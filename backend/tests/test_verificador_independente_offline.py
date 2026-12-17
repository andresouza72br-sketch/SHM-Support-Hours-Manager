import json
import subprocess
import sys
from pathlib import Path
import pytest

# Obtém o conteúdo do script diretamente de frontend/src/utils/verificador_script.ts
SCRIPT_TS_PATH = Path(__file__).resolve().parent.parent.parent / "frontend" / "src" / "utils" / "verificador_script.ts"


def extrair_script_python() -> str:
    content = SCRIPT_TS_PATH.read_text(encoding="utf-8")
    start_tag = "export const SCRIPT_PYTHON_VERIFICADOR = `"
    end_tag = "`;"
    start_idx = content.find(start_tag)
    if start_idx == -1:
        raise ValueError("Tag de início do script Python não encontrada em verificador_script.ts")
    start_idx += len(start_tag)
    end_idx = content.find(end_tag, start_idx)
    return content[start_idx:end_idx].replace("\\`", "`").replace("\\${", "${").replace("\\\\", "\\").strip()


@pytest.fixture
def python_script_path(tmp_path):
    script_content = extrair_script_python()
    script_file = tmp_path / "verificador_independente.py"
    script_file.write_text(script_content, encoding="utf-8")
    return script_file


def test_script_python_extraido_executa_em_cadeia_valida(python_script_path, tmp_path):
    """
    Testa a execução do utilitário em linha de comando contra uma cadeia com 2 elos válidos
    no formato oficial de backend/apps/core/canonical_json.py.
    """
    import importlib.util

    spec = importlib.util.spec_from_file_location("verificador_independente", python_script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    h0 = "0" * 64
    ts_1 = "2026-12-16T12:00:00+00:00"
    payload_1 = {"acao": "ACEITE", "horas": "10.00"}
    ph_1 = module.calcular_payload_hash(payload_1)
    h1 = module.calcular_hash_evento(h0, 1, ts_1, 1, "ACEITE", ph_1)

    ts_2 = "2026-12-16T12:05:00+00:00"
    payload_2 = {"acao": "CONSUMO", "horas": "4.50"}
    ph_2 = module.calcular_payload_hash(payload_2)
    h2 = module.calcular_hash_evento(h1, 2, ts_2, 1, "CONSUMO", ph_2)

    eventos = [
        {
            "id": 1,
            "sequencia": 1,
            "particao": "contrato:1",
            "timestamp": ts_1,
            "usuario_id": 1,
            "tipo_evento": "ACEITE",
            "payload_hash": ph_1,
            "dados_payload": payload_1,
            "previous_hash": h0,
            "current_hash": h1,
        },
        {
            "id": 2,
            "sequencia": 2,
            "particao": "contrato:1",
            "timestamp": ts_2,
            "usuario_id": 1,
            "tipo_evento": "CONSUMO",
            "payload_hash": ph_2,
            "dados_payload": payload_2,
            "previous_hash": h1,
            "current_hash": h2,
        },
    ]

    valido, logs, stats = module.validar_trilha_forense(eventos)
    assert valido is True
    assert stats["status_geral"] == "INTEGRA"
    assert stats["eventos_validos"] == 2

    # Executa via subprocess CLI
    json_path = tmp_path / "trilha.json"
    json_path.write_text(json.dumps({"eventos": eventos}), encoding="utf-8")

    res = subprocess.run(
        [sys.executable, str(python_script_path), "--arquivo", str(json_path)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0
    assert "INTEGRA" in res.stdout


def test_script_python_detecta_adulteracao_no_payload(python_script_path, tmp_path):
    """
    Testa que qualquer mutação no payload é detectada como fraude criptográfica.
    """
    import importlib.util

    spec = importlib.util.spec_from_file_location("verificador_independente", python_script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    h0 = "0" * 64
    ts_1 = "2026-12-16T12:00:00+00:00"
    payload_1 = {"acao": "ACEITE", "horas": "10.00"}
    ph_1 = module.calcular_payload_hash(payload_1)
    h1 = module.calcular_hash_evento(h0, 1, ts_1, 1, "ACEITE", ph_1)

    # Forja de adulteração: valor alterado de 10.00 para 20.00 sem atualizar o hash
    payload_adulterado = {"acao": "ACEITE", "horas": "20.00"}
    eventos_forjados = [
        {
            "id": 1,
            "sequencia": 1,
            "particao": "contrato:1",
            "timestamp": ts_1,
            "usuario_id": 1,
            "tipo_evento": "ACEITE",
            "payload_hash": ph_1,
            "dados_payload": payload_adulterado,
            "previous_hash": h0,
            "current_hash": h1,
        }
    ]

    valido, logs, stats = module.validar_trilha_forense(eventos_forjados)
    assert valido is False
    assert stats["status_geral"] == "ADULTERADA"
    assert stats["indice_corrompido"] == 1
