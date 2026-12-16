# Módulo `saldo` — Design Técnico

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Interface

### Endpoints HTTP (`/api/v1/saldo/`)
Mapeados em `backend/config/urls.py:40` → `backend/apps/saldo/urls.py:4-7` via `DefaultRouter` (`basename="saldo"`). 🟢

| Método | Caminho | Entrada | Saída | Status codes | Permissão |
|--------|---------|---------|-------|--------------|-----------|
| GET | `/api/v1/saldo/` | Query params `contrato?` (int), `page?` (`PAGE_SIZE=20`) | Lista paginada de `HistoricoSaldoSerializer` (ordenada por `-criado_em`) | 200, 401 | `IsAuthenticated` + filtro multi-tenant (`views.py:19-29`) 🟢 |
| GET | `/api/v1/saldo/{id}/` | `id: uuid` (path) | `HistoricoSaldoSerializer` | 200, 401, 404 | `IsAuthenticated` + filtro multi-tenant (`views.py:19-29`) 🟢 |
| POST | `/api/v1/saldo/transferir/` | `{ contrato_origem, contrato_destino, quantidade, motivo? }` | `{ detail, id }` (`TransferenciaSaldo.id`) | 200, 400, 401, 403, 500* | `IsEmpresaAdmin` (`views.py:31-38`) 🟢 |
| POST | `/api/v1/saldo/reabastecer/` | `{ contrato, quantidade, motivo? }` | `{ detail, id }` (`Reabastecimento.id`) | 200, 400, 401, 403, 500* | `IsEmpresaAdmin` (`views.py:40-46`) 🟢 |
| GET | `/api/v1/saldo/contratos_elegiveis/` | Query params `cliente_id` (obrigatório), `destino_id?` | Array JSON não paginado de contratos elegíveis para migração | 200, 400, 401, 403 | `IsEmpresaAdmin` (`views.py:48-73`) 🟢 |
| POST | `/api/v1/saldo/migrar/` | `{ contrato_origem, contrato_destino, quantidade?, motivo? }` | `{ detail, transferencia_id, quantidade, saldo_origem, saldo_destino }` | 200, 400, 401, 403, 500* | `IsEmpresaAdmin` (`views.py:75-105`) 🟢 |
| GET | `/api/v1/saldo/contratos_devedores/` | Query param `cliente_id` (obrigatório) | Array JSON não paginado de contratos com `saldo < 0` | 200, 400, 401, 403 | `IsEmpresaAdmin` (`views.py:107-135`) 🟢 |
| POST | `/api/v1/saldo/compensar_debito/` | `{ contrato_origem, contrato_destino, quantidade, motivo? }` | `{ detail, transferencia_id, quantidade, saldo_novo, saldo_devedor }` | 200, 400, 401, 403, 500* | `IsEmpresaAdmin` (`views.py:137-174`) 🟢 |

> *Observação sobre `500*`: valores não numéricos em `quantidade` (`InvalidOperation`) ou IDs de contrato inexistentes (`Contrato.DoesNotExist`) não têm tratamento explícito nas views/serviços e resultam em HTTP 500 pelo `custom_exception_handler` (`EC-SAL-03`, `EC-SAL-06`). 🟢*

### Classes, Models, Serializers, Serviços, Views e Admin

