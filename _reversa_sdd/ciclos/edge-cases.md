# Módulo `ciclos` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-CIC-01 — `NameError` em `reenviar_magic_link` e `aceitar` por ausência de import de `ValidationError`
- **Evidência:** `backend/apps/ciclos/views.py:1-14, 75, 93, 119-120, 138-139, 147` 🟢
- **Comportamento atual:** As actions `reenviar_magic_link` (`L119`) e `aceitar` (`L138`) possuem blocos `except ValidationError as e:` para retornar HTTP `400`, mas `django.core.exceptions.ValidationError` nunca foi importado no topo de `views.py`. Quando `CicloService` levanta `ValidationError` (ex.: trava de +30% sem justificativa em `POST /aceitar/` ou reenvio em status `orcado`), o Python dispara `NameError: name 'ValidationError' is not defined` (HTTP `500`) em vez de HTTP `400`. Adicionalmente, `apresentar_orcamento` (`L75`), `rejeitar` (`L93`) e `recusar` (`L147`) não tratam `ValidationError` nem `decimal.InvalidOperation`. 🟢
- **Severidade / Impacto:** Alta / Crítica (defeito a corrigir — `_reversa_sdd/questions.md#pergunta-11`, 2026-12-16). 🟢

### EC-CIC-02 — Ausência total de isolamento multi-tenant (`get_queryset`) no `CicloViewSet`
- **Evidência:** `backend/apps/ciclos/views.py:15-17, 25-70`, `backend/apps/core/permissions.py:10-33` 🟢
- **Comportamento atual:** `CicloViewSet` expõe `queryset = Ciclo.objects.select_related(...).all()` sem sobrescrever `get_queryset()` para filtrar por `request.user.cliente_id` quando `!user.is_empresa`. Como `list`, `retrieve`, `create`, `update`, `partial_update` e `destroy` usam apenas o padrão global `IsAuthenticated`, qualquer usuário autenticado de um cliente consegue listar e detalhar ciclos de outros tenants (ou criar/editar/excluir ciclos de pedidos de terceiros). Nas actions `IsClienteGerente`, o acesso cruzado é barrado apenas por `has_object_permission`. 🟢
- **Especificação-alvo validada:** `CicloViewSet.get_queryset()` deve filtrar por `user.cliente_id` quando usuário de cliente, e escrita CRUD (`POST`/`PUT`/`PATCH`/`DELETE`) restrita à empresa (`_reversa_sdd/questions.md#pergunta-8.1, 8.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (vazamento de dados cross-tenant mitigado na spec alvo). 🟢

### EC-CIC-03 — Campos forenses e de estado editáveis via `PUT`/`PATCH` no `CicloSerializer`
- **Evidência:** `backend/apps/ciclos/serializers.py:29-32`, `backend/apps/ciclos/views.py:15-23` 🟢
- **Comportamento atual:** `CicloSerializer.Meta` define `fields = "__all__"` e restringe `read_only_fields` apenas a `["id", "token_acesso", "criado_em", "atualizado_em"]`. Assim, `status`, `horas_realizadas`, `apresentado_em`, `aprovado_em`, `aprovado_por`, `aprovado_ip`, `aprovado_metodo`, `aceito_em`, `aceito_por`, `aceito_ip` e `aceito_metodo` permanecem graváveis diretamente via `POST`/`PUT`/`PATCH` por qualquer usuário autenticado, sem validação de papel (`IsEmpresaUser`) no CRUD padrão. 🟢
- **Especificação-alvo validada:** `status`, `horas_realizadas`, `aprovado_*` e `aceito_*` devem ser `read_only` no `CicloSerializer` (`_reversa_sdd/questions.md#pergunta-8.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (bypass completo bloqueado na spec alvo). 🟢

### EC-CIC-04 — Ausência de guardas de estado em `CicloService` (risco de duplo aceite e duplo débito)
- **Evidência:** `backend/apps/ciclos/services.py:49-392` 🟢
- **Comportamento atual:** Métodos como `apresentar_orcamento`, `aprovar_orcamento`, `rejeitar_orcamento`, `iniciar_execucao`, `solicitar_aceite`, `aceitar_ciclo` e `recusar_aceite` não verificam o `ciclo.status` atual antes de aplicar a transição (somente `reenviar_magic_link` e `registrar_avaliacao` validam o estado prévio). Chamar `POST /api/v1/ciclos/{id}/aceitar/` duas vezes em sequência sobre o mesmo ciclo executa `SaldoService.consumir` duas vezes, debitando o saldo do contrato em duplicidade; da mesma forma, `rejeitar_orcamento` ou `recusar_aceite` podem regredir um ciclo já `aceito` sem estornar o saldo debitado. 🟢
- **Especificação-alvo validada:** Registrado como **defeito a corrigir** adicionando guardas explícitas de estado de origem em `CicloService` (`_reversa_sdd/questions.md#pergunta-11`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (corrupção financeira prevenida na spec alvo). 🟢

### EC-CIC-05 — Falta de verificação entre `acao` e `magic_link.tipo_acao` em `processar_acao`
- **Evidência:** `backend/apps/ciclos/services.py:620-675` 🟢
- **Comportamento atual:** `CicloMagicLinkService.processar_acao` valida apenas se o token não foi usado (`409`) e não expirou (`410`), mas não verifica se `acao` corresponde a `magic_link.tipo_acao` (`aprovar` ↔ `aprovacao_orcamento`, `aceitar` ↔ `aceite_ciclo`, `avaliar` ↔ `avaliacao_ciclo`). Por exemplo, um token de `AVALIACAO_CICLO` (validade estendida de até 90 dias ou `data_termino`) não consumido pode aceitar/aprovar o ciclo se enviado com `{"acao": "aceitar"}`. 🟢
- **Especificação-alvo validada:** Registrado como **defeito a corrigir** exigindo correspondência estrita entre `acao` e `magic_link.tipo_acao` (`_reversa_sdd/questions.md#pergunta-11`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (escopo de autorização garantido na spec alvo). 🟢

### EC-CIC-06 — Race condition no consumo de `CicloMagicLink` e em `aceitar_ciclo`
- **Evidência:** `backend/apps/ciclos/services.py:240-325, 575-683` 🟢
- **Comportamento atual:** Embora `processar_acao` e `aceitar_ciclo` utilizem `@transaction.atomic`, nem `CicloMagicLink` nem `Ciclo` são bloqueados com `select_for_update()` antes de checar `magic_link.usado` ou executar `SaldoService.consumir`. Duas requisições simultâneas (ex.: duplo clique rápido no Magic Link) podem ler `usado=False` antes do commit da primeira e debitar o saldo duas vezes (apenas o `Contrato` é bloqueado dentro de `SaldoService.consumir`). 🟢
- **Severidade / Impacto:** Alta (duplicação de consumo de saldo sob cliques concorrentes). 🟢

### EC-CIC-07 — `gerar_magic_link` não revoga tokens anteriores não utilizados do mesmo ciclo
- **Evidência:** `backend/apps/ciclos/services.py:14-29, 175-211` 🟢
- **Comportamento atual:** Ao chamar `reenviar_magic_link` (ou `apresentar_orcamento` após rejeição e reorçamentação), `gerar_magic_link` cria um novo `CicloMagicLink` e sobrescreve `ciclo.token_acesso`, mas deixa todos os registros `CicloMagicLink` anteriores com `usado=False` válidos até expirarem. O link antigo enviado por e-mail continua utilizável mesmo após a emissão do novo link. 🟢
- **Severidade / Impacto:** Média (múltiplos tokens ativos concorrentes para a mesma decisão). 🟢

### EC-CIC-08 — Divergência `Decimal` vs `float` na tolerância +30% e momento da trava vs ADR 008
- **Evidência:** `backend/apps/ciclos/services.py:152-171, 214-236, 553-556`, `_reversa_sdd/adrs/008-trava-tolerancia-ciclos.md:11` 🟢
- **Comportamento atual:**
  1. Em `validar_tolerancia_horas`, o cálculo usa `Decimal`: `horas_estimadas * Decimal("1.30")`. Em `obter_dados_visualizacao` (exibição do Magic Link), usa `float` e `round(horas_estimadas * 1.30, 2)`, podendo haver diferença de arredondamento binário em frações decimais.
  2. O ADR 008 descreve a intercepção da trava de +30% na submissão para aceite (`solicitar_aceite`), exigindo justificativa do técnico antes de enviar ao cliente; porém, no código real, `solicitar_aceite` não verifica horas nem recebe justificativa, sendo a trava aplicada apenas em `aceitar_ciclo` com `justificativa_excedente` enviada pelo cliente/aprovador. 🟢
- **Especificação-alvo validada:** A trava de +30% deve ser exigida **também em `solicitar_aceite`** (`_reversa_sdd/questions.md#pergunta-12.2`, 2026-12-16); a reconciliação conceitual `Q-01` vs `justificativa_excedente` permanece como item moderado em `gaps.md`. 🟢 / 🟡
- **Severidade / Impacto:** Média (alinhamento do momento da trava com `ADR-008`). 🟡

### EC-CIC-09 — `DELETE /api/v1/ciclos/{id}/` não sincroniza `Pedido.status` e `StatusCiclo.CANCELADO` sem método de serviço
- **Evidência:** `backend/apps/ciclos/models.py:25`, `backend/apps/ciclos/views.py:15-23`, `backend/apps/ciclos/services.py` 🟢
- **Comportamento atual:** `CicloViewSet` implementa `perform_create` chamando `PedidoService.sincronizar_status_pedido(ciclo.pedido)`, mas não sobrescreve `perform_destroy`. Ao excluir um ciclo via `DELETE`, o pedido pode permanecer em estado desatualizado (ex.: `em_orcamento` sem ter mais nenhum ciclo). Além disso, `StatusCiclo.CANCELADO` não possui método dedicado no `CicloService`. 🟢
- **Severidade / Impacto:** Média (sub-item `12.3` de `questions.md#pergunta-12`: fluxo formal de `StatusCiclo.CANCELADO` + `perform_destroy` sincronizando o pedido registrado como lacuna moderada em `gaps.md`). 🟡

### EC-CIC-10 — Auditoria `aprovado_por=None` / `aceito_por=None` em Magic Link e fallback de avaliador
- **Evidência:** `backend/apps/ciclos/views.py:171-173, 191`, `backend/apps/ciclos/services.py:85, 257, 349-363, 422-437` 🟢
- **Comportamento atual:** `MagicLinkCicloView` define `authentication_classes = []`, portanto `request.user` é sempre `AnonymousUser` mesmo que o cliente possua JWT válido no navegador. Consequentemente, `aprovado_por` e `aceito_por` são gravados como `None` no `Ciclo` (e `autor=None` no `HistoricoSaldo`), e para enviar o e-mail de avaliação ou registrar `AvaliacaoCiclo` o sistema recorre ao primeiro `CLIENTE_GERENTE` ativo (ou primeiro usuário ativo) do cliente, podendo atribuir a avaliação a um usuário diferente de quem clicou no link. 🟢
- **Severidade / Impacto:** Média (perda de autoria nominal em aceites via Magic Link quando há mais de um gerente no cliente). 🟢

### EC-CIC-11 — Trava de tolerância +30% ignorada quando `horas_estimadas == 0`
- **Evidência:** `backend/apps/ciclos/services.py:226-236` 🟢
- **Comportamento atual:** `validar_tolerancia_horas` condiciona o cálculo a `if horas_estimadas and horas_estimadas > 0:`. Caso um ciclo tenha sido criado com `horas_estimadas = 0.00` (default do model) e aceito sem passar por `apresentar_orcamento`, qualquer quantidade de `horas_realizadas` é debitada sem exigir `justificativa_excedente` nem gerar auditoria de exceção `N1`. 🟢
- **Severidade / Impacto:** Média (fuga da trava de tolerância se um ciclo pular a orçamentação). 🟢

### EC-CIC-12 — Mensagem de expiração hardcoded como `"7 dias"` para links de avaliação (até 90 dias)
- **Evidência:** `backend/apps/ciclos/services.py:328-336, 601-607` 🟢
- **Comportamento atual:** Quando um `CicloMagicLink` expira, `processar_acao` retorna HTTP `410` com a mensagem fixa `"... (validade de 7 dias). Solicite um novo link ou acesse o app."`, mesmo quando o token expirado é de `AVALIACAO_CICLO` (cuja validade foi configurada como `contrato.data_termino` ou `90 dias`). 🟢
- **Severidade / Impacto:** Baixa (mensagem imprecisa ao usuário final em avaliação expirada). 🟢

### EC-CIC-13 — `CicloSerializer.cliente_nome` sem fallback para PF/Razão Social e N+1 em anexos referenciados
- **Evidência:** `backend/apps/ciclos/serializers.py:25, 34-36`, `backend/apps/pedidos/serializers.py:13-21` 🟢
- **Comportamento atual:** `CicloSerializer` define `cliente_nome = serializers.CharField(source="pedido.cliente.nome_fantasia", read_only=True)`, retornando vazio/nulo para clientes PF ou PJ sem `nome_fantasia` (enquanto `CicloMagicLinkService` aplica fallback para `razao_social`). Adicionalmente, `get_anexos_referenciados` delega para `AnexoPedidoSerializer`, gerando 2 consultas extras por anexo em `RegistroSincronizacaoDrive`. 🟢
- **Severidade / Impacto:** Baixa / Média (exibição incompleta do nome do cliente PF e consultas extras em listagens). 🟢

### EC-CIC-14 — Conversor `<uuid:token>` vs fallback `.hex`, ausência de `CicloMagicLinkAdmin` e `criar_ciclo` sem uso na API
- **Evidência:** `backend/apps/ciclos/urls.py:9`, `backend/apps/ciclos/services.py:33-45, 501`, `backend/apps/ciclos/views.py:19-23`, `backend/apps/ciclos/admin.py:1-18` 🟢
- **Comportamento atual:**
  1. A URL `publico/<uuid:token>/` usa o conversor `<uuid:token>`, que rejeita strings hex sem hifens com `404` no roteamento antes mesmo de chegar a `resolver_magic_link` (que trata `token_uuid.hex`).
  2. `CicloMagicLink` não está registrado em `admin.py`, impedindo inspeção direta via Django Admin.
  3. `CicloService.criar_ciclo` (L33-45) é utilizado em testes e scripts, mas `CicloViewSet.perform_create` (L19-23) executa `serializer.save()` diretamente. 🟢
- **Severidade / Impacto:** Baixa (inconsistência menor de roteamento/admin e duplicidade de ponto de entrada de criação). 🟢
