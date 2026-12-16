# Módulo `clientes` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-CLI-01 — Race condition na formalização simultânea do Magic Link de aprovação
- **Evidência:** `backend/apps/clientes/services.py:35-76` 🟢
- **Comportamento atual:** `ClienteService.formalizar_aceite` executa dentro de `@transaction.atomic`, mas consulta `ClienteAceiteLink` sem `select_for_update()`. Duas requisições concorrentes no mesmo milissegundo podem ler `link.usado == False`, aprovar duas vezes e disparar notificações duplicadas antes da confirmação da primeira transação. 🟢
- **Severidade / Impacto:** Média (duplicidade de notificações e sobrescrita de metadados de aprovação). 🟡

### EC-CLI-02 — Reativação indevida de cliente `suspenso` ou `inativo` via link antigo
- **Evidência:** `backend/apps/clientes/services.py:39-66` 🟢
- **Comportamento atual:** `formalizar_aceite` valida apenas `link.usado` e `link.data_expiracao`, sem verificar se `cliente.status == StatusCliente.PENDENTE_APROVACAO`. Se um administrador alterar manualmente o cliente para `suspenso` ou `inativo` dentro da janela de 7 dias enquanto houver um link não usado, o clique posterior no link público reverte o status do cliente para `ativo`. 🟢
- **Severidade / Impacto:** Média (bypass involuntário de bloqueio administrativo durante janela de 7 dias). 🟡

