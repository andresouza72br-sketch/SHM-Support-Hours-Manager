# ADR 020: Migração do Ambiente para Linux/Bash, Docker Compose e Nginx Proxy Reverso Unificado

## Status
Aceito e Implementado (`2026-10-08` a `2026-11-18`) 🟢

## Contexto
O projeto utilizava scripts PowerShell/Windows (`dev.ps1`, `dev.bat`, `reset_db.ps1`, scripts locais de sync) para orquestração de desenvolvimento e ainda não possuía empacotamento padronizado para servidor Linux de produção com Nginx como gateway reverso único.

## Decisão
1. Migrar toda a automação local para Linux/Bash nativo (`dev.sh`, `tools/database/reset_db.sh`), removendo scripts PowerShell obsoletos e padronizando finais de linha via `.gitattributes` (commit `aa7a70c`) e compatibilidade cross-platform nos hooks Git (`1816af9`).
2. Containerizar backend (`backend/Dockerfile` com `python:3.12-slim-bookworm`, dependências nativas do WeasyPrint e Gunicorn + `backend/entrypoint.sh`) e frontend (`frontend/Dockerfile` multi-stage Node 22 → Nginx 1.27 Alpine).
3. Configurar `docker-compose.yml` (dev: backend, frontend, Mailpit) e `docker-compose.prod.yml` + `nginx.prod.conf` (commit `12c6fa2`), roteando `/api/`, `/admin/`, `/static/` e `/media/` pelo Nginx para o container Gunicorn com suporte a uploads de até 50 MB.

## Alternativas Consideradas
- **Manter execução dual com scripts PowerShell e deploy manual direto no host via systemd (`🟡 INFERIDO`):** Descartado por divergência entre ambiente de dev Windows e servidor Linux de produção (especialmente bibliotecas GTK/Pango do WeasyPrint).
- **Expor o servidor Gunicorn diretamente na borda sem Nginx (`🟡 INFERIDO`):** Descartado por pior eficiência ao servir assets estáticos da SPA, arquivos `/media/` e falta de terminação/roteamento unificado na mesma origem.

## Consequências
- **Positivas:** Paridade entre desenvolvimento e produção, build reproduzível de WeasyPrint em container e eliminação de problemas de CORS na mesma origem em produção.
- **Trade-offs:** Requer manutenção sincronizada de `frontend/nginx.conf`, `nginx.prod.conf` e `vite.config.ts` para rotas de API/mídia.
