# User Story: Migração de Saldo, Compensação de Débitos e Reabastecimento Contábil

> **Módulos Relacionados:** `saldo`, `contratos`, `notificacoes`, `frontend`  
> **ADRs / Features:** `ADR 002`, `ADR 007` (`002-migracao-saldo-contratos`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Administrador da Empresa Prestadora (`EMPRESA_ADMIN`),  
**Quero** transferir saldos positivos remanescentes de contratos encerrados/vencidos para um novo contrato ativo do mesmo cliente, compensar eventuais saldos devedores anteriores e realizar reabastecimentos manuais auditados,  
**Para que** o histórico contábil no livro-razão (`HistoricoSaldo`) permaneça matematicamente conciliado, atômico e protegido contra inconsistências de concorrência. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`IsEmpresaAdmin`) | Executa `transferir`, `reabastecer`, `migrar`, `compensar_debito` e consulta `contratos_elegiveis` e `contratos_devedores` em `/api/v1/saldo/`, ou aciona resgate/compensação no `POST /api/v1/contratos/` (`_reversa_sdd/saldo/contracts.md:11`). 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` (`is_empresa`) | Leitura global do ledger `GET /api/v1/saldo/` e `/extrato/`; bloqueado (`403`) nas mutações de saldo (`IsEmpresaAdmin`). 🟢 |
| **Cliente (Gerente / Analista)** | `CLIENTE_GERENTE` / `CLIENTE_ANALISTA` | Leitura restrita do ledger do próprio tenant (`contrato__cliente_id == user.cliente_id`) em `GET /api/v1/saldo/?contrato=...`; bloqueado (`403`) nas operações de escrita. 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Migração e Compensação via `MigracaoSaldoModal` ou Criação de Contrato

```mermaid
sequenceDiagram
    autonumber
    actor Admin as EMPRESA_ADMIN
    participant SPA as ExtratoContratoPage / NovoContratoModal
    participant API as Backend (SaldoViewSet / ContratoService)
    participant Svc as SaldoService (select_for_update)
    participant DB as SQLite (Contrato / HistoricoSaldo / ForensicAudit)
    participant Notif as ContratoService / E-mail

    Admin->>SPA: Abre MigracaoSaldoModal em /contratos/{id}/extrato
    SPA->>API: GET /api/v1/saldo/contratos_elegiveis/?cliente_id={c}&destino_id={d}
    SPA->>API: GET /api/v1/saldo/contratos_devedores/?cliente_id={c}
    Admin->>SPA: Confirma migração de horas ou compensação de débito
    SPA->>API: POST /api/v1/saldo/migrar/ (ou /compensar_debito/)
    API->>Svc: Inicia @transaction.atomic + lock pessimista ordenado por ID
    Svc->>DB: Valida mesmo cliente, status elegível/devedor e valores > 0
    Svc->>DB: Atualiza Contrato.saldo e grava par em HistoricoSaldo (append-only)
    Svc->>Notif: Registra ContratoAuditLog e dispara CONTRATO_MIGRACAO_SALDO / CONTRATO_COMPENSACAO_DEBITO
    API-->>SPA: HTTP 200 OK com saldos atualizados
