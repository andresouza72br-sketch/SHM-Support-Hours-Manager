# Máquinas de Estado do Sistema — SHM 2.6

> Gerado pelo **Reversa Detective** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Ciclo Técnico (`StatusCiclo` — `shm_ciclo`)

- **Model:** `backend/apps/ciclos/models.py` (`StatusCiclo`)
- **Serviço:** `backend/apps/ciclos/services.py` (`CicloService`, `CicloMagicLinkService`)
- **Confiança geral:** 🟢 CONFIRMADO

### Estados
| Valor | Rótulo | Papel no Fluxo |
|---|---|---|
| `orcado` | Orçado | Estado inicial após criação técnica ou rejeição de orçamento |
| `aguardando_aprovacao` | Aguardando Aprovação | Orçamento apresentado; Magic Link de 7 dias gerado |
| `aprovado` | Aprovado | Orçamento aprovado pelo `CLIENTE_GERENTE` (não debita saldo) |
| `em_execucao` | Em Execução | Execução técnica em curso (apontamento de tarefas) |
| `aguardando_aceite` | Aguardando Aceite | Entrega submetida para aceite formal; Magic Link de 7 dias gerado |
| `aceito` | Aceito | Estado final positivo; debita `horas_realizadas` no ledger e gera link de avaliação |
| `cancelado` | Cancelado | Estado final de encerramento sem execução/faturamento |

### Transições e Gatilhos
| Origem | Destino | Gatilho / Método | Confiança |
|---|---|---|---|
| `[*]` | `orcado` | `CicloService.criar_ciclo` / `CicloViewSet.perform_create` | 🟢 CONFIRMADO |
| `orcado` | `aguardando_aprovacao` | `CicloService.apresentar_orcamento` (`horas_estimadas > 0`) | 🟢 CONFIRMADO |
| `aguardando_aprovacao` | `orcado` | `CicloService.rejeitar_orcamento` (exige `justificativa` via App) | 🟢 CONFIRMADO |
| `aguardando_aprovacao` | `aprovado` | `CicloService.aprovar_orcamento` (via App ou Magic Link) | 🟢 CONFIRMADO |
| `aprovado` | `em_execucao` | `CicloService.iniciar_execucao` | 🟢 CONFIRMADO |
| `em_execucao` | `aguardando_aceite` | `CicloService.solicitar_aceite` | 🟢 CONFIRMADO |
| `aguardando_aceite` | `em_execucao` | `CicloService.recusar_aceite` (exige `justificativa` via App) | 🟢 CONFIRMADO |
| `aguardando_aceite` | `aceito` | `CicloService.aceitar_ciclo` (valida tolerância +30% e debita saldo) | 🟢 CONFIRMADO |
| `orcado` / `aguardando_aprovacao` / `aprovado` / `em_execucao` | `cancelado` | Atualização administrativa ou cancelamento via API/Admin | 🟡 INFERIDO |

```mermaid
stateDiagram-v2
    [*] --> orcado: Criacao tecnica do ciclo
    orcado --> aguardando_aprovacao: Apresentar orcamento
    aguardando_aprovacao --> orcado: Orcamento rejeitado (App)
    aguardando_aprovacao --> aprovado: Orcamento aprovado (App ou Magic Link)
    aprovado --> em_execucao: Iniciar execucao
    em_execucao --> aguardando_aceite: Solicitar aceite
    aguardando_aceite --> em_execucao: Aceite recusado (App)
    aguardando_aceite --> aceito: Aceite formalizado e debito no ledger
    orcado --> cancelado: Cancelamento
    aguardando_aprovacao --> cancelado: Cancelamento
    aprovado --> cancelado: Cancelamento
    em_execucao --> cancelado: Cancelamento
    aceito --> [*]
    cancelado --> [*]
```

---

## 2. Contrato (`StatusContrato` — `shm_contrato`)