| Símbolo | Assinatura / Tipo | Retorno | Observação |
|---------|-------------------|---------|------------|
| `TipoOperacaoSaldo` | `models.TextChoices` | Enum (`5` tipos) | `CONSUMO`, `TRANSFERENCIA_ENVIO`, `TRANSFERENCIA_RECEBIMENTO`, `REABASTECIMENTO`, `ESTORNO` (`models.py:7-12`) 🟢 |
| `HistoricoSaldo` | `models.Model` (`shm_historico_saldo`) | Model (PK `UUID`) | Ledger append-only; ordenação `["-criado_em"]`; FKs `contrato` (`PROTECT`), `autor`/`pedido`/`ciclo` (`SET_NULL`) (`models.py:14-60`) 🟢 |
| `TransferenciaSaldo` | `TimeStampedModel` (`shm_transferencia_saldo`) | Model (PK `UUID`) | FKs `contrato_origem`, `contrato_destino`, `autor` com `on_delete=PROTECT` (`models.py:62-71`) 🟢 |
| `Reabastecimento` | `TimeStampedModel` (`shm_reabastecimento`) | Model (PK `UUID`) | FKs `contrato`, `autor` com `on_delete=PROTECT` (`models.py:73-81`) 🟢 |
| `_obter_par_contratos_com_lock_ordenado` | `(contrato_origem_id, contrato_destino_id)` | `tuple[Contrato, Contrato]` | Valida origem != destino; adquire `select_for_update()` ordenado por `str(id)` em query única (`services.py:11-29`) 🟢 |
| `_executar_transferencia_contabil_atomica` | `(contrato_origem, contrato_destino, quantidade, autor, motivo, descricao_envio=None, descricao_recebimento=None, ip_origem=None, user_agent=None)` | `TransferenciaSaldo` | Cria `TransferenciaSaldo`, ajusta ambos `saldo` (`update_fields`) e grava 2 `HistoricoSaldo` (`services.py:32-86`) 🟢 |
| `SaldoService.consumir` | `(contrato, horas, pedido=None, ciclo=None, autor=None, ip_origem=None, user_agent=None, metodo_aprovacao="APP")` | `HistoricoSaldo \| None` | `@transaction.atomic`; lock no contrato; debita saldo; grava ledger; registra `N2`; dispara alertas `80_porcento`/`saldo_esgotado` (`services.py:92-163`) 🟢 |
| `SaldoService.transferir` | `(contrato_origem_id, contrato_destino_id, quantidade, autor, motivo)` | `TransferenciaSaldo` | `@transaction.atomic`; valida `quantidade > 0`, mesmo cliente e `saldo >= quantidade`; chama `_executar_transferencia_contabil_atomica` (`services.py:168-186`) 🟢 |
| `SaldoService.reabastecer` | `(contrato_id, quantidade, autor, motivo)` | `Reabastecimento` | `@transaction.atomic`; lock no contrato; cria `Reabastecimento`, credita saldo, grava ledger e registra `N1` (`services.py:190-232`) 🟢 |
| `SaldoService.migrar_saldo_contratos_vencidos` | `(contrato_origem_id, contrato_destino_id, quantidade=None, autor=None, motivo=None, ip_origem=None, user_agent=None)` | `dict` | `@transaction.atomic`; migra total/parcial de saldo positivo entre contratos do mesmo cliente e chama `ContratoService.notificar_e_auditar_migracao_saldo` (`services.py:236-292`) 🟢 |
| `SaldoService.compensar_debito_contrato_anterior` | `(contrato_novo_id, contrato_devedor_id, quantidade, autor, motivo=None, ip_origem="", user_agent="")` | `dict` | `@transaction.atomic`; valida `c_devedor.saldo < 0`, teto `abs(c_devedor.saldo)` e `c_novo.saldo >= quantidade`; chama `ContratoService.notificar_e_auditar_compensacao_debito` (`services.py:296-357`) 🟢 |
| `HistoricoSaldoSerializer` | `serializers.ModelSerializer` | `dict` | `fields="__all__"` + `tipo_operacao_display`, `autor_nome` (`autor.get_full_name`), `contrato_numero` (`serializers.py:4-11`) 🟢 |
| `SaldoViewSet` | `viewsets.ReadOnlyModelViewSet` | ViewSet | `get_queryset` multi-tenant + `?contrato=` e 6 `@action` `IsEmpresaAdmin` (`views.py:15-174`) 🟢 |
| `HistoricoSaldoAdmin` / `TransferenciaSaldoAdmin` / `ReabastecimentoAdmin` | `admin.ModelAdmin` | ModelAdmin | Registrados em `admin.py:4-18` (`HistoricoSaldoAdmin` com `readonly_fields` parciais e `date_hierarchy`) 🟢 |
| `SaldoConfig` | `AppConfig` | Config | `default_auto_field = 'django.db.models.BigAutoField'`, `name = 'apps.saldo'` (`apps.py:3-5`) 🟢 |

## Fluxo Principal

