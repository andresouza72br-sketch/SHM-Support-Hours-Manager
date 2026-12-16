# Módulo `accounts` — Casos Extremos e Edge Cases

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Catálogo de Casos Extremos

### EC-ACC-01 — Race condition no consumo concorrente do Magic Link
- **Evidência:** `backend/apps/accounts/services.py:187-203` 🟢
- **Comportamento atual:** `AuthService.verificar_magic_login` lê `PasswordlessLoginToken` sem `transaction.atomic()` nem `select_for_update()`, valida `if token_obj.usado:` em memória e depois chama `token_obj.save(...)`. Duas requisições simultâneas com o mesmo token válido podem ambas passar pela checagem antes do `save` e emitir dois pares de tokens JWT. 🟢
- **Especificação-alvo validada:** Deve executar dentro de `transaction.atomic()` com `select_for_update()` garantindo uso único estrito sob concorrência (`_reversa_sdd/questions.md#pergunta-2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Média (violação da garantia estrita de uso único sob concorrência). 🟢

### EC-ACC-02 — Token UUID malformado em `POST /api/v1/auth/magic-link/verify/`
- **Evidência:** `backend/apps/accounts/models.py:56`, `backend/apps/accounts/services.py:187` 🟢
- **Comportamento atual:** O campo `token` é `UUIDField`, mas `verificar_magic_login` executa `PasswordlessLoginToken.objects.select_related("user").filter(token=token_str).first()` sem validar previamente o formato UUID de `token_str`. Uma string não-UUID (ex.: `"abc"`) dispara `django.core.exceptions.ValidationError` no ORM antes de chegar ao `if not token_obj: return 404`. 🟢
- **Especificação-alvo validada:** Deve validar o formato UUID previamente e retornar HTTP `404` para UUID malformado (`_reversa_sdd/questions.md#pergunta-2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Baixa (`custom_exception_handler` já converte `DjangoValidationError` em HTTP `400 Bad Request` com `detail` em `backend/apps/core/exceptions.py:13-20` e `backend/config/settings.py:196`, evitando HTTP 500; spec alvo padroniza HTTP `404`). 🟢

### EC-ACC-03 — Usuário desativado entre a solicitação e o uso do Magic Link
- **Evidência:** `backend/apps/accounts/services.py:126, 187-213` 🟢
- **Comportamento atual:** `solicitar_magic_login` filtra `is_active=True`, mas `verificar_magic_login` não revalida `user.is_active` ao consumir o token dentro da janela de 15 minutos, emitindo JWT para conta recém-desativada (embora o SimpleJWT valide `is_active` na autenticação subsequente das rotas protegidas). 🟢
- **Especificação-alvo validada:** Deve bloquear explicitamente `user.is_active=False` no consumo do Magic Link (`_reversa_sdd/questions.md#pergunta-2`, 2026-12-16). 🟢
- **Severidade / Impacto:** Baixa/Média (emissão indevida de token de refresh/access durante janela curta). 🟢

### EC-ACC-04 — Risco de `dev_simulated_token:` se `DEBUG=True` em produção
- **Evidência:** `backend/apps/accounts/services.py:31-39` 🟢
- **Comportamento atual:** Se `settings.DEBUG` for `True`, qualquer requisição com `credential="dev_simulated_token:<email>"` ignora validação OAuth2 do Google e autentica diretamente qualquer usuário ativo cadastrado cujo e-mail seja informado. 🟢
- **Severidade / Impacto:** Crítica em caso de configuração incorreta (`DEBUG=True` em ambiente exposto). 🟢

### EC-ACC-05 — Exposição do UUID do Magic Link na resposta HTTP em `DEBUG=True`
- **Evidência:** `backend/apps/accounts/views.py:88` 🟢
- **Comportamento atual:** Em `DEBUG=True`, `POST /api/v1/auth/magic-link/request/` retorna `"token": str(token_obj.token)` no JSON de resposta para facilitar QA/testes locais, permitindo login sem acesso ao e-mail; em `DEBUG=False`, retorna `null`. 🟢
- **Severidade / Impacto:** Crítica se `DEBUG=True` for mantido em ambiente de produção/staging acessível externamente. 🟢

### EC-ACC-06 — Exposição multi-tenant na listagem `GET /api/v1/auth/users/`
- **Evidência:** `backend/apps/accounts/views.py:34, 41-44` 🟢
- **Comportamento atual:** No legado, qualquer usuário autenticado (incluindo `CLIENTE_GERENTE` e `CLIENTE_ANALISTA`) pode listar **todos** os usuários cadastrados na plataforma (`User.objects.select_related("cliente").all()`), expondo nomes, e-mails, telefones, papéis e vínculo de empresas concorrentes. 🟢
- **Especificação-alvo validada:** O isolamento multi-tenant é requisito obrigatório (`RF-07`), filtrando por `request.user.cliente` quando usuário de cliente (ou restringindo listagem global a `IsEmpresaUser`) (`_reversa_sdd/questions.md#pergunta-1`, 2026-12-16). 🟢
- **Severidade / Impacto:** Alta (quebra de isolamento entre clientes/tenants corrigida na spec alvo). 🟢

### EC-ACC-07 — Enumeração de e-mails válidos nas rotas públicas de autenticação
- **Evidência:** `backend/apps/accounts/services.py:81-86, 88-92, 127-128` 🟢
- **Comportamento atual:** `POST /magic-link/request/` retorna HTTP 404 explícito informando que o e-mail não está cadastrado (ou está inativo), e `POST /google/` distingue explicitamente `user_not_found` de `user_inactive`. Isso permite sondagem de contas válidas e ativas por atacantes não autenticados. 🟢
- **Severidade / Impacto:** Média (decisão consciente de UX B2B para orientar usuário sem cadastro, porém aumenta superfície de enumeração). 🟡

### EC-ACC-08 — Falha silenciosa de entrega SMTP no Magic Link
- **Evidência:** `backend/apps/accounts/services.py:171-176` 🟢
- **Comportamento atual:** `msg.send(fail_silently=True)` dentro de `try/except` faz com que falhas de rede/SMTP sejam apenas logadas no servidor, enquanto a API devolve HTTP 200 informando que o link foi emitido. Em produção (`DEBUG=False`), o usuário não recebe o e-mail nem erro visual para tentar novamente. 🟢
- **Severidade / Impacto:** Média (falso positivo de envio de e-mail para o usuário final). 🟢

### EC-ACC-09 — Biblioteca `google-auth` ausente no runtime
- **Evidência:** `backend/apps/accounts/services.py:8-15, 41-42` 🟢
- **Comportamento atual:** Caso `google-auth` não esteja instalado no ambiente Python (e `credential` não use o prefixo simulado em `DEBUG`), o login Google falha graciosamente em runtime com HTTP 500 e mensagem explicativa, sem impedir o boot do Django nem o uso de `/token/` e Magic Link. 🟢
- **Severidade / Impacto:** Baixa (degradação isolada ao método de login Google). 🟢

### EC-ACC-10 — Fallback silencioso no Google Access Token
- **Evidência:** `backend/apps/accounts/services.py:50-65` 🟢
- **Comportamento atual:** Quando `id_token.verify_oauth2_token` falha (seja por token inválido ou por ter sido enviado um Access Token), uma segunda chamada síncrona é feita a `https://www.googleapis.com/oauth2/v3/userinfo` com timeout de 10s, aumentando a latência de respostas `400` para tokens corrompidos/expirados. Exceções dessa segunda tentativa são ignoradas (`except Exception: pass`) e reportam apenas a exceção original de `verify_oauth2_token`. 🟢
- **Severidade / Impacto:** Baixa (latência adicional de até 10s em falhas e mascaramento de eventual erro de rede com o endpoint `userinfo`). 🟢

### EC-ACC-11 — Múltiplos Magic Links ativos simultâneos
- **Evidência:** `backend/apps/accounts/services.py:130-135` 🟢
- **Comportamento atual:** Solicitar um novo Magic Link cria um novo `PasswordlessLoginToken` sem invalidar tokens anteriores não utilizados do mesmo usuário. Todos os tokens emitidos nos últimos 15 minutos permanecem válidos até o primeiro consumo de cada um. 🟢
- **Severidade / Impacto:** Baixa (comportamento funcional se o usuário clicar duas vezes em "Solicitar link"). 🟡

### EC-ACC-12 — Assimetria na sincronização de perfil Google (`avatar_url` vs. nome)
- **Evidência:** `backend/apps/accounts/services.py:98-109` 🟢
- **Comportamento atual:** `avatar_url` é sempre sobrescrito pela URL `picture` retornada pelo Google quando diferente, enquanto `first_name` e `last_name` são preenchidos **somente** se estiverem vazios no banco do SHM (`not user.first_name`). Assim, customizações manuais de `avatar_url` no banco são perdidas no próximo login Google, mas edições de nome são preservadas. 🟢
- **Severidade / Impacto:** Baixa (impacto apenas cosmético caso se adote upload próprio de avatar no futuro). 🟢