- **Model:** `backend/apps/contratos/models.py` (`StatusContrato`)
- **Serviço / Views:** `backend/apps/contratos/services.py`, `backend/apps/contratos/views.py`
- **Confiança geral:** 🟢 CONFIRMADO

### Estados
| Valor | Rótulo | Papel no Fluxo |
|---|---|---|
| `pendente_aceite` | Pendente de Aceite | Estado padrão na criação do contrato |
| `ativo` | Ativo | Contrato aceito/vigente, apto a receber pedidos e movimentar saldo |
| `suspenso` | Suspenso | Contrato pausado administrativamente |
| `concluido` | Concluído | Encerramento formal (bloqueia edição cadastral posterior) |
| `expirado` | Expirado | Contrato com vigência encerrada (sujeito a carência e migração se `saldo > 0`) |
| `cancelado` | Cancelado | Rescisão com justificativa >= 5 chars (bloqueia edição cadastral posterior) |

### Transições e Gatilhos
| Origem | Destino | Gatilho / Método | Confiança |
|---|---|---|---|
| `[*]` | `pendente_aceite` | `ContratoService.criar_contrato` (default) ou status informado válido | 🟢 CONFIRMADO |
| `pendente_aceite` | `ativo` | `ContratoService.formalizar_aceite` (Magic Link 30 dias) ou ativação admin | 🟢 CONFIRMADO |
| `ativo` | `suspenso` | Atualização cadastral `PATCH /api/v1/contratos/{id}/` (`EMPRESA_ADMIN`) | 🟢 CONFIRMADO |
| `suspenso` | `ativo` | Atualização cadastral `PATCH /api/v1/contratos/{id}/` (`EMPRESA_ADMIN`) | 🟢 CONFIRMADO |
| `ativo` | `concluido` | `ContratoViewSet.concluir` (`POST .../concluir/`) | 🟢 CONFIRMADO |
| `ativo` | `expirado` | Atualização cadastral (`PATCH`) ou encerramento de vigência | 🟡 INFERIDO |
| `expirado` | `ativo` | Renovação/reativação cadastral via `PATCH` (`EMPRESA_ADMIN`) | 🟡 INFERIDO |
| `pendente_aceite` / `ativo` / `suspenso` | `cancelado` | `ContratoViewSet.cancelar` (`POST .../cancelar/` com justificativa >= 5 chars) | 🟢 CONFIRMADO |

```mermaid
stateDiagram-v2
    [*] --> pendente_aceite: Cadastro do contrato
    pendente_aceite --> ativo: Aceite formal via Magic Link
    pendente_aceite --> cancelado: Cancelamento com justificativa
    ativo --> suspenso: Suspensao administrativa
    suspenso --> ativo: Reativacao administrativa
    ativo --> concluido: Marcar como concluido
    ativo --> expirado: Termino da vigencia
    expirado --> ativo: Renovacao administrativa
    ativo --> cancelado: Rescisao com justificativa
    suspenso --> cancelado: Rescisao com justificativa
    concluido --> [*]
    cancelado --> [*]
```

---

## 3. Pedido de Suporte (`StatusPedido` — `shm_pedido`)

- **Model:** `backend/apps/pedidos/models.py` (`StatusPedido`)
- **Serviço:** `backend/apps/pedidos/services.py` (`PedidoService.criar_pedido`, `PedidoService.sincronizar_status_pedido`)
- **Confiança geral:** 🟢 CONFIRMADO

### Estados
| Valor | Rótulo | Papel no Fluxo |
|---|---|---|
| `aberto` | Aberto | Estado inicial ao abrir OS (`OSYYYYMMNNNN`), antes de criar ciclos |
| `em_orcamento` | Em Orçamento | Possui ciclo(s) em `orcado` sem ciclos em etapas posteriores |
| `aguardando_aprovacao` | Aguardando Aprovação | Pelo menos um ciclo está `aguardando_aprovacao` (maior prioridade) |
| `em_execucao` | Em Execução | Possui ciclo `em_execucao` ou `aprovado` |
| `aguardando_aceite` | Aguardando Aceite | Possui ciclo `aguardando_aceite` (sem ciclo aguardando aprovação) |
| `concluido` | Concluído | Todos os ciclos vinculados estão em `aceito` ou `cancelado` |
| `cancelado` | Cancelado | Cancelamento do pedido |

