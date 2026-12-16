# User Story: Auditoria Forense RFC 8785, Selos Diários e Verificação Pericial Independente

> **Módulos Relacionados:** `contratos`, `core`, `frontend`  
> **ADRs / Features:** `ADR 011`, `ADR 012`, `ADR 014` (`005-auditoria-hash-chaining`, `006-doc-auditoria-forense`, `010-separacao-calendar-log-hash-chaining`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Administrador da Prestadora (`EMPRESA_ADMIN`), Gestor Auditado ou Perito Forense Externo,  
**Quero** registrar eventos críticos em cadeia criptográfica append-only (`RFC 8785 + SHA-256`) protegida por triggers no banco, consolidar selos diários na estação pericial e consultar a documentação pública com script verificador autônomo,  
**Para que** qualquer tentativa de adulteração retroativa seja detectada matematicamente e verificável inclusive em estação isolada (*air-gapped*). 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`IsEmpresaAdmin`) | Opera a estação pericial em `/admin/auditoria/hash-chaining` (`LogHashChainingPage.tsx`) consumindo `/api/v1/auditoria/painel_integridade/`, `/selos_diarios/` e `POST /executar_diaria/`. 🟢 |
| **Técnico / Usuário do Cliente** | `EMPRESA_TECNICO` / `CLIENTE_*` (escopo tenant) | Consulta `GET /api/v1/contratos/{id}/trilha_forense/?nivel=N1|N2|N3` e executa `GET/POST /api/v1/contratos/{id}/verificar_integridade/` no extrato do contrato visível ao seu tenant; bloqueado (`403`) em `/api/v1/auditoria/*`. 🟢 |
| **Perito / Auditor Externo** | Público / Anônimo | Acessa `/publico/auditoria-forense` (`isPublicView={true}`) sem autenticação e baixa `verificador_independente.py` para auditoria offline sobre os registros JSON. 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Encadeamento, Selo Diário e Verificação Pericial

```mermaid
sequenceDiagram
    autonumber
    participant Mod as Serviço Crítico (ciclos/saldo/clientes/schedule)
    participant For as ForensicAuditService
    participant DB as SQLite (shm_forensic_audit_trail + Triggers)
    actor Admin as EMPRESA_ADMIN
    participant Est as LogHashChainingPage / Extrato
    actor Perito as Perito Externo

    Mod->>For: registrar_evento(particao="contrato:{id}", nivel, payload, justificativa)
    For->>For: Valida justificativa >= 10 chars se nivel=="N1"
    For->>For: Canonicaliza payload (RFC 8785 / JCS) -> payload_hash
    For->>For: Calcula current_hash = SHA-256(previous_hash|seq|ts|uid|tipo|payload_hash)
    For->>DB: INSERT append-only (UPDATE/DELETE bloqueados por trigger nativo)
    Admin->>Est: Acessa /admin/auditoria/hash-chaining
    Est->>DB: GET /api/v1/auditoria/painel_integridade/ e /selos_diarios/
    Admin->>Est: Dispara selagem diária (POST /api/v1/auditoria/executar_diaria/)
    Est->>DB: Consolida AuditDailySeal por partição
    Est->>DB: GET/POST /api/v1/contratos/{id}/verificar_integridade/
    DB-->>Est: HTTP 200 ("integro") ou HTTP 409 ("rompido" com sequência/hashes)
    Perito->>Est: Acessa /publico/auditoria-forense e baixa verificador_independente.py
```

### 3.2 Passo a Passo Operacional

