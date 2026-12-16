# User Story: Gestão Contratual, Aceite Eletrônico, Opt-In de E-mails e Integridade Documental

> **Módulos Relacionados:** `contratos`, `core`, `notificacoes`, `frontend`  
> **ADRs / Features:** `ADR 004`, `ADR 015`, `ADR 022`  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Administrador da Empresa Prestadora (`EMPRESA_ADMIN`) ou Gestor de Contrato do Cliente (`CLIENTE_GERENTE`),  
**Quero** formalizar contratos (`novo`, `aditivo`, `renovacao`), coletar aceite eletrônico por Magic Link, gerenciar destinatários opt-in e armazenar documentos contratuais com verificação criptográfica SHA-256,  
**Para que** o banco de horas e os instrumentos jurídicos anexos possuam validade operacional, blindagem contra alterações indevidas após encerramento e comprovação de autenticidade de ponta a ponta. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`IsEmpresaAdmin`) | Cria/edita contratos (`POST/PUT/PATCH`), cancela (`cancelar`), conclui (`concluir`), reenvia aceite (`reenviar_aceite`), sobe e remove documentos (`upload_documento`, `DELETE .../documentos/{doc_id}/`). `DELETE /contratos/{id}/` é sempre bloqueado por regra de negócio. 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` (`is_empresa`) | Consulta contratos (`GET`), baixa e verifica documentos (`download`, `verificar`) e gerencia destinatários/convites de notificação. 🟢 |
| **Gestor do Contrato (Cliente)** | `CLIENTE_GERENTE` (`_is_gerente_do_contrato`) | Consulta contratos do próprio tenant, baixa/verifica documentos e gerencia `atualizar_emails` / `reenviar_convite_email` do contrato onde é gestor (ou de sua organização se `gestor_email` estiver vazio). 🟢 |
| **Analista do Cliente** | `CLIENTE_ANALISTA` (escopo `user.cliente_id`) | Consulta somente leitura (`GET /api/v1/contratos/` e `/{id}/`) dos contratos do próprio cliente. 🟢 |
| **Signatário / Destinatário Público** | Público / Anônimo (`AllowAny`) | Formaliza aceite eletrônico do contrato (`/aceite-contrato/:token`, 30 dias) e confirma ou recusa participação em cópia de e-mails (`/confirmar-notificacao/:token`, 15 dias). 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Criação, Aceite e Gestão Documental

```mermaid
sequenceDiagram
    autonumber
    actor Admin as EMPRESA_ADMIN
    participant SPA as Frontend SPA (/admin/contratos)
    participant API as Backend (ContratoViewSet / Views Públicas)
    participant DB as SQLite (shm_contrato / ContratoDocumento)
    participant FS as Disk + Drive (SHA-256)
    actor Gestor as Gestor / Destinatário CC

    Admin->>SPA: Preenche NovoContratoModal (horas, vigência, gestor, CCs)
    SPA->>API: POST /api/v1/contratos/
    API->>DB: Gera CT-YYYY-NNNN (status="pendente_aceite"), AceiteLink (30d) e convites CC (15d)
    API-->>SPA: HTTP 201 Created
    Gestor->>SPA: Acessa /aceite-contrato/{token}
    SPA->>API: POST /api/v1/contratos/aceite/{token}/
    API->>DB: Atualiza status="ativo", grava data_aceite + IP, marca usado=True
    Gestor->>SPA: Acessa /confirmar-notificacao/{token}
    SPA->>API: POST /api/v1/contratos/confirmar_email/{token}/ (ou recusar_email)
    API->>DB: Atualiza ContratoEmailNotificacao (status="confirmado" ou "recusado")
    Admin->>SPA: Abre DocumentosContratoModal e envia PDF
    SPA->>API: POST /api/v1/contratos/{id}/upload_documento/
    API->>FS: Grava arquivo (<= 25 MB, máx 5 docs) e calcula SHA-256 (chunks 64KB)
    API->>DB: Persiste ContratoDocumento + hash_sha256
    Gestor->>SPA: Clica em "Verificar Integridade"
    SPA->>API: POST /api/v1/contratos/{id}/documentos/{doc_id}/verificar/
    API->>FS: Recalcula SHA-256 do arquivo em disco e compara
    API-->>SPA: HTTP 200 {integro: true, hash_registrado, hash_calculado}
