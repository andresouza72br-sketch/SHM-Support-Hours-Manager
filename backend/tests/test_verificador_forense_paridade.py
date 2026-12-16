import re
from decimal import Decimal
from pathlib import Path

import pytest
from django.utils import timezone

from apps.accounts.models import User, UserRole
from apps.clientes.models import Cliente, StatusCliente, TipoCliente
from apps.contratos.forensic_service import ForensicAuditService
from apps.contratos.models import Contrato, NivelRelevanciaAudit, StatusContrato


def _carregar_modulo_verificador():
    raiz = Path(__file__).resolve().parents[2]
    ts_path = raiz / "frontend" / "src" / "utils" / "verificador_script.ts"
    conteudo = ts_path.read_text(encoding="utf-8")
    match = re.search(
        r"export const SCRIPT_PYTHON_VERIFICADOR\s*=\s*`([\s\S]*?)`;",
        conteudo,
    )
    assert match is not None, "SCRIPT_PYTHON_VERIFICADOR não encontrado em verificador_script.ts"
    codigo_py = match.group(1).replace("\\`", "`").replace("\\${", "${").replace("\\\\", "\\")
    namespace = {}
    exec(compile(codigo_py, str(ts_path), "exec"), namespace)
    return namespace


@pytest.mark.django_db
class TestVerificadorForenseParidade:
    def setup_method(self):
        self.admin = User.objects.create_user(
            username="forense_paridade_admin",
            email="forense_paridade@empresa.com",
            password="password123",
            role=UserRole.EMPRESA_ADMIN,
            is_staff=True,
        )
        self.cliente = Cliente.objects.create(
            tipo=TipoCliente.PJ,
            razao_social="Cliente Forense Paridade Ltda",
            cnpj="55.666.777/0001-88",
            email_contato="forense@paridade.com",
            status=StatusCliente.ATIVO,
        )
        self.contrato = Contrato.objects.create(
            numero="CT-FORENSE-PAR-001",
            cliente=self.cliente,
            data_inicio=timezone.localdate(),
            horas_contratadas=Decimal("100.00"),
            saldo=Decimal("100.00"),
            status=StatusContrato.ATIVO,
            criado_por=self.admin,
        )

    def _exportar_evento(self, log):
        return {
            "id": str(log.id),
            "particao": log.particao,
            "sequencia": log.sequencia,
            "timestamp": log.timestamp.isoformat(),
            "usuario_id": log.usuario_id,
            "tipo_evento": log.tipo_evento,
            "payload_hash": log.payload_hash,
            "dados_payload": log.dados_payload,
            "previous_hash": log.previous_hash,
            "current_hash": log.current_hash,
        }

    def test_verificador_valida_trilha_real_do_forensic_audit_service(self):
        mod = _carregar_modulo_verificador()

        log1 = ForensicAuditService.registrar_evento(
            tipo_evento="criacao",
            descricao="Criação do contrato",
            nivel_relevancia=NivelRelevanciaAudit.N1,
            contrato=self.contrato,
            cliente=self.cliente,
            usuario=self.admin,
            justificativa="Justificativa pericial inicial válida",
            dados_payload={"horas": Decimal("100.00"), "ativo": True},
        )
        log2 = ForensicAuditService.registrar_evento(
            tipo_evento="edicao",
            descricao="Atualização de observações",
            nivel_relevancia=NivelRelevanciaAudit.N2,
            contrato=self.contrato,
            cliente=self.cliente,
            usuario=None,
            dados_payload={},
        )

        eventos = [self._exportar_evento(log1), self._exportar_evento(log2)]
        valido, logs, stats = mod["validar_trilha_forense"](eventos)

        assert valido is True, f"Falha inesperada na validação: {logs}"
        assert stats["status_geral"] == "INTEGRA"
        assert stats["eventos_validos"] == 2

    def test_verificador_detecta_adulteracao_de_payload_e_hash(self):
        mod = _carregar_modulo_verificador()

        log1 = ForensicAuditService.registrar_evento(
            tipo_evento="criacao",
            descricao="Criação do contrato",
            nivel_relevancia=NivelRelevanciaAudit.N1,
            contrato=self.contrato,
            cliente=self.cliente,
            usuario=self.admin,
            justificativa="Justificativa pericial inicial válida",
            dados_payload={"horas": Decimal("100.00")},
        )

        evento_payload_adulterado = self._exportar_evento(log1)
        evento_payload_adulterado["dados_payload"] = {"horas": "999.00"}
        valido, _, stats = mod["validar_trilha_forense"]([evento_payload_adulterado])
        assert valido is False
        assert stats["status_geral"] == "ADULTERADA"

        evento_hash_adulterado = self._exportar_evento(log1)
        evento_hash_adulterado["current_hash"] = "f" * 64
        valido2, _, stats2 = mod["validar_trilha_forense"]([evento_hash_adulterado])
        assert valido2 is False
        assert stats2["status_geral"] == "ADULTERADA"
