# Módulo `core` — Casos Extremos e Lacunas

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

---

### EC-CORE-01 — Bug de precedência `and`/`or` em `IsEmpresaUser` e fail-open em `IsClienteGerente.has_object_permission`
- **Evidência:** `backend/apps/core/permissions.py:10-32` 🟢
- **Comportamento atual:**
  1. Em `IsEmpresaUser.has_permission` (`permissions.py:11-15`), a expressão `(request.user and request.user.is_authenticated and request.user.role in ("EMPRESA_ADMIN", "EMPRESA_TECNICO") or request.user.is_staff)` não possui parênteses agrupando `role in (...) or request.user.is_staff`. Embora em `AnonymousUser` `is_staff` seja `False`, qualquer usuário com `is_staff=True` e `is_authenticated=False` (ou custom user mockado) contornaria a checagem de `is_authenticated`, além de `is_superuser` não estar explicitamente contemplado (diferentemente de `IsEmpresaAdmin` na linha 7). 🟢
  2. Em `IsClienteGerente.has_object_permission` (`permissions.py:24-32`), se `request.user.role == "CLIENTE_GERENTE"` e o objeto `obj` não possuir atributo `pedido` nem `cliente_id`, o método executa `return True` na linha 31 (**fail-open**), permitindo acesso irrestrito caso a classe seja aplicada a um modelo sem esses atributos. 🟢
- **Severidade / Impacto:** Alta — **Spec alvo (`questions.md#pergunta-5.1`, 2026-12-16):** corrigir `core/permissions.py` para *fail-closed* (precedência `and`/`or`, incluir `is_superuser` em `IsEmpresaUser` e `return False` em `IsClienteGerente.has_object_permission`). 🟢

---

### EC-CORE-02 — Cache `LocMemCache` por worker em `ConfiguracaoBranding`, ausência de validação hex e contorno via `QuerySet.delete()`
- **Evidência:** `backend/apps/core/models.py:152-227`, `backend/config/settings.py` (sem bloco `CACHES`), `backend/apps/core/serializers.py:66` 🟢
- **Comportamento atual:**
  1. `ConfiguracaoBranding.get_instancia()` armazena a instância em `django.core.cache.cache` com timeout de `3600s` (`1h`) e `save()` chama `cache.delete("shm_configuracao_branding")` (`models.py:189-216`). Como `settings.py` não configura `CACHES` compartilhado (ex.: Redis), o Django usa `LocMemCache` por processo: em produção com múltiplos workers Gunicorn, apenas o worker que processou o `PATCH /api/v1/admin/branding/` invalida seu cache local, mantendo os demais workers com branding antigo por até 1 hora. 🟢
  2. `cor_primaria_hex` (`models.py:152-156`) é um `CharField(max_length=7)` sem regex/validador `#RRGGBB`, aceitando strings arbitrárias via API administrativa. 🟢
  3. `ConfiguracaoBranding.save()` força `self.id = 1` mas não chama `self.full_clean()`, e o bloqueio de exclusão (`def delete()` pass na linha 192-194) protege apenas `instance.delete()`, não impedindo `ConfiguracaoBranding.objects.all().delete()`. 🟢
- **Severidade / Impacto:** Média / Alta em produção multi-worker — **Spec alvo (`questions.md#pergunta-19.1`, 2026-12-16):** adotar cache compartilhado (Redis) e validação hex para `ConfiguracaoBranding`. 🟢

---

### EC-CORE-03 — Upload de `.svg` sem sanitização XSS e validação de anexos apenas por extensão nominal
- **Evidência:** `backend/apps/core/validators.py:9-62, 107-144` 🟢
- **Comportamento atual:**
  1. Tanto `EXTENSOES_PERMITIDAS` (`validators.py:13`) quanto `EXTENSOES_IMAGEM_BRANDING` (`validators.py:107`) aceitam arquivos `.svg`. Em `validar_imagem_branding()` (`validators.py:134-144`), a verificação com Pillow ocorre apenas para `{"png", "jpg", "jpeg", "webp"}`, de modo que um `.svg` contendo `<script>` ou event handlers maliciosos passa sem sanitização e pode ser servido em `/media/` (Stored XSS se aberto diretamente no navegador). 🟢
  2. `validar_arquivo_anexo()` inspeciona somente a extensão extraída de `arquivo.name` e `arquivo.size` (`validators.py:42-62`), sem validar MIME real ou assinatura binária (*magic bytes*), permitindo que um executável renomeado para `.pdf` ou `.png` passe pela validação. 🟢
- **Severidade / Impacto:** Alta — **Spec alvo (`questions.md#pergunta-18.3`, 2026-12-16):** sanitizar uploads `.svg` contra XSS (ou remover da whitelist) e validar MIME/magic bytes reais. 🟢

---

