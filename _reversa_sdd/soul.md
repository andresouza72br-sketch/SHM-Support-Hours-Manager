# Alma do Sistema

> Síntese executiva do projeto **SHM — Support Hours Manager**, gerada por `reversa-extract-soul` em `2026-12-15`.  
> Base: `.reversa/context/surface.json` + amostragem leve de domínio (`models.py`, `settings.py`, `PRODUCT.md`, `README.md`) + `git log`.

## 1. Propósito

O **SHM (Support Hours Manager)** é uma plataforma web B2B que gerencia contratos de horas técnicas, ordens de serviço, ciclos de atendimento, agendamentos de suporte e rastreabilidade contábil e pericial (`🟢 CONFIRMADO` em `PRODUCT.md` e `backend/config/urls.py`). Destina-se a consultorias e prestadoras de serviços de TI (gestores, administradores e equipe técnica) e aos seus clientes tomadores de serviço Pessoa Física ou Jurídica (`🟢 CONFIRMADO` em `backend/apps/clientes/models.py` e `PRODUCT.md`). Resolve a opacidade na apuração de esforço técnico e o atrito na aprovação de escopos ao fracionar pedidos em ciclos orçados individualmente, debitar o saldo contratual apenas após o aceite formal do cliente via aplicativo ou Magic Link sem login, e registrar movimentações em ledger imutável e trilha forense encadeada (`🟢 CONFIRMADO` em `backend/apps/ciclos/models.py`, `backend/apps/saldo/models.py` e `backend/apps/contratos/models.py`; foco em consultorias de TI `🟡 INFERIDO` a partir de `PRODUCT.md`).

## 2. Entidades centrais

Critério aplicado: entidades presentes em `backend/apps/*/models.py` que concentram chaves estrangeiras entre módulos, sustentam os fluxos principais da API ou governam os ativos centrais do sistema.

1. **`Cliente`** (`backend/apps/clientes/models.py`) — Representa o tomador de serviços (Pessoa Física ou Pessoa Jurídica), com dados cadastrais, aprovação via Magic Link (`ClienteAceiteLink`) e vínculo com pasta corporativa no Google Drive (`🟢 CONFIRMADO`).
   - Relacionamentos: `Cliente --1:N--> Contrato`, `Cliente --1:N--> Pedido`, `Cliente --1:N--> User`, `Cliente --1:N--> Agendamento`, `Cliente --1:N--> ForensicAuditLog` (`🟢 CONFIRMADO`).
2. **`Contrato`** (`backend/apps/contratos/models.py`) — Representa o acordo de horas contratadas, vigência, carência, aditivos/renovações (`contrato_referencia`), saldo disponível, horas consumidas, documentos e extratos oficiais PDF (`🟢 CONFIRMADO`).
   - Relacionamentos: `Cliente --1:N--> Contrato`, `Contrato --1:N--> Contrato` (aditivos), `Contrato --1:N--> Pedido`, `Contrato --1:N--> HistoricoSaldo`, `Contrato --1:N--> ForensicAuditLog` (`🟢 CONFIRMADO`).
3. **`Pedido`** (`backend/apps/pedidos/models.py`) — Representa a Ordem de Serviço (protocolo único) aberta sob um contrato, com assunto, descrição, prioridade, status e anexos (`AnexoPedido`) (`🟢 CONFIRMADO`).
   - Relacionamentos: `Cliente --1:N--> Pedido`, `Contrato --1:N--> Pedido`, `Pedido --1:N--> Ciclo`, `Pedido --1:N--> HistoricoSaldo`, `Pedido --1:N--> TimelineEvent`, `Pedido --1:N--> Agendamento` (`🟢 CONFIRMADO`).
4. **`Ciclo`** (`backend/apps/ciclos/models.py`) — Representa a unidade atômica de atendimento (Corretiva, Evolutiva, Preventiva, Análise, Consultoria, Treinamento ou Teste), com orçamento em horas estimadas, execução em horas realizadas, operador responsável, Magic Links e avaliação de satisfação (`AvaliacaoCiclo`) (`🟢 CONFIRMADO`).
   - Relacionamentos: `Pedido --1:N--> Ciclo`, `User --1:N--> Ciclo` (operador/aprovador/aceitador), `Ciclo --1:N--> Tarefa`, `Ciclo --1:N--> Comentario`, `Ciclo --1:1--> AvaliacaoCiclo`, `Ciclo --N:M--> AnexoPedido` (`🟢 CONFIRMADO`).
