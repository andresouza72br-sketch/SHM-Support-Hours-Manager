# Diagrama C4 — Nível 2: Containers — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fontes: `docker-compose.yml`, `docker-compose.prod.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `nginx.prod.conf`, `frontend/nginx.conf`, `backend/entrypoint.sh`, `backend/config/settings.py`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão de Containers

Em tempo de execução, o SHM é composto por **7 unidades de container/execução e persistência**: a **SPA React 19** executada no navegador do usuário, o container **Nginx** (servidor estático e gateway reverso unificado), o container **Backend Django + Gunicorn**, os **Comandos Batch CLI (`manage.py`)**, o **Banco de Dados Relacional** (SQLite 3 em modo `IMMEDIATE` ou PostgreSQL), o **Sistema de Arquivos Local (VPS Volumes)** e o **Mailpit** (em desenvolvimento).

---

## 2. Diagrama C4 — Containers (Nível 2) 🟢 CONFIRMADO

```mermaid
flowchart TB
    Browser["Navegador Web<br/>React 19 + TypeScript 5.7 + Vite 6<br/>TanStack Query 5 + Axios + lamejs (MP3)"]

    subgraph DockerHost["Ambiente Containerizado (Docker Compose Dev / Prod)"]
        Nginx["Container Frontend / Reverse Proxy<br/>nginx:1.27-alpine<br/>shm_prod_frontend (:8003->80) / shm-frontend (:5173->80)<br/>Upload máx. 50 MB | Gzip | SPA Fallback"]

        Backend["Container Backend API & Domain<br/>python:3.12-slim-bookworm + Gunicorn (3 workers, :8001)<br/>Django 5 + DRF + SimpleJWT + drf-spectacular<br/>WeasyPrint (Cairo/Pango) + ReportLab"]

        BatchCLI["Processos CLI / Management Commands<br/>python manage.py &lt;comando&gt;<br/>(extratos mensais, expiração, lembretes, sync Drive)<br/>🔴 LACUNA: sem scheduler/cron em prod"]

        DB[("Banco de Dados Relacional<br/>SQLite 3 (IMMEDIATE, timeout=30)<br/>ou PostgreSQL (psycopg2-binary)<br/>35 tabelas shm_*")]

        Volumes[("Volumes VPS / Filesystem<br/>./media (uploads/extratos/branding)<br/>./staticfiles | ./backups<br/>google_*.json (:ro)")]

        Mailpit["Mailpit (Apenas Dev)<br/>axllent/mailpit:latest<br/>shm-mailpit (:1025 SMTP / :8025 Web)"]
    end

    ExtGoogle["Google APIs<br/>OAuth2 / Calendar v3 / Drive v3"]
    ExtSMTP["Provedor SMTP (Produção)"]

    Browser -->|"HTTPS/HTTP :80/:8003/:5173<br/>Assets SPA, /api/*, /media/*"| Nginx
    Nginx -->|"HTTP proxy_pass :8001<br/>(/api/, /admin/)"| Backend
    Nginx -->|"Leitura direta volume :ro<br/>(/static/, /media/ em prod)"| Volumes

    Backend -->|"ORM / SQL<br/>Transações ACID & select_for_update"| DB
    Backend -->|"Leitura/Escrita Local-First<br/>& geração PDF"| Volumes
    Backend -->|"Threads assíncronas (on_commit)<br/>& APIs síncronas HTTPS"| ExtGoogle
    Backend -->|"SMTP (Dev: shm-mailpit:1025)"| Mailpit
    Backend -->|"SMTP / TLS (Prod)"| ExtSMTP

    BatchCLI -->|"ORM / SQL"| DB
    BatchCLI -->|"Leitura/Escrita"| Volumes
    BatchCLI -->|"HTTPS REST"| ExtGoogle
    BatchCLI -->|"SMTP"| ExtSMTP
```

---

## 3. Especificação dos Containers

