# User Story: Onboarding, Aprovação Cadastral e Gestão do Ciclo de Vida do Cliente

> **Módulos Relacionados:** `clientes`, `accounts`, `core`, `frontend`  
> **ADRs / Features:** `ADR 005`, `ADR 015`, `ADR 019`  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Administrador da Empresa Prestadora (`EMPRESA_ADMIN`),  
**Quero** cadastrar novas organizações contratantes (`PJ` ou `PF`), coletar o aceite cadastral formal via Magic Link público, gerenciar os usuários da organização e espelhar sua pasta no Google Drive,  
**Para que** os dados fiscais e cadastrais sejam verificados com validade jurídica antes da abertura de atendimentos e a operação mantenha integridade referencial e auditabilidade forense. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`IsEmpresaAdmin`) | Cadastra, edita e exclui clientes (`POST/PUT/PATCH /api/v1/clientes/`, `POST/DELETE .../excluir/`); reenvia aprovação (`reenviar_aprovacao`); gerencia usuários, perfil e Drive. 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` (`is_empresa`) | Consulta todos os clientes (`GET`); gerencia usuários do cliente (`POST .../usuarios/`, `reenviar_convite`, `alternar_status`), perfil e rotação do e-mail do Drive (`_check_cliente_gerente_access`). 🟢 |
| **Gestor do Cliente** | `CLIENTE_GERENTE` (escopo `user.cliente_id`) | Visualiza o próprio cadastro (`GET`); atualiza perfil (`atualizar_perfil`), gerencia usuários do próprio tenant e altera `email_google_drive` (`trocar_email_drive`). 🟢 |
| **Analista do Cliente** | `CLIENTE_ANALISTA` (escopo `user.cliente_id`) | Visualiza apenas o próprio cliente (`GET`), lista usuários do próprio tenant e pode acionar `sincronizar_drive`. 🟢 |
| **Responsável pelo Aceite (Público)** | Público / Anônimo (`AllowAny`) | Acessa o Magic Link de aprovação cadastral (`GET/POST /api/v1/clientes/aceite/<uuid:token>/`) sem login prévio para validar e ativar o cadastro. 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Cadastro e Aceite Cadastral

```mermaid
sequenceDiagram
    autonumber
    actor Admin as EMPRESA_ADMIN
    participant SPA as Frontend SPA (/admin/clientes)
    participant ViaCEP as ViaCEP API
    participant API as Backend (ClienteViewSet / AceiteClienteView)
    participant DB as SQLite (shm_cliente / ClienteAceiteLink)
    participant Drive as GoogleDriveStorageService
    participant Mail as NotificacaoService
    actor Client as Responsável do Cliente

    Admin->>SPA: Abre NovoClienteModal e preenche CEP
    SPA->>ViaCEP: GET https://viacep.com.br/ws/{cep}/json/
    ViaCEP-->>SPA: Logradouro, bairro, cidade e UF
    Admin->>SPA: Submete cadastro PJ/PF (com CPF/CNPJ e logo <= 5 MB)
    SPA->>API: POST /api/v1/clientes/
    API->>API: Valida CPF (11d) / CNPJ (14d) módulo 11
    API->>DB: Grava Cliente (status="pendente_aprovacao") e ClienteAceiteLink (7 dias)
    API->>Drive: Cria/espelha pasta "[SHM] {Nome} (ID: {id})" (se configurado)
    API->>Mail: Dispara e-mail com link /aceite-cliente/{token}
    API-->>SPA: HTTP 201 Created
    Client->>SPA: Acessa /aceite-cliente/{token} (ou /publico/cliente/{token})
    SPA->>API: GET /api/v1/clientes/aceite/{token}/
    API-->>SPA: HTTP 200 com resumo cadastral
    Client->>SPA: Confirma aceite cadastral
    SPA->>API: POST /api/v1/clientes/aceite/{token}/
    API->>DB: Ativa Cliente (status="ativo", email_verificado=True), marca usado=True + IP/UA
    API-->>SPA: HTTP 200 OK
