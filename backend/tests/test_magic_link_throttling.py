import uuid
import pytest
from django.core.cache import cache
from rest_framework.test import APIClient
from apps.core.throttling import MagicLinkRateThrottle


@pytest.mark.django_db
def test_gap_x01_magic_link_rate_limit_retorna_429_e_isola_por_ip(monkeypatch):
    """GAP-X01: endpoints públicos de Magic Link limitam requisições por IP retornando HTTP 429."""
    cache.clear()
    monkeypatch.setattr(MagicLinkRateThrottle, "THROTTLE_RATES", {"magic_link": "2/min"})

    client = APIClient()
    token_fake = str(uuid.uuid4())
    url = f"/api/v1/contratos/aceite/{token_fake}/"

    # Primeiras 2 requisições do IP 10.0.0.1 passam pelo throttle (retornam 404 por token inexistente)
    r1 = client.get(url, REMOTE_ADDR="10.0.0.1")
    r2 = client.get(url, REMOTE_ADDR="10.0.0.1")
    assert r1.status_code == 404
    assert r2.status_code == 404

    # 3ª requisição do mesmo IP é bloqueada com HTTP 429
    r3 = client.get(url, REMOTE_ADDR="10.0.0.1")
    assert r3.status_code == 429

    # IP distinto continua liberado
    r_outro_ip = client.get(url, REMOTE_ADDR="10.0.0.2")
    assert r_outro_ip.status_code == 404

    cache.clear()


@pytest.mark.django_db
def test_gap_x01_todas_as_7_views_publicas_possuem_magic_link_throttle():
    """GAP-X01: garante que todos os 7 endpoints públicos de Magic Link usam MagicLinkRateThrottle."""
    from apps.accounts.views import PasswordlessRequestView, PasswordlessVerifyView
    from apps.ciclos.views import MagicLinkCicloView
    from apps.clientes.views import AceiteClienteView
    from apps.contratos.views import (
        AceiteContratoView,
        ConfirmarEmailNotificacaoView,
        RecusarEmailNotificacaoView,
    )

    views_publicas = [
        PasswordlessRequestView,
        PasswordlessVerifyView,
        MagicLinkCicloView,
        AceiteClienteView,
        AceiteContratoView,
        ConfirmarEmailNotificacaoView,
        RecusarEmailNotificacaoView,
    ]
    for view_cls in views_publicas:
        assert MagicLinkRateThrottle in getattr(view_cls, "throttle_classes", []), (
            f"{view_cls.__name__} deveria declarar MagicLinkRateThrottle"
        )