```mermaid
flowchart TD
    A["Entrada: CicloService.aceitar_ciclo / ContratoService.criar_contrato / API /api/v1/saldo/"] --> B{"Operação"}
    B -->|"GET list / retrieve (IsAuthenticated)"| C["get_queryset(): ?contrato= + is_empresa ou cliente_id"]
    B -->|"SaldoService.consumir"| D["select_for_update() em Contrato -> horas > 0?"]
    D -->|"Sim"| E["Debita saldo + soma horas_consumidas -> HistoricoSaldo(CONSUMO) -> Forense N2 -> Alertas 80%/0h"]
    D -->|"Não (<= 0)"| F["Retorna None sem alterar ledger"]
    B -->|"POST /transferir/ (IsEmpresaAdmin)"| G["_obter_par_contratos_com_lock_ordenado -> mesmo cliente & saldo >= qtd"]
    B -->|"POST /migrar/ ou criar_contrato"| H["_obter_par_contratos_com_lock_ordenado -> mesmo cliente & origem.saldo > 0"]
    B -->|"POST /compensar_debito/ ou criar_contrato"| I["_obter_par_contratos_com_lock_ordenado -> devedor < 0 & qtd <= abs(divida) & novo >= qtd"]
    G --> J["_executar_transferencia_contabil_atomica: TransferenciaSaldo + 2 HistoricoSaldo"]
    H --> J
    I --> J
    H --> K["ContratoService.notificar_e_auditar_migracao_saldo (2 AuditLog + 2 N1 + E-mail + In-App)"]
    I --> L["ContratoService.notificar_e_auditar_compensacao_debito (2 AuditLog + 2 N1 + E-mail + In-App)"]
    B -->|"POST /reabastecer/ (IsEmpresaAdmin)"| M["select_for_update() -> Reabastecimento + credita saldo + HistoricoSaldo + Forense N1"]
```

1. **Consulta do Ledger (`GET /api/v1/saldo/` e `/{id}/`):** `SaldoViewSet.get_queryset()` aplica `select_related("contrato", "autor", "pedido", "ciclo")`, filtra por `contrato_id` se `?contrato=` estiver presente, retorna todos os registros para `user.is_empresa`, restringe a `contrato__cliente_id=user.cliente_id` para clientes e devolve `qs.none()` caso o usuário não possua vínculo (`views.py:16-29`). 🟢
2. **Consumo no Aceite de Ciclo (`SaldoService.consumir`):** Invocado exclusivamente por `CicloService.aceitar_ciclo` quando `ciclo.horas_realizadas > 0` (`ciclos/services.py:313-324`). Adquire `select_for_update()` no `Contrato`, decrementa `saldo`, incrementa `horas_consumidas`, grava `HistoricoSaldo(CONSUMO)` com `quantidade=-horas`, registra evento forense `N2` (`SALDO_CONSUMO_CICLO`) e verifica se o saldo cruzou a faixa de 20% restante (`80_porcento`) ou `<= 0` (`saldo_esgotado`) (`services.py:92-163`). 🟢
3. **Transferência Direta (`POST /api/v1/saldo/transferir/` → `SaldoService.transferir`):** Valida `IsEmpresaAdmin`, converte `quantidade` em `Decimal`, executa `_obter_par_contratos_com_lock_ordenado`, verifica `quantidade > 0`, mesmo `cliente_id` e `c_origem.saldo >= quantidade`, e executa `_executar_transferencia_contabil_atomica` (`views.py:31-38`, `services.py:168-186`). 🟢
4. **Reabastecimento Manual (`POST /api/v1/saldo/reabastecer/` → `SaldoService.reabastecer`):** Valida `IsEmpresaAdmin`, exige `quantidade > 0`, bloqueia o contrato com `select_for_update()`, persiste `Reabastecimento`, credita `contrato.saldo`, cria `HistoricoSaldo(REABASTECIMENTO)` e registra evento forense `N1` (`SALDO_REABASTECIMENTO`) (`views.py:40-46`, `services.py:190-232`). 🟢
5. **Migração de Saldo de Contratos Encerrados (`contratos_elegiveis` + `POST /api/v1/saldo/migrar/`):** `contratos_elegiveis` lista contratos retornados por `Contrato.objects.elegiveis_para_migracao`. Na execução, `migrar` captura IP e User-Agent da requisição, chama `SaldoService.migrar_saldo_contratos_vencidos` (bloqueia par ordenado, valida cliente e `c_origem.saldo > 0`, usa `c_origem.saldo` total se `quantidade` ausente/nula, executa `_executar_transferencia_contabil_atomica`) e aciona `ContratoService.notificar_e_auditar_migracao_saldo` (`views.py:48-105`, `services.py:236-292`). 🟢
6. **Compensação de Saldo Devedor (`contratos_devedores` + `POST /api/v1/saldo/compensar_debito/`):** `contratos_devedores` lista contratos retornados por `Contrato.objects.devedores`. Na execução, `compensar_debito` exige `quantidade` informada, captura IP/UA, chama `SaldoService.compensar_debito_contrato_anterior` (valida cliente, `c_devedor.saldo < 0`, `0 < quantidade <= abs(c_devedor.saldo)` e `c_novo.saldo >= quantidade`, executa `_executar_transferencia_contabil_atomica` de `c_novo` para `c_devedor`) e aciona `ContratoService.notificar_e_auditar_compensacao_debito` (`views.py:107-174`, `services.py:296-357`). 🟢

