# Arquitetura de Infraestrutura e Deployment — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fontes: `docker-compose.yml`, `docker-compose.prod.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `backend/entrypoint.sh`, `nginx.prod.conf`, `frontend/nginx.conf`, `dev.sh`, `backend/config/settings.py`, `.env.example`, `adrs/020-*.md`, `adrs/021-*.md`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Topologia de Deployment em Produção (`docker-compose.prod.yml`) 🟢 CONFIRMADO

Em produção, o SHM opera em dois containers principais conectados a uma rede interna isolada (`shm_internal`) e à rede externa do proxy de borda (`proxy_network`), com portas publicadas exclusivamente em `127.0.0.1` no host Linux.

```mermaid
flowchart TB
    Internet["Clientes Web / Signatários"] -->|"HTTPS :443"| EdgeProxy["Proxy Reverso Externo do Host<br/>(Terminação TLS na proxy_network)"]

    subgraph HostVPS["Servidor Linux / VPS (docker-compose.prod.yml)"]
        EdgeProxy -->|"proxy_network -> :8003 / :80"| NginxProd["Container shm_prod_frontend<br/>nginx:1.27-alpine<br/>Bind: 127.0.0.1:8003:80<br/>client_max_body_size 50M"]

        NginxProd -->|"shm_internal (:8001)<br/>/api/ e /admin/"| BackendProd["Container shm_prod_backend<br/>python:3.12-slim-bookworm + Gunicorn<br/>3 workers | timeout 120s | 127.0.0.1:8002:8001"]

        NginxProd -->|":ro /static/ (30d) e /media/ (7d)"| HostVols[("Volumes no Host VPS<br/>./data/db.sqlite3<br/>./media | ./staticfiles | ./backups<br/>google_*.json (:ro)")]
        BackendProd -->|"R/W DB, uploads, PDFs, backups"| HostVols
    end

    BackendProd -->|"HTTPS OAuth2 / Calendar / Drive"| GoogleCloud["Google Cloud APIs"]
    BackendProd -->|"SMTP / TLS"| SMTPProd["Servidor SMTP Produção"]
```

---

## 2. Comparativo dos Modos de Execução

| Modo | Arquivo Orquestrador | Serviços / Processos | Banco de Dados | E-mail / SMTP | Confiança |
|---|---|---|---|---|---|
| **Local Nativo (`dev.sh`)** | `dev.sh` (`start`, `stop`, `status`, `logs`, `backup-db`, `reset-db`) | Backend Django `runserver` (`:8001`), Vite dev server (`:5173`), Mail server local (`dev_mail_server.py`) | `backend/db.sqlite3` (SQLite `IMMEDIATE`) | `tools/mail-server/dev_mail_server.py` (`:1025`) | 🟢 CONFIRMADO |
| **Docker Dev** | `docker-compose.yml` (`shm-net`) | `shm-backend` (`127.0.0.1:8001:8001`), `shm-frontend` (`127.0.0.1:5173:80`), `shm-mailpit` (`127.0.0.1:1025` / `:8025`) | `./backend/db.sqlite3` + volume `shm_media` | `axllent/mailpit:latest` | 🟢 CONFIRMADO |
| **Docker Prod** | `docker-compose.prod.yml` (`shm_internal` + `proxy_network`) | `shm_prod_backend` (`127.0.0.1:8002:8001`), `shm_prod_frontend` (`127.0.0.1:8003:80`) | `./data/db.sqlite3` (ou PostgreSQL externo se `POSTGRES_DB` estiver em `.env.prod`) | SMTP externo via `.env.prod` | 🟢 CONFIRMADO |

---

## 3. Pipeline de Build e Boot dos Containers 🟢 CONFIRMADO

