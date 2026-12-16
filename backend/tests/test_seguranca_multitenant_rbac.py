from types import SimpleNamespace
from decimal import Decimal
import uuid
import pytest
from django.core.exceptions import ValidationError as DjangoValidationError
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import PasswordlessLoginToken, User, UserRole
from apps.ciclos.models import Ciclo, StatusCiclo, TipoCiclo
from apps.clientes.models import Cliente, ClienteAceiteLink, StatusCliente, TipoCliente
from apps.comunicacao.models import Comentario
from apps.contratos.models import Contrato, StatusContrato
from apps.core.permissions import IsClienteGerente, IsEmpresaUser
from apps.notificacoes.models import (
    CategoriaNotificacao,
    ConfiguracaoNotificacao,
    TimelineEvent,
    TipoEventoTimeline,
)
from apps.pedidos.models import Pedido, PrioridadePedido
from apps.tarefas.models import Tarefa


def _results(data):
    if isinstance(data, dict) and "results" in data:
        return data["results"]
    return data


@pytest.mark.django_db
class TestSegurancaMultiTenantRBAC:
    def setup_method(self):
        self.admin = User.objects.create_user(
            username="sec_admin",
            email="sec_admin@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_ADMIN,
            is_staff=True,
        )
        self.tecnico = User.objects.create_user(
            username="sec_tecnico",
            email="sec_tecnico@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_TECNICO,
        )
        self.cliente_a = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Tenant Alpha Ltda",
            cnpj="11.222.333/0001-81",
            email_contato="alpha@empresa.com",
            status=StatusCliente.ATIVO,
        )
        self.cliente_b = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Tenant Beta Ltda",
            cnpj="22.333.444/0001-09",
            email_contato="beta@empresa.com",
            status=StatusCliente.ATIVO,
        )
        self.gerente_a = User.objects.create_user(
            username="sec_gerente_a",
            email="gerente_a@alpha.com",
            password="password123",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_a,
        )
        self.analista_a = User.objects.create_user(
            username="sec_analista_a",
            email="analista_a@alpha.com",
            password="password123",
            role=UserRole.CLIENTE_ANALISTA,
            cliente=self.cliente_a,
        )
        self.gerente_b = User.objects.create_user(
            username="sec_gerente_b",
            email="gerente_b@beta.com",
            password="password123",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_b,
        )
        self.sem_cliente = User.objects.create_user(
            username="sec_sem_cliente",
            email="orphan@none.com",
            password="password123",
            role=UserRole.CLIENTE_ANALISTA,
            cliente=None,
        )
        self.contrato_a = Contrato.objects.create(
            numero="CT-SEC-A-001",
            cliente=self.cliente_a,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("40.00"),
            saldo=Decimal("40.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )
        self.pedido_a = Pedido.objects.create(
            protocolo="OS-SEC-A-001",
            cliente=self.cliente_a,
            contrato=self.contrato_a,
            assunto="Pedido Alpha",
            descricao="Desc Alpha",
            prioridade=PrioridadePedido.MEDIA,
            criado_por=self.gerente_a,
        )
        self.ciclo_a = Ciclo.objects.create(
            pedido=self.pedido_a,
            tipo=TipoCiclo.ANALISE,
            operador=self.tecnico,
            horas_estimadas=Decimal("4.00"),
            status=StatusCiclo.EM_EXECUCAO,
        )
        self.tarefa_a = Tarefa.objects.create(
            ciclo=self.ciclo_a,
            descricao="Tarefa Alpha",
            horas_estimadas=Decimal("2.00"),
        )
        self.comentario_a = Comentario.objects.create(
            ciclo=self.ciclo_a,
            autor=self.gerente_a,
            texto="Comentário confidencial Alpha",
        )
        self.timeline_a = TimelineEvent.objects.create(
            pedido=self.pedido_a,
            autor=self.admin,
            tipo=TipoEventoTimeline.PEDIDO_CRIADO,
            descricao="Evento Alpha",
        )

    def _client_for(self, user):
        api = APIClient()
        api.force_authenticate(user=user)
        return api

    # --- DT-02: Core Permissions Fail-Closed ---
    def test_is_empresa_user_precedencia_e_superuser(self):
        perm = IsEmpresaUser()
        anon = SimpleNamespace(is_authenticated=False, role=None, is_staff=True, is_superuser=False)
        assert perm.has_permission(SimpleNamespace(user=anon), None) is False

        superu = SimpleNamespace(is_authenticated=True, role=UserRole.CLIENTE_ANALISTA, is_staff=False, is_superuser=True)
        assert perm.has_permission(SimpleNamespace(user=superu), None) is True

        assert perm.has_permission(SimpleNamespace(user=self.tecnico), None) is True
        assert perm.has_permission(SimpleNamespace(user=self.gerente_a), None) is False

    def test_is_cliente_gerente_fail_closed(self):
        perm = IsClienteGerente()
        req = SimpleNamespace(user=self.gerente_a)
        # Objeto sem cliente_id/pedido/ciclo -> fail-closed (False)
        assert perm.has_object_permission(req, None, SimpleNamespace(nome="solto")) is False
        # Objeto do próprio cliente
        assert perm.has_object_permission(req, None, self.pedido_a) is True
        assert perm.has_object_permission(req, None, self.ciclo_a) is True
        assert perm.has_object_permission(req, None, self.tarefa_a) is True
        # Objeto de outro cliente
        req_b = SimpleNamespace(user=self.gerente_b)
        assert perm.has_object_permission(req_b, None, self.pedido_a) is False
        assert perm.has_object_permission(req_b, None, self.tarefa_a) is False

    # --- DT-01: Multi-Tenant Isolation ---
    def test_isolamento_users_ciclos_tarefas_timeline_comunicacao(self):
        cli_b = self._client_for(self.gerente_b)
        cli_orphan = self._client_for(self.sem_cliente)
        cli_a = self._client_for(self.gerente_a)

        # Users
        users_a = _results(cli_a.get("/api/v1/auth/users/").data)
        assert all(u["cliente"] == self.cliente_a.id for u in users_a)
        assert _results(cli_orphan.get("/api/v1/auth/users/").data) == []

        # Ciclos
        assert cli_b.get(f"/api/v1/ciclos/{self.ciclo_a.id}/").status_code == 404
        assert _results(cli_b.get("/api/v1/ciclos/").data) == []
        assert _results(cli_orphan.get("/api/v1/ciclos/").data) == []
        assert cli_a.get(f"/api/v1/ciclos/{self.ciclo_a.id}/").status_code == 200

        # Tarefas
        assert cli_b.get(f"/api/v1/tarefas/{self.tarefa_a.id}/").status_code == 404
        assert _results(cli_b.get("/api/v1/tarefas/").data) == []
        assert _results(cli_orphan.get("/api/v1/tarefas/").data) == []
        assert cli_a.get(f"/api/v1/tarefas/{self.tarefa_a.id}/").status_code == 200

        # Timeline
        assert cli_b.get(f"/api/v1/notificacoes/timeline/{self.timeline_a.id}/").status_code == 404
        assert _results(cli_b.get("/api/v1/notificacoes/timeline/").data) == []
        assert _results(cli_orphan.get("/api/v1/notificacoes/timeline/").data) == []
        assert cli_a.get(f"/api/v1/notificacoes/timeline/{self.timeline_a.id}/").status_code == 200

        # Comentários sem cliente_id
        assert _results(cli_orphan.get("/api/v1/comunicacao/comentarios/").data) == []

    # --- RF-03: Segregação EMPRESA_ADMIN vs EMPRESA_TECNICO ---
    def test_segregacao_empresa_tecnico_clientes_contratos_notificacoes(self):
        cli_tec = self._client_for(self.tecnico)
        cli_admin = self._client_for(self.admin)
        cli_analista = self._client_for(self.analista_a)

        # Clientes: sincronizar_drive, atualizar_perfil, criar usuario
        assert cli_tec.post(f"/api/v1/clientes/{self.cliente_a.id}/sincronizar_drive/").status_code == 403
        assert cli_tec.patch(f"/api/v1/clientes/{self.cliente_a.id}/atualizar_perfil/", {"telefone": "11999999999"}).status_code == 403
        assert cli_tec.post(f"/api/v1/clientes/{self.cliente_a.id}/usuarios/", {"email": "x@alpha.com"}).status_code == 403

        # Contratos: ações administrativas bloqueadas para EMPRESA_TECNICO
        assert cli_tec.get(f"/api/v1/contratos/{self.contrato_a.id}/destinatarios_extrato/").status_code == 403
        assert cli_tec.patch(f"/api/v1/contratos/{self.contrato_a.id}/atualizar_emails/", {"emails": []}).status_code == 403
        assert cli_admin.get(f"/api/v1/contratos/{self.contrato_a.id}/destinatarios_extrato/").status_code == 200

        # Preservação de leitura para CLIENTE_ANALISTA
        assert cli_analista.get(f"/api/v1/contratos/{self.contrato_a.id}/auditoria/").status_code == 200
        assert cli_analista.get(f"/api/v1/contratos/{self.contrato_a.id}/extrato/").status_code == 200

        # ConfiguracaoNotificacaoViewSet restrito a EMPRESA_ADMIN
        ConfiguracaoNotificacao.objects.get_or_create(
            codigo="TESTE_SEC",
            defaults={
                "categoria": CategoriaNotificacao.AUTENTICACAO,
                "nome": "Teste Sec",
                "descricao": "Desc",
            },
        )
        assert cli_tec.get("/api/v1/notificacoes/configuracoes-notificacoes/").status_code == 403
        assert cli_admin.get("/api/v1/notificacoes/configuracoes-notificacoes/").status_code == 200

    # --- RF-04: Magic Login Hardening ---
    def test_magic_login_uuid_invalido_usuario_inativo_e_uso_unico(self):
        anon = APIClient()

        # UUID malformado -> 404 (nunca 500)
        res_bad = anon.post("/api/v1/auth/magic-link/verify/", {"token": "nao-e-uuid"})
        assert res_bad.status_code == 404

        # Usuário inativo -> 403 com code=user_inactive e token preservado como não usado
        inativo = User.objects.create_user(
            username="sec_inativo",
            email="inativo@alpha.com",
            password="password123",
            role=UserRole.CLIENTE_ANALISTA,
            cliente=self.cliente_a,
            is_active=False,
        )
        tok_inativo = PasswordlessLoginToken.objects.create(
            user=inativo,
            expira_em=timezone.now() + timezone.timedelta(minutes=15),
        )
        res_inativo = anon.post("/api/v1/auth/magic-link/verify/", {"token": str(tok_inativo.token)})
        assert res_inativo.status_code == 403
        assert res_inativo.data.get("code") == "user_inactive"
        tok_inativo.refresh_from_db()
        assert tok_inativo.usado is False

        # Uso único: 1ª vez 200, 2ª vez 409
        tok_ok = PasswordlessLoginToken.objects.create(
            user=self.gerente_a,
            expira_em=timezone.now() + timezone.timedelta(minutes=15),
        )
        res_1 = anon.post("/api/v1/auth/magic-link/verify/", {"token": str(tok_ok.token)})
        assert res_1.status_code == 200
        res_2 = anon.post("/api/v1/auth/magic-link/verify/", {"token": str(tok_ok.token)})
        assert res_2.status_code == 409

    # --- RF-05: Proteção de Tokens e Unicidade CPF/CNPJ ---
    def test_ocultacao_aceite_token_e_unicidade_cpf_cnpj(self):
        ClienteAceiteLink.objects.create(
            cliente=self.cliente_a,
            data_expiracao=timezone.now() + timezone.timedelta(days=7),
        )
        cli_admin = self._client_for(self.admin)
        cli_tec = self._client_for(self.tecnico)

        with override_settings(DEBUG=False):
            res_admin = cli_admin.get(f"/api/v1/clientes/{self.cliente_a.id}/")
            assert res_admin.status_code == 200
            assert res_admin.data["aceite_token"] is None

            res_reenvio = cli_admin.post(f"/api/v1/clientes/{self.cliente_a.id}/reenviar_aprovacao/")
            assert res_reenvio.status_code == 200
            assert res_reenvio.data["token"] is None

        with override_settings(DEBUG=True):
            assert cli_admin.get(f"/api/v1/clientes/{self.cliente_a.id}/").data["aceite_token"] is not None
            assert cli_tec.get(f"/api/v1/clientes/{self.cliente_a.id}/").data["aceite_token"] is None

        # Unicidade CNPJ normalizado via API
        res_dup_cnpj = cli_admin.post(
            "/api/v1/clientes/",
            {
                "tipo": TipoCliente.PJ,
                "razao_social": "Clone Alpha Ltda",
                "cnpj": "11222333000181",  # mesmos dígitos sem máscara
                "email_contato": "clone@alpha.com",
            },
        )
        assert res_dup_cnpj.status_code == 400
        assert "cnpj" in res_dup_cnpj.data

        # Unicidade CPF normalizado no model
        Cliente.objects.create(
            tipo=TipoCliente.PF,
            nome_completo="Pessoa Um",
            cpf="529.982.247-25",
            email_contato="pf1@alpha.com",
        )
        with pytest.raises(DjangoValidationError):
            Cliente.objects.create(
                tipo=TipoCliente.PF,
                nome_completo="Pessoa Dois",
                cpf="52998224725",
                email_contato="pf2@alpha.com",
            )
