/**
 * SHM - Support Hours Manager
 * Módulo utilitário para distribuição do script Python de verificação pericial independente.
 * Permite que peritos, investigadores e auditores executem a validação matemática
 * da cadeia de hashes (RFC 8785 + SHA-256) em ambientes isolados (air-gapped).
 */

export const SCRIPT_PYTHON_VERIFICADOR = `#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SHM (Support Hours Manager) - Verificador Pericial Independente de Trilha Forense
Algoritmo de validação determinística de encadeamento criptográfico de hashes (Hash Chaining).
Em conformidade com a RFC 8785 (JSON Canonicalization Scheme), FIPS 180-4 (SHA-256)
e paridade exata com backend/apps/core/canonical_json.py.

Uso:
  python verificador_independente.py --arquivo trilha_contrato_12.json
  cat trilha.json | python verificador_independente.py --stdin
"""

import argparse
import hashlib
import json
import sys
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Tuple

GENESIS_BLOCK_HASH = "0" * 64
EMPTY_PAYLOAD_HASH = hashlib.sha256(b"").hexdigest()


def _normalize_canonical_value(val: Any) -> Any:
    """
    Normaliza recursivamente estruturas de dados para conformidade com JSON Canônico (RFC 8785)
    e padronização de tipos primitivos (Decimais com 2 casas, datas ISO 8601, UUIDs e chaves ordenadas).
    """
    if isinstance(val, dict):
        return {k: _normalize_canonical_value(val[k]) for k in sorted(val.keys())}
    if isinstance(val, (list, tuple)):
        return [_normalize_canonical_value(item) for item in val]
    if isinstance(val, Decimal):
        return f"{val:.2f}"
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, uuid.UUID):
        return str(val)
    return val


def canonicalize_rfc8785(data: Any) -> str:
    """
    Serialização JSON determinística conforme backend/apps/core/canonical_json.py (RFC 8785):
    - Retorna "{}" para None ou {}
    - Ordenação alfabética estrita de chaves
    - Supressão total de espaços em branco (separadores compactos)
    - Codificação UTF-8 sem escape de caracteres não-ASCII
    """
    if data is None or data == {}:
        return "{}"
    normalized = _normalize_canonical_value(data)
    return json.dumps(
        normalized,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def calcular_payload_hash(data: Any) -> str:
    """
    Calcula a dispersão SHA-256 determinística da carga útil em formato canônico.
    Para dados vazios (None, {} ou ""), retorna EMPTY_PAYLOAD_HASH.
    """
    if data is None or data == {} or data == "":
        return EMPTY_PAYLOAD_HASH
    return hashlib.sha256(canonicalize_rfc8785(data).encode("utf-8")).hexdigest()


def calcular_hash_evento(
    previous_hash: str,
    sequencia: int,
    timestamp_iso: str,
    usuario_id: Any,
    tipo_evento: str,
    payload_hash: str,
) -> str:
    """
    Calcula a dispersão SHA-256 do elo pericial corrente conforme RN-10:
    SHA-256(previous_hash|sequencia|timestamp_iso|usuario_id|tipo_evento|payload_hash)
    """
    prev = previous_hash or GENESIS_BLOCK_HASH
    user_str = str(usuario_id) if usuario_id is not None else ""
    token = f"{prev}|{sequencia}|{timestamp_iso}|{user_str}|{tipo_evento}|{payload_hash}"
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validar_trilha_forense(eventos: List[Dict[str, Any]]) -> Tuple[bool, List[str], Dict[str, Any]]:
    """
    Executa a varredura pericial completa sobre a cadeia de eventos fornecida.
    """
    logs: List[str] = []
    estatisticas: Dict[str, Any] = {
        "total_eventos": len(eventos),
        "eventos_validos": 0,
        "particoes_analisadas": set(),
        "status_geral": "INTEGRA",
        "indice_corrompido": None,
        "detalhes_falha": None,
    }

    if not eventos:
        return True, ["Aviso: Lista de eventos vazia. Nenhum nó para verificar."], estatisticas

    eventos_ordenados = sorted(
        eventos,
        key=lambda x: (x.get("sequencia", 0), str(x.get("id", ""))),
    )

    hash_esperado_anterior = GENESIS_BLOCK_HASH
    particao_atual = eventos_ordenados[0].get("particao", "desconhecida")
    estatisticas["particoes_analisadas"].add(particao_atual)

    logs.append(f"[INÍCIO DA PERÍCIA] Partição: {particao_atual} | Total de elos: {len(eventos_ordenados)}")
    logs.append(f"[GÊNESIS ESPERADO] {GENESIS_BLOCK_HASH}")

    for idx, evento in enumerate(eventos_ordenados):
        evento_id = evento.get("id", idx + 1)
        seq = evento.get("sequencia", idx + 1)
        particao = evento.get("particao", particao_atual)
        estatisticas["particoes_analisadas"].add(particao)

        prev_hash = evento.get("previous_hash", "")
        curr_hash = evento.get("current_hash", "")
        tipo_evento = evento.get("tipo_evento", "")
        ts_iso = evento.get("timestamp") or evento.get("timestamp_utc") or evento.get("timestamp_iso") or ""
        usuario_id = evento["usuario_id"] if "usuario_id" in evento else evento.get("usuario")

        # 1. Verificar continuidade do elo anterior
        if prev_hash != hash_esperado_anterior:
            msg = (
                f"[FALHA DE ENLACE] No evento #{evento_id} (seq {seq}):\\n"
                f"  previous_hash registrado: {prev_hash}\\n"
                f"  esperado pelo elo prévio: {hash_esperado_anterior}"
            )
            logs.append(msg)
            estatisticas["status_geral"] = "ADULTERADA"
            estatisticas["indice_corrompido"] = seq
            estatisticas["detalhes_falha"] = msg
            return False, logs, estatisticas

        # 2. Verificar payload_hash (e cross-check com dados_payload quando presente)
        payload_hash = evento.get("payload_hash")
        if "dados_payload" in evento:
            payload_hash_calculado = calcular_payload_hash(evento.get("dados_payload"))
            if payload_hash and payload_hash != payload_hash_calculado:
                msg = (
                    f"[FALHA DE PAYLOAD] No evento #{evento_id} (seq {seq}):\\n"
                    f"  payload_hash registrado : {payload_hash}\\n"
                    f"  payload_hash recalculado: {payload_hash_calculado}"
                )
                logs.append(msg)
                estatisticas["status_geral"] = "ADULTERADA"
                estatisticas["indice_corrompido"] = seq
                estatisticas["detalhes_falha"] = msg
                return False, logs, estatisticas
            payload_hash = payload_hash_calculado
        elif not payload_hash:
            payload_hash = EMPTY_PAYLOAD_HASH

        # 3. Recalcular current_hash com encadeamento oficial
        hash_recalculado = calcular_hash_evento(
            previous_hash=prev_hash,
            sequencia=seq,
            timestamp_iso=ts_iso,
            usuario_id=usuario_id,
            tipo_evento=tipo_evento,
            payload_hash=payload_hash,
        )
        if hash_recalculado != curr_hash and isinstance(ts_iso, str) and ts_iso.endswith("Z"):
            hash_recalculado = calcular_hash_evento(
                previous_hash=prev_hash,
                sequencia=seq,
                timestamp_iso=ts_iso[:-1] + "+00:00",
                usuario_id=usuario_id,
                tipo_evento=tipo_evento,
                payload_hash=payload_hash,
            )

        if hash_recalculado != curr_hash:
            msg = (
                f"[FALHA CRIPTOGRÁFICA] No evento #{evento_id} (seq {seq}):\\n"
                f"  current_hash registrado : {curr_hash}\\n"
                f"  hash recalculado pericial: {hash_recalculado}"
            )
            logs.append(msg)
            estatisticas["status_geral"] = "ADULTERADA"
            estatisticas["indice_corrompido"] = seq
            estatisticas["detalhes_falha"] = msg
            return False, logs, estatisticas

        estatisticas["eventos_validos"] += 1
        hash_esperado_anterior = curr_hash
        logs.append(f"  ✓ Elo {seq:04d} verificado [OK] | Hash: {curr_hash[:16]}...{curr_hash[-8:]}")

    logs.append(f"[CONCLUSÃO PERICIAL] Cadeia 100% íntegra. {estatisticas['eventos_validos']} nós verificados com sucesso.")
    return True, logs, estatisticas


def main():
    parser = argparse.ArgumentParser(
        description="SHM - Verificador Independente de Trilha Forense (RFC 8785 + SHA-256)",
        epilog="Desenvolvido para auditoria forense judicial e investigações policiais.",
    )
    parser.add_argument("-a", "--arquivo", help="Caminho do arquivo JSON contendo os eventos exportados")
    parser.add_argument("-s", "--stdin", action="store_true", help="Lê o fluxo JSON diretamente da entrada padrão (stdin)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Exibe detalhes completos de cada elo auditado")

    args = parser.parse_args()

    dados_json = None
    if args.arquivo:
        try:
            with open(args.arquivo, "r", encoding="utf-8") as f:
                dados_json = json.load(f)
        except Exception as e:
            print(f"[ERRO] Falha ao ler arquivo '{args.arquivo}': {e}", file=sys.stderr)
            sys.exit(2)
    elif args.stdin or not sys.stdin.isatty():
        try:
            dados_json = json.load(sys.stdin)
        except Exception as e:
            print(f"[ERRO] Falha ao ler JSON da entrada padrão: {e}", file=sys.stderr)
            sys.exit(2)
    else:
        parser.print_help()
        sys.exit(1)

    if isinstance(dados_json, list):
        eventos = dados_json
    elif isinstance(dados_json, dict):
        eventos = dados_json.get("eventos") or dados_json.get("results") or dados_json.get("trilha") or []
    else:
        eventos = None

    if not isinstance(eventos, list):
        print("[ERRO] Formato inválido: esperava lista de eventos ou objeto com chave 'eventos'/'results'/'trilha'.", file=sys.stderr)
        sys.exit(2)

    valido, logs, stats = validar_trilha_forense(eventos)

    if args.verbose or not valido:
        for linha in logs:
            print(linha)
    else:
        print(f"Status: {stats['status_geral']}")
        print(f"Total de elos verificados: {stats['eventos_validos']}/{stats['total_eventos']}")
        if logs:
            print(logs[-1])

    sys.exit(0 if valido else 1)


if __name__ == "__main__":
    main()
`;

/**
 * Dispara o download automático do script Python como arquivo independente no navegador.
 */
export function downloadScriptVerificador(nomeArquivo: string = 'verificador_independente.py'): void {
  const blob = new Blob([SCRIPT_PYTHON_VERIFICADOR], { type: 'text/x-python;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', nomeArquivo);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