### EC-CLI-03 — Exposição do `aceite_token` em produção e para perfis não administrativos
- **Evidência:** `backend/apps/clientes/serializers.py:67, 130-132`, `backend/apps/clientes/views.py:227` 🟢
- **Comportamento atual:** No legado, `ClienteSerializer` inclui `aceite_token` para qualquer usuário autenticado com leitura no cliente (inclusive `CLIENTE_ANALISTA`), e `POST /api/v1/clientes/{id}/reenviar_aprovacao/` retorna `"token": str(aceite_link.token)` incondicionalmente mesmo com `settings.DEBUG = False`. 🟢
- **Especificação-alvo validada:** Ocultar `aceite_token` e `token` quando `settings.DEBUG = False` e restringir para não expor a perfis não administrativos (`CLIENTE_ANALISTA`) (`_reversa_sdd/questions.md#pergunta-3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média/Alta (permite que um `CLIENTE_ANALISTA` consulte o token e aprove o cadastro em nome do gestor sem acesso ao e-mail corporativo). 🟢

### EC-CLI-04 — Endpoint `sincronizar_drive` acessível a `CLIENTE_ANALISTA`
- **Evidência:** `backend/apps/clientes/views.py:40-43, 54-66` 🟢
- **Comportamento atual:** No legado, `sincronizar_drive` não consta em `get_permissions()` como `IsEmpresaAdmin` e exige apenas `IsAuthenticated`, liberando `CLIENTE_ANALISTA`. 🟢
- **Especificação-alvo validada:** `POST /api/v1/clientes/{id}/sincronizar_drive/` deve exigir `IsEmpresaAdmin` (`_reversa_sdd/questions.md#pergunta-3`, 2026-12-16). 🟢
- **Severidade / Impacto:** Baixa/Média (exposição de ação administrativa de infraestrutura cloud a perfil operacional). 🟢

### EC-CLI-05 — `EMPRESA_TECNICO` liberado como gerente em `_check_cliente_gerente_access`
- **Evidência:** `backend/apps/clientes/views.py:41-42, 233-239` 🟢
- **Comportamento atual:** No legado, `_check_cliente_gerente_access` autoriza `request.user.is_empresa` (que inclui `EMPRESA_TECNICO`), permitindo que técnicos internos criem/editem/desativem usuários de clientes, alterem dados de perfil em `atualizar_perfil` e troquem o e-mail de compartilhamento do Google Drive. 🟢
- **Especificação-alvo validada:** Ações administrativas da empresa em `clientes` devem ser restritas a `EMPRESA_ADMIN`, retirando esse acesso de `EMPRESA_TECNICO` (`_reversa_sdd/questions.md#pergunta-5`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (assimetria de RBAC entre edição padrão do cliente e actions customizadas). 🟢

### EC-CLI-06 — Ausência de unicidade para `cnpj` e `cpf`
- **Evidência:** `backend/apps/clientes/models.py:63, 69`, `backend/apps/clientes/serializers.py:142-164` 🟢
- **Comportamento atual:** No legado, os campos `cnpj` e `cpf` são indexados (`db_index=True`), mas não possuem `unique=True` nem checagem de duplicidade no `ClienteSerializer.validate()`. 🟢
- **Especificação-alvo validada:** `cnpj` (PJ) e `cpf` (PF) devem possuir restrição de unicidade (`unique=True` / validação de domínio) para impedir múltiplos cadastros com o mesmo documento (`_reversa_sdd/questions.md#pergunta-4`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (risco de fragmentação de contratos, saldo de horas e pastas do Drive em cadastros duplicados). 🟢

### EC-CLI-07 — Validação de dígito verificador ausente no nível do modelo (`Cliente.clean()`)
- **Evidência:** `backend/apps/clientes/models.py:132-146`, `backend/apps/clientes/serializers.py:154-162` 🟢
- **Comportamento atual:** `Cliente.clean()` verifica apenas se `razao_social`/`cnpj` (PJ) ou `nome_completo`/`cpf` (PF) estão preenchidos, delegando a chamada a `validar_cnpj` e `validar_cpf` exclusivamente ao `ClienteSerializer.validate()`. Persistências via Django Admin, fixtures ou ORM direto aceitam documentos matematicamente inválidos. 🟢
- **Severidade / Impacto:** Baixa (somente contornável fora da API REST). 🟢

### EC-CLI-08 — Bypass de validação de formato em `atualizar_perfil`
- **Evidência:** `backend/apps/clientes/views.py:247-268` 🟢
- **Comportamento atual:** `atualizar_perfil` itera por uma lista fixa de 15 campos aplicando `setattr(cliente, campo, request.data.get(campo))` e chama `cliente.save()` diretamente sem passar por `ClienteSerializer`. Valores inválidos para `email_contato`, strings acima do `max_length` ou `cor_primaria_hex` fora de padrão HEX não passam por validação prévia do DRF (podendo gerar erro de banco/truncamento ou dados malformados), enquanto `emails_notificacao_padrao` é silenciosamente ignorado se não for `list` (ex.: string JSON em `multipart/form-data`). 🟢
- **Severidade / Impacto:** Média (especialmente em uploads `multipart/form-data` com logo + lista de e-mails). 🟡

### EC-CLI-09 — Comportamento divergente em falhas SMTP no cadastro vs. reenvio
- **Evidência:** `backend/apps/clientes/views.py:179-184, 219-222`, `backend/apps/clientes/email_service.py:123-128, 265-270` 🟢
- **Comportamento atual:** Em `perform_create`, se `enviar_email_aprovacao_cliente` retornar `False`, o erro é apenas logado e o cliente é criado normalmente (HTTP 201). Já em `reenviar_aprovacao`, `email_enviado=False` dispara `ValidationError` (HTTP 400). De forma análoga, em `POST /usuarios/` e `reenviar_convite`, falha SMTP retorna HTTP 201/200 com `"email_enviado": false`. 🟢
- **Severidade / Impacto:** Baixa (comportamento funcional para não perder o cadastro, mas assimétrico na sinalização de erro ao operador). 🟢

### EC-CLI-10 — Política mista *fail-closed* vs. *fail-open* entre exclusão e aceite
- **Evidência:** `backend/apps/clientes/services.py:117-118, 184-210` 🟢
- **Comportamento atual:** Na exclusão de cliente, falha ao gravar `ForensicAuditService` (nível `N1`) propaga exceção e executa rollback completo da transação (*fail-closed*). Já na formalização de aceite, falha ao resolver/enviar notificações de `CLIENTE_CADASTRO_CONFIRMADO` é capturada em `try/except` com `logger.warning` (*fail-open*), mantendo o cliente aprovado. 🟢
- **Severidade / Impacto:** Baixa (decisão coerente de priorização entre trilha forense N1 e notificação secundária). 🟢

### EC-CLI-11 — Colaboradores órfãos e agendamentos não verificados na exclusão de cliente
- **Evidência:** `backend/apps/clientes/services.py:140-151, 231`, `backend/apps/accounts/models.py:23-30` 🟢
- **Comportamento atual:** `excluir_cliente` impede exclusão apenas quando há `contratos` ou `pedidos`, sem verificar `agendamentos` (`apps.schedule`) ou vínculos de `User`. Como `User.cliente` usa `on_delete=models.SET_NULL`, colaboradores vinculados ao cliente excluído permanecem com `is_active=True` e `cliente=None` (ficando sem escopo em `ClienteViewSet.get_queryset()`). 🟡
- **Severidade / Impacto:** Média (possível erro de cascata em `schedule` se `Agendamento.cliente` tiver `PROTECT`, ou contas de usuários órfãs ativas após exclusão do cliente). 🟡

### EC-CLI-12 — Retorno HTTP 400 em vez de 404 para `user_id` inexistente em ações de `/usuarios/`
- **Evidência:** `backend/apps/clientes/views.py:325-327, 361-363, 381-383` 🟢
- **Comportamento atual:** Em `usuario_detail`, `reenviar_convite` e `alternar_status`, quando `User.objects.filter(id=user_id, cliente=cliente).first()` retorna `None`, a view lança `rest_framework.exceptions.ValidationError` (HTTP 400) em vez de `NotFound` (HTTP 404). Além disso, se `user_id` não for numérico, a consulta pode levantar `ValueError` no ORM. 🟢
- **Severidade / Impacto:** Baixa (divergência de semântica REST; sem impacto de segurança por já checar `cliente=cliente`). 🟢

### EC-CLI-13 — Reenvio de convite para colaborador desativado e acúmulo de tokens de 48h
- **Evidência:** `backend/apps/clientes/services.py:312-329`, `backend/apps/clientes/views.py:354-374` 🟢
- **Comportamento atual:** `reenviar_convite` não verifica se `target_user.is_active` é `True`, e `reenviar_convite_usuario` cria um novo `PasswordlessLoginToken` de 48h sem invalidar convites anteriores não usados do mesmo usuário. No legado, como `AuthService.verificar_magic_login` não revalidava `user.is_active`, um link emitido para usuário inativo podia gerar JWT. 🟢
- **Especificação-alvo validada:** `AuthService.verificar_magic_login` deve bloquear explicitamente `user.is_active=False` no consumo (`_reversa_sdd/questions.md#pergunta-2`, 2026-12-16); a invalidação prévia de convites anteriores permanece como melhoria recomendada. 🟢
- **Severidade / Impacto:** Baixa/Média (mitigada pela exigência de revalidação de `is_active` no consumo do token). 🟢

### EC-CLI-14 — Assimetria de auditoria na troca de `email_google_drive` via `PATCH` vs. `trocar_email_drive`
- **Evidência:** `backend/apps/clientes/views.py:68-141, 187-202` 🟢
- **Comportamento atual:** Alterar o e-mail do Drive pelo endpoint dedicado `POST /trocar_email_drive/` grava `ClienteAuditLog(ALTERACAO)` e notifica todos os `EMPRESA_ADMIN` ativos (sem excluir o próprio autor da notificação, diferente de `excluir_cliente`). Já alterar `email_google_drive` via `PUT`/`PATCH /api/v1/clientes/{id}/` (`perform_update`) sincroniza o Drive silenciosamente sem gravar `ClienteAuditLog` nem enviar notificações. 🟢
- **Severidade / Impacto:** Baixa/Média (lacuna de rastreabilidade caso a rotação ocorra pela tela de edição padrão do cliente). 🟡

### EC-CLI-15 — Tipos de evento declarados em `TipoEventoClienteAudit` sem emissão
- **Evidência:** `backend/apps/clientes/models.py:19-23`, `backend/apps/clientes/services.py:172`, `backend/apps/clientes/views.py:98` 🟢
- **Comportamento atual:** O enum `TipoEventoClienteAudit` declara `CRIACAO`, `ALTERACAO`, `APROVACAO` e `EXCLUSAO`, mas somente `EXCLUSAO` e `ALTERACAO` (restrita à troca de e-mail do Drive) são gravados em `ClienteAuditLog`; criação de cliente e aprovação por Magic Link não criam registros nessa tabela. 🟢
- **Severidade / Impacto:** Baixa (funcionalidade parcial do log cadastral). 🟢
