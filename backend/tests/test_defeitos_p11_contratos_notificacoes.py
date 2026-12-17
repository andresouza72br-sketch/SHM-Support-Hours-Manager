from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.clientes.models import Cliente, StatusCliente, TipoCliente
from apps.contratos.models import Contrato, ContratoEmailNotificacao, StatusContrato
from apps.notificacoes.config_service import NotificacaoConfigService
from apps.notificacoes.models import ConfiguracaoNotificacao


@pytest.mark.django_db
class TestDefeitosP11ContratosNotificacoes:
    def setup_method(self):
        self.admin = User.objects.create_user(
            username="p11_admin",
            email="p11_admin@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_ADMIN,
            is_staff=True,
        )
        self.tecnico = User.objects.create_user(
            username="p11_tecnico",
            email="p11_tecnico@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_TECNICO,
        )
        self.cliente = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Cliente P11 Ltda",
            cnpj="33.444.555/0001-66",
            email_contato="contato@p11.com",
            status=StatusCliente.ATIVO,
        )
        self.analista = User.objects.create_user(
            username="p11_analista",
            email="analista@p11.com",
            password="password123",
            role=UserRole.CLIENTE_ANALISTA,
            cliente=self.cliente,
        )
        self.contrato = Contrato.objects.create(
            numero="CT-P11-001",
            cliente=self.cliente,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("40.00"),
            saldo=Decimal("40.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )
        self.destinatario = ContratoEmailNotificacao.objects.create(
            contrato=self.contrato,
            email="destinatario@p11.com",
            nome="Destinatário P11",
            status="pendente",
            convidado_por=self.admin,
            expira_em=timezone.now() + timedelta(days=15),
        )

    @patch(
        "apps.contratos.email_service.ContratoEmailNotificacaoService.enviar_convite_confirmacao_email",
        return_value=True,
    )
    def test_rf01_reenviar_convite_email_retorna_200_e_renova_token(self, mock_envio):
        client = APIClient()
        client.force_authenticate(user=self.admin)
        token_anterior = self.destinatario.token

        resp = client.post(
            f"/api/v1/contratos/{self.contrato.id}/reenviar_convite_email/",
            {"email": "destinatario@p11.com"},
            format="json",
        )

        assert resp.status_code == 200
        assert "destinatario" in resp.data
        assert resp.data["destinatario"]["email"] == "destinatario@p11.com"
        self.destinatario.refresh_from_db()
        assert self.destinatario.token != token_anterior
        assert self.destinatario.expira_em is not None
        assert self.destinatario.expira_em > timezone.now()
        mock_envio.assert_called_once()

    def test_rf01_reenviar_convite_email_inexistente_retorna_400(self):
        client = APIClient()
        client.force_authenticate(user=self.admin)

        resp = client.post(
            f"/api/v1/contratos/{self.contrato.id}/reenviar_convite_email/",
            {"email": "naoexiste@p11.com"},
            format="json",
        )

        assert resp.status_code == 400

    def test_rf01_reenviar_convite_email_bloqueado_para_tecnico_e_analista(self):
        for user in (self.tecnico, self.analista):
            client = APIClient()
            client.force_authenticate(user=user)
            resp = client.post(
                f"/api/v1/contratos/{self.contrato.id}/reenviar_convite_email/",
                {"email": "destinatario@p11.com"},
                format="json",
            )
            assert resp.status_code == 403

    def test_rf03_configuracoes_notificacoes_retorna_35_eventos_sem_paginacao(self):
        NotificacaoConfigService.garantir_configuracoes_padrao()
        client = APIClient()
        client.force_authenticate(user=self.admin)

        resp = client.get("/api/v1/notificacoes/configuracoes-notificacoes/")

        assert resp.status_code == 200
        assert isinstance(resp.data, list)
        assert len(resp.data) >= 35

    def test_rf03_configuracoes_notificacoes_bloqueia_post_e_delete_com_405(self):
        NotificacaoConfigService.garantir_configuracoes_padrao()
        cfg = ConfiguracaoNotificacao.objects.first()
        client = APIClient()
        client.force_authenticate(user=self.admin)

        resp_post = client.post(
            "/api/v1/notificacoes/configuracoes-notificacoes/",
            {"codigo": "evento_forjado", "nome": "Forjado"},
            format="json",
        )
        resp_delete = client.delete(
            f"/api/v1/notificacoes/configuracoes-notificacoes/{cfg.id}/"
        )

        assert resp_post.status_code == 405
        assert resp_delete.status_code == 405

    def test_rf03_garantir_configuracoes_padrao_preserva_nao_enviar_autor(self):
        NotificacaoConfigService.garantir_configuracoes_padrao()
        cfg = ConfiguracaoNotificacao.objects.first()
        valor_original = cfg.nao_enviar_autor
        cfg.nao_enviar_autor = not valor_original
        cfg.save(update_fields=["nao_enviar_autor"])

        NotificacaoConfigService.garantir_configuracoes_padrao()

        cfg.refresh_from_db()
        assert cfg.nao_enviar_autor is (not valor_original)
