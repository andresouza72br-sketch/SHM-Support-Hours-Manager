# Dependências do Projeto — SHM (Support Hours Manager)

> **Gerado pelo agente Scout (Fase 1: Reconhecimento)**  
> **Data:** `2026-12-15`  
> **Fontes:** `backend/requirements.txt`, `backend/pyproject.toml`, `frontend/package.json`, `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`.

---

## 1. Gerenciadores de Pacotes e Runtimes

| Camada | Runtime | Gerenciador / Lockfiles |
|---|---|---|
| Backend | Python `3.12` (`python:3.12-slim-bookworm`) | `pip` (`backend/requirements.txt`), `uv` (`uv.lock`, `backend/uv.lock`) |
| Frontend | Node.js `22` (`node:22-alpine`) | `npm` (`package-lock.json`), `bun` (`bun.lock`, opcional no `dev.sh`) |
| Build / Serving Frontend | Vite `6.1.0` + Nginx `1.27-alpine` | Multi-stage Docker build |

---

## 2. Backend — Python (`backend/requirements.txt`)

### Core Web, API e Autenticação
| Pacote | Restrição de Versão | Papel no Sistema |
|---|---|---|
| `Django` | `>=5.0,<6.0` | Framework web, ORM, Admin, sessões e templates |
| `djangorestframework` | `>=3.15.0` | Construção da API REST (`/api/v1/*`) |
| `djangorestframework-simplejwt` | `>=5.3.1` | Autenticação JWT com rotação e blacklist de refresh tokens |
| `django-cors-headers` | `>=4.3.1` | Controle de CORS entre SPA e API |
| `django-filter` | `>=24.2` | Filtros declarativos em endpoints DRF |
| `drf-spectacular` | `>=0.28.0` | Geração de schema OpenAPI e Swagger UI (`/api/docs/`) |
| `gunicorn` | `>=23.0.0` | Servidor WSGI de produção (3 workers, porta 8001) |
| `python-dotenv` | `>=1.0.1` | Carregamento de variáveis de ambiente `.env` |

### Persistência, Documentos e Integrações
| Pacote | Restrição de Versão | Papel no Sistema |
|---|---|---|
| `psycopg2-binary` | `>=2.9.9` | Driver PostgreSQL (quando `POSTGRES_DB` está ativo) |
| `google-auth` | `>=2.0.0` | Validação Google OAuth2 e autenticação Service Account (Calendar/Drive) |
| `requests` | `>=2.31.0` | Chamadas HTTP às APIs Google Calendar v3 e Google Drive v3 |
| `weasyprint` | `>=61.0.0` | Renderização HTML → PDF do Extrato Oficial de Contrato |
| `reportlab` | `>=4.0.0` | Geração auxiliar/fallback de PDF |
| `Pillow` | `>=10.2.0` | Validação e processamento de imagens (branding/anexos) |
| `validate-docbr` | `>=2.0.0` | Validação algorítmica de CPF e CNPJ no cadastro de clientes |

### Testes e Qualidade (`backend/requirements.txt` & `backend/pyproject.toml`)
| Pacote / Ferramenta | Restrição / Config | Papel |
|---|---|---|
| `pytest` | `>=8.1.0` | Runner de testes do backend |
| `pytest-django` | `>=4.8.0` | Integração Pytest com banco e settings do Django |
| `factory-boy` | `>=3.3.0` | Factories de modelos para testes |
| `ruff` | `[tool.ruff]` (`py312`, `line-length = 100`) | Linter/formatador Python configurado em `pyproject.toml` |

### Dependências Nativas do Container Backend (`backend/Dockerfile`)
- Sistema operacional base: `python:3.12-slim-bookworm`
- Pacotes APT instalados: `build-essential`, `libcairo2`, `libpango-1.0-0`, `libpangocairo-1.0-0`, `libgdk-pixbuf-2.0-0`, `libffi-dev`, `shared-mime-info`, `fonts-dejavu-core` (suporte ao WeasyPrint), `libpq-dev` (PostgreSQL), `netcat-openbsd` (wait-for-db no `entrypoint.sh`), `curl`.

---

## 3. Frontend — Node / TypeScript (`frontend/package.json`)

Versão declarada do pacote: `shm-frontend@2.6.0` (`"type": "module"`).

### Dependências de Produção (`dependencies`)
| Pacote | Versão | Papel no Sistema |
|---|---|---|
| `react` | `^19.0.0` | Biblioteca UI principal |
| `react-dom` | `^19.0.0` | Renderização DOM |
| `react-router-dom` | `^7.2.0` | Roteamento SPA público e protegido |
| `@tanstack/react-query` | `^5.66.0` | Cache, queries, mutações e invalidação reativa |
| `axios` | `^1.7.9` | Cliente HTTP com interceptors JWT |
| `lucide-react` | `^0.475.0` | Biblioteca de ícones |
| `@breezystack/lamejs` | `^1.2.7` | Codificação client-side de áudio para MP3 (`GravadorAudio`) |
| `clsx` | `^2.1.1` | Composição condicional de classes CSS |
| `tailwind-merge` | `^3.0.1` | Resolução segura de conflitos de classes Tailwind |

### Dependências de Desenvolvimento (`devDependencies`)
| Pacote | Versão | Papel |
|---|---|---|
| `typescript` | `^5.7.3` | Verificação estática de tipos (`strict: true`) |
| `vite` | `^6.1.0` | Bundler e dev server com proxy `/api` e `/media` |
| `@vitejs/plugin-react` | `^4.3.4` | Suporte React Fast Refresh / JSX no Vite |
| `tailwindcss` | `^3.4.17` | Framework CSS utilitário |
| `postcss` | `^8.5.2` | Pipeline de processamento CSS |
| `autoprefixer` | `^10.4.20` | Prefixos CSS cross-browser |
| `@types/node` | `^22.13.4` | Tipos Node.js para configuração Vite/scripts |
| `@types/react` | `^19.0.10` | Definições de tipos do React 19 |
| `@types/react-dom` | `^19.0.4` | Definições de tipos do React DOM 19 |

### Scripts NPM (`frontend/package.json`)
| Script | Comando | Finalidade |
|---|---|---|
| `dev` | `vite` | Sobe o dev server na porta `5173` |
| `build` | `tsc && vite build` | Type-check estrito seguido de bundle em `dist/` |
| `preview` | `vite preview` | Pré-visualização do bundle de produção |

---

## 4. Serviços Auxiliares & Imagens Docker

| Serviço / Imagem | Arquivo | Papel |
|---|---|---|
| `python:3.12-slim-bookworm` | `backend/Dockerfile` | Runtime do backend Django + Gunicorn |
| `node:22-alpine` | `frontend/Dockerfile` | Stage de build da SPA React |
| `nginx:1.27-alpine` | `frontend/Dockerfile` | Stage de runtime servindo estáticos e proxy reverso |
| `axllent/mailpit:latest` | `docker-compose.yml` | Caixa postal SMTP local para testes em desenvolvimento (`1025` / `8025`) |