5. **`Tarefa`** (`backend/apps/tarefas/models.py`) — Representa o apontamento operacional e a entrega executada dentro de um ciclo por um operador técnico (`🟢 CONFIRMADO`).
   - Relacionamentos: `Ciclo --1:N--> Tarefa`, `User --1:N--> Tarefa`, `Tarefa --1:N--> Comentario`, `Tarefa --1:N--> Agendamento` (`🟢 CONFIRMADO`).
6. **`HistoricoSaldo`** (`backend/apps/saldo/models.py`) — Representa o lançamento imutável no ledger contábil de horas (consumo, transferência, reabastecimento ou estorno), registrando quantidade, saldo resultante e metadados de origem (`🟢 CONFIRMADO`).
   - Relacionamentos: `Contrato --1:N--> HistoricoSaldo`, `Pedido --0..1:N--> HistoricoSaldo`, `Ciclo --0..1:N--> HistoricoSaldo`, `User --0..1:N--> HistoricoSaldo` (`🟢 CONFIRMADO`).
7. **`User`** (`backend/apps/accounts/models.py`) — Representa o ator autenticado no sistema (administrador, gerente, técnico ou usuário vinculado a um cliente), suportando login por senha, Magic Login (`PasswordlessLoginToken`) e Google OAuth2 (`🟢 CONFIRMADO`).
   - Relacionamentos: `Cliente --0..1:N--> User`, `User --1:N--> Contrato` (criado/concluído/cancelado), `User --1:N--> Ciclo`, `User --1:N--> Tarefa`, `User --1:N--> Comentario`, `User --1:N--> Notification` (`🟢 CONFIRMADO`).
8. **`ForensicAuditLog`** (`backend/apps/contratos/models.py`) — Representa o registro de auditoria pericial vinculado ao contrato/cliente com encadeamento criptográfico (Hash Chaining) e consolidação por selo diário (`AuditDailySeal`) (`🟢 CONFIRMADO`).
   - Relacionamentos: `Contrato --0..1:N--> ForensicAuditLog`, `Cliente --0..1:N--> ForensicAuditLog`, `User --0..1:N--> ForensicAuditLog` (`🟢 CONFIRMADO`).
9. **`Comentario`** (`backend/apps/comunicacao/models.py`) — Representa a comunicação contextual em árvore (`parent` auto-referenciado) vinculada a ciclos e tarefas, com anexos (`AnexoComentario`), reações e conversão em tarefa (`🟢 CONFIRMADO`).
   - Relacionamentos: `Ciclo --0..1:N--> Comentario`, `Tarefa --0..1:N--> Comentario`, `Comentario --0..1:N--> Comentario` (respostas), `User --1:N--> Comentario` (`🟢 CONFIRMADO`).
10. **`Agendamento`** (`backend/apps/schedule/models.py`) — Representa reuniões de suporte integradas ao Google Calendar/Meet, com participantes (`ParticipanteAgendamento`) e lembretes automatizados (`LembreteAgendamento`) (`🟢 CONFIRMADO`).
    - Relacionamentos: `Cliente --0..1:N--> Agendamento`, `Pedido --0..1:N--> Agendamento`, `Ciclo --0..1:N--> Agendamento`, `Tarefa --0..1:N--> Agendamento`, `User --1:N--> Agendamento` (`🟢 CONFIRMADO`).