### 3.1 Container Backend (`backend/Dockerfile` + `backend/entrypoint.sh`)
- **Imagem base:** `python:3.12-slim-bookworm`.
- **Dependências nativas APT:** `build-essential`, `libcairo2`, `libpango-1.0-0`, `libpangocairo-1.0-0`, `libgdk-pixbuf-2.0-0`, `libffi-dev`, `shared-mime-info`, `fonts-dejavu-core` (requeridas pelo **WeasyPrint**), `libpq-dev` (PostgreSQL), `netcat-openbsd` e `curl`.
- **Dependências Python:** instaladas via `pip install --no-cache-dir -r requirements.txt`.
- **Diretórios garantidos na imagem:** `/app/staticfiles`, `/app/media`, `/app/backups`.
- **Sequência do `entrypoint.sh` no boot:**
  1. Se `POSTGRES_HOST` estiver definido, aguarda disponibilidade TCP via `nc -z $POSTGRES_HOST ${POSTGRES_PORT:-5432}`.
  2. Executa `python manage.py migrate --noinput`.
  3. Executa `python manage.py collectstatic --noinput`.
  4. Inicia o processo principal (`CMD`): `gunicorn config.wsgi:application --bind 0.0.0.0:8001 --workers 3 --timeout 120`.

### 3.2 Container Frontend (`frontend/Dockerfile`)
- **Stage 1 (`builder` — `node:22-alpine`):** copia `package.json`/`package-lock.json*`, executa `npm ci` e compila `npm run build` (`tsc && vite build` → `/app/dist`).
- **Stage 2 (`runtime` — `nginx:1.27-alpine`):** remove `default.conf`, copia `nginx.conf` (em prod sobreposto por `./nginx.prod.conf:ro`), copia `/app/dist` para `/usr/share/nginx/html` e inicia `nginx -g "daemon off;"` na porta `80`.

---

## 4. Regras de Roteamento Nginx (`nginx.prod.conf` vs `frontend/nginx.conf`) 🟢 CONFIRMADO

| Prefixo / Padrão | `nginx.prod.conf` (Produção) | `frontend/nginx.conf` (Dev Container) | Cache / Timeouts |
|---|---|---|---|
| `location ^~ /static/` | Serve direto do volume `/usr/share/nginx/staticfiles/` | Proxy para `http://backend:8001` | Prod: `expires 30d` |
| `location ^~ /media/` | Serve direto do volume `/usr/share/nginx/media/` | Proxy para `http://backend:8001` | Prod: `expires 7d` |
| `location /api/` | `proxy_pass http://shm_prod_backend:8001` | `proxy_pass http://backend:8001` | `proxy_read_timeout 120s`, `proxy_connect_timeout 60s` |
| `location /admin/` | `proxy_pass http://shm_prod_backend:8001` | `proxy_pass http://backend:8001` | `proxy_read_timeout 120s` |
| Assets (`css/js/woff2/svg/img`) | `try_files $uri =404` | `try_files $uri =404` | `expires 1y`, `Cache-Control: public, immutable` |
| `location /` (SPA Fallback) | `try_files $uri $uri/ /index.html` | `try_files $uri $uri/ /index.html` | — |
| Upload máximo & Gzip | `client_max_body_size 50M` + Gzip (`min_length 1024`) | Gzip (`min_length 1024`) | — |

---

## 5. Persistência, Segredos e Variáveis de Ambiente 🟢 CONFIRMADO

- **Volumes montados em produção (`docker-compose.prod.yml`):**
  - `./data/db.sqlite3:/app/db.sqlite3`
  - `./media:/app/media` (compartilhado `:ro` com `shm_prod_frontend`)
  - `./staticfiles:/app/staticfiles` (compartilhado `:ro` com `shm_prod_frontend`)
  - `./backups:/app/backups`
  - `./backend/config/google_credentials.json:/app/config/google_credentials.json:ro` (Service Account Calendar/Drive)
  - `./backend/config/google_oauth_client.json:/app/config/google_oauth_client.json:ro` (OAuth Drive CLI)
