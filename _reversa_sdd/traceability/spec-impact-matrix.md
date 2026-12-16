# Matriz de Impacto de Especificações (Spec Impact Matrix) — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fontes: `.reversa/context/modules.json`, `_reversa_sdd/domain.md`, `_reversa_sdd/state-machines.md`, `_reversa_sdd/data-dictionary.md`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Matriz Direcional de Impacto Entre Componentes (12 Módulos + Infra) 🟢 CONFIRMADO

| Componente Impactante | Componente Impactado | Tipo de Relação | Efeito / Invariante / Gatilho | Risco de Regressão | Confiança |
|---|---|---|---|---|---|
| `accounts` (JWT, OAuth2, Magic Login, `UserRole`) | Todos os apps backend + `frontend` (`AuthContext`, `api/client.ts`) | Autenticação & RBAC | Alterações em `User`, claims JWT (`60m`/`7d` + blacklist) ou `UserRole` quebram guards DRF e controle de UI/rotas protegidas. | **Crítico** | 🟢 CONFIRMADO |
| `clientes` (Cadastro PF/PJ, Aceite `7d`, Exclusão) | `contratos`, `pedidos`, `schedule`, `accounts` | Integridade Referencial & Tenant | `shm_contrato.cliente_id` e `shm_pedido.cliente_id` usam `ON DELETE PROTECT`; exclusão só é permitida sem contratos e exige justificativa >= 10 chars gravada em `shm_cliente_audit_log`. | **Alto** | 🟢 CONFIRMADO |
| `clientes` (Troca `email_google_drive`) | `core` (`GoogleDriveStorageService`), `notificacoes` | Governança Cloud / ACL | Alterar `email_google_drive` rotaciona permissão `role: reader` na pasta raiz do Drive, grava `ClienteAuditLog` e notifica admins in-app. | **Médio** | 🟢 CONFIRMADO |
| `contratos` (Ciclo de vida, Aditivos, Carência) | `saldo`, `pedidos`, `notificacoes` | Regra Comercial & Saldo | Status do contrato (`ativo`, `expirado`, `concluido`, `cancelado`) governa abertura de pedidos, migração de saldo em carência e bloqueio de edição após encerramento. | **Crítico** | 🟢 CONFIRMADO |
| `contratos` (Trilha Forense RFC 8785 & Selo Diário) | PostgreSQL / `core` (`canonical_json.py`), `frontend` (`LogHashChainingPage`, `verificador_script.ts`) | Cadeia Criptográfica | Alterar serialização canônica (`canonical_json_dumps`), campos do payload ou formato de `selo_digest` invalida a cadeia `previous_hash → current_hash` e o verificador Python 3 offline. | **Crítico** | 🟢 CONFIRMADO |
| `contratos` (Extrato Oficial PDF Dual-Engine) | `core` (Branding + Storage Híbrido), `contratos` (Auditoria), `notificacoes` | Emissão Documental & Hash | `ExtratoPdfService` consome `ConfiguracaoBranding`, estampa SHA-256 no rodapé, grava `ExtratoOficialGerado` + `ContratoAuditLog`, salva em `MEDIA_ROOT` e espelha no Google Drive. | **Alto** | 🟢 CONFIRMADO |
| `contratos` (Opt-in E-mail `15d`) | `notificacoes` | Resolução de Destinatários | Apenas destinatários com status `confirmado` (ou fallback elegível conforme `NotificacaoConfigService`) recebem extratos e notificações contratuais por e-mail. | **Médio** | 🟢 CONFIRMADO |
| `pedidos` (OS `OSYYYYMMNNNN`, Anexos máx. 10) | `ciclos`, `core` (Storage/Drive), `notificacoes` (Timeline), `frontend` (Kanban) | Agrupamento & Evidências | Signals `post_save`/`post_delete` em `AnexoPedido` calculam SHA-256 e enfileiram/expurgam espelhamento no Google Drive (`RegistroSincronizacaoDrive`). | **Alto** | 🟢 CONFIRMADO |
| `ciclos` (Orçamento, Aprovação, Execução, Aceite) | `saldo` (`consumir`), `pedidos` (`sincronizar_status_pedido`), `contratos` (Forense N1), `notificacoes` | Liquidação & Máquina de Estados | Aceite formal valida tolerância `+30%`, debita `horas_realizadas` no ledger (`SaldoService.consumir`), recalcula status do `Pedido` pai, grava trilha forense e gera Magic Link de avaliação (`AvaliacaoCiclo`). | **Crítico** | 🟢 CONFIRMADO |
| `tarefas` (CRUD de apontamentos) | `ciclos` (`recalcular_horas_ciclo`), `comunicacao`, `schedule` | Agregação Atômica | Criar, editar ou excluir `Tarefa` recalcula imediatamente `ciclo.horas_realizadas` somando apenas tarefas com `status == "realizada"`. | **Alto** | 🟢 CONFIRMADO |
| `saldo` (Consumo, Transferência, Reabastecimento, Migração, Compensação) | `contratos` (Lock ordenado + Saldo), `notificacoes` (Alertas 80% / 0h) | Consistência Contábil ACID | Locks pessimistas ordenados (`_obter_par_contratos_com_lock_ordenado`) evitam deadlocks; grava `HistoricoSaldo` imutável, dispara alertas em 80% e esgotamento e grava evento forense N1. | **Crítico** | 🟢 CONFIRMADO |
| `comunicacao` (Comentários em árvore, Anexos, Conversão) | `tarefas`, `ciclos`, `core` (Storage/Drive), `notificacoes`, `frontend` (`GravadorAudio`) | Colaboração & Conversão | Comentários podem gerar `Tarefa` (`converter_em_tarefa`); anexos (incl. MP3 do navegador) disparam cálculo SHA-256 e sync assíncrona no Drive; reações são idempotentes. | **Médio** | 🟢 CONFIRMADO |
| `notificacoes` (35 Eventos, Supressão do Autor, Expiração) | `accounts`, `clientes`, `contratos`, `pedidos`, `ciclos`, `schedule`, SMTP, `frontend` | Orquestração Transversal | Mudanças em `ConfiguracaoNotificacao` afetam todos os disparos in-app e SMTP; invariante RN-08 suprime auto-alerta no sininho e RN-09 aplica `nao_enviar_autor` em e-mails. | **Alto** | 🟢 CONFIRMADO |
| `schedule` (Reuniões, Google Meet, Lembretes `24h`/`30m`/`15m`) | `clientes`, `pedidos`, `ciclos`, `tarefas`, `notificacoes`, Google Calendar API | Integração Externa & Lembretes | Criação/edição/cancelamento sincroniza evento/Meet no Google Calendar (ou fallback `mock_evt_*`), recalcula `LembreteAgendamento` e grava `TimelineEvent`. | **Médio** | 🟢 CONFIRMADO |
| `core` (`permissions.py`, `canonical_json.py`, `storage/*`, `ConfiguracaoBranding`) | Todos os 11 apps backend + `frontend` | Infraestrutura Transversal | Mudanças em `permissions.py` impactam toda a superfície RBAC; alterações em `ConfiguracaoBranding` (cache `3600s`) afetam PDFs, e-mails e cabeçalho da SPA. | **Crítico** | 🟢 CONFIRMADO |
| `frontend` (SPA, `api/client.ts`, `NovoPedidoModal`, `LogHashChainingPage`) | Todos os endpoints `/api/v1/*` | Contrato HTTP & UX | Mudanças de DTOs nos serializers exigem atualização em `frontend/src/types/index.ts`; bug de `QueryFunctionContext` em queries de contratos afeta parâmetros de listagem. | **Alto** | 🟢 CONFIRMADO |

