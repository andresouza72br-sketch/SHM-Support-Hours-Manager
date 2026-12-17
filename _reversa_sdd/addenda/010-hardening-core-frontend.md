# Adendo de Convergência — 010 Hardening de Plataforma: `core` e `frontend` (`Pergunta 19`)

> Feature: `010-hardening-core-frontend` | Data: `2026-12-16` | Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Implementado o pacote final de hardening homologado na **Pergunta 19** (`7/7` ações, `36/36` testes pytest backend + `4/4` testes unitários frontend + `tsc && vite build` verdes):
- **Backend (`P19.1`):** `CACHES` compartilhado (Redis via `REDIS_URL` com fallback `LocMemCache`), `SPECTACULAR_SETTINGS["VERSION"] = "2.6.0"`, validação hex (`^#[0-9A-Fa-f]{6}$`) em `ConfiguracaoBranding`, remoção de `unittest.mock.MagicMock` + cache de `access_token` OAuth2 + parametrização do e-mail padrão em `GoogleDriveStorageService`, trava de produção em `seed_demo_data`, política `USE_X_FORWARDED_FOR`/`TRUSTED_PROXY_COUNT` em `get_client_ip` e `debug_error` restrito a `DEBUG=True` em `custom_exception_handler`.
- **Frontend (`P19.2`):** guard `EmpresaRoute` protegendo `/admin/dashboard`, `/admin/pedidos/:id/analise`, `/admin/ciclos/:id/execucao` e demais rotas `/admin/*`, evento `shm:auth-expired` limpando `AuthContext` ao falhar refresh JWT (`EC-FRONT-04`), unificação de `14 EXTENSOES_PROIBIDAS` (`app`, `pif` incluídos e `svg` removido da whitelist) em `frontend/src/utils/fileValidation.ts` e correção de `ThemeContext.tsx` para preservar a escuta a `prefers-color-scheme`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/core/tasks.md` | `#hardening-core` | `regra-alterada` | `CACHES`, versão `2.6.0`, validação hex em `ConfiguracaoBranding`, `GoogleDriveStorageService` sem `MagicMock` com cache OAuth2, trava em `seed_demo_data`, `get_client_ip` e `custom_exception_handler`. |
| `_reversa_sdd/frontend/tasks.md` | `#hardening-frontend` | `regra-alterada` | `EmpresaRoute` em `/admin/*`, `fileValidation.ts` unificado (14 extensões proibidas), `ThemeContext` reativo a `prefers-color-scheme` e testes unitários em `npm test`. |
| `_reversa_sdd/frontend/edge-cases.md` | `#ec-front-04` | `regra-alterada` | Falha no refresh JWT emite `shm:auth-expired`, limpa `AuthContext` e redireciona para `/login`, eliminando sessão zumbi. |

## Regras sob vigilância

- `W001`, `W002`, `W003`, `W004` — ver `_reversa_forward/010-hardening-core-frontend/regression-watch.md`.

## Fontes

- `_reversa_forward/010-hardening-core-frontend/requirements.md`
- `_reversa_forward/010-hardening-core-frontend/legacy-impact.md`
- `_reversa_forward/010-hardening-core-frontend/regression-watch.md`
- `_reversa_forward/010-hardening-core-frontend/actions.md`