| # | Container / Unidade | Tecnologia / Imagem | Portas & Redes | Responsabilidades Principais | Confiança |
|---|---|---|---|---|---|
| 1 | **SPA Frontend (Browser)** | React `^19.0.0`, TypeScript `^5.7.3`, React Router `^7.2.0`, TanStack Query `^5.66.0`, Axios `^1.7.9`, Tailwind `^3.4.17`, `@breezystack/lamejs` | Executa no browser do usuário | Interface Kanban, formulários de clientes/contratos/ciclos/agendamentos, interceptor de refresh JWT, gravação de áudio MP3 client-side, verificação visual de Hash Chaining e download do script pericial. | 🟢 CONFIRMADO |
| 2 | **Reverse Proxy & Static Server** | `nginx:1.27-alpine` (`frontend/Dockerfile` multi-stage com `node:22-alpine`) | Dev: `127.0.0.1:5173->80` (`shm-net`); Prod: `127.0.0.1:8003->80` (`shm_internal`, `proxy_network`) | Entrega bundle estático da SPA com fallback para `/index.html`; aplica `client_max_body_size 50M` (`nginx.prod.conf`), Gzip e cache `1y` em assets; roteia `/api/` e `/admin/` para o Gunicorn (`:8001`, timeout `120s`); serve `/static/` e `/media/` diretamente de volumes em produção. | 🟢 CONFIRMADO |
| 3 | **Backend API & Domain Monolith** | `python:3.12-slim-bookworm`, Django `>=5.0,<6.0`, DRF `>=3.15.0`, SimpleJWT, `drf-spectacular`, Gunicorn `>=23.0.0` (`--workers 3 --timeout 120`), WeasyPrint + ReportLab | Dev: `127.0.0.1:8001->8001`; Prod: `127.0.0.1:8002->8001` (`shm_internal`, `proxy_network`) | Exposição da API REST `/api/v1/*`, schema OpenAPI (`/api/schema/`, `/api/docs/`), Django Admin (`/admin/`), regras de negócio de 11 apps, geração de PDFs vetoriais (Cairo/Pango), hash chaining RFC 8785 e despacho de threads para espelhamento Google Drive. | 🟢 CONFIRMADO |
| 4 | **Batch CLI / Management Commands** | `python manage.py` sobre a mesma imagem/código do Backend | Execução CLI sob demanda ou cron externo | Executa `enviar_extratos_mensais`, `verificar_expiracao_contratos`, `processar_lembretes_schedule`, `sincronizar_storage_drive`, `gerenciar_storage_drive`, `autorizar_google_drive`, `seed_notificacoes_config` e `run_mail_server`. **Nota:** `docker-compose.prod.yml` não inclui serviço scheduler dedicado (`🔴 LACUNA`). | 🟢 CONFIRMADO / 🔴 LACUNA |
| 5 | **Banco de Dados Relacional** | SQLite 3 (`transaction_mode: IMMEDIATE`, `timeout: 30`) ou PostgreSQL (`psycopg2-binary` quando `POSTGRES_DB` definido) | Dev: `./backend/db.sqlite3`; Prod Compose: `./data/db.sqlite3` | Armazena as 35 tabelas `shm_*` (usuários, clientes, contratos, pedidos, ciclos, tarefas, ledger imutável, trilha forense, comunicações, notificações, agendamentos e configurações). No PostgreSQL, executa trigger nativo `trg_forensic_audit_immutable`. | 🟢 CONFIRMADO |
| 6 | **Armazenamento Local & Segredos (Volumes)** | Filesystem local da VPS montado em `/app/media`, `/app/staticfiles`, `/app/backups` e `/app/config/*.json` | Bind mounts locais (`:ro` para credenciais Google e volumes estáticos no Nginx prod) | Persistência local-first de anexos de pedidos/comentários, documentos contratuais, extratos PDF gerados, logos/assinaturas de branding, estáticos coletados (`collectstatic`), backups e credenciais Google. | 🟢 CONFIRMADO |
| 7 | **Mailpit (Desenvolvimento)** | `axllent/mailpit:latest` (`docker-compose.yml`) ou `tools/mail-server/dev_mail_server.py` | `127.0.0.1:1025` (SMTP) e `127.0.0.1:8025` (Web UI) | Captura e inspeciona todos os e-mails transacionais enviados localmente sem disparo real externo. | 🟢 CONFIRMADO |

---

## 4. Notas Arquiteturais de Comunicação entre Containers

- **Eliminação de CORS em Produção (`nginx.prod.conf`):** Como a SPA, `/api/`, `/media/`, `/static/` e `/admin/` respondem pela mesma origem HTTP via Nginx, as chamadas da SPA para `/api/v1/*` evitam preflight cross-origin em produção (`🟢 CONFIRMADO`).
- **Dual-Database e Trigger Forense (`settings.py` e `docker-compose.prod.yml`):** Embora `settings.py` e `entrypoint.sh` tenham suporte completo a PostgreSQL (e a trilha forense conte com trigger PL/pgSQL `trg_forensic_audit_immutable` específico do PostgreSQL), o `docker-compose.prod.yml` atual monta `./data/db.sqlite3` sem container PostgreSQL declarado (`🟢 CONFIRMADO` / `🔴 LACUNA` operacional).
- **Concorrência de Escrita vs Threads Assíncronas:** O despacho de sincronização para o Google Drive ocorre após `transaction.on_commit` em thread Python separada (`apps/core/storage/sync.py`), evitando segurar locks da transação HTTP principal (`🟢 CONFIRMADO`).