### Transições e Gatilhos
Todas as transições operacionais de progresso do pedido são **derivadas automaticamente** por `PedidoService.sincronizar_status_pedido(pedido)` segundo precedência explícita sobre os ciclos vinculados (`🟢 CONFIRMADO` em `backend/apps/pedidos/services.py:121-141`).

```mermaid
stateDiagram-v2
    [*] --> aberto: PedidoService.criar_pedido
    aberto --> em_orcamento: Primeiro ciclo criado (status orcado)
    em_orcamento --> aguardando_aprovacao: Ciclo submetido para aprovacao
    aguardando_aprovacao --> em_orcamento: Orcamento rejeitado sem outros ciclos ativos
    aguardando_aprovacao --> em_execucao: Ciclo aprovado ou em execucao
    em_execucao --> aguardando_aceite: Ciclo submetido a aceite final
    aguardando_aceite --> em_execucao: Aceite recusado (retorna a execucao)
    aguardando_aceite --> concluido: Todos os ciclos aceitos ou cancelados
    aberto --> cancelado: Cancelamento do pedido
    em_orcamento --> cancelado: Cancelamento do pedido
    concluido --> [*]
    cancelado --> [*]
```

---

## 4. Cliente (`StatusCliente` — `shm_cliente`)

- **Model:** `backend/apps/clientes/models.py` (`StatusCliente`)
- **Serviço / Views:** `backend/apps/clientes/services.py` (`ClienteService.formalizar_aceite`), `backend/apps/clientes/views.py`
- **Confiança geral:** 🟢 CONFIRMADO

### Estados
| Valor | Rótulo | Papel no Fluxo |
|---|---|---|
| `pendente_aprovacao` | Pendente de Aprovação | Estado default ao cadastrar novo cliente; envia Magic Link de 7 dias |
| `ativo` | Ativo | Homologado pelo gestor via Magic Link (`email_verificado = True`) ou edição admin |
| `suspenso` | Suspenso | Suspensão administrativa via `EMPRESA_ADMIN` (`PATCH`) |
| `inativo` | Inativo | Inativação administrativa via `EMPRESA_ADMIN` (`PATCH`) |

```mermaid
stateDiagram-v2
    [*] --> pendente_aprovacao: Cadastro inicial do cliente
    pendente_aprovacao --> ativo: Aceite cadastral via Magic Link (7 dias)
    ativo --> suspenso: Suspensao administrativa (PATCH)
    suspenso --> ativo: Reativacao administrativa (PATCH)
    ativo --> inativo: Inativacao administrativa (PATCH)
    inativo --> ativo: Reativacao administrativa (PATCH)
    suspenso --> inativo: Inativacao administrativa (PATCH)
```

---

## 5. Tarefa (`StatusTarefa` — `shm_tarefa`)

- **Model:** `backend/apps/tarefas/models.py` (`StatusTarefa`)
- **Serviço:** `backend/apps/tarefas/services.py` (`TarefaService`) e `backend/apps/comunicacao/services.py` (`converter_em_tarefa`)
- **Confiança geral:** 🟢 CONFIRMADO

### Estados e Regras
| Valor | Rótulo | Impacto no Ciclo |
|---|---|---|
| `prevista` | Prevista | Planejada; não soma em `ciclo.horas_realizadas` |
| `realizada` | Realizada | Somada automaticamente em `TarefaService.recalcular_horas_ciclo` |
| `cancelada` | Cancelada | Descartada; não soma em `ciclo.horas_realizadas` |

