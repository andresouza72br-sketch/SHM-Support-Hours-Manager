import inspect
from unittest.mock import MagicMock, patch

import pytest
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import RequestFactory, override_settings
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.core.exceptions import custom_exception_handler
from apps.core.models import ConfiguracaoBranding
from apps.core.storage import google_drive_service
from apps.core.storage.google_drive_service import GoogleDriveStorageService
from apps.core.utils import get_client_ip


def test_p19_spectacular_version_e_caches_configurados():
    assert settings.SPECTACULAR_SETTINGS["VERSION"] == "2.6.0"
    assert "default" in settings.CACHES
    assert settings.CACHES["default"]["BACKEND"]


@pytest.mark.django_db
def test_p19_branding_validacao_cor_hex():
    branding = ConfiguracaoBranding.get_instancia()
    branding.cor_primaria_hex = "azul"
    with pytest.raises(ValidationError):
        branding.clean()

    admin = User.objects.create_user(
        username="admin_p19_hex",
        email="admin_p19_hex@shm.com",
        password="123",
        role=UserRole.EMPRESA_ADMIN,
    )
    api = APIClient()
    api.force_authenticate(user=admin)

    resp_invalido = api.patch("/api/v1/admin/branding/", {"cor_primaria_hex": "#12345"}, format="json")
    assert resp_invalido.status_code == 400
    assert "cor_primaria_hex" in resp_invalido.json()

    resp_valido = api.patch("/api/v1/admin/branding/", {"cor_primaria_hex": "#1e40af"}, format="json")
    assert resp_valido.status_code == 200
    assert resp_valido.json()["cor_primaria_hex"] == "#1E40AF"


def test_p19_google_drive_sem_magicmock_email_parametrizado_e_cache_oauth(monkeypatch):
    source = inspect.getsource(google_drive_service)
    assert "unittest.mock" not in source
    assert "MagicMock" not in source
    assert "proj.eng.sw@gmail.com" not in source

    monkeypatch.setenv("GOOGLE_DRIVE_REFRESH_TOKEN", "fake-refresh-token")
    monkeypatch.delenv("GOOGLE_DRIVE_USER_EMAIL", raising=False)
    with override_settings(GOOGLE_DRIVE_DEFAULT_EMAIL="drive-corp@empresa.com"):
        svc = GoogleDriveStorageService()
        assert svc.obter_service_account_email() == "drive-corp@empresa.com"

    cache.delete(GoogleDriveStorageService.OAUTH_TOKEN_CACHE_KEY)
    monkeypatch.setenv("GOOGLE_DRIVE_OAUTH_CLIENT_ID", "cid-test")
    monkeypatch.setenv("GOOGLE_DRIVE_OAUTH_CLIENT_SECRET", "csec-test")

    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = {"access_token": "tok-cached-123", "expires_in": 3600}

    with patch("apps.core.storage.google_drive_service.requests.post", return_value=fake_resp) as mock_post:
        svc = GoogleDriveStorageService()
        s1 = svc._obter_sessao_autenticada()
        s2 = svc._obter_sessao_autenticada()
        assert s1.headers["Authorization"] == "Bearer tok-cached-123"
        assert s2.headers["Authorization"] == "Bearer tok-cached-123"
        assert mock_post.call_count == 1

    cache.delete(GoogleDriveStorageService.OAUTH_TOKEN_CACHE_KEY)


@pytest.mark.django_db
def test_p19_seed_demo_data_bloqueado_quando_debug_false(monkeypatch):
    monkeypatch.delenv("ALLOW_SEED_IN_PRODUCTION", raising=False)
    with override_settings(DEBUG=False):
        with pytest.raises(CommandError, match="DEBUG=False"):
            call_command("seed_demo_data")


def test_p19_get_client_ip_politica_proxy_confiavel():
    rf = RequestFactory()
    req = rf.get(
        "/api/v1/status/",
        HTTP_X_FORWARDED_FOR="198.51.100.77, 203.0.113.10",
        REMOTE_ADDR="10.0.0.2",
    )

    with override_settings(USE_X_FORWARDED_FOR=True, TRUSTED_PROXY_COUNT=1):
        assert get_client_ip(req) == "203.0.113.10"

    with override_settings(USE_X_FORWARDED_FOR=False, TRUSTED_PROXY_COUNT=1):
        assert get_client_ip(req) == "10.0.0.2"

    with override_settings(USE_X_FORWARDED_FOR=True, TRUSTED_PROXY_COUNT=0):
        assert get_client_ip(req) == "10.0.0.2"


def test_p19_custom_exception_handler_debug_controlado():
    exc = RuntimeError("falha interna simulada")

    with override_settings(DEBUG=False):
        resp_prod = custom_exception_handler(exc, {})
        assert resp_prod.status_code == 500
        assert "debug_error" not in resp_prod.data

    with override_settings(DEBUG=True):
        resp_dev = custom_exception_handler(exc, {})
        assert resp_dev.status_code == 500
        assert resp_dev.data["debug_error"] == "falha interna simulada"
        assert resp_dev.data["exception_type"] == "RuntimeError"