```

### 3.2 Passo a Passo Operacional

1. **Cadastro e Validação (`POST /api/v1/clientes/`):** Em `/admin/clientes` (`ClientesPage.tsx` / `NovoClienteModal.tsx`), o `EMPRESA_ADMIN` preenche dados `PJ` (`razao_social`, `cnpj`) ou `PF` (`nome_completo`, `cpf`), consulta opcionalmente o endereço via ViaCEP e envia opcionalmente `logo` (`<= 5 MB`). O backend valida os dígitos verificadores de CPF/CNPJ, cria o cliente com `status="pendente_aprovacao"` e emite `ClienteAceiteLink` (`UUIDv4`) válido por **7 dias** (`backend/apps/clientes/views.py:169-185`). 🟢
2. **Aprovação Cadastral via Magic Link (`GET/POST /api/v1/clientes/aceite/<uuid:token>/`):** O responsável acessa `/aceite-cliente/:token` (ou `/publico/cliente/:token` → `AceiteClientePage.tsx`), revisa os dados e confirma o aceite. Em transação atômica, `ClienteService` muda `status` para `ativo`, marca `email_verificado=True`, grava `aprovado_em`, `aprovado_ip`, `aprovado_user_agent` e invalida o token (`usado=True`) (`backend/apps/clientes/services.py:23-120`). Caso o link expire, o admin pode reenviar via `POST /api/v1/clientes/{id}/reenviar_aprovacao/`. 🟢
3. **Gestão de Usuários e Google Drive:** Pela interface (`ClienteUsuariosModal`), `EMPRESA_ADMIN`, `EMPRESA_TECNICO` ou `CLIENTE_GERENTE` do próprio tenant criam e administram usuários em `/api/v1/clientes/{id}/usuarios/` (`reenviar_convite`, `alternar_status`) e operam a governança da pasta no Google Drive via `POST /api/v1/clientes/{id}/sincronizar_drive/` e `POST /api/v1/clientes/{id}/trocar_email_drive/` (que rotaciona permissões e grava `ClienteAuditLog` + notificação in-app) (`backend/apps/clientes/views.py:187-330`). 🟢
4. **Exclusão Auditada (`DELETE/POST /api/v1/clientes/{id}/excluir/`):** Via `RemoverClienteModal`, o `EMPRESA_ADMIN` informa `justificativa` com no mínimo **10 caracteres**. Se o cliente possuir qualquer contrato vinculado, a exclusão é bloqueada; caso contrário, o registro é removido com gravação em `ClienteAuditLog(EXCLUSAO)` e trilha forense `N1` (`backend/apps/clientes/services.py:124-233`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-20 — Validação Cadastral PF/PJ, Aceite e Trava de Exclusão (`🟢 CONFIRMADO`):** CPF (11 dígitos) e CNPJ (14 dígitos) passam por validação matemática em módulo 11 (`backend/apps/clientes/models.py`); clientes nascem em `pendente_aprovacao` e são ativados exclusivamente pelo aceite em `AceiteClienteView` (`backend/apps/clientes/services.py:23-120`); exclusão definitiva exige `justificativa >= 10` caracteres após `strip()` e é **bloqueada se existir qualquer contrato vinculado** ao cliente (`services.py:124-233`).
- **RN-25 — Governança Google Drive e Rotação de Permissões (`🟢 CONFIRMADO`):** A pasta `[SHM] {Nome} (ID: {id})` no Google Drive é sincronizada sob demanda (`sincronizar_drive`) e alterações de `email_google_drive` (via `PUT/PATCH` ou `trocar_email_drive`) rotacionam permissões de compartilhamento com auditoria em `ClienteAuditLog` (`backend/apps/clientes/views.py:187-202`).
- **Parâmetros Temporais e de Limite (`🟢 CONFIRMADO`):**
  - Validade do `ClienteAceiteLink`: **7 dias** (`backend/apps/clientes/views.py:175`).
  - Teto de upload de `logo`: **5 MB** (`5 * 1024 * 1024` bytes, `backend/apps/clientes/views.py:264`).
  - Mínimo de `justificativa` na exclusão do cliente: **10 caracteres** (`backend/apps/clientes/services.py:124-233`).
- **Divergência de Permissão (🟢 resolvida — `questions.md#pergunta-5.2`: ações administrativas restritas a `EMPRESA_ADMIN`):** `_check_cliente_gerente_access` (`clientes/views.py:235`) permite que `EMPRESA_TECNICO` também gerencie usuários/perfil e `trocar_email_drive`, embora a documentação de apoio cite frequentemente apenas administradores e gerentes (`_reversa_sdd/permissions.md:111-112`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Cadastro PJ/PF com disparo de Magic Link de 7 dias
Dado que estou autenticado como EMPRESA_ADMIN na rota /admin/clientes
Quando preencho o NovoClienteModal com um CNPJ válido, consulto o CEP no ViaCEP e envio POST /api/v1/clientes/
Então o sistema cria o Cliente com status "pendente_aprovacao" e status HTTP 201
E gera um ClienteAceiteLink UUIDv4 válido por 7 dias disparando o e-mail de aprovação cadastral.