### EC-CORE-04 — Duplicação de `calcular_hash_sha256`, threads daemon sem fila durável e expurgo fora de `on_commit`
- **Evidência:** `backend/apps/core/utils.py:23-80`, `backend/apps/core/storage/paths.py:58-85`, `backend/apps/core/storage/sync.py:14-162`, `backend/apps/core/models.py:31-32` 🟢
- **Comportamento atual:**
  1. Existem duas funções `calcular_hash_sha256` distintas no módulo: `apps.core.utils.calcular_hash_sha256` (suporta `bytes`, `str` path, `.chunks()`, `.read()`) e `apps.core.storage.paths.calcular_hash_sha256` (suporta apenas `bytes` ou file-like com `.read()`). 🟢
  2. `agendar_sincronizacao_arquivo()` usa `threading.Thread(..., daemon=True)` (`sync.py:129-131`) em vez de fila persistente. Se o processo WSGI/ASGI reiniciar durante o upload, o `RegistroSincronizacaoDrive` fica preso no status `SINCRONIZANDO` (`sync.py:24-26`) — e o comando `sincronizar_storage_drive --apenas-erros` filtra apenas `ERRO` e `PENDENTE` (`sincronizar_storage_drive.py:106`), exigindo `--forcar` ou execução sem `--apenas-erros` para recuperar registros presos em `SINCRONIZANDO`. 🟢
  3. `RegistroSincronizacaoDrive` usa `objects.get_or_create(origem_modelo=..., origem_id=...)` (`sync.py:106-117`) sem `UniqueConstraint` no banco (apenas `Index` em `models.py:58`), sujeito a duplicidade sob concorrência. 🟢
  4. `agendar_expurgo_arquivo_drive()` inicia a thread imediatamente (`sync.py:161-162`) sem `transaction.on_commit`: caso a transação que excluiu o anexo sofra rollback, o arquivo no Google Drive já terá sido apagado. 🟢
- **Severidade / Impacto:** Média / Alta — **Spec alvo (`questions.md#pergunta-18.2`, 2026-12-16):** migrar threads daemon para fila durável / job de recuperação para `SINCRONIZANDO` e unificar `calcular_hash_sha256`. 🟢

---

