# User Story: Central Declarativa de Notificações e Supressão para o Autor

> **Módulos Relacionados:** `notificacoes`, `accounts`, `contratos`, `frontend`  
> **ADRs / Features:** `ADR 009`, `ADR 010`, `ADR 014` (`003-nao-enviar-para-autor`, `010-separacao-calendar-log-hash-chaining`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Administrador da Empresa Prestadora (`EMPRESA_ADMIN`),  
**Quero** parametrizar centralmente os canais (`ativo_email`, `ativo_in_app`), os perfis destinatários e a supressão de auto-cópia (`nao_enviar_autor`) para os 35 eventos do sistema, além de acompanhar alertas no sininho sem auto-notificações,  
**Para que** a equipe técnica e os clientes recebam apenas comunicações pertinentes, sem ruído em caixa de entrada nem badges redundantes para quem executou a ação. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`is_empresa` / `isGerenteEmpresa`) | Acessa `/admin/configuracoes/notificacoes` (`ConfiguracoesNotificacoesPage.tsx`), edita a matriz (`PATCH /api/v1/notificacoes/configuracoes-notificacoes/{id}/`), restaura padrões (`resetar-padroes/`) e testa disparos (`testar-disparo/`). 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` (`is_empresa`) | Bloqueado no frontend pela guard `isGerenteEmpresa`, mas autorizado no backend (`check_permissions` verifica `user.is_empresa`). Recebe notificações conforme matriz e possui sininho próprio. 🟢 |
| **Usuário do Cliente / Qualquer Autenticado** | `CLIENTE_GERENTE` / `CLIENTE_ANALISTA` | Bloqueado (`403`) em `/configuracoes-notificacoes/`; gerencia apenas as próprias notificações in-app (`/api/v1/notificacoes/notificacoes/`, `marcar_lida`, `marcar_todas_lidas`). 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Resolução Declarativa de Destinatários e Supressão do Autor

```mermaid
sequenceDiagram
    autonumber
    actor Autor as Autor da Ação
    participant Svc as NotificacaoService
    participant Cfg as NotificacaoConfigService
    participant DB as SQLite (ConfiguracaoNotificacao / Notification)
    participant SMTP as E-mail Transacional (EmailMultiAlternatives)
    participant Bell as Header.tsx (Polling 10s)

    Autor->>Svc: Executa ação de negócio (ex.: cria comentário / pedido)
    Svc->>Cfg: resolver_destinatarios_evento(codigo, ..., autor=Autor)
    Cfg->>DB: Busca ConfiguracaoNotificacao (ou cria de CONFIGURACOES_PADRAO - 35 eventos)
    Cfg->>Cfg: Coleta papéis ativos + gestor_contrato + emails_cc + emails_adicionais
    opt nao_enviar_autor == True
        Cfg->>Cfg: Remove Autor dos destinatários diretos e expurga e-mail de emails_cc (case-insensitive)
    end
    Cfg-->>Svc: (enviar_email, enviar_in_app, usuarios, emails_cc_filtrados)
    Svc->>Svc: destinatarios_in_app.discard(Autor) (Invariante universal RN-08)
    Svc->>DB: Notification.bulk_create(destinatarios_in_app)
    Svc->>SMTP: Envia [SHM] {assunto} (se emails_destino não vazio)
    Autor->>Bell: GET /api/v1/notificacoes/notificacoes/ (a cada 10s)
    Bell-->>Autor: Sininho sem auto-alerta da própria ação