## Fluxos Alternativos
- **Consumo com horas zero ou negativas:** `SaldoService.consumir` encerra imediatamente retornando `None` sem criar lançamento no ledger nem emitir alertas (`services.py:103-104`). 🟢
- **Consumo gerando ou aprofundando saldo devedor:** Não há bloqueio quando `novo_saldo < 0`; o débito é aceito, `contrato.saldo` fica negativo e `NotificacaoService.notificar_alerta_saldo(..., tipo_alerta="saldo_esgotado")` é disparado apenas na transição `saldo_anterior > 0` para `novo_saldo <= 0` (`services.py:107-110, 158-159`). 🟢
- **Falhas em auditoria forense ou notificações:** Em `consumir` e `reabastecer`, exceções em `ForensicAuditService` ou `NotificacaoService` são capturadas com `try/except Exception` e registradas via `logger.warning`, garantindo que a movimentação contábil não sofra rollback (`services.py:127-162, 214-230`). O mesmo isolamento ocorre nos blocos de auditoria/e-mail/in-app em `ContratoService.notificar_e_auditar_*` (`contratos/services.py:228-306, 341-419`). 🟢
- **Execução embutida na criação de contrato (`ContratoService.criar_contrato`):** Quando `resgatar_saldo_contrato_id`/`resgatar_saldo_horas` ou `compensar_debito_contrato_id`/`compensar_debito_horas` são informados na abertura de um contrato, `ContratoService.criar_contrato` chama `SaldoService.migrar_saldo_contratos_vencidos` e/ou `SaldoService.compensar_debito_contrato_anterior` dentro da própria transação atômica — porém encapsulando falhas em `try/except Exception` (`contratos/services.py:129-167`, `EC-SAL-08`). 🟢
- **Erros de validação e permissão (`400`, `401`, `403`):** `DjangoValidationError` lançado nos serviços é convertido para HTTP 400 pelo `custom_exception_handler` (`core/exceptions.py:13-20`); falta de autenticação retorna `401` e usuários sem `IsEmpresaAdmin` recebem `403` nas 6 actions (`views.py:31-137`). 🟢

## Dependências
- **`core`:** `TimeStampedModel` (`TransferenciaSaldo`, `Reabastecimento`), `IsEmpresaAdmin` (`views.py:12`), `get_client_ip`, `get_client_user_agent` (`views.py:13`), `custom_exception_handler` (`settings.py:196`). 🟢
- **`contratos`:** `Contrato`, `StatusContrato`, `ContratoQuerySet.elegiveis_para_migracao`, `ContratoQuerySet.devedores`, `ContratoService.notificar_e_auditar_migracao_saldo`, `ContratoService.notificar_e_auditar_compensacao_debito`, `ForensicAuditService`, `NivelRelevanciaAudit` (`services.py:5-6, 128-129, 215-216, 245, 277, 342`). 🟢
- **`notificacoes`:** `NotificacaoService.notificar_alerta_saldo` (`services.py:152`), além dos eventos `CONTRATO_MIGRACAO_SALDO` e `CONTRATO_COMPENSACAO_DEBITO` acionados via `ContratoService`. 🟢
- **`ciclos` e `pedidos`:** FKs `ciclo` e `pedido` em `HistoricoSaldo` (`models.py:33-46`); `CicloService.aceitar_ciclo` como único chamador de produção de `SaldoService.consumir` (`ciclos/services.py:313-324`). 🟢
- **`accounts`:** `settings.AUTH_USER_MODEL` (FKs `autor` em `HistoricoSaldo`, `TransferenciaSaldo` e `Reabastecimento`). 🟢
- **Consumidores externos do módulo:** `contratos/serializers.py:213-235` (`get_creditos_migrados`, `get_debitos_compensados`), `contratos/services.py:130-167, 532-563` (`criar_contrato`, `obter_dados_extrato`), `contratos/management/commands/enviar_extratos_mensais.py:9, 88-92`, `core/management/commands/seed_demo_data.py:21`, `frontend/src/api/client.ts:414-432` (`clientService.saldo`), `frontend/src/components/contratos/NovoContratoModal.tsx:99-105`. 🟢

