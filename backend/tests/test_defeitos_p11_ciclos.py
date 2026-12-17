from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.ciclos.models import (
    Ciclo,
    CicloMagicLink,
    StatusCiclo,
    TipoAcaoMagicLink,
    TipoCiclo,
)
from apps.clientes.models import Cliente, StatusCliente, TipoCliente
from apps.contratos.models import Contrato, StatusContrato
from apps.pedidos.models import Pedido, PrioridadePedido


@pytest.mark.django_db
class TestDefeitosP11Ciclos:
    def setup_method(self):
        self.admin = User.objects.create_user(
            username="p11_ciclo_admin",
            email="p11_ciclo_admin@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_ADMIN,
            is_staff=True,
        )
        self.tecnico = User.objects.create_user(
            username="p11_ciclo_tecnico",
            email="p11_ciclo_tecnico@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_TECNICO,
        )
        self.cliente = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Cliente Ciclos P11 Ltda",
            cnpj="44.555.666/0001-77",
            email_contato="ciclos@p11.com",
            status=StatusCliente.ATIVO,
        )
        self.gerente = User.objects.create_user(
            username="p11_ciclo_gerente",
            email="gerente@ciclos-p11.com",
            password="password123",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente,
        )
        self.contrato = Contrato.objects.create(
            numero="CT-P11-CICLO-001",
            cliente=self.cliente,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("50.00"),
            saldo=Decimal("50.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )
        self.pedido = Pedido.objects.create(
            protocolo="OS-P11-001",
            cliente=self.cliente,
            contrato=self.contrato,
            assunto="Pedido P11",
            descricao="Descrição P11",
            prioridade=PrioridadePedido.MEDIA,
            criado_por=self.gerente,
        )

    def _criar_ciclo(self, status_ciclo, horas_estimadas="10.00", horas_realizadas="0.00"):
        return Ciclo.objects.create(
            pedido=self.pedido,
            tipo=TipoCiclo.ANALISE,
            operador=self.tecnico,
            horas_estimadas=Decimal(horas_estimadas),
            horas_realizadas=Decimal(horas_realizadas),
            status=status_ciclo,
        )

    def test_apresentar_orcamento_invalido_estado_e_horas_nao_numericas_retorna_400(self):
        client = APIClient()
        client.force_authenticate(user=self.tecnico)

        ciclo_em_exec = self._criar_ciclo(StatusCiclo.EM_EXECUCAO)
        resp_estado = client.post(
            f"/api/v1/ciclos/{ciclo_em_exec.id}/apresentar_orcamento/",
            {"horas_estimadas": "8.00"},
            format="json",
        )
        assert resp_estado.status_code == 400

        ciclo_orcado = self._criar_ciclo(StatusCiclo.ORCADO)
        resp_nan = client.post(
            f"/api/v1/ciclos/{ciclo_orcado.id}/apresentar_orcamento/",
            {"horas_estimadas": "nao-numerico"},
            format="json",
        )
        assert resp_nan.status_code == 400

    def test_transicoes_fora_da_maquina_de_estados_retornam_400(self):
        client_gerente = APIClient()
        client_gerente.force_authenticate(user=self.gerente)
        client_tecnico = APIClient()
        client_tecnico.force_authenticate(user=self.tecnico)

        ciclo_orcado = self._criar_ciclo(StatusCiclo.ORCADO)
        assert client_gerente.post(f"/api/v1/ciclos/{ciclo_orcado.id}/aprovar/").status_code == 400
        assert (
            client_gerente.post(
                f"/api/v1/ciclos/{ciclo_orcado.id}/rejeitar/",
                {"justificativa": "Motivo"},
                format="json",
            ).status_code
            == 400
        )

        ciclo_aguardando = self._criar_ciclo(StatusCiclo.AGUARDANDO_APROVACAO)
        assert client_tecnico.post(f"/api/v1/ciclos/{ciclo_aguardando.id}/iniciar_execucao/").status_code == 400

        ciclo_aprovado = self._criar_ciclo(StatusCiclo.APROVADO)
        assert client_tecnico.post(f"/api/v1/ciclos/{ciclo_aprovado.id}/solicitar_aceite/").status_code == 400

        ciclo_exec = self._criar_ciclo(StatusCiclo.EM_EXECUCAO, horas_realizadas="5.00")
        assert client_gerente.post(f"/api/v1/ciclos/{ciclo_exec.id}/aceitar/").status_code == 400
        assert (
            client_gerente.post(
                f"/api/v1/ciclos/{ciclo_exec.id}/recusar/",
                {"justificativa": "Motivo"},
                format="json",
            ).status_code
            == 400
        )

    def test_duplo_aceite_retorna_400_sem_duplo_debito_de_saldo(self):
        ciclo = self._criar_ciclo(
            StatusCiclo.AGUARDANDO_ACEITE,
            horas_estimadas="10.00",
            horas_realizadas="10.00",
        )
        client = APIClient()
        client.force_authenticate(user=self.gerente)

        resp1 = client.post(f"/api/v1/ciclos/{ciclo.id}/aceitar/")
        assert resp1.status_code == 200
        self.contrato.refresh_from_db()
        assert self.contrato.saldo == Decimal("40.00")

        resp2 = client.post(f"/api/v1/ciclos/{ciclo.id}/aceitar/")
        assert resp2.status_code == 400
        self.contrato.refresh_from_db()
        assert self.contrato.saldo == Decimal("40.00")

    def test_magic_link_acao_incompativel_retorna_400_sem_consumir_token(self):
        ciclo = self._criar_ciclo(StatusCiclo.AGUARDANDO_APROVACAO)
        link = CicloMagicLink.objects.create(
            ciclo=ciclo,
            tipo_acao=TipoAcaoMagicLink.APROVACAO_ORCAMENTO,
            expira_em=timezone.now() + timedelta(days=2),
        )
        client = APIClient()

        resp = client.post(
            f"/api/v1/ciclos/publico/{link.token}/",
            {"acao": "aceitar"},
            format="json",
        )

        assert resp.status_code == 400
        link.refresh_from_db()
        assert link.usado is False

    def test_magic_link_estado_invalido_retorna_400_sem_consumir_token(self):
        ciclo = self._criar_ciclo(StatusCiclo.EM_EXECUCAO)
        link = CicloMagicLink.objects.create(
            ciclo=ciclo,
            tipo_acao=TipoAcaoMagicLink.APROVACAO_ORCAMENTO,
            expira_em=timezone.now() + timedelta(days=2),
        )
        client = APIClient()

        resp = client.post(
            f"/api/v1/ciclos/publico/{link.token}/",
            {"acao": "aprovar"},
            format="json",
        )

        assert resp.status_code == 400
        link.refresh_from_db()
        assert link.usado is False

    def test_magic_link_aprovacao_valida_transita_e_consome_token(self):
        ciclo = self._criar_ciclo(StatusCiclo.AGUARDANDO_APROVACAO)
        link = CicloMagicLink.objects.create(
            ciclo=ciclo,
            tipo_acao=TipoAcaoMagicLink.APROVACAO_ORCAMENTO,
            expira_em=timezone.now() + timedelta(days=2),
        )
        client = APIClient()

        resp = client.post(
            f"/api/v1/ciclos/publico/{link.token}/",
            {"acao": "aprovar"},
            format="json",
        )

        assert resp.status_code == 200
        ciclo.refresh_from_db()
        link.refresh_from_db()
        assert ciclo.status == StatusCiclo.APROVADO
        assert link.usado is True
