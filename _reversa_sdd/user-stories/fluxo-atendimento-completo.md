# User Story: Fluxo de Atendimento Completo (Pedido → Orçamento → Execução → Aceite → Avaliação)

> **Módulos Relacionados:** `pedidos`, `ciclos`, `tarefas`, `saldo`, `comunicacao`, `notificacoes`, `frontend`  
> **ADRs / Features:** `ADR 001`, `ADR 002`, `ADR 003`, `ADR 006`  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Gerente Tomador do Cliente (`CLIENTE_GERENTE`) e Equipe Técnica da Prestadora (`EMPRESA_ADMIN` / `EMPRESA_TECNICO`),  
**Quero** abrir chamados com anexos e áudio, decompô-los em ciclos orçados, aprovar orçamentos sem consumo prévio de franquia, registrar apontamentos reais e homologar a entrega com avaliação CSAT,  
**Para que** o cliente pague estritamente pelas horas efetivamente executadas e homologadas, com rastreabilidade financeira imutável e comunicação contextual. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Solicitante / Cliente** | `CLIENTE_GERENTE` ou `CLIENTE_ANALISTA` (próprio tenant) | Abre pedidos (`POST /api/v1/pedidos/`), acompanha o Kanban (`/dashboard`), comenta em threads (`POST /api/v1/comunicacao/comentarios/`) e reage a mensagens (`reagir`). 🟢 |
| **Gestor Tomador (Aprovador)** | `CLIENTE_GERENTE` (`IsClienteGerente`) | Aprova/rejeita orçamento (`aprovar`, `rejeitar`), aceita/recusa entrega (`aceitar`, `recusar`) e avalia o ciclo (`avaliar` 1–5★). `rejeitar` e `recusar` exigem acesso autenticado via App. 🟢 |
| **Equipe Técnica / Admin** | `EMPRESA_ADMIN` / `EMPRESA_TECNICO` (`IsEmpresaUser`) | Decompõe o pedido em ciclos (`/admin/pedidos/:id/analise`), referencia anexos (`referenciar_anexo`), apresenta orçamento (`apresentar_orcamento`), inicia execução (`iniciar_execucao`), aponta tarefas (`/api/v1/tarefas/`), converte comentários (`converter_em_tarefa`) e solicita aceite (`solicitar_aceite`). 🟢 |
| **Tomador via Magic Link** | Público / Anônimo (`AllowAny`) | Executa `aprovar`, `aceitar` ou `avaliar` sem login em `/magic-link/:token` (`POST /api/v1/ciclos/publico/<uuid:token>/`). 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Ciclo de Vida Completo

```mermaid
sequenceDiagram
    autonumber
    actor Cli as Cliente (App / Magic Link)
    participant SPA as Frontend SPA
    participant API as Backend (Pedidos/Ciclos/Tarefas/Saldo)
    participant DB as SQLite (HistoricoSaldo / CicloMagicLink)
    actor Tec as Técnico (Empresa)

    Cli->>SPA: Abre pedido em /dashboard (NovoPedidoModal)
    SPA->>API: POST /api/v1/pedidos/ (multipart até 10 anexos)
    API-->>SPA: HTTP 201 (OSYYYYMMNNNN, status="aberto")
    Tec->>SPA: Decompõe em /admin/pedidos/{id}/analise
    SPA->>API: POST /api/v1/ciclos/ + POST .../referenciar_anexo/
    Tec->>API: POST /api/v1/ciclos/{id}/apresentar_orcamento/ (horas_estimadas > 0)
    API->>DB: Ciclo -> "aguardando_aprovacao", CicloMagicLink (7d), Pedido -> "aguardando_aprovacao"
    Cli->>API: POST .../aprovar/ (ou /ciclos/publico/{token}/ acao="aprovar")
    API->>DB: Ciclo -> "aprovado", Saldo INALTERADO (0h debitadas)
    Tec->>API: POST .../iniciar_execucao/ e POST/PATCH /api/v1/tarefas/ (status="realizada")
    API->>DB: Recalcula ciclo.horas_realizadas e Pedido -> "em_execucao"
    Tec->>API: POST .../solicitar_aceite/
    API->>DB: Ciclo -> "aguardando_aceite", CicloMagicLink (7d), Pedido -> "aguardando_aceite"
    Cli->>API: POST .../aceitar/ (ou /ciclos/publico/{token}/ acao="aceitar")
    API->>DB: Ciclo -> "aceito", HistoricoSaldo(consumo = horas_realizadas), Link Avaliação (90d/fim contrato)
    Cli->>API: POST .../avaliar/ (ou acao="avaliar" nota 1..5)
    API->>DB: Cria/atualiza AvaliacaoCiclo + ContratoAuditLog(AVALIACAO_CICLO)
```