```

### 3.2 Passo a Passo Operacional

1. **Criação e Classificação (`POST /api/v1/contratos/`):** Em `/admin/contratos` (`ContratosPage.tsx` / `NovoContratoModal`), o `EMPRESA_ADMIN` cria contrato `novo`, `aditivo` ou `renovacao` (com `contrato_referencia` opcional, `data_fim_carencia` e opção atômica de resgate/compensação de saldo). Se `numero` for omitido, o backend gera `CT-YYYY-NNNN` e rejeita duplicidade antes de atingir erro de banco (`backend/apps/contratos/services.py:48-193`). 🟢
2. **Aceite Eletrônico do Contrato (30 dias):** A criação emite `AceiteLink` válido por **30 dias** (`backend/apps/contratos/views.py:378`). O gestor acessa `/aceite-contrato/:token` (`/publico/contrato/:token` → `AceiteContratoPage.tsx`) consumindo `GET/POST /api/v1/contratos/aceite/<uuid:token>/`. O reenvio é feito por `POST /api/v1/contratos/{id}/reenviar_aceite/`. 🟢
3. **Opt-In de Destinatários CC (15 dias):** Cada e-mail adicional cadastrado em `ContratoEmailNotificacao` recebe convite válido por **15 dias** (`views.py:346-352, 623-708`). Em `/confirmar-notificacao/:token` (`/publico/notificacao/:token` → `ConfirmarNotificacaoPage.tsx`), o convidado confirma (`/contratos/confirmar_email/<uuid:token>/`) ou recusa (`/contratos/recusar_email/<uuid:token>/`). 🟢
4. **Documentos com Integridade Criptográfica (`DocumentosContratoModal`):** `POST /api/v1/contratos/{id}/upload_documento/` aceita até **5 documentos por contrato** (máx. **25 MB**, extensões `{pdf, doc, docx, xls, xlsx, png, jpg, jpeg, ppt, pptx, mp3}`), calculando `SHA-256` em streaming de 64KB (`services.py:739-762`). O download (`GET .../download/`) grava `ContratoAuditLog`, a verificação (`GET/POST .../verificar/`) recalcula e compara o hash físico em disco (`services.py:870-883`), e a exclusão (`DELETE/POST .../documentos/{doc_id}/`) exige `EMPRESA_ADMIN` e `justificativa >= 5` caracteres. 🟢
5. **Encerramento e Blindagem (`RN-23`):** `DELETE /api/v1/contratos/{id}/` é sempre bloqueado com HTTP `400`; `PUT/PATCH` em contratos `concluido` ou `cancelado` é bloqueado com HTTP `400`; `POST .../cancelar/` exige `justificativa >= 5` caracteres e grava `ContratoAuditLog(cancelamento)`; `POST .../concluir/` encerra formalmente gravando `ContratoAuditLog(conclusao)` (`views.py:70-166`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-06 — Integridade Criptográfica SHA-256 (`🟢 CONFIRMADO`):** Todos os `ContratoDocumento` têm `hash_sha256` calculado via streaming de 64KB no upload e confrontado byte a byte em `/verificar/` (`backend/apps/contratos/views.py:257-273`).
- **RN-23 — Blindagem de Contratos, Duplicidade e Opt-In (`🟢 CONFIRMADO`):** Contratos `concluido`/`cancelado` são imutáveis via `PUT/PATCH`; `DELETE` é proibido; duplicidade de `numero` é tratada no serviço; destinatários CC só se tornam elegíveis após confirmação explícita por Magic Link (`status="confirmado"`).
- **Parâmetros Críticos (`🟢 CONFIRMADO`):**
  - Validade de `AceiteLink` do Contrato: **30 dias** (`backend/apps/contratos/views.py:378`).
  - Validade do convite `ContratoEmailNotificacao`: **15 dias** (`backend/apps/contratos/views.py:349, 625`).
  - Teto de documentos por contrato: **5 documentos** de até **25 MB** cada (`backend/apps/contratos/services.py:739-762`).
  - Mínimo de `justificativa` para cancelar contrato ou excluir documento: **5 caracteres** (`backend/apps/contratos/views.py:109, 201`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Criação de contrato e aceite eletrônico por Magic Link (30 dias)
Dado que estou autenticado como EMPRESA_ADMIN em /admin/contratos
Quando crio um contrato enviando POST /api/v1/contratos/ com horas_contratadas "100.00" e gestor_email válido
Então o backend gera o protocolo CT-YYYY-NNNN em status "pendente_aceite" e um AceiteLink válido por 30 dias
E quando o gestor acessa /aceite-contrato/{token} e envia POST /api/v1/contratos/aceite/{token}/
Então o contrato transiciona para "ativo", grava data_aceite e ip_origem e retorna HTTP 200.

# Cenário 2: Upload com SHA-256 e detecção de integridade íntegra vs. adulterada
Dado que existe um contrato e menos de 5 documentos anexados
Quando o EMPRESA_ADMIN envia um PDF <= 25 MB para POST /api/v1/contratos/{id}/upload_documento/
Então o servidor retorna HTTP 201 com hash_sha256 de 64 caracteres hexadecimais
E ao chamar POST /api/v1/contratos/{id}/documentos/{doc_id}/verificar/ com o arquivo intacto, retorna HTTP 200 com integro=true
Mas se o arquivo físico em disco sofrer qualquer alteração de bytes, a verificação reporta integro=false com hashes divergentes.

# Cenário 3: Confirmação e recusa de opt-in de e-mail CC (15 dias)
Dado que um destinatário adicional recebeu um convite de ContratoEmailNotificacao válido por 15 dias
Quando ele acessa /confirmar-notificacao/{token} e confirma via POST /api/v1/contratos/confirmar_email/{token}/
Então seu status passa a "confirmado" permitindo receber envios de extrato
Mas se ele acionar POST /api/v1/contratos/recusar_email/{token}/, seu status passa a "recusado".

# Cenário 4: Blindagem contra exclusão, edição de contrato encerrado e cancelamento sem justificativa
Dado que existe um contrato com status "concluido" ou "cancelado"
Quando o EMPRESA_ADMIN tenta editar via PATCH /api/v1/contratos/{id}/ ou excluir via DELETE /api/v1/contratos/{id}/
Então a API bloqueia ambas as operações retornando HTTP 400 Bad Request
E ao tentar cancelar um contrato ativo via POST /api/v1/contratos/{id}/cancelar/ com justificativa de menos de 5 caracteres
Então a API retorna HTTP 400 mantendo o status original do contrato.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/contratos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/requirements.md)
  - [_reversa_sdd/contratos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/contracts.md)
  - [_reversa_sdd/adrs/004-integridade-criptografica-sha256-em-documentos.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/004-integridade-criptografica-sha256-em-documentos.md)
  - [_reversa_sdd/adrs/015-storage-hibrido-vps-google-drive.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/015-storage-hibrido-vps-google-drive.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/contratos/models.py`, `backend/apps/contratos/services.py`, `backend/apps/contratos/views.py`, `backend/apps/contratos/serializers.py`
  - `frontend/src/pages/ContratosPage.tsx`, `frontend/src/pages/AceiteContratoPage.tsx`, `frontend/src/pages/ConfirmarNotificacaoPage.tsx`
