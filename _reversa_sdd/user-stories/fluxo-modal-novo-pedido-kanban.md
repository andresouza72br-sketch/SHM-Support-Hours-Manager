# User Story: Abertura de Novo Pedido em Modal Sobreposto no Kanban e Gravação de Áudio MP3

> **Módulos Relacionados:** `frontend`, `pedidos`, `core`  
> **ADRs / Features:** `ADR 015`, `ADR 022` (`014-modal-novo-pedido-kanban`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Usuário Autenticado (Cliente ou Equipe da Empresa) operando no Dashboard Kanban,  
**Quero** abrir o formulário de novo pedido diretamente em modal sobreposto ao quadro Kanban — preservando o filtro de contrato selecionado na URL, permitindo anexar até 10 arquivos ou gravar áudio em MP3 no navegador e protegendo contra descarte acidental de rascunho —,  
**Para que** a criação de novos chamados seja rápida, fluida, sem perda de contexto visual e com feedback imediato na coluna `Aberto`. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Usuário do Cliente** | `CLIENTE_GERENTE` / `CLIENTE_ANALISTA` (`IsAuthenticated`) | Abre `NovoPedidoModal` em `/dashboard` filtrando contratos do próprio tenant, grava áudio ou anexa arquivos e cria o chamado em `POST /api/v1/pedidos/`. 🟢 |
| **Equipe da Empresa** | `EMPRESA_ADMIN` / `EMPRESA_TECNICO` (`IsAuthenticated`) | Abre `NovoPedidoModal` a partir do Kanban (com filtro de contrato ativo em `?contrato=`) para registrar pedidos em nome da operação. 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Abertura, Gravação MP3, Submissão e Atualização do Kanban

```mermaid
sequenceDiagram
    autonumber
    actor User as Usuário Autenticado
    participant Dash as DashboardPage + KanbanBoard
    participant Modal as NovoPedidoModal + GravadorAudio
    participant Audio as mp3Encoder (@breezystack/lamejs)
    participant API as Backend (POST /api/v1/pedidos/)
    participant Drive as Storage Local + Google Drive

    User->>Dash: Acessa /dashboard?contrato=5 (ou /pedidos/novo -> redirect ?novo=true)
    Dash->>Modal: Abre NovoPedidoModal preservando contrato=5 e limpa flag com replace:true
    opt Gravação de Áudio no Browser
        User->>Modal: Inicia gravação via Web Audio API (AnalyserNode, máx 600s)
        Modal->>Audio: encodeAudioBufferToMp3 (1152 amostras, 128 kbps)
        Audio-->>Modal: File gravacao_pedido_YYYY-MM-DD_HH-mm-ss.mp3
    end
    User->>Modal: Seleciona prioridade, assunto, descrição e até 10 anexos (<= 25 MB)
    alt Usuário tenta fechar com alterações não salvas (dirty check)
        Modal->>User: Exibe ConfirmModal antes de descartar dados
    end
    User->>Modal: Submete formulário
    Modal->>API: POST /api/v1/pedidos/ (multipart/form-data: arquivos[])
    API->>Drive: Grava em MEDIA_ROOT + SHA-256 e agenda sync Google Drive (on_commit)
    API-->>Modal: HTTP 201 Created (OSYYYYMMNNNN, status="aberto")
    Modal->>Dash: Invalida ['kanban'] e ['contratos'] + exibe Toast (3000ms)
```

### 3.2 Passo a Passo Operacional

1. **Abertura Contextual e Redirect Legado (`DashboardPage.tsx`, `NovoPedidoPage.tsx`):** `DashboardPage.tsx:15-57` lê os `searchParams` `?contrato`, `?novo=true` e `?novo_pedido=true`. Quando uma flag de criação está presente (inclusive após redirect da rota legada `/pedidos/novo` → `/dashboard?novo=true` em `NovoPedidoPage.tsx:8-10`), a página abre `NovoPedidoModal` mantendo o filtro de contrato selecionado e limpa a flag da URL com `replace: true`. 🟢
2. **Preenchimento, Dirty Check e Trava de Scroll (`NovoPedidoModal.tsx:21-625`):** O modal aplica trava de scroll no `body` enquanto aberto e disponibiliza seleção de contrato, prioridade (`baixa`, `media`, `alta`, `urgente`), `assunto` (até 200 chars), `descricao` e upload de até **10 anexos** com teto individual de **25 MB** (validando extensões permitidas/proibidas em `core/validators.py`). Caso haja dados digitados/anexados e o usuário clique para fechar ou cancelar, o sistema exige confirmação via `ConfirmModal` (*dirty check*) antes de descartar (`ADR-022`). 🟢
3. **Gravação e Transcodificação MP3 Client-Side (`GravadorAudio.tsx:12-409`, `mp3Encoder.ts:6-108`):** Captura áudio via `navigator.mediaDevices.getUserMedia`, exibe medidor visual em tempo real via `AnalyserNode` (`fftSize=64`), coleta chunks a cada `100ms` com limite máximo de **600 segundos** (`10 min`) e converte PCM `Float32Array` → `Int16Array` para MP3 `128 kbps` (frames de `1152` amostras) via `@breezystack/lamejs`, gerando `gravacao_pedido_YYYY-MM-DD_HH-mm-ss.mp3` (com fallback seguro para o `Blob` original se `AudioContext` ou LameJS falharem). 🟢
4. **Envio Multipart, Storage Híbrido e UX do Kanban (`KanbanBoard.tsx:13-229`):** O envio multipart para `POST /api/v1/pedidos/` cria o pedido com protocolo `OSYYYYMMNNNN` em `aberto`, dispara `PEDIDO_CRIADO`, persiste arquivos em `MEDIA_ROOT` com hash `SHA-256` e agenda espelhamento assíncrono no Google Drive (`transaction.on_commit`). No frontend, invalida `['kanban']` e `['contratos']` e dispara toast via `ToastProvider` (`3000ms`). O `KanbanBoard` (polling `5000ms`) suporta drag-to-scroll horizontal com limiar de movimento `> 4px` (`hasMovedRef`) para não confundir arraste de tela com clique de navegação para `/pedidos/:id`. 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-11 — Gravação MP3 no Browser (`🟢 CONFIRMADO`):** Encode PCM → MP3 `128 kbps` com `@breezystack/lamejs`, chunks `100ms`, limite `600s` (`frontend/src/components/pedidos/GravadorAudio.tsx`, `utils/mp3Encoder.ts`).
- **RN-15 — Storage Híbrido Local-First + Google Drive (`🟢 CONFIRMADO`):** Gravação local imediata com `SHA-256` (chunks 64KB) + espelhamento background pós-commit (`backend/apps/core/storage/sync.py`).
- **RN-24 / RN-26 — Limites de Upload e Padrão Operacional Modal/ConfirmModal (`🟢 CONFIRMADO`):** Máximo de **10 anexos** por pedido (`backend/apps/pedidos/services.py:57-59`), **25 MB** por arquivo (`core/validators.py:6`), bloqueio de extensões executáveis (`EXTENSOES_PROIBIDAS`), abertura sobreposta ao Kanban (`NovoPedidoModal`) e confirmação via `ConfirmModal` (`ADR-022`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Abertura no Kanban preservando filtro de contrato e criação imediata
Dado que estou em /dashboard?contrato=5 com o Kanban filtrado para o contrato 5
Quando clico em "Novo Pedido" abrindo o NovoPedidoModal, preencho assunto, descrição e submeto
Então a requisição multipart é enviada para POST /api/v1/pedidos/ retornando HTTP 201 com protocolo OSYYYYMMNNNN
E as queries ['kanban'] e ['contratos'] são invalidadas exibindo o novo card na coluna "Aberto" sem perder o filtro ?contrato=5.

# Cenário 2: Redirecionamento da rota legada /pedidos/novo para o modal no Kanban
Dado que acesso diretamente a rota legada /pedidos/novo
Quando o componente NovoPedidoPage é montado
Então o sistema redireciona com replace para /dashboard?novo=true
E o DashboardPage abre automaticamente o NovoPedidoModal e limpa a flag ?novo=true da URL via replace:true.

# Cenário 3: Gravação de áudio MP3 e validação de limites de anexos
Dado que estou no NovoPedidoModal
Quando gravo um áudio pelo GravadorAudio (até 600s) e paro a gravação
Então o áudio é transcodificado para MP3 128 kbps via LameJS (ou fallback seguro) e adicionado à lista de anexos
Mas se eu tentar anexar mais de 10 arquivos, arquivo > 25 MB ou extensão proibida (.exe, .sh, .js)
Então o envio/anexo é bloqueado com feedback de erro ao usuário.

# Cenário 4: Proteção contra descarte acidental (dirty check via ConfirmModal)
Dado que abri o NovoPedidoModal e preenchi campos do formulário ou anexei arquivos
Quando tento fechar ou cancelar o modal
Então o sistema exibe o ConfirmModal solicitando confirmação explícita antes de descartar o rascunho.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/frontend/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/frontend/requirements.md) e [_reversa_sdd/frontend/design.md](file:///home/andre/Work/active/shm/_reversa_sdd/frontend/design.md)
  - [_reversa_sdd/pedidos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/pedidos/requirements.md) e [_reversa_sdd/pedidos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/pedidos/contracts.md)
  - [_reversa_sdd/adrs/022-modal-novo-pedido-kanban-e-design-system.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/022-modal-novo-pedido-kanban-e-design-system.md)
- **Arquivos-Fonte Principais:**
  - `frontend/src/App.tsx`, `frontend/src/pages/DashboardPage.tsx`, `frontend/src/pages/NovoPedidoPage.tsx`, `frontend/src/components/kanban/KanbanBoard.tsx`
  - `frontend/src/components/pedidos/NovoPedidoModal.tsx`, `frontend/src/components/pedidos/GravadorAudio.tsx`, `frontend/src/utils/mp3Encoder.ts`, `frontend/src/components/ui/ConfirmModal.tsx`
  - `backend/apps/pedidos/views.py`, `backend/apps/pedidos/services.py`, `backend/apps/core/validators.py`