# Cenário 2: Aprovação cadastral pública via Magic Link e proteção contra reuso/expiração
Dado que existe um Cliente em "pendente_aprovacao" com ClienteAceiteLink válido
Quando o responsável acessa /aceite-cliente/{token} e confirma enviando POST /api/v1/clientes/aceite/{token}/
Então o sistema responde HTTP 200 ativando o cliente (status="ativo", email_verificado=true) e gravando IP e User-Agent
Mas se o mesmo token for submetido novamente, a API responde HTTP 409 (já utilizado)
E se o token estiver com mais de 7 dias de emissão, a API responde HTTP 410 (expirado).

# Cenário 3: Rejeição de cadastro com CPF ou CNPJ inválido
Dado que estou autenticado como EMPRESA_ADMIN
Quando submeto POST /api/v1/clientes/ com um CNPJ ou CPF com dígitos verificadores inválidos
Então a API rejeita a criação com HTTP 400 Bad Request sem persistir o cliente.

# Cenário 4: Exclusão auditada bloqueada por contrato vinculado vs. permitida com justificativa
Dado que existe um cliente com ao menos um Contrato vinculado no sistema
Quando o EMPRESA_ADMIN tenta excluí-lo via POST /api/v1/clientes/{id}/excluir/ mesmo informando justificativa válida
Então a operação é bloqueada preservando o cliente e seus contratos
Mas dado que o cliente não possui contratos vinculados e o EMPRESA_ADMIN envia justificativa com 10 ou mais caracteres
Então o cliente é excluído e a operação é gravada em ClienteAuditLog(EXCLUSAO) e na trilha forense N1.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/clientes/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/clientes/requirements.md)
  - [_reversa_sdd/clientes/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/clientes/contracts.md)
  - [_reversa_sdd/adrs/005-aprovacao-cadastral-de-clientes-por-magic-link.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/005-aprovacao-cadastral-de-clientes-por-magic-link.md)
  - [_reversa_sdd/adrs/015-storage-hibrido-vps-google-drive.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/015-storage-hibrido-vps-google-drive.md)
  - [_reversa_sdd/adrs/019-oauth-google-drive-rotacao-permissoes-e-governanca-cloud.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/019-oauth-google-drive-rotacao-permissoes-e-governanca-cloud.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/clientes/models.py`, `backend/apps/clientes/services.py`, `backend/apps/clientes/views.py`, `backend/apps/clientes/serializers.py`
  - `frontend/src/pages/ClientesPage.tsx`, `frontend/src/components/clientes/NovoClienteModal.tsx`, `frontend/src/components/clientes/ClienteUsuariosModal.tsx`, `frontend/src/components/clientes/RemoverClienteModal.tsx`, `frontend/src/pages/AceiteClientePage.tsx`
