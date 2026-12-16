# Módulo `contratos` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-CNT-01 — `NameError` em runtime em `ContratoViewSet.reenviar_convite_email`
- **Evidência:** `backend/apps/contratos/views.py:1-32, 349, 360` 🟢
- **Comportamento atual:** O método `reenviar_convite_email` referencia `timedelta(days=15)` na linha 349 e `ContratoEmailNotificacaoSerializer(dest)` na linha 360, porém nem `timedelta` nem `ContratoEmailNotificacaoSerializer` estão importados em `views.py`. Qualquer chamada ao endpoint `POST /api/v1/contratos/{id}/reenviar_convite_email/` para um destinatário válido dispara `NameError` (HTTP 500 não tratado). 🟢
- **Especificação-alvo validada:** Registrado como **defeito a corrigir** importando `timedelta` e `ContratoEmailNotificacaoSerializer` (`_reversa_sdd/questions.md#pergunta-11`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (quebra total da funcionalidade de reenvio de convite de 15 dias). 🟢

### EC-CNT-02 — Divergência matemática entre o SHA-256 impresso no PDF e o `hash_final` armazenado
- **Evidência:** `backend/apps/contratos/pdf_service.py:739-751` 🟢
- **Comportamento atual:** `ExtratoPdfService.gerar_extrato_pdf` compila `pdf_preliminar` (com `hash_sha256 = "0" * 64`), calcula `hash_sha256 = sha256(pdf_preliminar)`, injeta esse hash no HTML e recompila `pdf_bytes`. Em seguida calcula `hash_final = sha256(pdf_bytes)` para gravar em `ExtratoOficialGerado.hash_sha256`, `ContratoAuditLog.documento_hash` e header `X-SHA256-Checksum`. Como o conteúdo binário mudou na segunda passagem, o hash impresso no rodapé do PDF nunca corresponde ao SHA-256 real do arquivo entregue. 🟢
- **Especificação-alvo validada:** O código impresso no PDF deve ser definido como um código de verificação/conteúdo distinto do `hash_final` SHA-256 do arquivo binário salvo em disco (`_reversa_sdd/questions.md#pergunta-13.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (invalida conferência pericial direta entre o texto impresso no PDF e o checksum do arquivo). 🟢

### EC-CNT-03 — Sobrescrita silenciosa de extratos PDF no mesmo mês e desrespeito a `periodo` no nome do arquivo
- **Evidência:** `backend/apps/contratos/pdf_service.py:655-657, 758-765` 🟢
- **Comportamento atual:** Embora o método receba `periodo` (ex.: `2026-11`), `nome_arquivo` sempre usa `agora.strftime("%m-%Y")` (`Extrato-{contrato.numero}-{MM-YYYY}.pdf`) e grava diretamente via `open(caminho_absoluto, "wb")`. Múltiplas emissões no mesmo mês (ou reprocessamentos mensais retroativos) sobrescrevem o arquivo físico anterior no disco, tornando o `hash_sha256` de registros antigos de `ExtratoOficialGerado` inconsistente com o arquivo no storage. 🟢
- **Especificação-alvo validada:** O caminho de salvamento em `MEDIA_ROOT` deve incluir timestamp/UUID para evitar sobrescrita de extratos gerados no mesmo mês (`_reversa_sdd/questions.md#pergunta-13.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média/Alta (perda de histórico físico e quebra de verificação retroativa de extratos no mesmo mês). 🟡

### EC-CNT-04 — Cobertura parcial da trilha forense N1, modo *fail-open* e duplicidade em `ContratoAuditLog`
- **Evidência:** `backend/apps/contratos/services.py:209-255, 322-367`, `forensic_service.py:168-180`, `views.py:81-88, 123-131, 153-160` 🟢
- **Comportamento atual:** Eventos críticos do ciclo de vida do contrato (`criar_contrato`, `perform_update`, `cancelar`, `concluir`, `formalizar_aceite`, `adicionar_documento`, `excluir_documento`) gravam apenas `ContratoAuditLog` legado e **não** criam elos em `ForensicAuditLog`. Já `notificar_e_auditar_migracao_saldo` e `notificar_e_auditar_compensacao_debito` criam `ContratoAuditLog` manualmente e depois chamam `ForensicAuditService.registrar_evento(...)` dentro de `try/except Exception` (*fail-open*), o que silencia falhas forenses e, em caso de sucesso, grava um segundo `ContratoAuditLog` via escrita dupla reflexa (`forensic_service.py:169-180`). 🟢
- **Especificação-alvo validada:** Estender `ForensicAuditService` (N1) para criação, edição, cancelamento, conclusão, aceite e gestão de documentos, com política *fail-closed* abortando a transação em falha forense (`_reversa_sdd/questions.md#pergunta-14.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média/Alta (lacuna na cobertura pericial de eventos contratuais e logs operacionais duplicados na migração/compensação). 🟡

### EC-CNT-05 — Falha silenciosa e risco de transação abortada em `criar_contrato` com migração/compensação
- **Evidência:** `backend/apps/contratos/services.py:48, 134-167` 🟢
- **Comportamento atual:** Dentro de `@transaction.atomic`, `criar_contrato` envolve `SaldoService.migrar_saldo_contratos_vencidos` e `SaldoService.compensar_debito_contrato_anterior` em `try/except Exception` sem savepoint (`with transaction.atomic():`). Se uma validação falhar antes de SQL, o contrato é criado silenciosamente sem executar o ajuste de saldo solicitado; se ocorrer erro de banco dentro do `SaldoService` em PostgreSQL, a transação externa fica marcada como `needs_rollback` e falha no commit subsequente. 🟢
- **Especificação-alvo validada:** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar a criação do contrato via rollback completo conforme `ADR-007` (`_reversa_sdd/questions.md#pergunta-15.4`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média/Alta (inconsistência silenciosa entre intenção do operador e saldo efetivo do contrato). 🟡

### EC-CNT-06 — Race condition e reativação indevida em `ContratoService.formalizar_aceite`
- **Evidência:** `backend/apps/contratos/services.py:435-467` 🟢
- **Comportamento atual:** `formalizar_aceite` consulta `AceiteLink` sem `select_for_update()`, permitindo que duas requisições simultâneas aprovem o mesmo link antes do commit. Além disso, não verifica se `contrato.status == StatusContrato.PENDENTE_ACEITE`: se um administrador cancelar ou suspender o contrato dentro da janela de 30 dias enquanto o `AceiteLink` não foi usado, o clique no link público reverte `contrato.status` para `ativo`. 🟢
- **Severidade / Impacto:** Média (duplicidade de notificações/logs em concorrência e bypass involuntário de cancelamento/suspensão). 🟡

### EC-CNT-07 — Exposição de tokens em `ContratoSerializer` / `reenviar_aceite` e N+1 queries
- **Evidência:** `backend/apps/contratos/serializers.py:116, 147-151, 201-235`, `views.py:52-55, 389` 🟢
- **Comportamento atual:** `ContratoSerializer` expõe `aceite_token` e `destinatarios[].token` para qualquer usuário autenticado com leitura no contrato (inclusive `CLIENTE_ANALISTA`), e `POST /reenviar_aceite/` retorna `"token"` mesmo com `settings.DEBUG = False`. Adicionalmente, `ContratoSerializer` executa 3 queries separadas em `aceite_links.order_by("-criado_em").first()` e 2 agregações em `HistoricoSaldo` por contrato serializado, gerando N+1 queries na listagem. 🟢
- **Especificação-alvo validada:** `aceite_token` e `destinatarios[].token` devem ser ocultados quando `DEBUG=False` e para perfis não administrativos (`_reversa_sdd/questions.md#pergunta-14.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (exposição de magic link de aceite/confirmação a usuários não titulares e degradação de latência na listagem). 🟡

### EC-CNT-08 — Divergência contábil de `creditos_migrados` entre `ContratoSerializer` e `obter_dados_extrato`
- **Evidência:** `backend/apps/contratos/serializers.py:213-223`, `backend/apps/contratos/services.py:554-559` 🟢
- **Comportamento atual:** `ContratoSerializer.get_creditos_migrados` soma `HistoricoSaldo` com `tipo_operacao__in=[TRANSFERENCIA_RECEBIMENTO, REABASTECIMENTO]`, enquanto `ContratoService.obter_dados_extrato` calcula `creditos_migrados` somando apenas `TRANSFERENCIA_RECEBIMENTO`. Para contratos que passaram por reabastecimento manual, a API de detalhes/extrato apresenta dois valores diferentes para `contrato.creditos_migrados` e `conciliacao.creditos_migrados`. 🟢
- **Especificação-alvo validada:** O cálculo de `creditos_migrados` deve ser unificado entre `ContratoSerializer` e `obter_dados_extrato` (`_reversa_sdd/questions.md#pergunta-13.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (inconsistência contábil visível na tela/PDF de extrato). 🟢

### EC-CNT-09 — Transições de status irrestritas em `cancelar` e `concluir`
- **Evidência:** `backend/apps/contratos/views.py:104-166` 🟢
- **Comportamento atual:** `cancelar` bloqueia apenas `status == CANCELADO` (permitindo cancelar um contrato já `CONCLUIDO`), e `concluir` bloqueia apenas `status == CONCLUIDO` (permitindo concluir um contrato `CANCELADO` ou `PENDENTE_ACEITE`). Nenhuma das ações verifica se existem pedidos ou ciclos abertos vinculados ao contrato antes do encerramento. 🟢
- **Especificação-alvo validada:** `cancelar` e `concluir` devem bloquear transições entre estados terminais (`concluido` ↔ `cancelado`) e exigir ausência de pedidos/ciclos em aberto (`_reversa_sdd/questions.md#pergunta-14.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (possibilidade de transição inválida entre estados terminais e encerramento com demandas em aberto). 🟡

### EC-CNT-10 — Assimetria de RBAC entre `EMPRESA_ADMIN`, `EMPRESA_TECNICO` e `CLIENTE_ANALISTA`
- **Evidência:** `backend/apps/contratos/views.py:60-63, 225, 262, 280, 331, 398, 433, 463, 479, 514-568` 🟢
- **Comportamento atual:** Apesar de mensagens de erro/docstrings citarem "Administrador da Empresa", as actions `atualizar_emails`, `reenviar_convite_email`, `download_documento`, `verificar_documento`, `auditar_relatorio`, `extrato_pdf`, `destinatarios_extrato` e `enviar_extrato_email` verificam `request.user.is_empresa`, liberando `EMPRESA_TECNICO`. Em contrapartida, `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` usam apenas `IsAuthenticated` + `get_queryset()`, permitindo acesso a qualquer `CLIENTE_ANALISTA` do cliente. 🟢
- **Especificação-alvo validada:** Restringir ações administrativas de e-mails, documentos e extrato a `EMPRESA_ADMIN` (retirando `EMPRESA_TECNICO`), e manter acesso de `CLIENTE_ANALISTA` a `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` do seu cliente (`_reversa_sdd/questions.md#pergunta-5.2, 5.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (superfície de acesso mais ampla do que a documentada nas mensagens de negócio). 🟡

### EC-CNT-11 — Governança ausente, filtro `ativo=False` ignorado e log duplicado no envio de extrato oficial
- **Evidência:** `backend/apps/contratos/email_service.py:1438-1487, 1527-1536`, `pdf_service.py:785-802` 🟢
- **Comportamento atual:** `obter_destinatarios_elegiveis_extrato` filtra `status=CONFIRMADO` sem exigir `ativo=True`; `enviar_extrato_oficial_email` aceita uma lista arbitrária de e-mails no payload sem validar vínculo com o contrato, não consulta `NotificacaoConfigService`, e grava `ContratoAuditLog(ENVIO_RELATORIO)` mesmo após `ExtratoPdfService.gerar_extrato_pdf` já ter gravado um `ContratoAuditLog(ENVIO_RELATORIO)` na mesma requisição `POST /enviar_extrato_email/`. 🟢
- **Especificação-alvo validada:** `NotificacaoConfigService` deve governar `enviar_extrato_oficial_email`, respeitando `ativo=True` em `ContratoEmailNotificacao` e validando destinatários vinculados (`_reversa_sdd/questions.md#pergunta-16.1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (desrespeito ao toggle de desativação de destinatário, bypass de configuração global de e-mail e log duplicado por envio). 🟡

### EC-CNT-12 — Dessincronização e ausência de checagem de expiração em `processar_recusa`
- **Evidência:** `backend/apps/contratos/email_service.py:361-391` 🟢
- **Comportamento atual:** Ao contrário de `processar_confirmacao`, o método `processar_recusa` não verifica se o token de 15 dias já expirou e não atualiza o campo JSON `contrato.emails_notificacao` (que permanece com os valores anteriores até a próxima chamada de `atualizar_emails`). 🟢
- **Severidade / Impacto:** Baixa/Média (divergência temporária entre `ContratoEmailNotificacao` e `contrato.emails_notificacao`). 🟡

### EC-CNT-13 — `TipoEventoContratoAudit.ENVIO_MENSAL_RELATORIO` declarado mas nunca emitido
- **Evidência:** `backend/apps/contratos/models.py:57`, `pdf_service.py:785-789`, `email_service.py:1529` 🟢
- **Comportamento atual:** O enum declara `ENVIO_MENSAL_RELATORIO`, mas `ExtratoPdfService.gerar_extrato_pdf` classifica qualquer `origem != MANUAL_DOWNLOAD` (inclusive `MENSAL_AUTOMATICO`) como `ENVIO_RELATORIO`, e `enviar_extrato_oficial_email` fixa `ENVIO_RELATORIO`. 🟢
- **Severidade / Impacto:** Baixa (dificulta distinguir envios mensais automáticos de envios manuais na auditoria). 🟢

### EC-CNT-14 — *Trust on first check* na verificação de integridade documental
- **Evidência:** `backend/apps/contratos/services.py:863-868` 🟢
- **Comportamento atual:** Em `ContratoDocumentoService.verificar_integridade`, se `doc.hash_sha256` estiver vazio (ex.: registro legado sem hash calculado), o serviço grava o hash atual do arquivo em disco como sendo o hash oficial e retorna `integro: true`. 🟢
- **Severidade / Impacto:** Baixa/Média (aceita o estado atual do arquivo como autêntico se não houver hash prévio). 🟡

### EC-CNT-15 — Remoção prematura de arquivo físico na exclusão de documento e upload em contrato encerrado
- **Evidência:** `backend/apps/contratos/services.py:802-807`, `views.py:168-182` 🟢
- **Comportamento atual:** `excluir_documento` apaga o arquivo físico (`doc.arquivo.delete(save=False)`) antes de `doc.delete()` e `ContratoAuditLog.objects.create(...)`; se ocorrer erro após a remoção no disco, a transação faz rollback mas o arquivo físico já foi perdido. Adicionalmente, `upload_documento` e `atualizar_emails` não bloqueiam contratos com status `cancelado` ou `concluido`. 🟢
- **Severidade / Impacto:** Baixa/Média (inconsistência potencial entre storage e banco em falha transacional). 🟡

### EC-CNT-16 — Imutabilidade física da trilha forense restrita a PostgreSQL
- **Evidência:** `backend/apps/contratos/migrations/0008_forensic_audit_trail_and_trigger.py:10-27` 🟢
- **Comportamento atual:** O trigger `trg_forensic_audit_immutable` (`BEFORE UPDATE OR DELETE`) só é criado quando `connection.vendor == "postgresql"`. Em ambientes SQLite (desenvolvimento/testes), mutações via SQL puro ou `cursor.execute` não são bloqueadas pelo SGBD, dependendo apenas das travas em `ForensicAuditLog.save/delete` e `ForensicAuditLogQuerySet.update/delete`. 🟢
- **Severidade / Impacto:** Média em SQLite / Baixa em PostgreSQL (comportamento intencional por limitação de sintaxe PL/pgSQL). 🟢

### EC-CNT-17 — Varredura síncrona `O(N)` nos endpoints globais de `/api/v1/auditoria/`
- **Evidência:** `backend/apps/contratos/views.py:717-730, 782-845`, `forensic_service.py:210-305` 🟢
- **Comportamento atual:** Tanto `GET /api/v1/auditoria/painel_integridade/` quanto `POST /api/v1/auditoria/executar_diaria/` listam todas as partições distintas e iteram por **todos** os registros de `ForensicAuditLog` recalculando dois SHA-256 canônicos por registro dentro da requisição HTTP síncrona, sem cache incremental nem fila em background. 🟢
- **Severidade / Impacto:** Baixa/Média (risco de timeout HTTP com crescimento linear da tabela `shm_forensic_audit_trail`). 🟡

### EC-CNT-18 — Modelo legado `ContratoPDF` sem endpoint ativo de upload
- **Evidência:** `backend/apps/contratos/models.py:209-216`, `serializers.py:14-19, 146`, `admin.py:4-24` 🟢
- **Comportamento atual:** O modelo `ContratoPDF` permanece registrado no Django Admin e serializado em `ContratoSerializer.pdfs`, porém não há endpoints de criação ou remoção na API REST (substituído por `ContratoDocumento` e `ExtratoOficialGerado`). 🟢
- **Severidade / Impacto:** Baixa (mantido por retrocompatibilidade). 🟢

---

## Resumo por Severidade

| Código | Título | Severidade | Evidência Principal |
|--------|--------|------------|---------------------|
| `EC-CNT-01` | `NameError` em `reenviar_convite_email` (`timedelta` / Serializer) — *defeito a corrigir* 🟢 | Alta | `views.py:349, 360` |
| `EC-CNT-02` | Código de verificação no PDF distinto de `hash_final` em disco 🟢 | Alta | `pdf_service.py:739-751` |
| `EC-CNT-03` | Timestamp/UUID no caminho do extrato PDF em `MEDIA_ROOT` 🟢 | Média/Alta | `pdf_service.py:655-657, 758-765` |
| `EC-CNT-04` | Trilha forense N1 *fail-closed* estendida a todo o ciclo contratual 🟢 | Média/Alta | `services.py:209-255, 322-367` |
| `EC-CNT-05` | Rollback completo na migração/compensação em `criar_contrato` 🟢 | Média/Alta | `services.py:48, 134-167` |
| `EC-CNT-06` | Race condition e reativação indevida em `formalizar_aceite` | Média | `services.py:435-467` |
| `EC-CNT-07` | Ocultação de tokens em `DEBUG=False` / não-admins e N+1 queries 🟢 | Média | `serializers.py:116, 201-235`, `views.py:389` |
| `EC-CNT-08` | Unificação contábil de `creditos_migrados` 🟢 | Média | `serializers.py:219`, `services.py:555-557` |
| `EC-CNT-09` | Bloqueio de transições terminais e pendências em `cancelar`/`concluir` 🟢 | Média | `views.py:104-166` |
| `EC-CNT-10` | RBAC estrito (`EMPRESA_ADMIN`; leitura mantida p/ `CLIENTE_ANALISTA`) 🟢 | Média | `views.py:225-568` |
| `EC-CNT-11` | Governança de extrato (`NotificacaoConfigService`, `ativo=True`, validação) 🟢 | Média | `email_service.py:1438-1536`, `pdf_service.py:785-802` |
| `EC-CNT-12` | `processar_recusa` não sincroniza JSON nem checa expiração | Baixa/Média | `email_service.py:361-391` |
| `EC-CNT-13` | `ENVIO_MENSAL_RELATORIO` não emitido | Baixa | `models.py:57`, `pdf_service.py:785-789` |
| `EC-CNT-14` | *Trust on first check* em `verificar_integridade` de documento | Baixa/Média | `services.py:863-868` |
| `EC-CNT-15` | Remoção física antes do commit e falta de trava em contrato encerrado | Baixa/Média | `services.py:802-807`, `views.py:168-182` |
| `EC-CNT-16` | Trigger físico `trg_forensic_audit_immutable` apenas em PostgreSQL | Média (SQLite) | `migrations/0008_*.py:10-27` |
| `EC-CNT-17` | Varredura síncrona `O(N)` em `/api/v1/auditoria/` | Baixa/Média | `views.py:717-730, 782-845` |
| `EC-CNT-18` | Modelo legado `ContratoPDF` sem endpoint de escrita | Baixa | `models.py:209-216` |
