# Adendo de Convergência — 011 Melhorias Cosméticas (`GAP-X01` e `GAP-X02`)

> Feature: `011-cosmeticos-rate-limit-lazy-spa` | Data: `2026-12-16` | Cenário: `legado`

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Resolvidas as 2 últimas lacunas cosméticas de `_reversa_sdd/gaps.md`: `GAP-X01` (rate limit por IP via `MagicLinkRateThrottle` nos 7 endpoints públicos de Magic Link) e `GAP-X02` (`React.lazy()` + `Suspense` em 20 rotas secundárias, `manualChunks` no Vite reduzindo o bundle inicial de 1.441 kB para < 500 kB e modularização de `CicloCarousel.tsx` → `carousel/CommentSection.tsx`).

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/gaps.md` | `#cosmetico` | `regra-nova` | `GAP-X01` e `GAP-X02` resolvidos (0 lacunas abertas). |
| `_reversa_sdd/frontend/requirements.md` | `#performance` | `regra-alterada` | Rotas secundárias carregadas sob demanda via `React.lazy()` + `Suspense` e chunks de vendor isolados. |

## Regras sob vigilância

- `W001`, `W002` — ver `_reversa_forward/011-cosmeticos-rate-limit-lazy-spa/regression-watch.md`.