```mermaid
erDiagram
    Cliente ||--o{ Contrato : "possui"
    Cliente ||--o{ Pedido : "solicita"
    Cliente ||--o{ User : "vincula"
    Cliente ||--o{ Agendamento : "participa"
    Cliente ||--o{ ForensicAuditLog : "audita"

    Contrato ||--o{ Contrato : "adita ou renova"
    Contrato ||--o{ Pedido : "custeia"
    Contrato ||--o{ HistoricoSaldo : "movimenta"
    Contrato ||--o{ ForensicAuditLog : "registra"

    Pedido ||--o{ Ciclo : "decompoe em"
    Pedido ||--o{ HistoricoSaldo : "origina"
    Pedido ||--o{ Agendamento : "gera"

    Ciclo ||--o{ Tarefa : "executa via"
    Ciclo ||--o{ Comentario : "discute em"
    Ciclo ||--o{ HistoricoSaldo : "debita em"
    Ciclo ||--o| AvaliacaoCiclo : "recebe"
    Ciclo ||--o{ Agendamento : "agenda"

    Tarefa ||--o{ Comentario : "comenta"
    Tarefa ||--o{ Agendamento : "agenda"

    Comentario ||--o{ Comentario : "responde"

    User ||--o{ Ciclo : "opera ou aprova"
    User ||--o{ Tarefa : "aponta"
    User ||--o{ Comentario : "publica"
    User ||--o{ HistoricoSaldo : "autoriza"
    User ||--o{ Agendamento : "organiza"
    User ||--o{ ForensicAuditLog : "origina"
```

## 3. Decisões fundadoras

