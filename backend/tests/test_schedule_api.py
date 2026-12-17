from datetime import timedelta
from unittest.mock import patch
import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from apps.accounts.models import User, UserRole
from apps.clientes.models import Cliente, TipoCliente
from apps.schedule.models import Agendamento, StatusAgendamento, TipoEventoSchedule
from apps.schedule.services import ScheduleService

@pytest.mark.django_db
class TestScheduleAPI:
    def setup_method(self):
        self.client = APIClient()

        self.cliente_a = Cliente.objects.create(
            razao_social="Alpha Corp Ltda",
            nome_fantasia="Alpha",
            cnpj="11111111000100",
            tipo=TipoCliente.PJ,
        )
        self.cliente_b = Cliente.objects.create(
            razao_social="Beta Corp Ltda",
            nome_fantasia="Beta",
            cnpj="22222222000100",
            tipo=TipoCliente.PJ,
        )

        self.tecnico = User.objects.create_user(
            username="tecnico_api",
            email="tecnico@shm.local",
            role=UserRole.EMPRESA_TECNICO,
        )
        self.gerente_a = User.objects.create_user(
            username="gerente_a",
            email="gerente@alpha.com",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_a,
        )
        self.gerente_b = User.objects.create_user(
            username="gerente_b",
            email="gerente@beta.com",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_b,
        )

        # Reunião para cliente A
        self.agendamento_a = ScheduleService.criar_agendamento(
            cliente=self.cliente_a,
            organizador=self.tecnico,
            titulo="Alinhamento Alpha",
            data_inicio=timezone.now() + timedelta(days=1),
            participantes=[{"nome": "Alpha", "email": self.gerente_a.email, "usuario": self.gerente_a}],
            sincronizar_google=False,
        )
        # Reunião para cliente B
        self.agendamento_b = ScheduleService.criar_agendamento(
            cliente=self.cliente_b,
            organizador=self.tecnico,
            titulo="Alinhamento Beta",
            data_inicio=timezone.now() + timedelta(days=2),
            participantes=[{"nome": "Beta", "email": self.gerente_b.email, "usuario": self.gerente_b}],
            sincronizar_google=False,
        )

    def test_tecnico_visualiza_todos_agendamentos(self):
        self.client.force_authenticate(user=self.tecnico)
        res = self.client.get("/api/v1/schedule/agendamentos/")
        assert res.status_code == status.HTTP_200_OK
        results = res.data.get("results", res.data) if isinstance(res.data, dict) else res.data
        ids = [item["id"] for item in results]
        assert str(self.agendamento_a.id) in ids
        assert str(self.agendamento_b.id) in ids

    def test_isolamento_multitenant_cliente_ve_apenas_sua_empresa(self):
        self.client.force_authenticate(user=self.gerente_a)
        res = self.client.get("/api/v1/schedule/agendamentos/")
        assert res.status_code == status.HTTP_200_OK
        results = res.data.get("results", res.data) if isinstance(res.data, dict) else res.data
        ids = [item["id"] for item in results]
        assert str(self.agendamento_a.id) in ids
        assert str(self.agendamento_b.id) not in ids

    def test_cliente_nao_consegue_criar_agendamento_para_outro_cliente(self):
        self.client.force_authenticate(user=self.gerente_a)
        payload = {
            "cliente": self.cliente_b.id,
            "titulo": "Tentativa Invasiva",
            "data_inicio": (timezone.now() + timedelta(days=3)).isoformat(),
            "duracao_minutos": 45,
            "sincronizar_google": False,
        }
        res = self.client.post("/api/v1/schedule/agendamentos/", payload, format="json")
        assert res.status_code == status.HTTP_403_FORBIDDEN

    @patch("apps.schedule.google_service.GoogleCalendarService.criar_evento")
    def test_tecnico_cria_agendamento_com_sucesso(self, mock_google):
        mock_google.return_value = {
            "success": True,
            "google_event_id": "evt_google_999",
            "google_meet_link": "https://meet.google.com/shm-test-meet",
        }
        self.client.force_authenticate(user=self.tecnico)
        payload = {
            "cliente": self.cliente_a.id,
            "titulo": "Apresentação de Orçamento",
            "tipo": TipoEventoSchedule.ORCAMENTO,
            "data_inicio": (timezone.now() + timedelta(days=1)).isoformat(),
            "duracao_minutos": 45,
            "participantes": [
                {"nome": "Gerente", "email": "gerente@alpha.com", "usuario": self.gerente_a.id}
            ],
            "sincronizar_google": True,
        }
        res = self.client.post("/api/v1/schedule/agendamentos/", payload, format="json")
        assert res.status_code == status.HTTP_201_CREATED
        assert res.data["google_meet_link"] == "https://meet.google.com/shm-test-meet"
        assert res.data["google_sincronizado"] is True

    def test_cancelamento_de_agendamento(self):
        self.client.force_authenticate(user=self.tecnico)
        res = self.client.post(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/cancelar/",
            {"motivo": "Reunião desnecessária, resolvido por chamado."},
            format="json",
        )
        assert res.status_code == status.HTTP_200_OK
        assert res.data["status"] == StatusAgendamento.CANCELADO
        assert res.data["motivo_cancelamento"] == "Reunião desnecessária, resolvido por chamado."

    def test_endpoint_proxima_reuniao(self):
        self.client.force_authenticate(user=self.gerente_a)
        res = self.client.get("/api/v1/schedule/agendamentos/proxima/")
        assert res.status_code == status.HTTP_200_OK
        assert res.data is not None
        assert res.data["id"] == str(self.agendamento_a.id)

    def test_iniciar_e_concluir_agendamento_manual(self):
        """GAP-M03: endpoints manuais iniciar (em_andamento) e concluir (realizado)."""
        # Cliente não pode iniciar
        self.client.force_authenticate(user=self.gerente_a)
        res_forbidden = self.client.post(f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/iniciar/")
        assert res_forbidden.status_code == status.HTTP_403_FORBIDDEN

        # Técnico inicia -> em_andamento
        self.client.force_authenticate(user=self.tecnico)
        res_iniciar = self.client.post(f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/iniciar/")
        assert res_iniciar.status_code == status.HTTP_200_OK
        assert res_iniciar.data["status"] == StatusAgendamento.EM_ANDAMENTO

        # Concluir -> realizado
        res_concluir = self.client.post(f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/concluir/")
        assert res_concluir.status_code == status.HTTP_200_OK
        assert res_concluir.data["status"] == StatusAgendamento.REALIZADO

        # Concluir novamente -> 400
        res_repetido = self.client.post(f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/concluir/")
        assert res_repetido.status_code == status.HTTP_400_BAD_REQUEST

        from apps.contratos.models import ForensicAuditLog
        assert ForensicAuditLog.objects.filter(tipo_evento="SCHEDULE_AGENDAMENTO_INICIADO").exists()
        assert ForensicAuditLog.objects.filter(tipo_evento="SCHEDULE_AGENDAMENTO_REALIZADO").exists()

    def test_rsvp_participante_confirmado_e_recusado(self):
        """GAP-M03: endpoint manual de RSVP para participantes do agendamento."""
        from apps.schedule.models import ParticipanteAgendamento, StatusPresenca

        ParticipanteAgendamento.objects.get_or_create(
            agendamento=self.agendamento_a,
            email=self.gerente_a.email,
            defaults={
                "usuario": self.gerente_a,
                "nome": "Gerente Alpha",
            },
        )

        # Participante confirma presença -> 200
        self.client.force_authenticate(user=self.gerente_a)
        res_ok = self.client.post(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/rsvp/",
            {"status_presenca": StatusPresenca.CONFIRMADO},
            format="json",
        )
        assert res_ok.status_code == status.HTTP_200_OK
        part = self.agendamento_a.participantes.get(usuario=self.gerente_a)
        assert part.status_presenca == StatusPresenca.CONFIRMADO

        from apps.contratos.models import ForensicAuditLog
        assert ForensicAuditLog.objects.filter(tipo_evento="SCHEDULE_RSVP_REGISTRADO").exists()

        # Valor inválido -> 400
        res_inv = self.client.post(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/rsvp/",
            {"status_presenca": "talvez"},
            format="json",
        )
        assert res_inv.status_code == status.HTTP_400_BAD_REQUEST

    def test_filtros_invalidos_retornam_400_em_vez_de_500(self):
        """GAP-M06: query params malformados em GET /agendamentos/ retornam HTTP 400."""
        self.client.force_authenticate(user=self.tecnico)

        res_cliente = self.client.get("/api/v1/schedule/agendamentos/?cliente=abc")
        assert res_cliente.status_code == status.HTTP_400_BAD_REQUEST

        res_data = self.client.get("/api/v1/schedule/agendamentos/?data_inicio_apos=data-invalida")
        assert res_data.status_code == status.HTTP_400_BAD_REQUEST

    def test_p17_bloqueio_put_delete_e_validacao_patch_serializer(self):
        """P17.1: PUT e DELETE bloqueados (405); PATCH validado via AtualizarAgendamentoSerializer."""
        self.client.force_authenticate(user=self.tecnico)

        res_put = self.client.put(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/",
            {"titulo": "Substituir"},
            format="json",
        )
        assert res_put.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

        res_del = self.client.delete(f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/")
        assert res_del.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

        # PATCH com duracao_minutos inválida (< 5) -> 400
        res_patch_inv = self.client.patch(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/",
            {"duracao_minutos": 1},
            format="json",
        )
        assert res_patch_inv.status_code == status.HTTP_400_BAD_REQUEST

    def test_p17_cancelar_autorizacao_e_justificativa_minima(self):
        """P17.1: cancelar restringe a empresa/organizador (403) e exige motivo >= 5 chars (400)."""
        # Cliente que não é organizador -> 403
        self.client.force_authenticate(user=self.gerente_a)
        res_403 = self.client.post(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/cancelar/",
            {"motivo": "Tentativa sem ser organizador"},
            format="json",
        )
        assert res_403.status_code == status.HTTP_403_FORBIDDEN

        # Empresa com motivo curto (< 5 chars) -> 400
        self.client.force_authenticate(user=self.tecnico)
        res_400 = self.client.post(
            f"/api/v1/schedule/agendamentos/{self.agendamento_a.id}/cancelar/",
            {"motivo": "abc"},
            format="json",
        )
        assert res_400.status_code == status.HTTP_400_BAD_REQUEST

    def test_p17_google_calendar_atualizar_evento_fallback_nao_workspace(self):
        """P17.1: atualizar_evento faz retry sem attendees quando recebe HTTP 403 forbiddenForServiceAccounts."""
        from unittest.mock import MagicMock, patch
        from apps.schedule.google_service import GoogleCalendarService

        self.agendamento_a.google_event_id = "evt_test_123"
        self.agendamento_a.save(update_fields=["google_event_id"])

        resp_403 = MagicMock(status_code=403, text="forbiddenForServiceAccounts: attendees delegation required")
        resp_200 = MagicMock(status_code=200)
        resp_200.json.return_value = {"id": "evt_test_123", "hangoutLink": "https://meet.google.com/abc-defg-hij"}

        mock_session = MagicMock()
        mock_session.patch.side_effect = [resp_403, resp_200]

        svc = GoogleCalendarService()
        with patch.object(svc, "_tem_credenciais_configuradas", return_value=True), \
             patch.object(svc, "_obter_sessao_autenticada", return_value=mock_session):
            res = svc.atualizar_evento(self.agendamento_a)

        assert res["success"] is True
        assert mock_session.patch.call_count == 2
        segundo_payload = mock_session.patch.call_args_list[1].kwargs["json"]
        assert "attendees" not in segundo_payload
