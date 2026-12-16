# User Story: Trava de Tolerância (+30%) e Exceção Auditada no Aceite de Ciclos

> **Módulos Relacionados:** `ciclos`, `contratos`, `saldo`, `frontend`  
> **ADRs / Features:** `ADR 008`, `ADR 011` (`001-trava-tolerancia-ciclos`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Gestor do Cliente (`CLIENTE_GERENTE`) e Técnico da Empresa (`EMPRESA_ADMIN` / `EMPRESA_TECNICO`),  
**Quero** que entregas cujas horas realizadas excedam em mais de 30% o orçamento aprovado exijam justificativa explícita de exceção no ato do aceite e gerem registro forense de criticidade máxima (`N1`),  
**Para que** desvios expressivos de esforço não sejam debitados silenciosamente do saldo contratual sem ciência formal e rastreabilidade jurídica. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Gestor Tomador (App)** | `CLIENTE_GERENTE` (`IsClienteGerente`) | Revisa o comparativo `horas_realizadas` vs. `horas_estimadas` no `CicloCarousel` e formaliza o aceite em `POST /api/v1/ciclos/{id}/aceitar/`, fornecendo `justificativa_excedente` quando acima de `+30%`. 🟢 |
| **Gestor Tomador (Magic Link)** | Público / Anônimo (`AllowAny`) | Visualiza o alerta de excedente em `/magic-link/:token` (`MagicLinkPage.tsx`) e envia `POST /api/v1/ciclos/publico/{token}/` com `acao="aceitar"` e `justificativa_excedente`. 🟢 |
| **Equipe Técnica** | `EMPRESA_ADMIN` / `EMPRESA_TECNICO` (`IsEmpresaUser`) | Aponta tarefas e solicita aceite em `POST /api/v1/ciclos/{id}/solicitar_aceite/`. *(Nota: a trava no código real bloqueia o aceite em `aceitar_ciclo`, não a solicitação de aceite.)* 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Validação `+30%` em `CicloService.aceitar_ciclo`

```mermaid
sequenceDiagram
    autonumber
    actor Cli as CLIENTE_GERENTE (App ou Magic Link)
    participant UI as CicloCarousel / MagicLinkPage
    participant API as Ciclos (views.py / services.py)
    participant Tol as validar_tolerancia_horas
    participant Ledger as SaldoService + ContratoAuditLog
    participant Forense as ForensicAuditService (N1)

    Cli->>UI: Clica em "Aceitar Ciclo"
    UI->>API: POST /api/v1/ciclos/{id}/aceitar/ (ou /publico/{token}/)
    API->>Tol: validar_tolerancia_horas(ciclo, justificativa_excedente)
    Tol->>Tol: Calcula limite = horas_estimadas * Decimal("1.30")
    alt horas_estimadas > 0 e horas_realizadas > limite e justificativa vazia
        Tol-->>API: Levanta ValidationError
        API-->>UI: Bloqueia aceite (mantém aguardando_aceite e saldo intacto)
    else Dentro de <= +30% OU justificativa_excedente preenchida
        Tol-->>API: Validação aprovada
        API->>Ledger: Debita horas_realizadas em HistoricoSaldo + ContratoAuditLog(ACEITE)
        opt horas_realizadas > limite (exceção justificada)
            API->>Forense: registrar_evento("CICLO_ACEITE_EXCECAO_TOLERANCIA", nivel="N1") (fail-open)
        end
        API-->>UI: HTTP 200 OK (status="aceito")
    end
```

### 3.2 Passo a Passo Operacional

1. **Cálculo do Limite de Tolerância (`backend/apps/ciclos/services.py:214-236`):** Ao invocar `CicloService.aceitar_ciclo`, o método `CicloService.validar_tolerancia_horas(ciclo, justificativa_excedente)` verifica se `ciclo.horas_estimadas > 0`. Em caso positivo, calcula `limite = horas_estimadas * Decimal("1.30")` (exibido com arredondamento de 2 casas no payload de visualização do Magic Link). 🟢
2. **Interceptação sem Justificativa:** Se `ciclo.horas_realizadas > limite` e `(justificativa_excedente or "").strip()` estiver vazio, `validar_tolerancia_horas` levanta `django.core.exceptions.ValidationError`, abortando a transação `@transaction.atomic` de `aceitar_ciclo`. 🟢
3. **Formalização de Exceção e Auditoria Forense N1 (`services.py:249-326`):** Quando `justificativa_excedente` é informada, o sistema formaliza o aceite (`status="aceito"`), debita integralmente `ciclo.horas_realizadas` do contrato via `SaldoService.consumir`, registra `ContratoAuditLog(tipo_evento=ACEITE)` e chama `ForensicAuditService.registrar_evento(tipo_evento="CICLO_ACEITE_EXCECAO_TOLERANCIA", nivel_relevancia=NivelRelevanciaAudit.N1)` dentro de um bloco `try/except` fail-open. 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-03 — Trava de Tolerância de Horas Excedentes (`+30%`) (`🟢 CONFIRMADO`):** Limite fixo em `horas_estimadas * Decimal("1.30")`. Exceder esse teto exige `justificativa_excedente` não vazia no aceite, gerando auditoria forense `N1` (`backend/apps/ciclos/services.py:214-310`).
- **RN-01 — Débito Integral das Horas Reais (`🟢 CONFIRMADO`):** Mesmo na aprovação de exceção, o débito no `HistoricoSaldo` corresponde ao valor integral de `ciclo.horas_realizadas` (`services.py:314-324`).
- **Lacunas e Divergências Documentadas (status após validação de 2026-12-16):**
  1. 🔴 **Pendente (`questions.md#pergunta-12.1` sem resposta; item 12.2 resolvido: trava também em `solicitar_aceite`) — Divergência histórica (`questions.md` Q-01 / ADR 008 vs. código atual):** O `questions.md` (`Q-01`) e o texto conceitual inicial do ADR 008 mencionavam exigir aditivo/reorçamento prévio acima de `+30%` na solicitação de aceite; no código vigente (`2026-12-16`), a trava atua em `aceitar_ciclo` mediante **justificativa obrigatória de exceção** + auditoria forense N1 (`_reversa_sdd/domain.md:50, 190`).
  2. 🟢 **Resolvida (`questions.md#pergunta-11b`, defeito a corrigir) — Erro de importação na view autenticada (`backend/apps/ciclos/views.py:1-14, 138`):** `CicloViewSet.aceitar` captura `except ValidationError as e:`, mas `ValidationError` não está importado no módulo `views.py`, podendo causar `NameError` (HTTP `500`) em vez de HTTP `400` quando o bloqueio ocorre na rota autenticada (enquanto `CicloMagicLinkService` e chamadas diretas ao serviço propagam `ValidationError` normalmente) (`_reversa_sdd/ciclos/requirements.md:36`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Ciclo dentro da margem de tolerância (<= +30%)
Dado um ciclo em "aguardando_aceite" com 10.00h estimadas e 13.00h realizadas (exatamente +30%)
Quando o CLIENTE_GERENTE envia o aceite via App ou Magic Link sem preencher justificativa_excedente
Então validar_tolerancia_horas aprova a operação sem bloqueios
E o ciclo passa para "aceito" com débito de 13.00h no contrato.

# Cenário 2: Bloqueio de aceite acima de +30% sem justificativa
Dado um ciclo em "aguardando_aceite" com 10.00h estimadas e 13.50h realizadas (acima do limite de 13.00h)
Quando o CLIENTE_GERENTE tenta aceitar via CicloService.aceitar_ciclo ou POST /api/v1/ciclos/publico/{token}/ (acao="aceitar") sem justificativa_excedente
Então a operação é bloqueada mantendo o ciclo em "aguardando_aceite" e preservando o saldo do contrato intacto.

# Cenário 3: Formalização de exceção com justificativa e auditoria forense N1
Dado o mesmo ciclo com 10.00h estimadas e 13.50h realizadas em "aguardando_aceite"
Quando o CLIENTE_GERENTE preenche justificativa_excedente no CicloCarousel ou MagicLinkPage e confirma o aceite
Então o ciclo transiciona para "aceito" e o contrato é debitado integralmente em 13.50h
E o sistema grava registro em ContratoAuditLog(ACEITE) e evento "CICLO_ACEITE_EXCECAO_TOLERANCIA" de nível N1 no ForensicAuditLog.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/ciclos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/ciclos/requirements.md)
  - [_reversa_sdd/domain.md](file:///home/andre/Work/active/shm/_reversa_sdd/domain.md)
  - [_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md)
  - [_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/ciclos/services.py` (`validar_tolerancia_horas`, `aceitar_ciclo`), `backend/apps/ciclos/views.py`
  - `frontend/src/components/ciclos/CicloCarousel.tsx`, `frontend/src/pages/MagicLinkPage.tsx`
  - `backend/tests/test_workflow_e_ciclos.py`
