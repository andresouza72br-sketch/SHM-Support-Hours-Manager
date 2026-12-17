from decimal import Decimal
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User, UserRole
from apps.ciclos.models import Ciclo, StatusCiclo, TipoCiclo
from apps.clientes.models import Cliente, StatusCliente, TipoCliente
from apps.comunicacao.models import Comentario, ReacaoComentario
from apps.contratos.models import Contrato, StatusContrato
from apps.notificacoes.models import Notification
from apps.pedidos.models import Pedido, PrioridadePedido, StatusPedido
from apps.tarefas.models import Tarefa


@pytest.mark.django_db
class TestIntegridadeDominiosSeguranca:
    def setup_method(self):
        self.admin = User.objects.create_user(
            username="dom_admin",
            email="dom_admin@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_ADMIN,
            is_staff=True,
        )
        self.tecnico = User.objects.create_user(
            username="dom_tecnico",
            email="dom_tecnico@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_TECNICO,
        )
        self.cliente_a = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Dominio Alpha",
            cnpj="33.444.555/0001-24",
            email_contato="dom_a@empresa.com",
            status=StatusCliente.ATIVO,
        )
        self.cliente_b = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Dominio Beta",
            cnpj="44.555.666/0001-52",
            email_contato="dom_b@empresa.com",
            status=StatusCliente.ATIVO,
        )
        self.gerente_a = User.objects.create_user(
            username="dom_gerente_a",
            email="dom_ga@alpha.com",
            password="password123",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_a,
        )
        self.gerente_b = User.objects.create_user(
            username="dom_gerente_b",
            email="dom_gb@beta.com",
            password="password123",
            role=UserRole.CLIENTE_GERENTE,
            cliente=self.cliente_b,
        )
        self.contrato_a = Contrato.objects.create(
            numero="CT-DOM-A-001",
            cliente=self.cliente_a,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("40.00"),
            saldo=Decimal("40.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )
        self.contrato_a_pendente = Contrato.objects.create(
            numero="CT-DOM-A-002",
            cliente=self.cliente_a,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("10.00"),
            saldo=Decimal("10.00"),
            status=StatusContrato.PENDENTE_ACEITE,
            criado_por=self.admin,
        )
        self.contrato_b = Contrato.objects.create(
            numero="CT-DOM-B-001",
            cliente=self.cliente_b,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("20.00"),
            saldo=Decimal("20.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )
        self.pedido_a = Pedido.objects.create(
            protocolo="OS-DOM-A-001",
            cliente=self.cliente_a,
            contrato=self.contrato_a,
            assunto="Pedido Ativo",
            descricao="Desc",
            prioridade=PrioridadePedido.MEDIA,
            criado_por=self.gerente_a,
        )
        self.ciclo_aberto = Ciclo.objects.create(
            pedido=self.pedido_a,
            tipo=TipoCiclo.ANALISE,
            operador=self.tecnico,
            horas_estimadas=Decimal("5.00"),
            status=StatusCiclo.EM_EXECUCAO,
        )
        self.ciclo_aceito = Ciclo.objects.create(
            pedido=self.pedido_a,
            tipo=TipoCiclo.EVOLUTIVA,
            operador=self.tecnico,
            horas_estimadas=Decimal("5.00"),
            status=StatusCiclo.ACEITO,
        )

    def _client_for(self, user):
        api = APIClient()
        api.force_authenticate(user=user)
        return api

    # --- RF-06: Pedidos ---
    def test_pedido_ownership_contrato_ativo_e_imutabilidade_terminal(self):
        cli_a = self._client_for(self.gerente_a)
        cli_admin = self._client_for(self.admin)

        # Contrato de outro tenant -> 403
        res_cross = cli_a.post(
            "/api/v1/pedidos/",
            {
                "contrato": self.contrato_b.id,
                "assunto": "Tentativa cross-tenant",
                "descricao": "Desc",
            },
        )
        assert res_cross.status_code == 403

        # Contrato não-ativo -> 400
        res_pendente = cli_a.post(
            "/api/v1/pedidos/",
            {
                "contrato": self.contrato_a_pendente.id,
                "assunto": "Contrato pendente",
                "descricao": "Desc",
            },
        )
        assert res_pendente.status_code == 400

        # Pedido concluído bloqueia PATCH, DELETE e adicionar_anexos (mesmo para EMPRESA_ADMIN)
        pedido_concluido = Pedido.objects.create(
            protocolo="OS-DOM-CONC-001",
            cliente=self.cliente_a,
            contrato=self.contrato_a,
            assunto="Concluído",
            descricao="Desc",
            status=StatusPedido.CONCLUIDO,
            criado_por=self.gerente_a,
        )
        assert cli_admin.patch(f"/api/v1/pedidos/{pedido_concluido.id}/", {"assunto": "Alterado"}).status_code == 400
        assert cli_admin.delete(f"/api/v1/pedidos/{pedido_concluido.id}/").status_code == 400
        arquivo = SimpleUploadedFile("doc.txt", b"conteudo", content_type="text/plain")
        assert cli_admin.post(
            f"/api/v1/pedidos/{pedido_concluido.id}/adicionar_anexos/",
            {"anexos": arquivo},
            format="multipart",
        ).status_code == 400

    # --- RF-07: Ciclos & Tarefas ---
    def test_ciclo_escrita_empresa_e_campos_read_only(self):
        cli_a = self._client_for(self.gerente_a)
        cli_admin = self._client_for(self.admin)

        # Cliente não pode criar/editar/excluir ciclo
        assert cli_a.post("/api/v1/ciclos/", {"pedido": self.pedido_a.id, "tipo": TipoCiclo.ANALISE}).status_code == 403
        assert cli_a.patch(f"/api/v1/ciclos/{self.ciclo_aberto.id}/", {"horas_estimadas": "9.00"}).status_code == 403
        assert cli_a.delete(f"/api/v1/ciclos/{self.ciclo_aberto.id}/").status_code == 403

        # Campos de estado/auditoria são ignorados em PATCH
        res = cli_admin.patch(
            f"/api/v1/ciclos/{self.ciclo_aberto.id}/",
            {"status": StatusCiclo.ACEITO, "horas_realizadas": "99.00", "aprovado_metodo": "FORJADO"},
        )
        assert res.status_code == 200
        self.ciclo_aberto.refresh_from_db()
        assert self.ciclo_aberto.status == StatusCiclo.EM_EXECUCAO
        assert self.ciclo_aberto.horas_realizadas == Decimal("0.00")
        assert self.ciclo_aberto.aprovado_metodo != "FORJADO"

    def test_tarefa_bloqueio_ciclo_terminal_e_ciclo_imutavel(self):
        cli_admin = self._client_for(self.admin)

        # Criar tarefa em ciclo aceito -> 400
        res_create = cli_admin.post(
            "/api/v1/tarefas/",
            {"ciclo": self.ciclo_aceito.id, "descricao": "Bloqueada", "horas_estimadas": "1.00"},
        )
        assert res_create.status_code == 400

        # Editar/deletar tarefa existente em ciclo aceito -> 400
        tarefa_aceita = Tarefa.objects.create(ciclo=self.ciclo_aceito, descricao="Antiga", horas_estimadas=Decimal("1.00"))
        assert cli_admin.patch(f"/api/v1/tarefas/{tarefa_aceita.id}/", {"descricao": "Novo"}).status_code == 400
        assert cli_admin.delete(f"/api/v1/tarefas/{tarefa_aceita.id}/").status_code == 400

        # Trocar ciclo de tarefa em ciclo aberto -> 400
        tarefa_aberta = Tarefa.objects.create(ciclo=self.ciclo_aberto, descricao="Aberta", horas_estimadas=Decimal("1.00"))
        outro_ciclo = Ciclo.objects.create(
            pedido=self.pedido_a,
            tipo=TipoCiclo.ANALISE,
            operador=self.tecnico,
            status=StatusCiclo.EM_EXECUCAO,
        )
        res_move = cli_admin.patch(f"/api/v1/tarefas/{tarefa_aberta.id}/", {"ciclo": outro_ciclo.id})
        assert res_move.status_code == 400

    # --- RF-08: Comunicação ---
    def test_comunicacao_moderacao_idor_reacao_reconversao_e_arvore(self):
        cli_admin = self._client_for(self.admin)
        cli_tec = self._client_for(self.tecnico)
        cli_a = self._client_for(self.gerente_a)
        cli_b = self._client_for(self.gerente_b)

        # Cross-tenant IDOR no POST
        assert cli_b.post(
            "/api/v1/comunicacao/comentarios/",
            {"ciclo": self.ciclo_aberto.id, "texto": "Invasão"},
        ).status_code == 403

        # Comentário raiz + árvore de profundidade 2 (herança de ciclo via parent)
        c_raiz = cli_a.post(
            "/api/v1/comunicacao/comentarios/",
            {"ciclo": self.ciclo_aberto.id, "texto": "Raiz"},
        )
        assert c_raiz.status_code == 201
        raiz_id = c_raiz.data["id"]

        c_n1 = cli_a.post(
            "/api/v1/comunicacao/comentarios/",
            {"parent": raiz_id, "texto": "Resposta N1"},
        )
        assert c_n1.status_code == 201
        n1_id = c_n1.data["id"]

        c_n2 = cli_a.post(
            "/api/v1/comunicacao/comentarios/",
            {"parent": n1_id, "texto": "Resposta N2"},
        )
        assert c_n2.status_code == 201

        # Parent de outro ciclo -> 400
        assert cli_a.post(
            "/api/v1/comunicacao/comentarios/",
            {"ciclo": self.ciclo_aceito.id, "parent": raiz_id, "texto": "Cross-ciclo"},
        ).status_code == 400

        # Árvore recursiva serializada
        res_tree = cli_a.get(f"/api/v1/comunicacao/comentarios/{raiz_id}/")
        assert res_tree.status_code == 200
        assert len(res_tree.data["respostas"]) == 1
        assert len(res_tree.data["respostas"][0]["respostas"]) == 1
        assert res_tree.data["respostas"][0]["respostas"][0]["texto"] == "Resposta N2"

        # Curtida única normalizada para "like"
        r1 = cli_a.post(f"/api/v1/comunicacao/comentarios/{raiz_id}/reagir/", {"tipo": "curtir"})
        assert r1.status_code == 200
        assert ReacaoComentario.objects.filter(comentario_id=raiz_id, autor=self.gerente_a, tipo="like").count() == 1
        r2 = cli_a.post(f"/api/v1/comunicacao/comentarios/{raiz_id}/reagir/", {"tipo": "like"})
        assert r2.status_code == 200
        assert ReacaoComentario.objects.filter(comentario_id=raiz_id, autor=self.gerente_a).count() == 0

        # converter_em_tarefa: horas inválidas -> 400, 1ª conversão -> 200, 2ª conversão -> 400
        assert cli_tec.post(
            f"/api/v1/comunicacao/comentarios/{raiz_id}/converter_em_tarefa/",
            {"descricao": "Task", "horas_estimadas": "nao-decimal"},
        ).status_code == 400
        assert cli_tec.post(
            f"/api/v1/comunicacao/comentarios/{raiz_id}/converter_em_tarefa/",
            {"descricao": "Task OK", "horas_estimadas": "1.50"},
        ).status_code == 200
        assert cli_tec.post(
            f"/api/v1/comunicacao/comentarios/{raiz_id}/converter_em_tarefa/",
            {"descricao": "Task Dup", "horas_estimadas": "1.00"},
        ).status_code == 400

        # Moderação: EMPRESA_TECNICO não edita comentário de terceiros (403); EMPRESA_ADMIN pode moderar (200/204)
        assert cli_tec.patch(f"/api/v1/comunicacao/comentarios/{raiz_id}/", {"texto": "Edit tec"}).status_code == 403
        assert cli_admin.patch(f"/api/v1/comunicacao/comentarios/{raiz_id}/", {"texto": "Moderado"}).status_code == 200
        assert cli_admin.delete(f"/api/v1/comunicacao/comentarios/{n1_id}/").status_code == 204

    # --- RF-09: NotificationViewSet ---
    def test_notification_viewset_bloqueia_forjamento_post_put_patch(self):
        cli_a = self._client_for(self.gerente_a)
        notif = Notification.objects.create(
            usuario=self.gerente_a,
            titulo="Aviso",
            mensagem="Mensagem",
        )
        assert cli_a.post(
            "/api/v1/notificacoes/notificacoes/",
            {"usuario": self.gerente_b.id, "titulo": "Fake", "mensagem": "Spoof"},
        ).status_code == 405
        assert cli_a.put(
            f"/api/v1/notificacoes/notificacoes/{notif.id}/",
            {"titulo": "Alterado", "mensagem": "Alterado"},
        ).status_code == 405
        assert cli_a.patch(
            f"/api/v1/notificacoes/notificacoes/{notif.id}/",
            {"lida": True},
        ).status_code == 405
        assert cli_a.post(f"/api/v1/notificacoes/notificacoes/{notif.id}/marcar_lida/").status_code == 200
        assert cli_a.delete(f"/api/v1/notificacoes/notificacoes/{notif.id}/").status_code == 204
