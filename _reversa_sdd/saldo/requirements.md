# Módulo `saldo` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `saldo` implementa o subsistema financeiro e contábil de horas do **SHM — Support Hours Manager** (`backend/apps/saldo/`). 🟢  
Baseado em um livro-razão append-only (`HistoricoSaldo` na tabela `shm_historico_saldo`), o módulo registra todas as movimentações de horas dos contratos — consumo no aceite formal de ciclo, transferências entre contratos do mesmo cliente (`TransferenciaSaldo`), reabastecimentos manuais (`Reabastecimento`), migração de saldo remanescente de contratos encerrados e compensação de saldo devedor de contratos anteriores — mantendo trilha de auditoria forense e disparando alertas automáticos de consumo de franquia. 🟢

## Responsabilidades
- Persistir as entidades financeiras em `backend/apps/saldo/models.py`: `HistoricoSaldo` (`shm_historico_saldo`, PK `UUID`, sem `TimeStampedModel` e com `criado_em` `db_index=True`, ordenação `["-criado_em"]`, armazenando `tipo_operacao`, `quantidade` `Decimal(8,2)`, `saldo_resultante` `Decimal(10,2)`, vínculos opcionais `autor`, `pedido`, `ciclo`, campo `operacao_original_id`, e metadados periciais `ip_origem`, `user_agent` e `metodo_aprovacao`), `TransferenciaSaldo` (`shm_transferencia_saldo`, `TimeStampedModel`, PK `UUID`) e `Reabastecimento` (`shm_reabastecimento`, `TimeStampedModel`, PK `UUID`) (`backend/apps/saldo/models.py:7-81`). 🟢
- Garantir atomicidade transacional (`@transaction.atomic`) e prevenção de deadlocks por ordenação determinística de IDs em locks pessimistas `select_for_update()` (`_obter_par_contratos_com_lock_ordenado` em `backend/apps/saldo/services.py:11-29`). 🟢
- Executar movimentações contábeis duplas atômicas via `_executar_transferencia_contabil_atomica`, criando `TransferenciaSaldo`, atualizando `saldo` de origem e destino (`update_fields=["saldo", "atualizado_em"]`) e gravando duas entradas correlacionadas no `HistoricoSaldo` (`TRANSFERENCIA_ENVIO` negativa e `TRANSFERENCIA_RECEBIMENTO` positiva) (`backend/apps/saldo/services.py:32-86`). 🟢
- Processar o débito exclusivo no aceite formal de ciclo por meio de `SaldoService.consumir`, registrando `HistoricoSaldo(CONSUMO)`, trilha forense `N2` (`SALDO_CONSUMO_CICLO`) via `ForensicAuditService.registrar_evento` e alertas automáticos `80_porcento` e `saldo_esgotado` via `NotificacaoService.notificar_alerta_saldo` (`backend/apps/saldo/services.py:92-163`, `backend/apps/ciclos/services.py:313-324`). 🟢
- Orquestrar operações administrativas de transferência (`SaldoService.transferir`), reabastecimento manual com auditoria forense `N1` (`SaldoService.reabastecer`), migração de saldo de contratos vencidos/concluídos (`SaldoService.migrar_saldo_contratos_vencidos`) e compensação de saldo devedor anterior com trava de teto (`SaldoService.compensar_debito_contrato_anterior`) (`backend/apps/saldo/services.py:168-357`). 🟢
- Expor API REST em `/api/v1/saldo/` (`SaldoViewSet`) com consulta somente-leitura multi-tenant do livro-razão (`GET /api/v1/saldo/`, `GET /api/v1/saldo/{id}/`, filtro `?contrato=`) e 6 `@action` administrativas restritas a `IsEmpresaAdmin` (`transferir`, `reabastecer`, `contratos_elegiveis`, `migrar`, `contratos_devedores`, `compensar_debito`) (`backend/apps/saldo/views.py:15-174`, `urls.py:1-7`, `backend/config/urls.py:40`). 🟢
- Integrar-se com `contratos` (`ContratoQuerySet.elegiveis_para_migracao`, `ContratoQuerySet.devedores`, `ContratoService.criar_contrato`, `notificar_e_auditar_migracao_saldo`, `notificar_e_auditar_compensacao_debito`, `ContratoSerializer.get_creditos_migrados`/`get_debitos_compensados`, `obter_dados_extrato`, `enviar_extratos_mensais`), `ciclos` (`CicloService.aceitar_ciclo`), `notificacoes` (`NotificacaoService.notificar_alerta_saldo`) e `frontend` (`clientService.saldo`, `NovoContratoModal.tsx`). 🟢

