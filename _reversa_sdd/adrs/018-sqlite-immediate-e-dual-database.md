# ADR 018: Suporte Dual de Banco de Dados (SQLite `IMMEDIATE` em Dev + PostgreSQL em Produção)

## Status
Aceito e Implementado (`2026-09-16`, atualizado em `2026-10-08`) 🟢

## Contexto
Durante o desenvolvimento local e a execução de threads assíncronas de sincronização/auditoria (como o espelhamento em background no Google Drive via `RegistroSincronizacaoDrive`), o SQLite padrão do Django apresentava risco de erro `database is locked` sob concorrência de escrita. Ao mesmo tempo, o ambiente de produção exigia capacidade de escalar para PostgreSQL mantendo o mesmo código ORM sem dependências obrigatórias de SGBD externo no desenvolvimento local.

## Decisão
1. Configurar em `backend/config/settings.py:99-121` seleção condicional por variável de ambiente `POSTGRES_DB`:
   - Quando `POSTGRES_DB` está definida: usa `django.db.backends.postgresql` (`psycopg2-binary`) com aguardo de disponibilidade no `backend/entrypoint.sh`.
   - Caso contrário: usa `django.db.backends.sqlite3` (`db.sqlite3`) com `CONN_MAX_AGE = 0`, `timeout = 30` segundos e `transaction_mode = "IMMEDIATE"` (commit `2a8bc8a`).
2. Preservar compatibilidade de SQL e migrations (incluindo triggers de imutabilidade e lookups UUID) entre ambos os motores.

## Alternativas Consideradas
- **Adotar PostgreSQL obrigatório também em desenvolvimento local (`🟡 INFERIDO`):** Descartado para manter onboarding imediato sem exigir container de banco ativo fora do Docker Compose.
- **Manter SQLite em modo `DEFERRED` padrão (`🟢 CONFIRMADO`):** Descartado pelos erros de concorrência (`database is locked`) sob threads paralelas de upload/espelhamento.

## Consequências
- **Positivas:** Desenvolvimento ágil com zero infraestrutura externa e redução drástica de contenção de lock no SQLite (`IMMEDIATE` + `30s`).
- **Trade-offs / Lacunas (`🔴 LACUNA`):** `docker-compose.prod.yml` ainda monta `./data/db.sqlite3` por padrão sem serviço PostgreSQL declarado no compose de produção, exigindo atenção em cargas concorrentes elevadas.