1. **Encadeamento Criptográfico RFC 8785 (`ForensicAuditService.registrar_evento`):** Eventos de criticidade `N1`/`N2`/`N3` gravam em `ForensicAuditLog` (`shm_forensic_audit_trail`) particionado por `contrato:{id}`. Eventos `N1` exigem `len(justificativa.strip()) >= 10` (`contratos/forensic_service.py:65-207`). O payload é canonicalizado via `backend/apps/core/canonical_json.py` (`GENESIS_HASH = "0"*64`, `EMPTY_PAYLOAD_HASH`, `calculate_current_hash`). A tabela possui triggers nativos no banco que impedem `UPDATE` e `DELETE`. 🟢
2. **Estação Pericial Desacoplada (`/admin/auditoria/hash-chaining`):** Restrita a `EMPRESA_ADMIN` (`LogHashChainingPage.tsx`), exibe métricas consolidadas via `GET /api/v1/auditoria/painel_integridade/`, histórico via `GET /api/v1/auditoria/selos_diarios/?particao=&limite=` e permite consolidar selos do dia via `POST /api/v1/auditoria/executar_diaria/` gravando `AuditDailySeal` (`shm_audit_daily_seal`) (`contratos/views.py:710-845`). 🟢
3. **Verificação de Integridade por Contrato (`TimelineAuditoriaContrato.tsx`):** Em `/contratos/:id/extrato`, usuários autorizados filtram `GET /api/v1/contratos/{id}/trilha_forense/?nivel=N1|N2|N3` e acionam `GET/POST /api/v1/contratos/{id}/verificar_integridade/`. Se a cadeia estiver intacta, retorna HTTP `200 OK` (`status="integro"`); se houver qualquer divergência de sequência, `previous_hash` ou `current_hash`, retorna HTTP `409 Conflict` (`status="rompido"`, `registro_falha_sequencia`, `hash_calculado`, `hash_armazenado`) (`contratos/views.py:521-546`). 🟢
4. **Documentação Autocontida e Script Offline (`verificador_independente.py`):** A rota pública `/publico/auditoria-forense` (`isPublicView={true}`, sem login) e a rota autenticada `/documentacao/auditoria-forense` (`DocumentacaoAuditoriaPage.tsx`) apresentam normas, especificações técnicas com índice lateral flutuante e disponibilizam download direto de `verificador_independente.py` (`frontend/src/utils/verificador_script.ts:8-203`) para auditoria independente offline. 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-12 — Imutabilidade e Hash Chaining RFC 8785 (`🟢 CONFIRMADO`):** Particionamento por `contrato:{id}`, `GENESIS_HASH = "0" * 64`, `calculate_current_hash(previous_hash, sequencia, timestamp_iso, usuario_id, tipo_evento, payload_hash)` (`core/canonical_json.py`) e triggers de bloqueio a `UPDATE`/`DELETE` em `shm_forensic_audit_trail`.
- **RN-13 — Selo Diário Pericial (`🟢 CONFIRMADO`):** `AuditDailySeal` consolida última sequência e digest diário por partição (`_reversa_sdd/contratos/contracts.md:352-397`).
- **RN-14 — Estação Pericial Desacoplada (`🟢 CONFIRMADO`):** Separada da configuração do Google Calendar (`LogHashChainingPage.tsx` vs. `ConfiguracoesSistemaPage.tsx`).
- **Parâmetro de Criticidade `N1` (`🟢 CONFIRMADO`):** Eventos `N1` falham validação (`ValidationError`) se `justificativa` tiver menos de **10 caracteres** após `.strip()` (`contratos/forensic_service.py:65-207`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Registro encadeado RFC 8785 + SHA-256 e verificação íntegra
Dado que eventos críticos foram gravados na partição "contrato:10" com encadeamento SHA-256
Quando um usuário autorizado aciona POST /api/v1/contratos/10/verificar_integridade/
Então a API recalcula payload_hash e current_hash desde o GENESIS_HASH ("0" * 64)
E retorna HTTP 200 OK com status "integro", total_registros_verificados e ultimo_hash.

# Cenário 2: Detecção de violação / rompimento de cadeia (HTTP 409)
Dado que um registro intermediário da partição "contrato:10" teve seu payload ou hash adulterado no banco
Quando POST /api/v1/contratos/10/verificar_integridade/ é executado
Então a API retorna HTTP 409 Conflict com status "rompido"
E aponta registro_falha_sequencia, registro_falha_id, hash_calculado e hash_armazenado divergentes.

# Cenário 3: Selo diário na estação pericial e controle de acesso (HTTP 403)
Dado que estou autenticado como EMPRESA_ADMIN em /admin/auditoria/hash-chaining
Quando aciono POST /api/v1/auditoria/executar_diaria/
Então o sistema valida todas as partições e gera os registros em AuditDailySeal retornando HTTP 200
Mas se um EMPRESA_TECNICO ou cliente tentar acessar /api/v1/auditoria/*, a API retorna HTTP 403 Forbidden.

# Cenário 4: Consulta pública sem login e download do verificador offline
Dado que um perito externo sem credenciais acessa /publico/auditoria-forense
Quando a página carrega com isPublicView=true
Então a documentação pericial com índice lateral flutuante é exibida integralmente sem exigir login
E o perito consegue baixar o script verificador_independente.py para validação offline.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/contratos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/requirements.md) e [_reversa_sdd/contratos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/contracts.md)
  - [_reversa_sdd/core/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/core/contracts.md)
  - [_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md), [_reversa_sdd/adrs/012-documentacao-pericial-autocontida-indice-flutuante.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/012-documentacao-pericial-autocontida-indice-flutuante.md), [_reversa_sdd/adrs/014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/core/canonical_json.py`, `backend/apps/contratos/forensic_service.py`, `backend/apps/contratos/models.py`, `backend/apps/contratos/views.py`
  - `frontend/src/pages/LogHashChainingPage.tsx`, `frontend/src/pages/DocumentacaoAuditoriaPage.tsx`, `frontend/src/components/contratos/TimelineAuditoriaContrato.tsx`, `frontend/src/utils/verificador_script.ts`