```mermaid
stateDiagram-v2
    [*] --> prevista: Criacao ou conversao de comentario
    prevista --> realizada: Conclusao e apontamento de horas
    prevista --> cancelada: Cancelamento da tarefa
    realizada --> cancelada: Estorno ou cancelamento da tarefa
    realizada --> prevista: Reabertura via edicao
    realizada --> [*]
    cancelada --> [*]
```

---

## 6. Convite de E-mail de Notificação (`StatusConfirmacaoEmail` — `shm_contrato_email_notificacao`)

- **Model:** `backend/apps/contratos/models.py` (`StatusConfirmacaoEmail`)
- **Serviço / Views:** `backend/apps/contratos/email_service.py`, `backend/apps/contratos/views.py`
- **Confiança geral:** 🟢 CONFIRMADO

### Estados e Regras
- Todo e-mail cadastrado para acompanhamento de contrato recebe convite com token UUIDv4 válido por **15 dias** (`backend/apps/contratos/views.py:349, 625`).
- `status_calculado` devolve `expirado` automaticamente caso ainda esteja `pendente` após `expira_em`.

```mermaid
stateDiagram-v2
    [*] --> pendente: Convite emitido (validade 15 dias)
    pendente --> confirmado: Opt-in via ConfirmarEmailNotificacaoView
    pendente --> recusado: Recusa via RecusarEmailNotificacaoView
    pendente --> expirado: Prazo de 15 dias ultrapassado
    expirado --> pendente: Reenvio de convite (novo token 15 dias)
    confirmado --> [*]
    recusado --> [*]
```

---

## 7. Agendamento de Reuniões (`StatusAgendamento` — `shm_agendamento`)

- **Model:** `backend/apps/schedule/models.py` (`StatusAgendamento`)
- **Serviço:** `backend/apps/schedule/services.py` (`ScheduleService`)
- **Confiança:** 🟢 CONFIRMADO (estados e fluxo `agendado` → `cancelado`) | 🟡 INFERIDO (transições `em_andamento` / `realizado` sem rotina no legado; spec alvo exige rotinas/endpoints próprios — `questions.md#pergunta-17.2`, 2026-12-16; contratos detalhados em `gaps.md`)

### Estados
| Valor | Rótulo | Implementação no Backend |
|---|---|---|
| `agendado` | Agendado | Persistido na criação (`ScheduleService.criar_agendamento`) |
| `em_andamento` | Em Andamento | Declarado no enum `StatusAgendamento`, sem transição automática implementada |
| `realizado` | Realizado | Declarado no enum `StatusAgendamento`, sem transição automática implementada |
| `cancelado` | Cancelado | Persistido via `ScheduleService.cancelar_agendamento` (exige `motivo`) |

```mermaid
stateDiagram-v2
    [*] --> agendado: ScheduleService.criar_agendamento
    agendado --> agendado: Reagendamento (atualiza lembretes)
    agendado --> em_andamento: Inicio previsto (sem rotina automatica)
    em_andamento --> realizado: Termino previsto (sem rotina automatica)
    agendado --> cancelado: Cancelar com motivo obrigatorio
    em_andamento --> cancelado: Cancelar com motivo obrigatorio
    realizado --> [*]
    cancelado --> [*]
```

---

## 8. Lembrete de Agendamento (`StatusLembrete` — `shm_lembrete_agendamento`)

- **Model:** `backend/apps/schedule/models.py` (`StatusLembrete`)
- **Serviço:** `backend/apps/schedule/services.py` (`_criar_lembretes`, `atualizar_agendamento`, `cancelar_agendamento`, `processar_lembretes`)
- **Confiança geral:** 🟢 CONFIRMADO

