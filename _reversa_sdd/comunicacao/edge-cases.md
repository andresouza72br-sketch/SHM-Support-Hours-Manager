# Módulo `comunicacao` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-COM-01 — Usuário não-empresa com `cliente_id=None` enxerga todos os comentários na listagem
- **Evidência:** `backend/apps/comunicacao/views.py:47-48` 🟢
- **Comportamento atual:** O filtro multi-tenant executa `if not user.is_empresa and user.cliente_id: qs = qs.filter(ciclo__pedido__cliente_id=user.cliente_id)`. Caso exista um usuário autenticado com `is_empresa == False` e `cliente_id is None`, a condição falha e `get_queryset()` não aplica `qs.none()`, expondo comentários de todos os clientes. 🟢
- **Severidade / Impacto:** Alta (`qs.none()` obrigatório para não-empresa com `cliente_id=None` na spec alvo — `_reversa_sdd/questions.md#pergunta-9.1`, 2026-12-16). 🟢

### EC-COM-02 — Ausência de validação de ownership no `POST` (IDOR entre tenants) e permissão de comentário órfão
- **Evidência:** `backend/apps/comunicacao/serializers.py:64-76`, `backend/apps/comunicacao/views.py:47-48, 56-66` 🟢
- **Comportamento atual:** `ComentarioSerializer` aceita `ciclo`, `tarefa` e `parent` diretamente sem validar se o `ciclo` ou o comentário pai pertence ao `cliente_id` do usuário cliente autenticado, nem exige que ao menos `ciclo` ou `tarefa` seja informado. 🟢
- **Especificação-alvo validada:** O `POST /comentarios/` deve validar ownership do `ciclo` (impedindo IDOR entre clientes) e correspondência `comentario.ciclo == parent.ciclo` (`_reversa_sdd/questions.md#pergunta-9.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (risco de IDOR e inconsistência referencial mitigados na spec alvo). 🟢

### EC-COM-03 — Divergência entre `default="curtir"` no model e `"like"` hardcoded na API/serializer/frontend
- **Evidência:** `backend/apps/comunicacao/models.py:120`, `backend/apps/comunicacao/migrations/0004_alter_reacaocomentario_options_and_more.py:29-31`, `backend/apps/comunicacao/views.py:91`, `backend/apps/comunicacao/services.py:49`, `backend/apps/comunicacao/serializers.py:33-46`, `frontend/src/api/client.ts:386` 🟢
- **Comportamento atual:** A migration `0004` alterou `ReacaoComentario.tipo` para `default="curtir"`, porém `ComentarioViewSet.reagir`, `ComentarioService.toggle_reacao`, `BaseComentarioSerializer.get_user_reacted()` e `clientService.comunicacao.reagir` usam `"like"`. 🟢
- **Especificação-alvo validada:** Adotar **curtida única** por usuário/comentário, unificando para o tipo canônico `"like"` usado pela API/frontend e alinhando o default do model (`_reversa_sdd/questions.md#pergunta-9.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (contrato unificado na spec alvo). 🟢

### EC-COM-04 — Reconversão duplicada em `converter_em_tarefa` e `InvalidOperation` sem tratamento (HTTP 500)
- **Evidência:** `backend/apps/comunicacao/services.py:68-93`, `backend/apps/comunicacao/views.py:104-116` 🟢
- **Comportamento atual:** `converter_em_tarefa` não verifica se `comentario.tarefa_convertida` já está preenchido, e `Decimal(str(horas_estimadas))` (`services.py:78`) não captura `InvalidOperation`, gerando HTTP 500. 🟢
- **Especificação-alvo validada:** Bloquear reconversão duplicada em `converter_em_tarefa` e tratar `InvalidOperation` em `horas_estimadas` retornando HTTP 400 (`_reversa_sdd/questions.md#pergunta-9.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (duplicação e erro 500 evitados na spec alvo). 🟢

### EC-COM-05 — Respostas com profundidade >= 2 invisíveis na listagem padrão e sem validação de ciclo do `parent`
- **Evidência:** `backend/apps/comunicacao/models.py:21-28`, `backend/apps/comunicacao/views.py:45-46`, `backend/apps/comunicacao/serializers.py:49-65` 🟢
- **Comportamento atual:** No legado, `ComentarioViewSet.get_queryset()` filtra `parent__isnull=True` na ação `list` e `RespostaComentarioSerializer` é flat (1 nível, sem campo `respostas`), ocultando respostas com profundidade >= 2 na listagem padrão. 🟢
- **Especificação-alvo validada:** Comentários com profundidade >= 2 **devem ser exibidos na árvore padrão**, com validação `comentario.ciclo == parent.ciclo` (`_reversa_sdd/questions.md#pergunta-9.1, 9.4`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (visibilidade completa da thread na árvore padrão). 🟢

### EC-COM-06 — Silenciamento total de exceções (`except Exception: pass`) e re-disparo em todo `post_save` nos signals de `AnexoComentario`
- **Evidência:** `backend/apps/comunicacao/models.py:51-99` 🟢
- **Comportamento atual:** Os signals `disparar_sincronizacao_anexo_comentario` e `remover_arquivo_fisico_anexo_comentario` envolvem cálculo de hash, resolução de `cliente`, agendamento no Drive e remoção de arquivo local em `except Exception: pass`, ocultando falhas sem gerar logs. Além disso, `post_save` não checa `if created:` (reagendando sincronização a cada `save()` do anexo), e se um anexo for excluído antes de a thread assíncrona concluir o upload e gravar `gdrive_file_id` em `RegistroSincronizacaoDrive`, o expurgo no Drive não será agendado (`models.py:87-92`). 🟢
- **Severidade / Impacto:** Média / Alta (melhoria recomendada: substituir `except Exception: pass` por logging estruturado e integrar à fila durável de `core`, `questions.md#pergunta-18.2`). 🟡

### EC-COM-07 — `IsAuthorOrReadOnly` bloqueia moderação administrativa (`EMPRESA_ADMIN`) via API REST
- **Evidência:** `backend/apps/comunicacao/views.py:10-24, 68` 🟢
- **Comportamento atual:** No legado, `IsAuthorOrReadOnly.has_object_permission` verifica estritamente `obj.autor_id == request.user.id`, sem exceção para `EMPRESA_ADMIN` ou `is_superuser`. 🟢
- **Especificação-alvo validada:** O papel `EMPRESA_ADMIN` **deve ter permissão de moderação** para editar/excluir comentários e remover anexos de terceiros via API REST (`_reversa_sdd/questions.md#pergunta-6`, 2026-12-16). 🟢
- **Severidade / Impacto:** Baixa / Média (moderação administrativa habilitada na spec alvo). 🟢

### EC-COM-08 — Edição (`PUT`/`PATCH`) não aceita novos anexos e `AnexoComentarioSerializer` omite `hash_sha256`
- **Evidência:** `backend/apps/comunicacao/views.py:56-66`, `backend/apps/comunicacao/serializers.py:5-10`, `backend/apps/comunicacao/models.py:42` 🟢
- **Comportamento atual:** Somente `perform_create` lê `request.FILES` (`arquivos`/`anexos`); chamadas `PUT` ou `PATCH` não processam uploads adicionais (novos anexos exigem novo comentário ou uso do Django Admin). Além disso, embora `AnexoComentario.hash_sha256` seja calculado e armazenado no banco, `AnexoComentarioSerializer` expõe apenas `["id", "nome_original", "tamanho", "url", "criado_em"]`. 🟢
- **Severidade / Impacto:** Baixa (restrição funcional de edição de anexos e omissão do digest SHA-256 na API). 🟢

### EC-COM-09 — Concorrência sem lock em `toggle_reacao`, `ReacaoComentario` fora do Admin e `ReacaoComentarioSerializer` órfão
- **Evidência:** `backend/apps/comunicacao/services.py:49-65`, `backend/apps/comunicacao/admin.py:1-21`, `backend/apps/comunicacao/serializers.py:13-19` 🟢
- **Comportamento atual:** `ComentarioService.toggle_reacao` não utiliza `@transaction.atomic` nem tratamento de `IntegrityError` em `get_or_create`: dois cliques simultâneos do mesmo usuário podem colidir na constraint `unique_together = ("comentario", "autor", "tipo")`. No módulo, `ReacaoComentarioSerializer` está implementado mas não é referenciado por nenhuma view, e `ReacaoComentario` não está registrado no Django Admin. 🟢
- **Severidade / Impacto:** Baixa (risco eventual de `IntegrityError` em duplo clique concorrente). 🟢

### EC-COM-10 — `Comentario.texto` `TextField(max_length=4000)` sem constraint no DB e fallback `"geral"` sem notificação quando `ciclo` é nulo
- **Evidência:** `backend/apps/comunicacao/models.py:20`, `backend/apps/core/storage/paths.py:37-55`, `backend/apps/notificacoes/services.py:125-127` 🟢
- **Comportamento atual:** Em Django/SQLite/PostgreSQL, `TextField(max_length=4000)` aplica validação no nível de formulário/serializer DRF (`400 Bad Request` se > 4000 chars na API), mas não cria constraint de tamanho na coluna do banco. Quando `comentario.ciclo` é `None` (ex.: comentário vinculado apenas a `tarefa` sem ciclo ou totalmente avulso), `caminho_anexo_comentario` grava o arquivo em `clientes/geral/ciclos/geral/{ano}/{nome}` e `NotificacaoService.notificar_novo_comentario` só notifica se `comentario.tarefa` possuir `ciclo` (retornando `None` se ambos forem nulos). 🟢
- **Severidade / Impacto:** Baixa (comportamento de fallback seguro no storage e na notificação). 🟢