- **Variáveis de ambiente principais (`.env.example` / `settings.py` / `docker-compose.prod.yml`):**
  - **Segurança Django (ADR-021):** `DEBUG`, `SECRET_KEY` (boot aborta se `DEBUG=False` e chave for padrão/insegura), `ALLOWED_HOSTS` (boot aborta se `DEBUG=False` e contiver `*`), `CSRF_TRUSTED_ORIGINS`, `CORS_ALLOWED_ORIGINS`, `FRONTEND_URL`, `TAILSCALE_IP`.
  - **Banco de Dados (ADR-018):** `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` (se `POSTGRES_DB` ausente, usa SQLite `IMMEDIATE`).
  - **Google & SMTP:** `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `VITE_GOOGLE_CLIENT_ID`, `EMAIL_BACKEND`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_USE_TLS`, `EMAIL_USE_SSL`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`.

---

## 6. Management Commands Periódicos & Lacunas Operacionais

### 6.1 Comandos Operacionais Existentes (`backend/apps/*/management/commands/`) 🟢 CONFIRMADO

| Comando | App | Finalidade | Periodicidade Esperada |
|---|---|---|---|
| `processar_lembretes_schedule` | `schedule` | Dispara lembretes `24h`, `30m` e `15m` pendentes | A cada 1–5 minutos (`🟡 INFERIDO`) |
| `verificar_expiracao_contratos` | `notificacoes` | Alerta contratos a `30`, `15` e `7` dias do vencimento | Diária (`🟡 INFERIDO`) |
| `enviar_extratos_mensais` | `contratos` | Emite e envia extratos PDF mensais automáticos | Mensal (`🟡 INFERIDO`) |
| `sincronizar_storage_drive` | `core` | Reprocessa fila `shm_registro_sincronizacao_drive` com erro/pendente | Periódica / sob demanda (`🟡 INFERIDO`) |
| `seed_notificacoes_config` | `notificacoes` | Garante os 35 registros padrão de `ConfiguracaoNotificacao` | Pós-deploy / idempotente |
| `autorizar_google_drive` / `gerenciar_storage_drive` | `core` | Autorização OAuth e manutenção do storage Drive | Sob demanda (CLI) |

### 6.2 Requisitos Operacionais e Observações de Infraestrutura (`🟢 CONFIRMADO` / `🟡 INFERIDO`)

1. **Serviço de Agendamento Periódico Dedicado em `docker-compose.prod.yml` (`🟢 CONFIRMADO` / `🟡 INFERIDO`):** No legado, `docker-compose.prod.yml` não possui serviço de cron/worker. Validado pelo usuário (`_reversa_sdd/questions.md#pergunta-18.1`, 2026-12-16) adotar serviço periódico dedicado (`cron`/worker único ou Celery Beat) para executar `processar_lembretes_schedule`, `verificar_expiracao_contratos`, `enviar_extratos_mensais` e `sincronizar_storage_drive`, substituindo a thread daemon de `NotificacoesConfig.ready()`. A definição da engine específica (`cron` dedicado vs Celery Beat) permanece como detalhe de implementação (`🟡 INFERIDO`) em `_reversa_sdd/gaps.md`.
2. **Ausência de Pipeline CI/CD (`🟢 CONFIRMADO`):** Não existem workflows em `.github/workflows/`, `.gitlab-ci.yml` ou `Jenkinsfile` para automatizar testes (`pytest`), lint (`ruff`), build (`tsc && vite build`) e deploy.
3. **Ausência de Healthchecks Docker & Observabilidade Centralizada (`🟢 CONFIRMADO`):** Apesar de existir o endpoint `GET /api/v1/status/`, os arquivos `docker-compose.yml` e `docker-compose.prod.yml` não definem blocos `healthcheck:` nem stack de métricas/logs estruturados.
4. **SQLite em Produção no Compose (`🟢 CONFIRMADO`):** `docker-compose.prod.yml` mapeia `./data/db.sqlite3` com 3 workers Gunicorn; caso haja migração futura para PostgreSQL em produção, recomenda-se adicionar serviço `db` ou apontar `.env.prod` para instância gerenciada para ativar também o trigger nativo `trg_forensic_audit_immutable`.