## Decisões de Design Identificadas

| Decisão | Evidência no código | Confiança |
|---------|---------------------|-----------|
| Ledger append-only (`HistoricoSaldo`) separando histórico imutável do saldo materializado em `Contrato.saldo` | `backend/apps/saldo/models.py:14-60`, `ADR-002` | 🟢 |
| Bloqueio pessimista `select_for_update()` em par de contratos ordenado por `str(id)` em query única para eliminar deadlocks (`_obter_par_contratos_com_lock_ordenado`) | `backend/apps/saldo/services.py:11-29` | 🟢 |
| Reutilização da primitiva contábil `_executar_transferencia_contabil_atomica` para `transferir`, `migrar_saldo_contratos_vencidos` e `compensar_debito_contrato_anterior` | `backend/apps/saldo/services.py:32-86, 180, 264, 329` | 🟢 |
| Exposição da API via `ReadOnlyModelViewSet` + `@action` explícitas, impedindo `POST`/`PUT`/`DELETE` genérico no ledger | `backend/apps/saldo/views.py:15-174` | 🟢 |
| Isolamento de efeitos colaterais (auditoria forense N1/N2 e alertas) em `try/except` com `logger.warning` para não abortar transações contábeis | `backend/apps/saldo/services.py:127-162, 214-230` | 🟢 |
| Delegação de `ContratoAuditLog`, forense, e-mail e in-app de migração/compensação ao `ContratoService` | `backend/apps/saldo/services.py:277-285, 342-350`, `ADR-007` | 🟢 |

## Estado Interno
- **Tabela `shm_historico_saldo` (`models.py:14-60`, `migrations/0001_initial.py:21-42`, `migrations/0002_historicosaldo_ip_origem_and_more.py:13-27`):** 🟢
  - `id`: `UUIDField` PK (`default=uuid.uuid4, editable=False`)
  - `contrato_id`: `ForeignKey("contratos.Contrato", on_delete=PROTECT, related_name="historico_saldo")`
  - `tipo_operacao`: `CharField(max_length=30, choices=TipoOperacaoSaldo.choices, db_index=True)`
  - `quantidade`: `DecimalField(max_digits=8, decimal_places=2)` (negativo em débitos, positivo em créditos)
  - `saldo_resultante`: `DecimalField(max_digits=10, decimal_places=2)`
  - `autor_id`: `ForeignKey(AUTH_USER_MODEL, on_delete=SET_NULL, null=True, blank=True)`
  - `descricao`: `TextField(blank=True, null=True)`
  - `pedido_id`: `ForeignKey("pedidos.Pedido", on_delete=SET_NULL, null=True, blank=True)`
  - `ciclo_id`: `ForeignKey("ciclos.Ciclo", on_delete=SET_NULL, null=True, blank=True)`
  - `operacao_original_id`: `UUIDField(null=True, blank=True)`
  - `ip_origem`: `GenericIPAddressField(null=True, blank=True)` *(adicionado na migration `0002`)*
  - `user_agent`: `TextField(null=True, blank=True)` *(adicionado na migration `0002`)*
  - `metodo_aprovacao`: `CharField(max_length=50, default="APP")` *(adicionado na migration `0002`)*
  - `criado_em`: `DateTimeField(auto_now_add=True, db_index=True)`
  - **Ordenação padrão (`Meta.ordering`):** `["-criado_em"]`. 🟢
