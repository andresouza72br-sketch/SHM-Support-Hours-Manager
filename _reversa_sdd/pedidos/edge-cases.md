# Módulo `pedidos` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-PED-01 — Vínculo cross-tenant de `contrato` na criação e edição de pedido
- **Evidência:** `backend/apps/pedidos/views.py:48-55`, `backend/apps/pedidos/services.py:34-40, 63-76`, `backend/apps/pedidos/serializers.py:62-77` 🟢
- **Comportamento atual:** `PedidoDetailSerializer` aceita qualquer `contrato` válido existente no banco e `PedidoService.criar_pedido` resolve `cliente = usuario.cliente` (quando `usuario.is_cliente`) sem verificar se `contrato.cliente_id == cliente.id`. Da mesma forma, `PUT`/`PATCH` permite reatribuir `contrato` para um contrato de outro cliente (`cliente` é `read_only`, mas `contrato` não é). 🟢
- **Especificação-alvo validada:** Na criação/edição de pedido por usuário de cliente, rejeitar `contrato` cujo `contrato.cliente_id != user.cliente_id` (`_reversa_sdd/questions.md#pergunta-7.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta / Crítica (vazamento cross-tenant mitigado na spec alvo). 🟢

### EC-PED-02 — Criação de pedido em contrato inativo, em rascunho, vencido ou cancelado
- **Evidência:** `backend/apps/pedidos/services.py:44-76`, `backend/apps/pedidos/serializers.py:62-77` 🟢
- **Comportamento atual:** Nenhuma verificação é feita sobre `contrato.status` (ex.: `rascunho`, `aguardando_aceite`, `vencido`, `cancelado`) no código legado. 🟢
- **Especificação-alvo validada:** Permitir abertura de novos pedidos **apenas** em contratos com status `ativo` (`_reversa_sdd/questions.md#pergunta-7.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (abertura em contratos não aceitos ou encerrados bloqueada na spec alvo). 🟢

### EC-PED-03 — Permissividade excessiva em `PUT`, `PATCH` e `DELETE` no `PedidoViewSet`
- **Evidência:** `backend/apps/pedidos/views.py:31-37`, `backend/apps/pedidos/serializers.py:74-77` 🟢
- **Comportamento atual:** `PedidoViewSet` herda `ModelViewSet` usando apenas a permissão global `IsAuthenticated`, sem bloquear mutações após encerramento. 🟢
- **Especificação-alvo validada:** Nenhum papel pode executar `PUT`/`PATCH`/`DELETE` em pedidos (nem `adicionar_anexos`) após conclusão (`concluido`) ou cancelamento (`cancelado`) (`_reversa_sdd/questions.md#pergunta-7.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (imutabilidade pós-encerramento garantida na spec alvo). 🟢

### EC-PED-04 — Execução síncrona bloqueante em `POST /sincronizar_storage/` e omissão de anexos sem registro
- **Evidência:** `backend/apps/pedidos/views.py:98-116`, `backend/apps/core/storage/sync.py:14-90` 🟢
- **Comportamento atual:** Diferentemente do `post_save` (que agenda em thread via `transaction.on_commit`), `PedidoViewSet.sincronizar_storage` invoca `_executar_sincronizacao_em_thread(str(reg.id))` **diretamente de forma síncrona** dentro da requisição HTTP. Além disso, se um `AnexoPedido` não possuir `RegistroSincronizacaoDrive` prévio (`reg is None`, por exemplo, caso o `post_save` tenha falhado), o loop `if reg:` simplesmente o ignora em vez de chamar `agendar_sincronizacao_arquivo`. 🟢
- **Severidade / Impacto:** Alta (bloqueio de worker WSGI/timeout HTTP em pedidos com vários anexos de até 25 MB, e impossibilidade de recuperar anexos órfãos via API). 🟢

### EC-PED-05 — `StatusPedido.CANCELADO` inalcançável pela sincronização e promoção indevida para `CONCLUIDO`
- **Evidência:** `backend/apps/pedidos/models.py:21`, `backend/apps/pedidos/services.py:134-135`, `backend/apps/pedidos/serializers.py:77` 🟢
- **Comportamento atual:** Em `sincronizar_status_pedido`, a condição `elif not ciclos.exclude(status__in=[StatusCiclo.ACEITO, StatusCiclo.CANCELADO]).exists():` atribui `StatusPedido.CONCLUIDO` mesmo quando **todos** os ciclos vinculados estão com status `cancelado` (e nenhum `aceito`). 🟢
- **Especificação-alvo validada:** Quando todos os ciclos de um pedido estiverem em `cancelado`, `sincronizar_status_pedido` deve transicionar o pedido para `StatusPedido.CANCELADO` (`_reversa_sdd/questions.md#pergunta-7.4`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média / Alta (pedidos inteiramente cancelados passam a refletir `cancelado` na spec alvo). 🟢

### EC-PED-06 — Descarte silencioso de pedidos `cancelado` no Kanban e ausência de paginação
- **Evidência:** `backend/apps/pedidos/views.py:142-158` 🟢
- **Comportamento atual:** O dicionário `kanban_data` contempla apenas 6 chaves (`aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`); pedidos com `status == "cancelado"` são silenciosamente ignorados (`if st in kanban_data:`). Adicionalmente, `kanban` ignora `pagination_class` e serializa todos os pedidos do tenant (incluindo todos os `concluido` históricos) em uma única resposta JSON. 🟢
- **Severidade / Impacto:** Média (degradação progressiva de latência e payload no endpoint `/kanban/` com o crescimento do histórico de pedidos concluídos). 🟢

### EC-PED-07 — Race condition e quebra de ordenação acima de 9.999 pedidos/mês em `gerar_protocolo()`
- **Evidência:** `backend/apps/pedidos/services.py:12-31`, `backend/apps/pedidos/models.py:30` 🟢
- **Comportamento atual:** `gerar_protocolo()` lê `Pedido.objects.filter(protocolo__startswith=prefixo).order_by("-protocolo").values_list("protocolo", flat=True).first()` sem `select_for_update()` nem lock de sequência. Duas criações simultâneas podem gerar o mesmo `candidato`, causando `IntegrityError` na constraint `unique=True` de `Pedido.protocolo`. Além disso, caso o volume mensal ultrapasse `9999` (`OSYYYYMM10000`, 14 caracteres), a ordenação lexicográfica decrescente retorna `"OSYYYYMM9999"` antes de `"OSYYYYMM10000"`, forçando o loop `while` a executar `N` queries sequenciais extras. 🟢
- **Severidade / Impacto:** Média (falha intermitente de `IntegrityError` sob concorrência na abertura simultânea de pedidos). 🟢

### EC-PED-08 — Race condition no teto de 10 anexos em `adicionar_anexos_ao_pedido()`
- **Evidência:** `backend/apps/pedidos/services.py:96-117` 🟢
- **Comportamento atual:** `total_atual = pedido.anexos.count()` lê a contagem atual sem bloquear a linha do `Pedido` (`select_for_update()`). Duas requisições concorrentes de `POST /{id}/adicionar_anexos/` para um pedido com 7 anexos enviando 3 arquivos cada podem ambas passar pela validação `7 + 3 <= 10` e persistir 13 anexos. 🟢
- **Severidade / Impacto:** Baixa / Média (violação do limite de 10 anexos por pedido sob uploads paralelos). 🟢

### EC-PED-09 — Consultas N+1 (2N queries) em `AnexoPedidoSerializer`
- **Evidência:** `backend/apps/pedidos/serializers.py:13-21`, `backend/apps/pedidos/views.py:78-96` 🟢
- **Comportamento atual:** Os métodos `get_drive_status` e `get_drive_url` executam, cada um, uma query separada em `RegistroSincronizacaoDrive.objects.filter(origem_modelo="pedidos.AnexoPedido", origem_id=str(obj.id)).first()`. Em um pedido com 10 anexos, `GET /pedidos/{id}/` ou `GET /pedidos/{id}/status_storage/` executa 20 consultas extras desnecessárias ao banco. 🟢
- **Severidade / Impacto:** Média (sobrecarga evitável no SQLite sob carga concorrente, ampliando risco de lock). 🟡

### EC-PED-10 — Engolimento silencioso de exceções no `post_save` / `post_delete` e re-disparo em updates
- **Evidência:** `backend/apps/pedidos/models.py:91-134` 🟢
- **Comportamento atual:** `disparar_sincronizacao_anexo_pedido` não verifica `if created:` e envolve todo o cálculo `SHA-256` + agendamento no Drive em `except Exception: pass`. Se ocorrer erro de I/O, permissão ou banco na criação de `RegistroSincronizacaoDrive`, nenhum log é emitido e o anexo permanece sem `hash_sha256` ou sem registro de sync até execução manual do comando `sincronizar_storage_drive`. O mesmo `except Exception: pass` ocorre na remoção física do arquivo em `post_delete`. 🟢
- **Severidade / Impacto:** Média (falhas silenciosas de integridade forense e lixo órfão no disco da VPS). 🟢

### EC-PED-11 — Adição de anexos permitida em pedidos `concluido` ou `cancelado`
- **Evidência:** `backend/apps/pedidos/views.py:61-76`, `backend/apps/pedidos/services.py:97-117` 🟢
- **Comportamento atual:** `adicionar_anexos` não valida `pedido.status`, permitindo anexar novos arquivos em pedidos já encerrados (`concluido` ou `cancelado`). 🟢
- **Especificação-alvo validada:** Nenhum papel pode executar `adicionar_anexos` após `concluido` ou `cancelado` (`_reversa_sdd/questions.md#pergunta-7.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Baixa / Média (alteração de evidências após conclusão/cancelamento bloqueada na spec alvo). 🟢

### EC-PED-12 — Validação de uploads baseada apenas em extensão e permissão de arquivos `.svg`
- **Evidência:** `backend/apps/core/validators.py:9-62` 🟢
- **Comportamento atual:** `validar_arquivo_anexo` inspeciona apenas `os.path.splitext(nome)` e `arquivo.size`, sem checar magic bytes / MIME real do conteúdo. Um executável renomeado para `.pdf` é aceito; além disso, `"svg"` consta em `EXTENSOES_PERMITIDAS`, podendo conter scripts embutidos caso seja servido diretamente no mesmo domínio pelo Nginx sem `Content-Disposition: attachment`. 🟢
- **Severidade / Impacto:** Média (risco potencial de Stored XSS via `.svg` e spoofing de extensão). 🟡

### EC-PED-13 — `status_storage` reporta `"sincronizado"` para pedidos sem anexos e `sincronizar_status_pedido` sem lock
- **Evidência:** `backend/apps/pedidos/views.py:86-96`, `backend/apps/pedidos/services.py:120-141` 🟢
- **Comportamento atual:** Em `status_storage`, `todos_sincronizados = all(...) if anexos_data else True` retorna `status_geral: "sincronizado"` mesmo quando `total_anexos == 0`. Em `sincronizar_status_pedido`, a leitura de `Ciclo.objects.filter(pedido=pedido)` seguida de `pedido.save(...)` não bloqueia a linha do `Pedido`, permitindo overwrite de status caso dois ciclos sejam atualizados simultaneamente. 🟢
- **Severidade / Impacto:** Baixa (semântica ambígua para 0 anexos e corrida rara entre atualizações paralelas de ciclos). 🟢

### EC-PED-14 — Query param `?contrato=` ignora tokens inválidos silenciosamente e migration `0002` tem nome enganoso
- **Evidência:** `backend/apps/pedidos/views.py:121-129`, `backend/apps/pedidos/migrations/0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py:16-36` 🟢
- **Comportamento atual:** Caso o cliente envie `?contrato=abc`, `ids` fica vazio e `if ids:` não aplica filtro algum, retornando todos os pedidos sem erro HTTP 400. Adicionalmente, o nome da migration `0002_remove_pedido_contrato_...` sugere remoção de `contrato`, embora a operação de remoção não esteja presente no arquivo e o campo `Pedido.contrato` permaneça ativo no schema. 🟢
- **Severidade / Impacto:** Baixa (comportamento inesperado em query inválida e potencial confusão para desenvolvedores lendo o histórico de migrations). 🟢
