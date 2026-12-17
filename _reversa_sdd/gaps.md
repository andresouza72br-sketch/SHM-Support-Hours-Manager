# Lacunas Remanescentes — SHM - Support Hours Manager

> Consolidado em **2026-12-16** após conclusão das features `001` a `011` (`_reversa_forward/001..011`)  
> Base: 19/19 respostas de [`questions.md`](file:///home/andre/orca/workspaces/shm/correcoes-reestracao/_reversa_sdd/questions.md) + fechamento integral de `GAP-C01`, `GAP-M01`–`M07` e `GAP-X01`–`X02`

---

## Resumo

| Severidade | Quantidade em Aberto |
|------------|---------------------:|
| 🔴 Crítico | 0 |
| 🟡 Moderado | 0 |
| ⚪ Cosmético | 0 |
| **Total** | **0** |

> Todas as lacunas críticas, moderadas e cosméticas identificadas na extração de 2026-12-15/16 foram resolvidas, implementadas, testadas e convergidas.

---

## Histórico de Lacunas Resolvidas (2026-12-16)

| ID | Severidade | Resolução / Feature | Status |
|----|------------|---------------------|--------|
| **GAP-C01** | 🔴 Crítico | Regra canônica da trava de `+30%` em `solicitar_aceite` e `aceitar_ciclo` com `justificativa_excedente` + auditoria forense N1 (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M01** | 🟡 Moderado | Fluxo formal `POST /api/v1/ciclos/{id}/cancelar/` + recálculo determinístico de `Pedido.status` no `DELETE` (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M02** | 🟡 Moderado | `POST /api/v1/pedidos/{id}/sincronizar_storage/` síncrono com isolamento multi-tenant (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M03** | 🟡 Moderado | Endpoints manuais `iniciar`, `concluir` e `rsvp` em `schedule` (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M04** | 🟡 Moderado | Container scheduler dedicado em `docker-compose.prod.yml` + remoção de thread daemon em `NotificacoesConfig.ready()` (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M05** | 🟡 Moderado | Recuperação de registros presos em `SINCRONIZANDO` (`001`) + unificação `calcular_hash_sha256` e backfill completo (`009`). | 🟢 Resolvido |
| **GAP-M06** | 🟡 Moderado | Validação de query params em `GET /api/v1/schedule/agendamentos/` retornando HTTP `400` (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-M07** | 🟡 Moderado | Pipeline CI/CD em `.github/workflows/ci.yml` (`001-resolucao-gaps-c01-m01-m07`). | 🟢 Resolvido |
| **GAP-X01** | ⚪ Cosmético | `MagicLinkRateThrottle` (`AnonRateThrottle`, padrão `30/min` por IP) aplicado aos 7 endpoints públicos de Magic Link (`011-cosmeticos-rate-limit-lazy-spa`). | 🟢 Resolvido |
| **GAP-X02** | ⚪ Cosmético | `React.lazy()` + `Suspense` nas 20 rotas secundárias, `manualChunks` no Vite (bundle inicial `1.441 kB` → `336 kB`, zero warnings) e modularização de `CicloCarousel.tsx` (`011-cosmeticos-rate-limit-lazy-spa`). | 🟢 Resolvido |
| **P1–P10** | 🔴 Segurança | Isolamento multi-tenant, RBAC, unicidade CNPJ/CPF, curtida única e hardening (`002-seguranca-multitenant-rbac`). | 🟢 Resolvido |
| **P11 / DT-05** | 🟡 Defeitos | Imports faltantes, guardas de máquina de estados, 35+ eventos sem paginação, Rules of Hooks, verificador RFC 8785, Nginx e `queryFn` (`003-correcao-defeitos-p11-dt05`). | 🟢 Resolvido |
| **P13–P19** | 🟡 Evolução | Extrato PDF + `codigo_verificacao` (`004`), tokens/forense N1/terminais (`005`), estorno/imutabilidade/atomicidade de saldo (`006`), governança de notificações/XSS/CC-only (`007`), hardening schedule (`008`), backfill/SVG/magic bytes (`009`) e hardening core/frontend (`010`). | 🟢 Resolvido |