- **Tabela `shm_transferencia_saldo` (`models.py:62-71`, `migrations/0001_initial.py:59-73`):** 🟢
  - Herda `TimeStampedModel` (`criado_em`, `atualizado_em`), `id` `UUIDField` PK, `contrato_origem_id` (`PROTECT`), `contrato_destino_id` (`PROTECT`), `quantidade` (`Decimal(8,2)`), `motivo` (`TextField`), `autor_id` (`PROTECT`).
- **Tabela `shm_reabastecimento` (`models.py:73-81`, `migrations/0001_initial.py:44-57`):** 🟢
  - Herda `TimeStampedModel` (`criado_em`, `atualizado_em`), `id` `UUIDField` PK, `contrato_id` (`PROTECT`), `quantidade` (`Decimal(8,2)`), `motivo` (`TextField`), `autor_id` (`PROTECT`).

## Observabilidade
- **Logging em `backend/apps/saldo/services.py`:** apenas `logger.warning` em falhas secundárias: `services.py:148` (falha forense em `consumir`), `services.py:161` (falha nos alertas automáticos de saldo) e `services.py:230` (falha forense em `reabastecer`). Não há chamadas `logger.info` para sucesso das operações no módulo `saldo`. 🟢
- **Trilha Forense Encadeada (`ForensicAuditService`) e `ContratoAuditLog`:**
  - `consumir` emite `SALDO_CONSUMO_CICLO` (`N2`) com IP/UA (`services.py:130-146`). 🟢
  - `reabastecer` emite `SALDO_REABASTECIMENTO` (`N1`, `justificativa=motivo`) sem IP/UA (`services.py:217-228`). 🟢
  - `migrar_saldo_contratos_vencidos` emite 2 `ContratoAuditLog` + 2 eventos `N1` (`SALDO_MIGRACAO_ENVIO`, `SALDO_MIGRACAO_RECEBIMENTO`) com IP/UA (`contratos/services.py:209-252`). 🟢
  - `compensar_debito_contrato_anterior` emite 2 `ContratoAuditLog` + 2 eventos `N1` (`SALDO_COMPENSACAO_ABATIMENTO`, `SALDO_COMPENSACAO_QUITACAO`) com IP/UA (`contratos/services.py:322-365`). 🟢
  - `transferir` **não** emite `ForensicAuditService`, `ContratoAuditLog` nem grava `ip_origem`/`user_agent` (`services.py:168-186`). 🟢

## Riscos e Lacunas
- 🟢 **`ESTORNO` formal previsto (`EC-SAL-01`, `questions.md#pergunta-15.1`):** Confirmado que `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` devem possuir fluxo formal de serviço/endpoint protegido (`IsEmpresaAdmin`). *(Detalhamento específico do contrato HTTP/payload registrado como item moderado 🟡 em `_reversa_sdd/gaps.md`.)*
- 🟢 **Trava técnica de imutabilidade no Model e Admin (`EC-SAL-02`, `questions.md#pergunta-15.2`):** `HistoricoSaldo` deve bloquear `save()` (update) e `delete()`, e `HistoricoSaldoAdmin` deve bloquear edição/adição/exclusão protegendo `ip_origem`, `user_agent` e `metodo_aprovacao`.
- 🟢 **Auditoria forense N1 e IP/UA em `SaldoService.transferir` (`EC-SAL-04`, `questions.md#pergunta-15.3`):** `SaldoService.transferir` deve gravar evento em `ForensicAuditService`, `ContratoAuditLog` e registrar IP/User-Agent.
- 🟢 **Rollback completo em `ContratoService.criar_contrato` e validação HTTP 400 (`EC-SAL-03` a `EC-SAL-10`, `questions.md#pergunta-15.4`):** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar a criação do contrato via rollback completo (`ADR-007`), e entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar`, `motivo` obrigatório em `reabastecer`) devem retornar HTTP 400 padronizado.
- 🟢 **Exposição de IP/UA no `HistoricoSaldoSerializer` (`EC-SAL-09`):** `fields = "__all__"` retorna `ip_origem` e `user_agent` inclusive para usuários de cliente em `GET /api/v1/saldo/`.