## Regras de Negócio
- **RN-SAL-01 — Taxonomia do ledger (`TipoOperacaoSaldo`) e convenção de sinais:** `HistoricoSaldo.tipo_operacao` (`max_length=30`) assume um dos cinco valores de `TipoOperacaoSaldo`: `consumo`, `transferencia_envio`, `transferencia_recebimento`, `reabastecimento` ou `estorno` (`backend/apps/saldo/models.py:7-12, 22`). Débitos (`consumo`, `transferencia_envio`) são persistidos com `quantidade` negativa (`-horas` / `-quantidade`) e créditos (`transferencia_recebimento`, `reabastecimento`) com `quantidade` positiva, sempre registrando o `saldo_resultante` pós-operação (`services.py:65-66, 78-79, 115-116, 207-208`, `ADR-002`). 🟢
- **RN-SAL-02 — Débito exclusivo no aceite formal de ciclo e alertas automáticos (`RN-01`):** `SaldoService.consumir` adquire lock `select_for_update()` no `Contrato`; caso `horas <= 0`, retorna `None` sem alterar o contrato nem gravar ledger (`services.py:102-104`). Para `horas > 0`, reduz `contrato.saldo`, incrementa `contrato.horas_consumidas` (permitindo saldo negativo/devedor sem bloqueio), grava `HistoricoSaldo(CONSUMO)` com `ip_origem`, `user_agent` e `metodo_aprovacao` (default `"APP"`), registra evento forense `N2` (`SALDO_CONSUMO_CICLO`) e dispara `NotificacaoService.notificar_alerta_saldo` quando ocorre travessia de limiar: `80_porcento` (`saldo_anterior > franquia * 0.20` e `0 < novo_saldo <= franquia * 0.20`) ou `saldo_esgotado` (`saldo_anterior > 0` e `novo_saldo <= 0`) (`services.py:106-163`). 🟢
- **RN-SAL-03 — Lock ordenado anti-deadlock e transferência entre contratos do mesmo cliente:** `_obter_par_contratos_com_lock_ordenado` rejeita `str(origem) == str(destino)` (`ValidationError`) e bloqueia ambos os registros em uma única query `Contrato.objects.select_for_update().filter(id__in=ids_ordenados).order_by("id")` ordenados por `str(id)` (`services.py:11-29`). `SaldoService.transferir` exige `quantidade > 0`, contratos do mesmo `cliente_id` e `c_origem.saldo >= quantidade`, delegando a `_executar_transferencia_contabil_atomica` (`services.py:168-186`). 🟢
- **RN-SAL-04 — Reabastecimento manual de horas com trilha pericial N1:** `SaldoService.reabastecer` exige `quantidade > 0`, bloqueia o contrato com `select_for_update()`, cria `Reabastecimento`, soma `quantidade` em `contrato.saldo`, registra `HistoricoSaldo(REABASTECIMENTO)` e grava evento forense `N1` (`SALDO_REABASTECIMENTO`) com `justificativa=motivo` (`services.py:190-232`). 🟢
- **RN-SAL-05 — Elegibilidade e migração de saldo de contratos encerrados (`RN-04`, `ADR-007`):** O endpoint `contratos_elegiveis` consulta `Contrato.objects.elegiveis_para_migracao(cliente_id, destino_id)`, que retorna contratos do cliente com `saldo > 0` cujo `status` seja `expirado` ou `concluido`, ou cuja `data_termino < hoje`, excluindo `destino_id` e ordenando por `["-data_termino", "-criado_em"]` (`contratos/models.py:62-73`, `saldo/views.py:48-73`). `SaldoService.migrar_saldo_contratos_vencidos` exige mesmo `cliente_id`, contratos distintos, `c_origem.saldo > 0` e `qtd_migrar <= c_origem.saldo` (assumindo `c_origem.saldo` integral quando `quantidade` é omitida ou `<= 0`), executa `_executar_transferencia_contabil_atomica` e invoca `ContratoService.notificar_e_auditar_migracao_saldo` (2 `ContratoAuditLog`, 2 eventos forenses `N1` `SALDO_MIGRACAO_ENVIO`/`SALDO_MIGRACAO_RECEBIMENTO`, e-mail e notificação in-app `CONTRATO_MIGRACAO_SALDO`) (`services.py:236-292`, `contratos/services.py:196-306`). 🟢
- **RN-SAL-06 — Listagem de contratos devedores e compensação com trava de teto (`RN-05`, `ADR-007`):** O endpoint `contratos_devedores` consulta `Contrato.objects.devedores(cliente_id)` (`saldo < 0`, independente de status, ordenação `["saldo", "-criado_em"]`) (`contratos/models.py:75-79`, `saldo/views.py:107-135`). `SaldoService.compensar_debito_contrato_anterior` exige mesmo `cliente_id`, `c_devedor.saldo < 0`, `quantidade > 0`, `quantidade <= abs(c_devedor.saldo)` (teto máximo estrito na dívida) e `c_novo.saldo >= quantidade`; executa `_executar_transferencia_contabil_atomica` (`origem=c_novo`, `destino=c_devedor`) e invoca `ContratoService.notificar_e_auditar_compensacao_debito` (2 `ContratoAuditLog`, 2 eventos forenses `N1` `SALDO_COMPENSACAO_ABATIMENTO`/`SALDO_COMPENSACAO_QUITACAO`, e-mail e notificação in-app `CONTRATO_COMPENSACAO_DEBITO`) (`services.py:296-357`, `contratos/services.py:309-419`). 🟢
- **RN-SAL-07 — Isolamento multi-tenant na leitura e RBAC `IsEmpresaAdmin` nas mutações:** `SaldoViewSet` herda `ReadOnlyModelViewSet` (herda `IsAuthenticated` global de `settings.py:189-192`). Em `get_queryset()`, aplica filtro opcional `?contrato=<id>`, libera todos os lançamentos para `user.is_empresa`, restringe a `contrato__cliente_id=user.cliente_id` quando `user.cliente_id` está preenchido e retorna `qs.none()` caso contrário (`views.py:19-29`). Todas as 6 `@action` (`transferir`, `reabastecer`, `contratos_elegiveis`, `migrar`, `contratos_devedores`, `compensar_debito`) exigem `IsEmpresaAdmin` (`views.py:31, 40, 48, 75, 107, 137`). 🟢
- **RN-SAL-08 — Proteção referencial (`PROTECT` vs `SET_NULL`):** `HistoricoSaldo.contrato`, `TransferenciaSaldo.{contrato_origem, contrato_destino, autor}` e `Reabastecimento.{contrato, autor}` utilizam `on_delete=models.PROTECT`, impedindo exclusão física de contratos ou autores com movimentações registradas. Em `HistoricoSaldo`, `autor`, `pedido` e `ciclo` utilizam `on_delete=models.SET_NULL` (`models.py:16-79`). 🟢
- **RN-SAL-09 — Imutabilidade técnica e fluxo de estorno (`EC-SAL-01`, `EC-SAL-02`, Spec alvo):** `HistoricoSaldo` deve receber trava técnica de imutabilidade em `save()`/`delete()`, e `HistoricoSaldoAdmin` deve bloquear completamente adição, edição e exclusão protegendo `ip_origem`, `user_agent` e `metodo_aprovacao`. Confirmado também que `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` devem possuir fluxo formal de serviço/endpoint protegido (`IsEmpresaAdmin`) *(validado em `_reversa_sdd/questions.md#pergunta-15.1, 15.2`, 2026-12-16; detalhamento HTTP específico registrado em `gaps.md` como 🟡)*. 🟢 / 🟡
- **RN-SAL-10 — Validação de entrada, auditoria em `transferir` e rollback completo na abertura de contrato (`EC-SAL-03` a `EC-SAL-10`, Spec alvo):** `SaldoService.transferir` deve gravar evento em `ForensicAuditService`, `ContratoAuditLog` e registrar IP/User-Agent; falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar `ContratoService.criar_contrato` via rollback completo (`ADR-007`); e entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar` e `motivo` obrigatório em `reabastecer`) devem retornar HTTP 400 padronizado *(validado em `_reversa_sdd/questions.md#pergunta-15.3, 15.4`, 2026-12-16)*. 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | Consultar lançamentos do ledger via `GET /api/v1/saldo/` e `GET /api/v1/saldo/{id}/` com filtro opcional `?contrato=<id>`, paginação (`PAGE_SIZE=20`) e isolamento multi-tenant (`views.py:15-29`, `serializers.py:4-11`). 🟢 | Must | Usuário de empresa visualiza todos os registros (ou filtrados por `?contrato=`); usuário de cliente visualiza apenas registros de contratos do próprio `cliente_id`; usuário sem `cliente_id` recebe lista vazia; não autenticado recebe HTTP 401. |
| RF-02 | Debitar horas realizadas de um contrato no aceite formal de ciclo via `SaldoService.consumir`, gravando `HistoricoSaldo(CONSUMO)`, trilha forense `N2` e disparando alertas `80_porcento` e `saldo_esgotado` (`services.py:92-163`, `ciclos/services.py:313-324`). 🟢 | Must | Para `horas > 0`, `contrato.saldo` diminui e `contrato.horas_consumidas` aumenta atomicamente, `HistoricoSaldo` recebe `-horas` com IP/UA/`metodo_aprovacao` e `Contrato` dispara alertas nos limiares 20% e 0h; para `horas <= 0`, retorna `None` sem efeitos colaterais. |
| RF-03 | Transferir saldo positivo entre contratos do mesmo cliente via `POST /api/v1/saldo/transferir/` restrito a `IsEmpresaAdmin` (`views.py:31-38`, `services.py:168-186`). 🟢 | Must | HTTP 200 criando `TransferenciaSaldo`, debitando origem, creditando destino e gravando `TRANSFERENCIA_ENVIO` e `TRANSFERENCIA_RECEBIMENTO`; HTTP 400 se `origem == destino`, clientes distintos, `quantidade <= 0` ou saldo insuficiente; HTTP 403 para não-admin. |
| RF-04 | Reabastecer manualmente o saldo de um contrato via `POST /api/v1/saldo/reabastecer/` restrito a `IsEmpresaAdmin` com auditoria forense `N1` (`views.py:40-46`, `services.py:190-232`). 🟢 | Must | HTTP 200 criando `Reabastecimento`, somando `quantidade` em `contrato.saldo`, gravando `HistoricoSaldo(REABASTECIMENTO)` e evento forense `N1` (`SALDO_REABASTECIMENTO`); HTTP 400 se `quantidade <= 0`; HTTP 403 para não-admin. |
| RF-05 | Listar contratos elegíveis para migração de saldo via `GET /api/v1/saldo/contratos_elegiveis/?cliente_id=&destino_id=` restrito a `IsEmpresaAdmin` (`views.py:48-73`, `contratos/models.py:62-73`). 🟢 | Must | HTTP 200 com array JSON contendo contratos do cliente com `saldo > 0` e (`status` em `expirado`/`concluido` ou `data_termino < hoje`), excluindo `destino_id`; HTTP 400 sem `cliente_id`; HTTP 403 para não-admin. |
| RF-06 | Migrar saldo total ou parcial de contrato encerrado para outro contrato do mesmo cliente via `POST /api/v1/saldo/migrar/` (`IsEmpresaAdmin`) ou via `ContratoService.criar_contrato` (`views.py:75-105`, `services.py:236-292`, `contratos/services.py:132-148`). 🟢 | Must | HTTP 200 transferindo `quantidade` (ou saldo total se omitido), gravando ledger duplo, 2 `ContratoAuditLog`, 2 eventos forenses `N1`, e-mail e notificação in-app `CONTRATO_MIGRACAO_SALDO`; HTTP 400 se `saldo <= 0`, `qtd > saldo`, clientes distintos ou mesmo contrato. |
| RF-07 | Listar contratos com saldo devedor (`saldo < 0`) via `GET /api/v1/saldo/contratos_devedores/?cliente_id=` restrito a `IsEmpresaAdmin` (`views.py:107-135`, `contratos/models.py:75-79`). 🟢 | Must | HTTP 200 com array JSON dos contratos do cliente onde `saldo < 0`, incluindo `valor_devedor = abs(saldo)`, ordenados por `saldo, -criado_em`; HTTP 400 sem `cliente_id`; HTTP 403 para não-admin. |
| RF-08 | Compensar saldo devedor de contrato anterior abatendo horas de novo contrato do mesmo cliente via `POST /api/v1/saldo/compensar_debito/` (`IsEmpresaAdmin`) ou via `ContratoService.criar_contrato` (`views.py:137-174`, `services.py:296-357`, `contratos/services.py:151-167`). 🟢 | Must | HTTP 200 debitando novo contrato e creditando devedor respeitando `0 < quantidade <= min(abs(c_devedor.saldo), c_novo.saldo)`, gerando ledger duplo, 2 `ContratoAuditLog`, 2 eventos `N1`, e-mail e in-app `CONTRATO_COMPENSACAO_DEBITO`; HTTP 400 em violações de teto/saldo/cliente. |
| RF-09 | Expor visualização auditável no Django Admin para `HistoricoSaldo` (campos `readonly_fields`), `TransferenciaSaldo` e `Reabastecimento` (`backend/apps/saldo/admin.py:4-18`). 🟢 | Should | Modelos registrados no Admin com `list_display`, filtros e busca por `contrato__numero`, `descricao` e `pedido__protocolo`. |
| RF-10 | Suportar lançamento formal de `ESTORNO` com referência a `operacao_original_id` (`backend/apps/saldo/models.py:12, 47`). 🟡 | Could | Fluxo formal de serviço/endpoint protegido (`IsEmpresaAdmin`) confirmado em `questions.md#pergunta-15.1` (2026-12-16); detalhamento do contrato HTTP/payload específico pendente de especificação em `/reversa-forward`. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Segurança | Autenticação obrigatória (`JWTAuthentication`/`SessionAuthentication`), isolamento multi-tenant em `get_queryset()` por `cliente_id` e autorização restrita a `IsEmpresaAdmin` em todas as 6 actions de escrita e consulta administrativa | `backend/config/settings.py:185-192`, `backend/apps/saldo/views.py:19-49, 75, 107, 137`, `backend/apps/core/permissions.py:3-8` | 🟢 |
| Integridade e Concorrência | Atomicidade via `@transaction.atomic`, bloqueio pessimista `select_for_update()` com ordenação determinística por `str(id)` anti-deadlock em query única, precisão decimal fixa (`Decimal(8,2)` e `Decimal(10,2)`), PK `UUID` e `on_delete=models.PROTECT` nas FKs financeiras | `backend/apps/saldo/models.py:15-79`, `backend/apps/saldo/services.py:11-29, 91, 167, 189, 235, 295` | 🟢 |
| Auditabilidade e Compliance | Ledger append-only com `saldo_resultante`, `ip_origem`, `user_agent`, `metodo_aprovacao` e vínculo com `ForensicAuditService` (N1/N2) e `ContratoAuditLog` | `backend/apps/saldo/models.py:14-51`, `backend/apps/saldo/services.py:127-148, 214-230, 277-285, 342-350`, `backend/apps/saldo/views.py:86-87, 155-156` | 🟢 |
| Resiliência | Falhas no registro forense (`N1`/`N2`), alertas de saldo (`NotificacaoService`), e-mails ou notificações in-app são capturadas com `try/except` e `logger.warning`, preservando o débito/crédito contábil na transação | `backend/apps/saldo/services.py:127-162, 214-230`, `backend/apps/contratos/services.py:228-306, 341-419` | 🟢 |
| Performance | `select_related("contrato", "autor", "pedido", "ciclo")` no `SaldoViewSet`, query única de lock para pares de contratos (`filter(id__in=...).order_by("id")`), atualização parcial com `update_fields` e índices em `tipo_operacao` e `criado_em` | `backend/apps/saldo/views.py:16`, `backend/apps/saldo/services.py:21, 61, 74, 110, 203`, `backend/apps/saldo/models.py:22, 51` | 🟢 |

