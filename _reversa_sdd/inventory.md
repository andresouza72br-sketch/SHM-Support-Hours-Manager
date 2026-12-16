# Inventário do Sistema — SHM (Support Hours Manager)

> **Gerado pelo agente Scout (Fase 1: Reconhecimento)**  
> **Data:** `2026-12-15`  
> **Escopo:** Mapeamento completo da superfície atual do repositório (`backend/`, `frontend/`, `tools/`, configurações Docker e documentação operacional).  
> **Nota de exclusão:** Contagens excluem `.git`, `node_modules`, `.venv`/`venv`, `__pycache__`, `.reversa`, `.agents`, `.claude`, `_reversa_*`, `dist`, `build`, `coverage`, `media`, `backups` e arquivos `*.sqlite3*`.

---

## 1. Visão Geral

- **Projeto:** SHM — Support Hours Manager (versão `2.6.0` / `2.6 Branding` conforme `frontend/package.json` e `backend/config/urls.py`)
- **Arquitetura:** Monólito modular Django 5 + DRF no backend (`backend/`) e SPA React 19 + TypeScript + Vite no frontend (`frontend/`), servida via Nginx em produção/Docker.
- **Total de arquivos mapeados:** `356` arquivos no projeto.
- **Módulos identificados (12):**
  - **Backend (11 apps Django em `backend/apps/`):** `accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `tarefas`, `saldo`, `comunicacao`, `notificacoes`, `schedule`, `core`
  - **Frontend (1 SPA em `frontend/src/`):** `frontend`

---

## 2. Estrutura de Diretórios

```text
shm/
├── backend/
│   ├── apps/
│   │   ├── accounts/          # Usuários customizados, JWT, Magic Login, Google OAuth2
│   │   ├── ciclos/            # Ciclos de orçamento/execução, aceite, avaliação, trava de tolerância
│   │   ├── clientes/          # Cadastro PF/PJ, aceite cadastral por Magic Link, pasta Drive
│   │   ├── comunicacao/       # Threads de comentários, respostas em árvore, reações, anexos
│   │   ├── contratos/         # Contratos, aditivos, carência, auditoria SHA-256 (Hash Chaining), extrato PDF
│   │   ├── core/              # Models base, Storage Híbrido (VPS + Google Drive), Branding singleton
│   │   ├── notificacoes/      # Timeline, alertas In-App/E-mail, config declarativa, supressão do autor
│   │   ├── pedidos/           # Ordens de Serviço (protocolo OS), agrupador, anexos híbridos
│   │   ├── saldo/             # Ledger imutável de horas, transferências e migração de saldo
│   │   ├── schedule/          # Agendamentos, integração Google Calendar/Meet, lembretes
│   │   └── tarefas/           # Apontamentos de horas reais e recálculo de ciclos
│   ├── config/                # settings.py, urls.py, wsgi.py, asgi.py, templates de credenciais
│   ├── tests/                 # 29 suítes de testes Pytest/Django
│   ├── Dockerfile             # python:3.12-slim-bookworm + WeasyPrint (Cairo/Pango) + Gunicorn
│   ├── entrypoint.sh          # Espera Postgres (se configurado), migrate, collectstatic
│   ├── manage.py
│   ├── pyproject.toml         # Configuração Pytest e Ruff
│   ├── requirements.txt       # Dependências Python
│   └── uv.lock
├── frontend/
│   ├── src/
│   │   ├── __tests__/         # Testes unitários TypeScript (NovoPedidoModal, verificador_script)
│   │   ├── api/               # client.ts (Axios + interceptors JWT)
│   │   ├── components/        # Componentes de UI, Kanban, Modais, Schedule, Documentação
│   │   ├── contexts/          # AuthContext, ThemeContext, ToastContext
│   │   ├── hooks/             # Hooks customizados React
│   │   ├── pages/             # 22 páginas (Dashboard, Kanban, Extrato, Auditoria, Schedule, Branding, etc.)
│   │   ├── types/             # Tipagens TypeScript (index.ts)
│   │   ├── utils/             # Codificação MP3 (@breezystack/lamejs) e script verificador pericial
│   │   ├── App.tsx            # Roteamento React Router v7
│   │   ├── main.tsx           # Bootstrap SPA + TanStack Query + ErrorBoundary
│   │   └── index.css          # Estilos Tailwind CSS
│   ├── Dockerfile             # Multi-stage (node:22-alpine -> nginx:1.27-alpine)
│   ├── nginx.conf             # Proxy reverso dev/docker (/api, /media, /admin, /static)
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── tailwind.config.js
├── docs/                      # Manuais técnicos, API, workflow, checklists de deploy
├── tools/
│   ├── database/              # reset_db.sh, seed_base_limpa.py
│   ├── docs-testing/          # Ferramentas auxiliares de documentação
│   ├── mail-server/           # dev_mail_server.py (SMTP local de desenvolvimento)
│   └── scripts/git-hooks/     # post-checkout, post-merge
├── dev.sh                     # Orquestrador local Linux (start/stop/status/logs/backup-db/reset-db)
├── docker-compose.yml         # Stack local: backend, frontend, mailpit
├── docker-compose.prod.yml    # Stack produção: shm_prod_backend, shm_prod_frontend
├── nginx.prod.conf            # Proxy reverso Nginx produção (50M upload, static/media/api)
├── pyproject.toml             # Config raiz Pytest e Ruff
└── uv.lock
```

---

## 3. Linguagens e Distribuição de Arquivos

| Linguagem / Tipo | Extensões | Quantidade | Observações |
|---|---|---:|---|
| Python | `.py` | 215 | Backend Django 5, apps de domínio, services, management commands, testes e scripts |
| TypeScript / TSX | `.tsx` (59), `.ts` (8) | 67 | Frontend SPA React 19, páginas, componentes, API client e testes |
| Markdown | `.md` | 21 | Documentação do projeto (`README.md`, `ARCHITECTURE.md`, `DESIGN.md`, `PRODUCT.md`, `docs/`) |
| JSON | `.json` | 12 | Configurações frontend (`package.json`, `tsconfig.json`, `package-lock.json`) e templates Google |
| Shell Script | `.sh` | 3 | `dev.sh`, `backend/entrypoint.sh`, `tools/database/reset_db.sh` |
| YAML | `.yml` | 2 | `docker-compose.yml`, `docker-compose.prod.yml` |
| Nginx / Conf | `.conf` | 2 | `frontend/nginx.conf`, `nginx.prod.conf` |
| HTML | `.html` | 2 | `frontend/index.html`, `backend/apps/contratos/templates/contratos/extrato_oficial.html` |
| JavaScript | `.js` | 2 | `frontend/tailwind.config.js`, `frontend/postcss.config.js` |
| CSS | `.css` | 1 | `frontend/src/index.css` |
| TOML | `.toml` | 2 | `pyproject.toml`, `backend/pyproject.toml` |
| Docker | `Dockerfile` | 2 | `backend/Dockerfile`, `frontend/Dockerfile` |
| Outros | `.txt`, `.lock`, `.example`, `.env`, etc. | 25 | `requirements.txt`, `uv.lock`, `bun.lock`, `.env.example`, hooks |
| **Total** | — | **356** | — |

**Linguagem principal:** Python (215 arquivos `.py`, 60,4% do total de arquivos do projeto).

---

## 4. Pontos de Entrada (Entry Points) e Configurações

### Entry Points
| Caminho | Tipo | Papel |
|---|---|---|
| `backend/manage.py` | `django_cli` | Ponto de entrada CLI Django (`runserver`, `migrate`, commands customizados) |
| `backend/config/wsgi.py` | `wsgi_entry` | Entrada WSGI usada pelo Gunicorn (`config.wsgi:application`) em produção |
| `backend/config/asgi.py` | `asgi_entry` | Entrada ASGI configurada no projeto Django |
| `backend/config/urls.py` | `url_router` | Roteador raiz da API (`/api/v1/*`, `/admin/`, `/api/schema/`, `/api/docs/`) |
| `frontend/index.html` | `html_entry` | Documento raiz da SPA React |
| `frontend/src/main.tsx` | `frontend_entry` | Montagem React (`QueryClientProvider`, `ErrorBoundary`, `App`) |
| `frontend/src/App.tsx` | `spa_router` | Definição das rotas públicas e protegidas (`BrowserRouter`) |
| `dev.sh` | `dev_orchestrator` | Script CLI de desenvolvimento local (backend + frontend + mail server) |

### Management Commands Customizados (`backend/apps/`)
- `apps/contratos/management/commands/enviar_extratos_mensais.py`
- `apps/notificacoes/management/commands/seed_notificacoes_config.py`
- `apps/notificacoes/management/commands/verificar_expiracao_contratos.py`
- `apps/schedule/management/commands/processar_lembretes_schedule.py`
- `apps/core/management/commands/autorizar_google_drive.py`
- `apps/core/management/commands/gerenciar_storage_drive.py`
- `apps/core/management/commands/sincronizar_storage_drive.py`
- `apps/core/management/commands/run_mail_server.py`

### Arquivos de Configuração, Docker e CI/CD
- **Configurações Backend/Frontend:** `backend/config/settings.py`, `backend/pyproject.toml`, `pyproject.toml`, `frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/tailwind.config.js`, `frontend/postcss.config.js`
- **Templates de Ambiente:** `.env.example`, `backend/.env.example`, `frontend/.env.example`, `backend/config/google_credentials.json.template`
- **Docker / Compose / Proxy:** `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml`, `frontend/nginx.conf`, `nginx.prod.conf`, `backend/entrypoint.sh`
- **CI/CD:** Não foram detectados workflows em `.github/workflows/`, `Jenkinsfile` ou `.gitlab-ci.yml`.

---

## 5. Integrações Externas Detectadas (4)

| # | Integração | Evidência no Código | Finalidade |
|---|---|---|---|
| 1 | **Google OAuth2 (Identity)** | `backend/config/settings.py` (`GOOGLE_CLIENT_ID`), `backend/apps/accounts/services.py`, `google-auth` | Login social com Google para usuários autorizados |
| 2 | **Google Calendar & Google Meet API** | `backend/apps/schedule/google_service.py` (`googleapis.com/calendar/v3/calendars`), `ConfiguracaoSchedule` | Criação de eventos corporativos e links Google Meet via Service Account |
| 3 | **Google Drive API (Storage Híbrido)** | `backend/apps/core/storage/google_drive_service.py` (`googleapis.com/drive/v3`), `apps/clientes/models.py` | Espelhamento/armazenamento híbrido de anexos e pastas por cliente/contrato |
| 4 | **SMTP / Servidor de E-mail** | `backend/config/settings.py` (`EMAIL_BACKEND`, `EMAIL_HOST`), `docker-compose.yml` (`axllent/mailpit`), `tools/mail-server/dev_mail_server.py` | Envio de magic links, extratos mensais, lembretes de agenda e notificações operacionais |

---

## 6. Banco de Dados (Visão Superficial)

- **Status:** **Presente**
- **SGBDs suportados (`backend/config/settings.py`):**
  - **SQLite 3** (`backend/db.sqlite3`, modo `IMMEDIATE`, `timeout=30`) quando `POSTGRES_DB` não está definido.
  - **PostgreSQL** (`django.db.backends.postgresql`, via `psycopg2-binary`) quando `POSTGRES_DB` está definido.
- **Models e Migrations por App (`11` models, `44` arquivos de migration):**

| App | Arquivo de Models | Pasta de Migrations | Qtd. Migrations |
|---|---|---|---:|
| `accounts` | `backend/apps/accounts/models.py` | `backend/apps/accounts/migrations/` | 4 |
| `ciclos` | `backend/apps/ciclos/models.py` | `backend/apps/ciclos/migrations/` | 6 |
| `clientes` | `backend/apps/clientes/models.py` | `backend/apps/clientes/migrations/` | 6 |
| `comunicacao` | `backend/apps/comunicacao/models.py` | `backend/apps/comunicacao/migrations/` | 4 |
| `contratos` | `backend/apps/contratos/models.py` | `backend/apps/contratos/migrations/` | 10 |
| `core` | `backend/apps/core/models.py` | `backend/apps/core/migrations/` | 2 |
| `notificacoes` | `backend/apps/notificacoes/models.py` | `backend/apps/notificacoes/migrations/` | 5 |
| `pedidos` | `backend/apps/pedidos/models.py` | `backend/apps/pedidos/migrations/` | 2 |
| `saldo` | `backend/apps/saldo/models.py` | `backend/apps/saldo/migrations/` | 2 |
| `schedule` | `backend/apps/schedule/models.py` | `backend/apps/schedule/migrations/` | 2 |
| `tarefas` | `backend/apps/tarefas/models.py` | `backend/apps/tarefas/migrations/` | 1 |

---

## 7. Cobertura de Testes

- **Total de arquivos de teste identificados:** `31` arquivos (`29` no backend + `2` no frontend).
- **Backend (`backend/tests/`):**
  - **Framework:** `pytest` (`>=8.1.0`) + `pytest-django` (`>=4.8.0`) + `factory-boy` (`>=3.3.0`), configurado em `backend/pyproject.toml`.
  - **Quantidade:** `29` arquivos `test_*.py` cobrindo anexos, endpoints da API, auditoria/hash-chaining/daily seal/triggers, branding, canonical JSON, ciclos, clientes/usuários, comentários, configurações de notificações, contratos, extrato PDF, Google OAuth, Google Calendar diagnóstico/serviço, migração de saldo, schedule, storage híbrido Drive, verificador offline e workflow.
- **Frontend (`frontend/src/__tests__/`):**
  - **Observação:** Não há runner dedicado (Jest/Vitest) listado em `frontend/package.json`; os `2` arquivos (`NovoPedidoModal.test.ts` e `verificador_script.test.ts`) contêm funções de asserção TypeScript (`assertNovoPedidoModalContrato`, `assertVerificadorScriptValido`) verificadas via `tsc`/execução direta.