### EC-CORE-05 — `MagicMock` importado em produção, renovação OAuth2 sem cache e fragilidades no `GoogleDriveStorageService`
- **Evidência:** `backend/apps/core/storage/google_drive_service.py:47, 62-119, 213, 266, 311, 417-465` 🟢
- **Comportamento atual:**
  1. `_tem_credenciais_configuradas()` importa `unittest.mock.MagicMock` em código de produção para detectar mocks de teste (`google_drive_service.py:63-65`). 🟢
  2. `_obter_sessao_autenticada()` executa `load_dotenv()` e realiza `POST https://oauth2.googleapis.com/token` a cada chamada de método (`google_drive_service.py:75-118`) sem cache em memória do `access_token` até expirar. 🟢
  3. `obter_service_account_email()` possui `"proj.eng.sw@gmail.com"` como fallback hardcoded quando `GOOGLE_DRIVE_REFRESH_TOKEN` está definido (`google_drive_service.py:46-47`), acoplando o código a uma conta específica. 🟢
  4. As buscas `q` em `obter_ou_criar_pasta_raiz` e `obter_ou_criar_subpasta` (`google_drive_service.py:213, 311`) interpolam `self.root_folder_name` e `nome_subpasta` diretamente entre aspas simples sem escapar `'`, podendo quebrar a query se houver apóstrofo. 🟢
  5. `obter_ou_criar_pasta_cliente` nomeia pastas como `"{cliente.id} - {identificador}"` (`google_drive_service.py:266`), divergindo da especificação conceitual descrita em `ADR-015` (`"[SHM] {Nome} (ID: {id})"`). 🟢
  6. `trocar_email_compartilhamento()` revoga o e-mail antigo antes de conceder acesso ao novo (`google_drive_service.py:439-450`): se a concessão falhar por erro transitório de rede, o cliente fica temporariamente sem acesso no Drive até reexecução. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-19.1`, 2026-12-16):** remover `unittest.mock.MagicMock` em produção, cachear `access_token` OAuth2 e parametrizar e-mail corporativo padrão. 🟢

---

### EC-CORE-06 — Fragilidades e acoplamento inverso nos comandos CLI e divergência de versão da API
- **Evidência:** `backend/apps/core/management/commands/*.py`, `backend/config/urls.py:14`, `backend/config/settings.py:212` 🟢
- **Comportamento atual:**
  1. `seed_demo_data.py` não possui guarda contra execução acidental em produção (`DEBUG=False`), sobrescreve senhas (`admin123`, `tecnico123`, `cliente123`), cria `CT-2025-0099` em duplicidade (`seed_demo_data.py:309, 383`) e imprime no resumo final `gerente.acme` / `analista.acme` (`seed_demo_data.py:603-604`) quando os usernames criados são `cligerente` / `clianalista` (`seed_demo_data.py:111, 127`). 🟢
  2. `autorizar_google_drive.py` usa atributos de classe mutáveis em `OAuthCallbackHandler` (`auth_code`, `error`), escuta em `http://localhost:{porta}/` (`120s` timeout) e reescreve diretamente o arquivo `.env` (`autorizar_google_drive.py:10-56, 180-205`). 🟢
  3. `sincronizar_storage_drive.py` inventaria apenas `AnexoPedido` e `AnexoComentario` (`sincronizar_storage_drive.py:36-96`), não realizando backfill automático de `ExtratoOficialGerado` ou `ContratoDocumento`. 🟢
  4. Os comandos em `core/management/commands/` importam diretamente models e services de `clientes`, `contratos`, `pedidos`, `comunicacao`, `accounts`, `ciclos`, `tarefas`, `saldo` e `notificacoes`, criando acoplamento circular/inverso de `core` para os apps de domínio. 🟢
  5. `config/urls.py:14` reporta `"version": "2.6.0"` enquanto `SPECTACULAR_SETTINGS["VERSION"]` em `config/settings.py:212` ainda permanece em `"2.3.0"`. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-18.2, 19.1`, 2026-12-16):** trava de ambiente em `seed_demo_data`, padronização da versão `2.6.0` e inclusão de `ExtratoOficialGerado`/`ContratoDocumento` no backfill de `sincronizar_storage_drive`. 🟢

---

### EC-CORE-07 — `custom_exception_handler` oculta traceback em `DEBUG=True` e `get_client_ip` confia cegamente em `X-Forwarded-For`
- **Evidência:** `backend/apps/core/exceptions.py:9-28`, `backend/apps/core/utils.py:1-12` 🟢
- **Comportamento atual:**
  1. `custom_exception_handler` captura qualquer exceção não tratada pelo DRF e retorna `{"detail": "Ocorreu um erro interno no servidor."}` (HTTP 500) mesmo quando `settings.DEBUG=True`, ocultando detalhes em desenvolvimento local (embora registre `logger.error(..., exc_info=True)`). 🟢
  2. `get_client_ip()` retorna o primeiro endereço da lista `HTTP_X_FORWARDED_FOR` sem validar se a requisição veio de um proxy reverso confiável (`nginx.prod.conf`), permitindo que um cliente malicioso envie cabeçalho `X-Forwarded-For` forjado registrado em trilhas de auditoria (`ContratoAuditLog`, `ForensicAuditLog`, `ClienteAuditLog`). 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-19.1`, 2026-12-16):** política de `HTTP_X_FORWARDED_FOR` confiável e exibição controlada de erros em `DEBUG=True`. 🟢

---

### EC-CORE-08 — Invariantes sensíveis da canonicalização RFC 8785 (`canonical_json.py`)
- **Evidência:** `backend/apps/core/canonical_json.py:8-80`, `_reversa_sdd/adrs/011-trilha-auditoria-forense-hash-chaining-rfc8785.md` 🟢
- **Comportamento atual:**
  1. `_normalize_canonical_value()` formata qualquer `Decimal` com `f"{val:.2f}"` (`canonical_json.py:21-22`), arredondando/truncando valores que eventualmente possuam mais de 2 casas decimais. 🟢
  2. `datetime` é serializado via `.isoformat()` (`canonical_json.py:23-24`) sem normalização prévia para UTC — diferenças entre `+00:00` e `-03:00` produzem hashes distintos. 🟢
  3. Há uma assimetria intencional entre `canonical_json_dumps({})` (que retorna `"{}"`) e `sha256_canonical_json({})` (que retorna `EMPTY_PAYLOAD_HASH`, ou seja, `sha256(b"")`, `canonical_json.py:38-39, 59-60`). Qualquer verificador independente (como o script Python/TS do `LogHashChainingPage`) precisa reproduzir exatamente essas 3 regras para não acusar falso rompimento de cadeia. 🟢
- **Severidade / Impacto:** Baixa / Crítica em evolução (qualquer alteração quebra retroativamente a validação matemática da trilha forense histórica). 🟡

---

## Resumo de Severidade

| ID | Título Resumido | Severidade | Status |
|----|-----------------|------------|--------|
| `EC-CORE-01` | Precedência `and`/`or`, `is_superuser` e *fail-closed* em `permissions.py` | Alta | 🟢 Validado (`#5.1`) |
| `EC-CORE-02` | Cache compartilhado (Redis) e validação hex em `ConfiguracaoBranding` | Média / Alta | 🟢 Validado (`#19.1`) |
| `EC-CORE-03` | Sanitização `.svg` contra XSS e validação MIME/magic bytes | Alta | 🟢 Validado (`#18.3`) |
| `EC-CORE-04` | Fila durável (`SINCRONIZANDO`) e unificação de `calcular_hash_sha256` | Média / Alta | 🟢 Validado (`#18.2`) |
| `EC-CORE-05` | Remoção `MagicMock`, cache OAuth2 e parametrização de e-mail | Média | 🟢 Validado (`#19.1`) |
| `EC-CORE-06` | Trava `seed_demo_data`, backfill completo e versão `2.6.0` | Média | 🟢 Validado (`#18.2, #19.1`) |
| `EC-CORE-07` | Erro controlado em `DEBUG=True` e `X-Forwarded-For` confiável | Média | 🟢 Validado (`#19.1`) |
| `EC-CORE-08` | Invariantes rígidas de `canonical_json.py` (`:.2f`, `isoformat`, `EMPTY_PAYLOAD_HASH`) | Crítica (evolução) | 🟡 Invariante |