### D1. Construir como monólito modular Django 5 + DRF desacoplado de SPA React 19 + TypeScript
- **Evidência:** `backend/config/settings.py`, `backend/config/urls.py`, `frontend/package.json` e commit `cf92800` (`feat(release): initial public release v2.5 Manifest`).
- **Implicação:** Toda a lógica de domínio reside em 11 apps Django sob `backend/apps/` expostos em `/api/v1/*`, enquanto toda a experiência de usuário é servida como SPA React 19 com TanStack Query e React Router v7 consumindo a API REST via Axios. Isso impede o acoplamento de templates Django à interface operacional (templates ficam restritos à geração de PDFs e e-mails) e exige contratos explícitos de serialização e CORS entre backend e frontend (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

### D2. Utilizar banco relacional único suportando SQLite em desenvolvimento e PostgreSQL em produção
- **Evidência:** `backend/config/settings.py` (bloco `DATABASES` condicional por `POSTGRES_DB` e `transaction_mode="IMMEDIATE"`), `backend/entrypoint.sh` e commit `2a8bc8a`.
- **Implicação:** O ORM do Django abstrai o armazenamento único para todas as entidades transacionais, permitindo desenvolvimento local sem dependências externas de banco em SQLite (`timeout=30`, `IMMEDIATE`) e operação concorrente em PostgreSQL (`psycopg2-binary`) quando variáveis `POSTGRES_*` estão definidas. Por outro lado, recursos específicos de SGBD (como triggers físicos de imutabilidade) precisam respeitar a compatibilidade entre SQLite e PostgreSQL (`🟢 CONFIRMADO` na configuração dual; `🟡 INFERIDO` quanto ao impacto nos triggers sem escavação completa das migrations).
- **Confiança:** 🟢 CONFIRMADO

### D3. Decompor pedidos monolíticos em ciclos atômicos com débito contábil exclusivo no aceite
- **Evidência:** `backend/apps/pedidos/models.py`, `backend/apps/ciclos/models.py`, `backend/apps/saldo/models.py` e `PRODUCT.md`.
- **Implicação:** Um `Pedido` não consome saldo diretamente; ele é particionado em um ou mais registros de `Ciclo` (cada qual com tipo, operador, horas estimadas, horas realizadas e fluxo próprio de aprovação de orçamento e aceite final), preservando o saldo do `Contrato` até a conclusão formal pelo cliente. Isso obriga a existência de sincronização de status entre `Ciclo` e `Pedido`, além de um ledger separado (`HistoricoSaldo`) para estornos, transferências e reabastecimentos (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

### D4. Separar ledger contábil de saldo (`HistoricoSaldo`) da trilha de auditoria forense encadeada (`ForensicAuditLog` / `AuditDailySeal`)
- **Evidência:** `backend/apps/saldo/models.py`, `backend/apps/contratos/models.py`, `backend/apps/core/canonical_json.py`, `frontend/src/utils/verificador_script.ts` e commits `8a49557` e `d1ba70c`.
- **Implicação:** Movimentações de horas são auditadas contabilmente em `HistoricoSaldo` com vínculo a contrato/pedido/ciclo, enquanto eventos jurídicos e operacionais recebem prova criptográfica independente em `ForensicAuditLog` usando canonicalização JSON (RFC 8785) e encadeamento SHA-256 com selo diário (`AuditDailySeal`). Alterações no modelo de dados ou no formato canônico impactam diretamente a verificação pericial offline e o script verificador distribuído no frontend (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

### D5. Combinar autenticação JWT stateless com Magic Links UUID sem senha para ações externas do cliente e Google OAuth2
- **Evidência:** `backend/config/settings.py` (`SIMPLE_JWT` com rotação e blacklist), `backend/apps/accounts/models.py` (`PasswordlessLoginToken`), `backend/apps/clientes/models.py` (`ClienteAceiteLink`), `backend/apps/contratos/models.py` (`AceiteLink`), `backend/apps/ciclos/models.py` (`CicloMagicLink`) e commits `6f47ae5` e `fc9a8bf`.
- **Implicação:** Usuários internos e clientes autenticados operam via JWT Bearer com renovação e revogação por blacklist, enquanto fluxos críticos de aprovação externa (cadastro de cliente, aceite de contrato, aprovação/aceite/avaliação de ciclo e confirmação de e-mail) aceitam tokens UUID públicos descartáveis com registro de IP e User-Agent. Isso reduz o atrito de aprovação em dispositivos móveis, mas obriga todos os endpoints públicos a implementarem validação estrita de expiração, uso único e trilha de não-repúdio (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

### D6. Adotar Storage Híbrido Local-First com espelhamento assíncrono e checksum SHA-256 para Google Drive
- **Evidência:** `backend/apps/pedidos/models.py` (signals `post_save`/`post_delete` em `AnexoPedido`), `backend/apps/core/models.py` (`RegistroSincronizacaoDrive`), `backend/apps/core/storage/google_drive_service.py` e commit `9d231fd`.
- **Implicação:** Uploads de pedidos, comentários e documentos são gravados imediatamente no disco local (`MEDIA_ROOT`), recebem hash SHA-256 e são enfileirados em `RegistroSincronizacaoDrive` para sincronização e expurgo espelhado no Google Drive corporativo via Service Account. Isso garante baixa latência e resiliência caso a API do Google esteja indisponível, ao custo de manter consistência eventual entre o armazenamento local e a pasta do cliente no Drive (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

### D7. Padronizar entrega containerizada via Docker Compose e Nginx como proxy reverso unificado
- **Evidência:** `docker-compose.yml`, `docker-compose.prod.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `nginx.prod.conf` e commits `aa7a70c` e `12c6fa2`.
- **Implicação:** O frontend Nginx serve os assets estáticos da SPA com fallback de rotas e atua como gateway reverso único para `/api/`, `/admin/`, `/static/` e `/media/` rumo ao container Gunicorn do backend, eliminando dependência de exposição direta da porta WSGI em produção. Essa topologia exige alinhamento permanente entre os prefixos roteados no Nginx, o `vite.config.ts` em desenvolvimento e os `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` do Django (`🟢 CONFIRMADO`).
- **Confiança:** 🟢 CONFIRMADO

## 4. Lacunas

1. **Topologia de banco e execução periódica em produção (`🔴 LACUNA`):** Embora `backend/config/settings.py` suporte PostgreSQL via `POSTGRES_DB`, o arquivo `docker-compose.prod.yml` monta `./data/db.sqlite3` e não declara um serviço de banco PostgreSQL nem scheduler (cron/worker) para os management commands periódicos (`enviar_extratos_mensais`, `verificar_expiracao_contratos`, `processar_lembretes_schedule`).
   - *Pergunta sugerida:* Em produção, o sistema roda com SQLite em volume local ou conecta a um PostgreSQL externo na rede `proxy_network`, e como os comandos periódicos (`enviar_extratos_mensais`, `processar_lembretes_schedule`, `verificar_expiracao_contratos`) são disparados no servidor?

## 5. Como ler esse documento

Esse `soul.md` é uma síntese, não substitui:
- `inventory.md` (Scout) para mapeamento de superfície
- `code-analysis.md` (Archaeologist) para detalhes módulo a módulo
- `domain.md` (Detective) para regras de negócio implícitas
- `architecture.md` (Architect) para diagramas C4 e ERD completo