```

### 3.2 Passo a Passo Operacional

1. **Catálogo Declarativo (`CONFIGURACOES_PADRAO`):** O sistema mantém **7 categorias** (`autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule`) e **35 eventos** com toggles por canal (`ativo_email`, `ativo_in_app`), matriz de 6 perfis (`notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`, `notificar_gestor_contrato`, `notificar_emails_cc`), `emails_adicionais` e `nao_enviar_autor` (`backend/apps/notificacoes/config_service.py`). 🟢
2. **Governança e Trava `AUTH_MAGIC_LOGIN`:** Em `/admin/configuracoes/notificacoes` (`ConfiguracoesNotificacoesPage.tsx`), administradores editam regras via `PATCH /api/v1/notificacoes/configuracoes-notificacoes/{id}/`, testam via `POST .../testar-disparo/` ou restauram o catálogo completo em `POST .../resetar-padroes/`. O evento `AUTH_MAGIC_LOGIN` possui `bloqueado_edicao=True`, impedindo desativar `ativo_email=false` (retorna HTTP `400`) (`backend/apps/notificacoes/views.py:64-78`). 🟢
3. **Invariante Universal In-App (`RN-08`):** No despacho de notificações in-app, o usuário `autor` da ação é sempre descartado (`destinatarios_in_app.discard(autor)`), garantindo que ninguém receba badge no próprio sininho (`Header.tsx`, polling a cada `10000ms` em `GET /api/v1/notificacoes/notificacoes/`, com `marcar_lida` e `marcar_todas_lidas`). 🟢
4. **Supressão Declarativa de E-mail (`RN-09`):** Dos 35 eventos padrão, **19 eventos operacionais** nascem com `nao_enviar_autor=True` e **16 eventos** (autenticação, convites, lembretes de agenda, alertas de saldo/expiração e exclusão) com `nao_enviar_autor=False`. Quando `nao_enviar_autor=True`, `resolver_destinatarios_evento` exclui `autor` dos destinatários diretos e remove seu e-mail de `emails_cc` de forma *case-insensitive* (`config_service.py:659-699`). 🟢
5. **Alertas Periódicos de Expiração:** O comando CLI `python manage.py verificar_expiracao_contratos [--dias 30 15 7] [--forcar]` avalia contratos ativos com `data_termino` nos marcos padrão de **30, 15 e 7 dias** antes do vencimento, evitando duplicidade diária via `ContratoAuditLog` (`notificacoes/management/commands/verificar_expiracao_contratos.py:10-80`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-07 — Central Declarativa (`🟢 CONFIRMADO`):** 7 categorias, 35 eventos em `CONFIGURACOES_PADRAO`, com trava `bloqueado_edicao=True` em `AUTH_MAGIC_LOGIN`.
- **RN-08 — Sininho sem Auto-Alerta (`🟢 CONFIRMADO`):** `destinatarios_in_app.discard(autor)` independe da matriz RBAC ou do flag `nao_enviar_autor`.
- **RN-09 — Supressão de E-mail para o Autor (`🟢 CONFIRMADO`):** `nao_enviar_autor=True` remove o autor e seu e-mail em `emails_cc` (case-insensitive) (`19` com `True`, `16` com `False`).
- **Lacunas (🟢 resolvidas pela validação humana de 2026-12-16):**
  1. 🟢 **Resolvida (`questions.md#pergunta-11c`) — Paginação truncando a matriz (`EC-NOT-03`):** `ConfiguracaoNotificacaoViewSet` herda `PAGE_SIZE = 20` sem desativar paginação, enquanto `clientService.configuracoesNotificacoes.list()` usa `normalizeArray` na primeira página — truncando os **35 eventos** aos primeiros **20** (`_reversa_sdd/notificacoes/contracts.md:12, 229`).
  2. 🟢 **Resolvida (`questions.md#pergunta-5.2`: restrito a `EMPRESA_ADMIN`) — Assimetria de RBAC Backend vs. Frontend:** `ConfiguracaoNotificacaoViewSet.check_permissions` libera `user.is_empresa` (incluindo `EMPRESA_TECNICO`) na API, enquanto a rota `/admin/configuracoes/notificacoes` na SPA restringe acesso a `isGerenteEmpresa` (`_reversa_sdd/permissions.md:111-112`).
  3. 🟢 **Resolvida (`questions.md#pergunta-18.1`) — Scheduler em produção:** `docker-compose.prod.yml` não declara serviço cron/beat para executar periodicamente `verificar_expiracao_contratos` (`_reversa_sdd/domain.md:191`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Invariante do sininho in-app (autor nunca recebe auto-notificação)
Dado que um usuário autenticado dispara uma ação notificável (ex.: cria comentário ou pedido)
Quando NotificacaoService processa o evento mesmo com seu papel habilitado na matriz
Então o sistema descarta o autor de destinatarios_in_app
E nenhuma notificação referente à própria ação aparece em GET /api/v1/notificacoes/notificacoes/ para esse usuário.

# Cenário 2: Supressão de e-mail para o autor inclusive em emails_cc (case-insensitive)
Dado que o evento COMENTARIO_CRIADO possui nao_enviar_autor=true e o e-mail "Tecnico@Empresa.com" está em emails_cc
Quando o usuário com e-mail "tecnico@empresa.com" publica um novo comentário
Então resolver_destinatarios_evento remove o autor dos destinatários diretos e expurga "Tecnico@Empresa.com" de emails_cc
E o usuário não recebe cópia por e-mail da própria mensagem.

# Cenário 3: Edição na matriz e proteção bloqueado_edicao em AUTH_MAGIC_LOGIN
Dado que o administrador acessa /admin/configuracoes/notificacoes
Quando envia PATCH /api/v1/notificacoes/configuracoes-notificacoes/{id}/ alterando nao_enviar_autor ou canais de PEDIDO_CRIADO
Então a API persiste a alteração e retorna HTTP 200
Mas se tentar enviar ativo_email=false para o evento AUTH_MAGIC_LOGIN (bloqueado_edicao=true)
Então a API rejeita a alteração com HTTP 400 Bad Request.

# Cenário 4: Marcação de leitura no sininho e bloqueio RBAC para clientes
Dado que um usuário possui notificações não lidas no sininho
Quando ele aciona POST /api/v1/notificacoes/notificacoes/{id}/marcar_lida/ ou marcar_todas_lidas/
Então a API retorna HTTP 200 atualizando lida=true apenas para notificações de request.user
E se um usuário de perfil CLIENTE_GERENTE ou CLIENTE_ANALISTA tentar acessar /api/v1/notificacoes/configuracoes-notificacoes/, a API retorna HTTP 403 Forbidden.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/notificacoes/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/notificacoes/requirements.md) e [_reversa_sdd/notificacoes/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/notificacoes/contracts.md)
  - [_reversa_sdd/adrs/009-central-declarativa-notificacoes.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/009-central-declarativa-notificacoes.md), [_reversa_sdd/adrs/010-supressao-notificacoes-autor.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/010-supressao-notificacoes-autor.md), [_reversa_sdd/adrs/014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/014-desacoplamento-painel-hash-chaining-e-governanca-notificacoes.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/notificacoes/config_service.py`, `backend/apps/notificacoes/services.py`, `backend/apps/notificacoes/views.py`, `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py`
  - `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx`, `frontend/src/components/layout/Header.tsx`
