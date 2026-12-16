# Adendo de Convergência SDD — Feature 010: Separação de Configurar Calendar, Log Hash Chaining e Menu do Usuário

> **Identificador:** `010-separacao-calendar-log-hash-chaining`  
> **Data:** `2026-12-15`  
> **Cenário:** `legado`  

## Vigência

Vigente desde 2026-12-15.
Superado pela re-extração de 2026-12-16.

## Resumo da entrega

Esta entrega segregou funcional e visualmente a infraestrutura de sincronização com o Google Calendar e a estação pericial de integridade criptográfica da Auditoria Forense (Hash Chaining / Daily Seal), anteriormente agrupadas em `/admin/configuracoes/sistema`. A tela de Google Calendar (`ConfiguracoesSistemaPage.tsx`) passou a atender em `/admin/configuracoes/calendar` exclusivamente para diagnóstico da Service Account, parametrização do ID da Agenda Corporativa, teste de conexão e manual; a auditoria forense ganhou uma página dedicada de alta densidade informativa (`LogHashChainingPage.tsx`) em `/admin/auditoria/hash-chaining` com 4 KPIs de integridade, gatilho sob demanda de fechamento diário, filtros por partição, busca com debounce e cópia em 1 clique de digests SHA-256; e o menu do usuário no `Header.tsx` foi padronizado para administradores com as 3 opções na ordem `1. Configurar Notificação`, `2. Configurar Calendar` e `3. Log Hash Chaining`.

Total de **8 ações concluídas** (`T001` a `T008`, 100% de conclusão em `actions.md` e `progress.jsonl`), com compilação TypeScript validada via `npm run build`.

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|:---:|---|
| `_reversa_sdd/architecture.md` | `#1-visao-arquitetural` (`frontend/pages`) | `componente-novo` | Criação da página dedicada `LogHashChainingPage.tsx` com 4 KPIs de integridade, gatilho manual de auditoria diária, filtros por partição, busca com debounce e cópia de digests SHA-256; ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#1-visao-arquitetural` (`frontend/pages`) | `regra-alterada` | `ConfiguracoesSistemaPage.tsx` deixou de exibir controles de auditoria forense e passou a concentrar apenas a governança de Service Account e Google Calendar; ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#1-visao-arquitetural` (`frontend/routes`) | `regra-alterada` | `App.tsx` passou a registrar as rotas protegidas `/admin/auditoria/hash-chaining` (com alias `/admin/log-hash-chaining`) e `/admin/configuracoes/calendar` (mantendo compatibilidade em `/admin/configuracoes/sistema`); ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#1-visao-arquitetural` (`frontend/components`) | `regra-alterada` | `Header.tsx` passou a ordenar o dropdown administrativo em: 1. Configurar Notificação, 2. Configurar Calendar e 3. Log Hash Chaining; ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-14-desacoplamento-da-estacao-pericial-e-governanca-de-notificacoes` | `regra-alterada` | **RN-04 (Menu do Usuário no Header):** o dropdown administrativo passou a exigir exatamente a ordenação Configurar Notificação, Configurar Calendar e Log Hash Chaining; ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-14-desacoplamento-da-estacao-pericial-e-governanca-de-notificacoes` | `regra-alterada` | **Segregação de Rotas Administrativas:** Google Calendar e Auditoria Forense não coexistem mais na mesma tela e operam em rotas administrativas dedicadas com compatibilidade reversa em `/admin/configuracoes/sistema`; ver `legacy-impact.md` da feature. |

## Regras sob vigilância

- `W001` — ver `_reversa_forward/010-separacao-calendar-log-hash-chaining/regression-watch.md`
- `W002` — ver `_reversa_forward/010-separacao-calendar-log-hash-chaining/regression-watch.md`
- `W003` — ver `_reversa_forward/010-separacao-calendar-log-hash-chaining/regression-watch.md`
- `W004` — ver `_reversa_forward/010-separacao-calendar-log-hash-chaining/regression-watch.md`

## Fontes

- `_reversa_forward/010-separacao-calendar-log-hash-chaining/legacy-impact.md`
- `_reversa_forward/010-separacao-calendar-log-hash-chaining/regression-watch.md`
- `_reversa_forward/010-separacao-calendar-log-hash-chaining/requirements.md`
- `_reversa_forward/010-separacao-calendar-log-hash-chaining/actions.md`
- `_reversa_forward/010-separacao-calendar-log-hash-chaining/progress.jsonl`
