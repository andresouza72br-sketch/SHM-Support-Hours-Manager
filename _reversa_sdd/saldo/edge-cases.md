# Módulo `saldo` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-SAL-01 — `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` sem implementação em serviço ou endpoint
- **Evidência:** `backend/apps/saldo/models.py:12, 47`, `backend/apps/saldo/services.py`, `backend/apps/saldo/views.py` 🟢
- **Comportamento atual:** Embora o livro-razão defina a opção `TipoOperacaoSaldo.ESTORNO = "estorno"` e o campo `HistoricoSaldo.operacao_original_id = UUIDField(...)` (e o `ADR-002` preveja correções via novas entradas de estorno), no legado não existe método em `SaldoService` nem endpoint em `SaldoViewSet` para estornar uma operação existente. 🟢
- **Especificação-alvo validada:** Confirmado fluxo formal de serviço/endpoint protegido para `TipoOperacaoSaldo.ESTORNO` e `operacao_original_id` (`_reversa_sdd/questions.md#pergunta-15.1`, 2026-12-16; detalhamento do contrato HTTP específico mantido como item moderado em `gaps.md`). 🟡
- **Severidade / Impacto:** Alta (endereçada na spec alvo). 🟢

### EC-SAL-02 — Ausência de trava técnica de imutabilidade em `HistoricoSaldo` e proteção incompleta no Admin
- **Evidência:** `backend/apps/saldo/models.py:14-60`, `backend/apps/saldo/admin.py:4-10`, `_reversa_sdd/adrs/002-ledger-imutavel-historico-saldo.md` 🟢
- **Comportamento atual:** No legado, `HistoricoSaldo` não sobrescreve `save()` nem `delete()`, e `HistoricoSaldoAdmin` omite `ip_origem`, `user_agent` e `metodo_aprovacao` em `readonly_fields` e não bloqueia adição/exclusão. 🟢
- **Especificação-alvo validada:** `HistoricoSaldo` deve receber trava técnica de imutabilidade em `save()`/`delete()` e bloqueio total de edição/exclusão no `HistoricoSaldoAdmin` (`_reversa_sdd/questions.md#pergunta-15.2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (garantia de livro-razão append-only). 🟢

### EC-SAL-03 — Parsing direto de `Decimal(str(...))` sem tratar `InvalidOperation` nas actions HTTP
- **Evidência:** `backend/apps/saldo/views.py:35, 43, 83, 152`, `backend/apps/core/exceptions.py:9-26` 🟢
- **Comportamento atual:** As actions `transferir`, `reabastecer`, `migrar` e `compensar_debito` executam `Decimal(str(request.data.get(...)))` diretamente sem bloco `try/except InvalidOperation` (nem serializer DRF de entrada). O envio de string não numérica (ex.: `"abc"`, `"NaN"` ou lista) dispara exceção não tratada pelo `custom_exception_handler`, retornando HTTP 500 em vez de HTTP 400. 🟢
- **Severidade / Impacto:** Média (erro 500 por payload malformado em endpoints administrativos). 🟢

### EC-SAL-04 — `SaldoService.transferir` sem captura de IP/User-Agent, auditoria forense ou notificações
- **Evidência:** `backend/apps/saldo/services.py:168-186`, `backend/apps/saldo/views.py:31-38` 🟢
- **Comportamento atual:** No legado, a action `transferir` não extrai `get_client_ip(request)` nem `get_client_user_agent(request)`, e `SaldoService.transferir` grava apenas `TransferenciaSaldo` e `HistoricoSaldo` (com `ip_origem=None`, `user_agent=None`), sem emitir `ForensicAuditService.registrar_evento`, `ContratoAuditLog` ou notificação. 🟢
- **Especificação-alvo validada:** `SaldoService.transferir` deve gravar evento em `ForensicAuditService`, `ContratoAuditLog` e registrar IP/User-Agent (`_reversa_sdd/questions.md#pergunta-15.3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média / Alta (paridade pericial garantida na spec alvo). 🟢

### EC-SAL-05 — `SaldoService.reabastecer` aceita `motivo` vazio na API e não registra IP/User-Agent
- **Evidência:** `backend/apps/saldo/views.py:40-46`, `backend/apps/saldo/services.py:190-232` 🟢
- **Comportamento atual:** Na action `POST /api/v1/saldo/reabastecer/`, `motivo` assume default `""` sem validação de obrigatoriedade, e `SaldoService.reabastecer` aceita string vazia mesmo gerando evento forense `N1` (`SALDO_REABASTECIMENTO`) com `justificativa=motivo`. Adicionalmente, `ip_origem` e `user_agent` não são coletados na view nem gravados em `HistoricoSaldo` ou no `ForensicAuditLog`. 🟢
- **Severidade / Impacto:** Média (possibilidade de crédito manual de horas sem justificativa ou metadados de origem). 🟢

### EC-SAL-06 — `migrar_saldo_contratos_vencidos` sem validação de status/vigência no serviço e `DoesNotExist` → HTTP 500
- **Evidência:** `backend/apps/saldo/services.py:24-27, 194, 247-260`, `backend/apps/saldo/views.py:75-97`, `backend/apps/contratos/models.py:62-73` 🟢
- **Comportamento atual:** Enquanto `contratos_elegiveis` filtra contratos com `status in [EXPIRADO, CONCLUIDO]` ou `data_termino < hoje`, `SaldoService.migrar_saldo_contratos_vencidos` não verifica o status/vigência da origem nem se o destino está ativo (permitindo migrar de contrato ativo ou para contrato encerrado se chamado diretamente via `POST /migrar/`). Além disso, em `_obter_par_contratos_com_lock_ordenado` e `reabastecer`, IDs de contrato inexistentes levantam `Contrato.DoesNotExist`, resultando em HTTP 500 em vez de 400/404. 🟢
- **Severidade / Impacto:** Média / Alta (divergência de regra entre listagem elegível e endpoint de execução, e HTTP 500 para ID inválido). 🟢

### EC-SAL-07 — `SaldoService.consumir` ignora `horas <= 0`, permite saldo negativo ilimitado e dispara alertas só na travessia
- **Evidência:** `backend/apps/saldo/services.py:103-162` 🟢
- **Comportamento atual:** Quando `horas <= 0`, `SaldoService.consumir` retorna `None` silenciosamente sem gravar histórico. Para `horas > 0`, não impõe limite mínimo de saldo (permitindo `contrato.saldo < 0`), e os alertas `80_porcento` e `saldo_esgotado` são disparados somente quando `saldo_anterior` estava acima do respectivo limiar (`saldo_anterior > 20%` ou `saldo_anterior > 0`). Se `horas_contratadas <= 0` ou se o contrato já estava negativo antes do consumo, nenhum novo alerta de saldo esgotado é emitido. 🟢
- **Severidade / Impacto:** Média (comportamento intencional para overuse, mas exige atenção em contratos já devedores ou sem franquia positiva). 🟢

### EC-SAL-08 — Supressão silenciosa de falhas de migração/compensação em `ContratoService.criar_contrato`
- **Evidência:** `backend/apps/contratos/services.py:129-167`, `_reversa_sdd/adrs/007-compensacao-de-debitos-e-resgate-atomico-de-saldo.md` 🟢
- **Comportamento atual:** Durante a criação de um novo contrato com resgate de saldo ou compensação de débito, no legado `ContratoService.criar_contrato` envolve as chamadas a `SaldoService` em `try/except Exception`, logando `logger.error(...)` e prosseguindo sem executar a operação financeira. 🟢
- **Especificação-alvo validada:** Falhas em `migrar_saldo_contratos_vencidos` ou `compensar_debito_contrato_anterior` devem abortar a criação do contrato via rollback completo conforme `ADR-007`, e entradas inválidas (`InvalidOperation`, `Contrato.DoesNotExist`, `quantidade <= 0` em `migrar`, `motivo` obrigatório em `reabastecer`) devem retornar HTTP 400 padronizado (`_reversa_sdd/questions.md#pergunta-15.4`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (atomicidade financeira garantida na spec alvo). 🟢

### EC-SAL-09 — Exposição de `ip_origem` e `user_agent` a clientes e `autor_nome` sem fallback em `HistoricoSaldoSerializer`
- **Evidência:** `backend/apps/saldo/serializers.py:4-11`, `backend/apps/saldo/views.py:19-29` 🟢
- **Comportamento atual:** `HistoricoSaldoSerializer` usa `fields = "__all__"`, retornando `ip_origem` e `user_agent` de operações no endpoint `GET /api/v1/saldo/` inclusive quando consultado por usuários de cliente (`CLIENTE_GERENTE` / `CLIENTE_ANALISTA`). Além disso, `autor_nome` usa `source="autor.get_full_name"`, retornando `""` quando o usuário não tem nome completo cadastrado (sem fallback para `username`). 🟢
- **Severidade / Impacto:** Baixa / Média (exposição de metadados técnicos de cliente/auditoria e string vazia no campo de autor). 🟢

### EC-SAL-10 — `quantidade` negativa em `POST /api/v1/saldo/migrar/` aciona fallback silencioso para migração total
- **Evidência:** `backend/apps/saldo/views.py:82-83`, `backend/apps/saldo/services.py:258` 🟢
- **Comportamento atual:** A view `migrar` transforma apenas `(None, "", 0, "0")` em `None`, repassando valores negativos (ex.: `"-5.00"`) ao `SaldoService.migrar_saldo_contratos_vencidos`. Lá, a expressão `Decimal(str(quantidade)) if quantidade is not None and Decimal(str(quantidade)) > 0 else c_origem.saldo` substitui silenciosamente a quantidade negativa pelo saldo total disponível em `c_origem.saldo`, executando a migração completa em vez de retornar HTTP 400. 🟢
- **Severidade / Impacto:** Média (comportamento inesperado frente a entrada negativa inválida). 🟢
