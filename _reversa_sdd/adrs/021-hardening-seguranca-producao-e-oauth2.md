# ADR 021: Hardening de Segurança em Produção, Blacklist JWT e Google OAuth2 Defensivo

## Status
Aceito e Implementado (`2026-09-03` a `2026-12-15`) 🟢

## Contexto
A preparação do SHM para exposição em ambiente produtivo revelou riscos críticos caso configurações padrão de desenvolvimento fossem mantidas em produção: `CORS` permissivo, ausência de revogação de refresh tokens, presença de botões de login rápido/demo na tela de login, risco de falha de importação caso `google-auth` não estivesse instalado e aceitação silenciosa de `SECRET_KEY` insegura ou `ALLOWED_HOSTS = ["*"]` com `DEBUG=False`.

## Decisão
1. Restringir CORS (`CORS_ALLOW_ALL_ORIGINS = False`, lista explícita por env `FRONTEND_URL` / `CORS_ALLOWED_ORIGINS`), habilitar `rest_framework_simplejwt.token_blacklist` com rotação de refresh tokens e validar extensões permitidas em uploads (`commit 6f47ae5`).
2. Tornar a importação de `google-auth` defensiva (`GOOGLE_AUTH_AVAILABLE`, commit `4f4a82e`), corrigir integração Google OAuth em produção e remover botões de demonstração da `LoginPage.tsx` (`commit fc9a8bf`).
3. Exigir em `backend/config/settings.py:17-31` (`RuntimeError` na inicialização quando `DEBUG=False`) uma `SECRET_KEY` segura (não vazia, diferente do default e sem prefixo `django-insecure-`) e `ALLOWED_HOSTS` explícito sem `"*"` (`commit e7f6403`).

## Alternativas Consideradas
- **Emitir apenas `logging.warning` quando `DEBUG=False` usasse `SECRET_KEY` padrão (`🟡 INFERIDO`):** Descartado por permitir que ambientes de produção subissem vulneráveis a forjamento de sessões e tokens.
- **Manter botões de acesso rápido demo controlados apenas por flag visual no frontend (`🟢 CONFIRMADO`):** Descartado para evitar exposição de credenciais ou atalhos de teste em builds de produção.

## Consequências
- **Positivas:** Fail-fast garantido no boot de produção contra misconfiguração crítica, proteção contra reutilização de refresh tokens vazados e login social estável em produção.
- **Trade-offs:** Ambientes com `DEBUG=False` não inicializam se `.env` de produção não definir explicitamente `SECRET_KEY` e `ALLOWED_HOSTS`.