## Critérios de Aceitação

```gherkin
# Cenário 1: Consumo no aceite de ciclo com travessia de alertas 80% e saldo esgotado
Dado que um contrato ativo possui horas_contratadas "20.00" e saldo "20.00"
Quando SaldoService.consumir é chamado no aceite de um ciclo com "17.00" horas realizadas (saldo resultante "3.00") e depois com "4.00" horas (saldo resultante "-1.00")
Então contrato.saldo passa para "-1.00" e contrato.horas_consumidas para "21.00"
E são criados dois registros HistoricoSaldo(CONSUMO) com quantidade "-17.00" e "-4.00"
E são disparadas notificações de alerta "80_porcento" e "saldo_esgotado".

# Cenário 2: Transferência atômica entre contratos do mesmo cliente e bloqueio entre clientes distintos
Dado que um mesmo cliente possui contrato A com saldo "100.00" e contrato B com saldo "20.00"
Quando um EMPRESA_ADMIN envia POST /api/v1/saldo/transferir/ transferindo "15.00"h de A para B
Então a API retorna HTTP 200, saldo de A passa para "85.00" e de B para "35.00" com lançamentos espelhados no ledger
E quando o destino pertence a outro cliente ou a quantidade supera o saldo de origem, a API retorna HTTP 400.

# Cenário 3: Reabastecimento manual com trilha forense N1
Dado que um contrato ativo possui saldo "50.00"
Quando um EMPRESA_ADMIN envia POST /api/v1/saldo/reabastecer/ com quantidade "25.00" e motivo válido
Então a API retorna HTTP 200, contrato.saldo passa para "75.00", é criado Reabastecimento e HistoricoSaldo(REABASTECIMENTO)
E é registrado evento forense N1 "SALDO_REABASTECIMENTO".

# Cenário 4: Migração total e parcial de saldo de contrato expirado/concluído
Dado que o cliente Alfa possui contrato expirado CT-2025-001 com saldo "15.50" e contrato ativo CT-2026-001 com saldo "60.00"
Quando um EMPRESA_ADMIN envia POST /api/v1/saldo/migrar/ sem informar quantidade
Então os "15.50"h integrais são migrados (origem "0.00", destino "75.50") com ledger duplo, ContratoAuditLog e eventos forenses N1 em ambos os contratos
E se o contrato de origem tiver saldo "0.00" ou quantidade solicitada superior ao saldo, a API retorna HTTP 400.

# Cenário 5: Compensação de saldo devedor com trava estrita de teto
Dado que um contrato anterior possui saldo "-12.00" e o novo contrato possui saldo "60.00"
Quando um EMPRESA_ADMIN envia POST /api/v1/saldo/compensar_debito/ com quantidade "12.00"
Então o contrato devedor passa para "0.00" e o novo contrato para "48.00"
E se a quantidade informada for "15.00" (maior que abs(-12.00)), a API retorna HTTP 400.

# Cenário 6: Isolamento multi-tenant na leitura do livro-razão
Dado que existem lançamentos em HistoricoSaldo para Cliente A e Cliente B
Quando um usuário CLIENTE_GERENTE do Cliente A envia GET /api/v1/saldo/
Então a API retorna HTTP 200 contendo apenas os lançamentos cujo contrato pertence ao Cliente A.

# Cenário 7: Bloqueio RBAC nas actions administrativas
Dado que um usuário autenticado possui perfil CLIENTE_GERENTE ou EMPRESA_TECNICO
Quando envia requisição para transferir, reabastecer, contratos_elegiveis, migrar, contratos_devedores ou compensar_debito
Então a API retorna HTTP 403 Forbidden.
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-02 — Débito no aceite (`SaldoService.consumir`) + alertas | Must | Núcleo financeiro acionado em todo aceite formal de ciclo (`CicloService.aceitar_ciclo`) e monitorado por alertas |
| RF-01 — Consulta multi-tenant do ledger (`GET /api/v1/saldo/`) | Must | Base de transparência e extrato para empresa e clientes |
| RF-03, RF-04 — Transferência e reabastecimento administrativo | Must | Únicos mecanismos auditáveis de ajuste e realocação de horas em contratos ativos |
| RF-05, RF-06, RF-07, RF-08 — Migração de saldo e compensação de débitos | Must | Regras centrais de renovação contratual (`ADR-007`), integradas ao `ContratoService.criar_contrato` e `NovoContratoModal.tsx` |
| RF-09 — Registro no Django Admin | Should | Ferramenta administrativa de inspeção do ledger, transferências e reabastecimentos |
| RF-10 — Fluxo formal de `ESTORNO` (`operacao_original_id`) | Could | Modelado no banco (`models.py:12, 47`); fluxo protegido confirmado (`questions.md#pergunta-15.1`), detalhamento de payload HTTP pendente (🟡 `gaps.md`). |

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/saldo/__init__.py` | Inicialização do pacote Django app | 🟢 |
| `backend/apps/saldo/apps.py` | `SaldoConfig` (`name = 'apps.saldo'`) | 🟢 |
| `backend/apps/saldo/models.py` | `TipoOperacaoSaldo`, `HistoricoSaldo`, `TransferenciaSaldo`, `Reabastecimento` | 🟢 |
| `backend/apps/saldo/services.py` | `_obter_par_contratos_com_lock_ordenado`, `_executar_transferencia_contabil_atomica`, `SaldoService` (`consumir`, `transferir`, `reabastecer`, `migrar_saldo_contratos_vencidos`, `compensar_debito_contrato_anterior`) | 🟢 |
| `backend/apps/saldo/serializers.py` | `HistoricoSaldoSerializer` | 🟢 |
| `backend/apps/saldo/views.py` | `SaldoViewSet` (`get_queryset`, `transferir`, `reabastecer`, `contratos_elegiveis`, `migrar`, `contratos_devedores`, `compensar_debito`) | 🟢 |
| `backend/apps/saldo/urls.py` | `DefaultRouter` registrando `SaldoViewSet` (`basename="saldo"`) | 🟢 |
| `backend/apps/saldo/admin.py` | `HistoricoSaldoAdmin`, `TransferenciaSaldoAdmin`, `ReabastecimentoAdmin` | 🟢 |
| `backend/apps/saldo/migrations/0001_initial.py` | Migration inicial criando `HistoricoSaldo`, `Reabastecimento` e `TransferenciaSaldo` | 🟢 |
| `backend/apps/saldo/migrations/0002_historicosaldo_ip_origem_and_more.py` | Migration adicionando `ip_origem`, `metodo_aprovacao` e `user_agent` em `HistoricoSaldo` | 🟢 |