```

### 3.2 Passo a Passo Operacional

1. **Consulta de Elegibilidade (`IsEmpresaAdmin`):** Na página `/contratos/:id/extrato` (`ExtratoContratoPage.tsx` → `MigracaoSaldoModal`), o frontend consulta `GET /api/v1/saldo/contratos_elegiveis/?cliente_id={c}&destino_id={d}` (contratos do mesmo cliente com `saldo > 0` e status `expirado`/`concluido` ou `data_termino < hoje`) e `GET /api/v1/saldo/contratos_devedores/?cliente_id={c}` (contratos com `saldo < 0`) (`backend/apps/saldo/views.py:48-174`). 🟢
2. **Migração de Saldo Remanescente (`POST /api/v1/saldo/migrar/`):** `SaldoService.migrar_saldo_contratos_vencidos` adquire locks pessimistas (`select_for_update`) ordenados por ID para evitar deadlock, valida que origem e destino pertencem ao mesmo cliente, debita a origem e credita o destino gerando lançamentos pareados `transferencia_envio` e `transferencia_recebimento` em `HistoricoSaldo`, grava `ContratoAuditLog` e notifica via `CONTRATO_MIGRACAO_SALDO` (`backend/apps/contratos/services.py:280`). 🟢
3. **Compensação de Saldo Devedor (`POST /api/v1/saldo/compensar_debito/`):** `SaldoService.compensar_debito_contrato_anterior` abate horas da franquia do contrato ativo para quitar saldo negativo (`saldo < 0`) do contrato anterior, limitado a `abs(saldo_devedor)` e ao saldo disponível no contrato novo, registrando o par contábil no ledger, `ContratoAuditLog` e notificação `CONTRATO_COMPENSACAO_DEBITO` (`backend/apps/contratos/services.py:393`). 🟢
4. **Execução na Criação de Contrato e Reabastecimento:** Ambos os fluxos também podem ser executados atomicamente no `POST /api/v1/contratos/` via `resgatar_saldo_contrato_id`/`resgatar_saldo_horas` e `compensar_debito_contrato_id`/`compensar_debito_horas` (`_reversa_sdd/contratos/contracts.md:44-47`). Além disso, `POST /api/v1/saldo/reabastecer/` adiciona horas manualmente com registro em `Reabastecimento`, `HistoricoSaldo` e trilha forense `N1` (`_reversa_sdd/saldo/contracts.md:83-102`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-02 — Imutabilidade do Ledger (`🟢 CONFIRMADO`):** `HistoricoSaldo` (`shm_historico_saldo`) é estritamente append-only; cada lançamento persiste `quantidade`, `saldo_resultante`, `ip_origem`, `user_agent` e `metodo_aprovacao`. Correções utilizam `TipoOperacaoSaldo.ESTORNO` (`backend/apps/saldo/models.py`).
- **RN-04 — Migração Atômica entre Contratos (`🟢 CONFIRMADO`):** Exige mesmo `cliente_id`, transação atômica com `select_for_update` e origem elegível (`expirado`/`concluido` ou vencida) com `saldo > 0` (`backend/apps/contratos/models.py:66-74`, `saldo/views.py:48-105`).
- **RN-05 — Compensação de Saldo Devedor (`🟢 CONFIRMADO`):** Limitada ao menor valor entre `abs(saldo_devedor)` do contrato anterior e o saldo disponível no contrato ativo (`backend/apps/saldo/views.py:107-174`).
- **Lacuna de Tratamento de Erro (🟢 resolvida — `questions.md#pergunta-15.4`: entradas inválidas devem retornar HTTP 400 padronizado):** Em `POST /api/v1/saldo/transferir/` e `/reabastecer/`, entradas malformadas de `Decimal` (`InvalidOperation`) ou IDs inexistentes (`DoesNotExist`) podem propagar HTTP `500` em vez de HTTP `400`/`404` (`_reversa_sdd/saldo/contracts.md:79, 102`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Migração atômica de saldo remanescente de contrato expirado
Dado que o cliente possui o contrato CT-2025-0010 expirado com saldo de 18.00h e o contrato CT-2026-0001 ativo com 100.00h
Quando o EMPRESA_ADMIN confirma a migração via POST /api/v1/saldo/migrar/ transferindo 18.00h
Então o contrato CT-2025-0010 fica com saldo 0.00h e o CT-2026-0001 passa para 118.00h
E o ledger HistoricoSaldo registra lançamentos pareados transferencia_envio (-18.00h) e transferencia_recebimento (+18.00h) além de ContratoAuditLog.

# Cenário 2: Compensação de saldo negativo devedor (em modal ou criação de contrato)
Dado que o contrato anterior encerrou com saldo devedor de -6.00h e o novo contrato ativo possui 40.00h
Quando o EMPRESA_ADMIN aciona POST /api/v1/saldo/compensar_debito/ (ou envia compensar_debito_contrato_id na criação)
Então 6.00h são abatidas do novo contrato (resultando em 34.00h) e o contrato anterior é liquidado para 0.00h
E o sistema grava lançamentos no HistoricoSaldo, ContratoAuditLog e dispara notificação CONTRATO_COMPENSACAO_DEBITO.

# Cenário 3: Reabastecimento manual com auditoria forense N1
Dado um contrato ativo com saldo de 10.00h
Quando o EMPRESA_ADMIN envia POST /api/v1/saldo/reabastecer/ com quantidade "25.00" e motivo válido
Então o saldo do contrato passa para 35.00h com registro em Reabastecimento, HistoricoSaldo e trilha forense N1.

# Cenário 4: Bloqueios de validação e RBAC
Dado uma tentativa de migrar/transferir saldo entre contratos de clientes diferentes, com quantidade <= 0 ou saldo insuficiente
Quando a requisição chega à API
Então a operação é rejeitada com HTTP 400 Bad Request sem alterar nenhum saldo
E se um usuário sem papel EMPRESA_ADMIN tentar chamar as actions de escrita em /api/v1/saldo/, a API retorna HTTP 403 Forbidden.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/saldo/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/saldo/requirements.md) e [_reversa_sdd/saldo/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/saldo/contracts.md)
  - [_reversa_sdd/contratos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/contracts.md)
  - [_reversa_sdd/adrs/002-ledger-imutavel-historico-saldo.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/002-ledger-imutavel-historico-saldo.md)
  - [_reversa_sdd/adrs/007-compensacao-de-debitos-e-resgate-atomico-de-saldo.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/007-compensacao-de-debitos-e-resgate-atomico-de-saldo.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/saldo/models.py`, `backend/apps/saldo/services.py`, `backend/apps/saldo/views.py`
  - `backend/apps/contratos/services.py`, `frontend/src/pages/ExtratoContratoPage.tsx`