---

## 2. Matriz Quadrada de Dependências Diretas (12 × 12) 🟢 CONFIRMADO

Legenda: `→` módulo da linha depende diretamente (import / FK / serviço / API) do módulo da coluna | `—` sem dependência direta mapeada.

| Origem \ Alvo | `acc` | `cli` | `con` | `ped` | `cic` | `tar` | `sal` | `com` | `not` | `sch` | `cor` | `frt` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `accounts` | — | → | — | — | — | — | — | — | → | — | → | — |
| `clientes` | → | — | → | — | — | — | — | — | → | — | → | — |
| `contratos` | → | → | — | → | → | — | → | — | → | — | → | — |
| `pedidos` | → | → | → | — | → | — | — | — | → | — | → | — |
| `ciclos` | → | — | → | → | — | → | → | — | → | — | → | — |
| `tarefas` | → | — | — | — | → | — | — | — | — | — | → | — |
| `saldo` | → | — | → | → | → | — | — | — | → | — | → | — |
| `comunicacao` | → | — | — | — | → | → | — | — | → | — | → | — |
| `notificacoes` | → | — | → | → | → | — | — | — | — | → | → | — |
| `schedule` | → | → | → | → | → | → | — | — | → | — | → | — |
| `core` | → | → | → | → | → | — | → | → | → | — | — | — |
| `frontend` | → | → | → | → | → | → | → | → | → | → | → | — |

---

## 3. Classificação por Raio de Explosão (Blast Radius)

| Nível de Blast Radius | Módulos | Justificativa Arquitetural |
|---|---|---|
| **Crítico (Núcleo Sistêmico)** | `core`, `contratos`, `accounts` | `core` provê permissões globais, JSON canônico, branding e storage híbrido; `contratos` concentra ledger/aditivos/trilha forense/extratos; `accounts` governa autenticação e RBAC de todo o sistema. |
| **Alto (Fluxo Central de Valor)** | `ciclos`, `saldo`, `notificacoes`, `pedidos`, `clientes`, `frontend` | Sustentam o ciclo operacional completo (OS → Orçamento → Execução → Aceite → Débito → Alerta) e a interface unificada do usuário. |
| **Moderado (Especializados)** | `schedule`, `comunicacao`, `tarefas` | Acoplamento mais localizado (apontamento de horas, threads de comentários e reuniões Google Meet), porém com efeitos diretos sobre `ciclos` e `notificacoes`. |