### Regras de Transição
- Na criação do agendamento, os 3 marcos (`24h`, `30m`, `15m`) nascem como `pendente` se `data_prevista > now`, ou `ignorado` se o horário já tiver passado.
- Ao remarcar, lembretes `pendente` ou `ignorado` são recalculados.
- Ao cancelar o agendamento, lembretes `pendente` passam a `cancelado`.
- Durante o processamento CLI (`processar_lembretes_schedule`), se o agendamento não estiver mais válido/fora da janela torna-se `ignorado`; após envio com sucesso torna-se `enviado`; em erro de despacho pode registrar `falha`.

```mermaid
stateDiagram-v2
    [*] --> pendente: Marco futuro na criacao do agendamento
    [*] --> ignorado: Marco ja expirado na criacao
    ignorado --> pendente: Reagendamento para data futura
    pendente --> ignorado: Reagendamento ou janela vencida
    pendente --> cancelado: Cancelamento do agendamento
    pendente --> enviado: Despacho realizado pelo scheduler
    pendente --> falha: Erro no envio de notificacao
    enviado --> [*]
    cancelado --> [*]
```

---

## 9. Presença de Participante (`StatusPresenca` — `shm_participante_agendamento`)

- **Model:** `backend/apps/schedule/models.py` (`StatusPresenca`)
- **Confiança:** 🟢 CONFIRMADO (estado inicial `pendente`) | 🟡 INFERIDO (valores `confirmado` e `recusado` sem endpoint de RSVP no legado; spec alvo exige endpoints de RSVP — `questions.md#pergunta-17.2`, 2026-12-16; payloads em `gaps.md`)

```mermaid
stateDiagram-v2
    [*] --> pendente: Participante adicionado ao agendamento
    pendente --> confirmado: Confirmacao de presenca (reservado no enum)
    pendente --> recusado: Recusa de presenca (reservado no enum)
```

---

## 10. Sincronização Google Drive (`StatusSincronizacaoDrive` — `shm_registro_sincronizacao_drive`)

- **Model:** `backend/apps/core/models.py` (`StatusSincronizacaoDrive`)
- **Serviço:** `backend/apps/core/storage/sync.py` (`agendar_sincronizacao_arquivo`, `_executar_sincronizacao_em_thread`, `marcar_exclusao_drive`)
- **Confiança geral:** 🟢 CONFIRMADO

### Transições e Gatilhos
| Origem | Destino | Gatilho / Método | Confiança |
|---|---|---|---|
| `[*]` | `pendente` | `agendar_sincronizacao_arquivo` (no upload local via signal `post_save`) | 🟢 CONFIRMADO |
| `pendente` / `erro` | `sincronizando` | `_executar_sincronizacao_em_thread` (incrementa `tentativas`) | 🟢 CONFIRMADO |
| `sincronizando` | `sincronizado` | Upload Google Drive concluído (`gdrive_file_id` gravado) | 🟢 CONFIRMADO |
| `sincronizando` | `erro` | Arquivo local ausente, falha de API ou exceção | 🟢 CONFIRMADO |
| `erro` | `pendente` | Novo agendamento ou reprocessamento manual (`sincronizar_storage_drive`) | 🟢 CONFIRMADO |
| `pendente` / `sincronizado` / `erro` | `excluido` | `marcar_exclusao_drive` (via signal `post_delete` no anexo local) | 🟢 CONFIRMADO |

```mermaid
stateDiagram-v2
    [*] --> pendente: Upload local salvo e enfileirado (on_commit)
    pendente --> sincronizando: Thread background iniciada
    sincronizando --> sincronizado: Upload no Google Drive concluido
    sincronizando --> erro: Falha de rede, cota ou arquivo ausente
    erro --> pendente: Reenfileiramento ou retentativa CLI
    erro --> sincronizando: Retentativa direta em thread
    pendente --> excluido: Anexo removido antes do espelhamento
    sincronizado --> excluido: Expurgo em cascata (post_delete)
    erro --> excluido: Anexo removido apos erro
    excluido --> [*]
```