### 3.2 Passo a Passo Operacional

1. **Abertura de Pedido (`POST /api/v1/pedidos/`):** Gera protocolo sequencial mensal `OSYYYYMMNNNN` em `aberto`, aceitando até **10 anexos** de até **25 MB** cada (incluindo gravações MP3 `128 kbps` via `GravadorAudio`), gravando em disco local e agendando sincronização com o Google Drive (`backend/apps/pedidos/services.py:43-93`). 🟢
2. **Decomposição e Multi-Referência (`POST /api/v1/ciclos/`):** Em `/admin/pedidos/:id/analise` (`AnalisePedidoPage.tsx`), técnicos criam ciclos (`corretiva`, `evolutiva`, `preventiva`, `analise`, `consultoria`, `treinamento`, `teste`) e referenciam anexos do mesmo pedido via `POST .../referenciar_anexo/` e `desvincular_anexo/` (`backend/apps/ciclos/views.py:25-70`). 🟢
3. **Orçamento e Aprovação sem Débito (`RN-01`):** `POST /api/v1/ciclos/{id}/apresentar_orcamento/` exige `horas_estimadas > 0`, muda para `aguardando_aprovacao` e gera `CicloMagicLink(APROVACAO_ORCAMENTO)` de **7 dias**. A aprovação (`POST .../aprovar/` ou Magic Link `acao="aprovar"`) registra IP, User-Agent e `aprovado_metodo` (`APP`/`MAGIC_LINK`) **sem debitar saldo do contrato**. A rejeição (`POST .../rejeitar/`) é exclusiva do App com `justificativa` obrigatória e retorna o ciclo para `orcado` (`backend/apps/ciclos/services.py:49-134, 586-591`). 🟢
4. **Execução, Tarefas e Comunicação em Árvore:** Em `/admin/ciclos/:id/execucao` (`ExecucaoCicloPage.tsx`), `iniciar_execucao` muda o ciclo para `em_execucao`. Cada `Tarefa` com `status="realizada"` recalcula atomicamente `ciclo.horas_realizadas` (`RN-21`, `backend/apps/tarefas/services.py:16-32`). Em `DetalhePedidoPage.tsx` (`CicloCarousel.tsx`), cliente e equipe interagem via `/api/v1/comunicacao/comentarios/` (respostas `parent`, até 3 anexos `<= 25 MB`, `reagir`, e `converter_em_tarefa` pela empresa). 🟢
5. **Solicitação de Aceite e Homologação Formal:** `POST .../solicitar_aceite/` gera `CicloMagicLink(ACEITE_CICLO)` de **7 dias** (reenviável via `POST .../reenviar_magic_link/`). No aceite (`POST .../aceitar/` ou Magic Link `acao="aceitar"`), dentro de `@transaction.atomic`, o sistema aplica a trava `+30%` (`RN-03`), debita `ciclo.horas_realizadas` via `SaldoService.consumir` no ledger imutável `HistoricoSaldo(consumo)`, sincroniza `Pedido.status` (`RN-21`) e emite `CicloMagicLink(AVALIACAO_CICLO)` válido até `contrato.data_termino` ou **90 dias** (`backend/apps/ciclos/services.py:239-369`). A recusa (`POST .../recusar/`) é exclusiva do App com `justificativa` e devolve o ciclo para `em_execucao`. 🟢
6. **Avaliação CSAT (`1–5★`):** Via App (`POST /api/v1/ciclos/{id}/avaliar/`) ou Magic Link (`acao="avaliar"`), o tomador atribui nota `1..5` e comentário opcional em `AvaliacaoCiclo` (1:1), gravando `ContratoAuditLog(AVALIACAO_CICLO)` e notificando `"ciclo_avaliado"` (`backend/apps/ciclos/services.py:396-483`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-01 / RN-02 — Débito Exclusivo no Aceite e Ledger Imutável (`🟢 CONFIRMADO`):** Orçamento aprovado nunca consome horas; somente `aceitar_ciclo` debita estritamente `horas_realizadas` em `HistoricoSaldo` (append-only).
- **RN-21 — Sincronização Determinística do Pedido e Recálculo de Tarefas (`🟢 CONFIRMADO`):** `PedidoService.sincronizar_status_pedido` deriva `Pedido.status` dos estados dos ciclos na precedência `aguardando_aprovacao > aguardando_aceite > (em_execucao|aprovado) -> em_execucao > orcado -> em_orcamento > todos(aceito|cancelado) -> concluido` (ou `aberto` sem ciclos) (`backend/apps/pedidos/services.py:121-141`).
- **RN-22 — Comunicação em Árvore (`🟢 CONFIRMADO`):** `IsAuthorOrReadOnly` protege edição/exclusão/remoção de anexo ao autor; `converter_em_tarefa` é exclusivo de `IsEmpresaUser`.
- **Lacunas (🟢 resolvidas pela validação humana de 2026-12-16):**
  1. 🟢 *(Resolvida — `questions.md#pergunta-8.1`: usuário de cliente só lê ciclos/tarefas do próprio tenant.)* `CicloViewSet` e `TarefaViewSet` não sobrescrevem `get_queryset()` com filtro multi-tenant por `cliente_id` nas operações CRUD padrão (`_reversa_sdd/permissions.md:106-108`).
  2. 🟢 *(Resolvida — `questions.md#pergunta-11b`: guardas de estado e conferência `acao` vs `tipo_acao` registradas como defeito a corrigir.)* `CicloService` não valida estado prévio em todas as transições de método (risco de duplo aceite) e `CicloMagicLinkService.processar_acao` não confronta `acao` com `magic_link.tipo_acao` (`_reversa_sdd/ciclos/requirements.md:36`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Fluxo completo com débito exclusivo das horas reais no aceite
Dado um contrato ativo com saldo de 100.00h e um pedido aberto OS2026120001
Quando a empresa cria um ciclo com 10.00h estimadas, apresenta orçamento e o CLIENTE_GERENTE aprova
Então o saldo do contrato permanece exatamente em 100.00h
E quando o técnico aponta 6.00h em tarefas realizadas, solicita aceite e o CLIENTE_GERENTE aceita o ciclo
Então o ciclo passa para "aceito", o pedido passa para "concluido" e o ledger HistoricoSaldo registra consumo de 6.00h (saldo 94.00h).

# Cenário 2: Magic Link público com bloqueio de ações contestatórias e reuso
Dado um CicloMagicLink válido emitido para aprovação ou aceite
Quando um usuário anônimo envia POST /api/v1/ciclos/publico/{token}/ com acao "aprovar" ou "aceitar"
Então a API retorna HTTP 200 gravando metodo="MAGIC_LINK", IP e User-Agent e marcando usado=true
Mas se enviar acao "rejeitar" ou "recusar" via Magic Link, a API retorna HTTP 403 Forbidden
E novas tentativas no mesmo token já consumido retornam HTTP 409 Conflict (ou HTTP 410 Gone se expirado).

# Cenário 3: Rejeição de orçamento ou recusa de aceite via App com justificativa
Dado que o CLIENTE_GERENTE está autenticado no App
Quando envia POST /api/v1/ciclos/{id}/rejeitar/ (ou /recusar/) com justificativa vazia
Então a operação é rejeitada por validação
Mas quando envia justificativa preenchida, o ciclo retorna para "orcado" (na rejeição) ou "em_execucao" (na recusa) e sincroniza o Pedido.

# Cenário 4: Avaliação CSAT pós-aceite (1 a 5 estrelas)
Dado que um ciclo está em status "aceito"
Quando o CLIENTE_GERENTE envia POST /api/v1/ciclos/{id}/avaliar/ com nota 5 e comentário
Então a API retorna HTTP 200 persistindo AvaliacaoCiclo e ContratoAuditLog(AVALIACAO_CICLO)
Mas se o ciclo não estiver "aceito" ou a nota estiver fora de 1..5, a API retorna HTTP 400 Bad Request.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/pedidos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/pedidos/requirements.md) e [_reversa_sdd/pedidos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/pedidos/contracts.md)
  - [_reversa_sdd/ciclos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/ciclos/requirements.md) e [_reversa_sdd/ciclos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/ciclos/contracts.md)
  - [_reversa_sdd/tarefas/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/tarefas/requirements.md) e [_reversa_sdd/comunicacao/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/comunicacao/requirements.md)
  - [_reversa_sdd/adrs/001-decomposicao-em-ciclos-e-debito-no-aceite.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/001-decomposicao-em-ciclos-e-debito-no-aceite.md), [_reversa_sdd/adrs/003-magic-links-publicos-sem-atrito.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/003-magic-links-publicos-sem-atrito.md), [_reversa_sdd/adrs/006-avaliacao-de-satisfacao-pos-aceite.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/006-avaliacao-de-satisfacao-pos-aceite.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/pedidos/services.py`, `backend/apps/ciclos/services.py`, `backend/apps/ciclos/views.py`, `backend/apps/tarefas/services.py`, `backend/apps/comunicacao/views.py`
  - `frontend/src/pages/AnalisePedidoPage.tsx`, `frontend/src/pages/ExecucaoCicloPage.tsx`, `frontend/src/pages/DetalhePedidoPage.tsx`, `frontend/src/components/ciclos/CicloCarousel.tsx`, `frontend/src/pages/MagicLinkPage.tsx`
