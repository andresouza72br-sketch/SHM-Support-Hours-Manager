# Módulo `frontend` — Casos Extremos e Lacunas

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

---

### EC-FRONT-01 — Divergência algorítmica crítica no `SCRIPT_PYTHON_VERIFICADOR` vs `canonical_json.py` do backend
- **Evidência:** `frontend/src/utils/verificador_script.ts:61-68, 88-120`, `backend/apps/core/canonical_json.py:64-80`, `frontend/src/__tests__/verificador_script.test.ts:17-25` 🟢
- **Comportamento atual:**
  1. O script Python embutido para download em `DocumentacaoAuditoriaPage` (`SCRIPT_PYTHON_VERIFICADOR`) lê os campos `sequence_number`, `partition` e `payload` e calcula `SHA-256(f"{previous_hash}{canonicalize_rfc8785(payload)}")` (`verificador_script.ts:61-68, 88-102`). 🟢
  2. O algoritmo oficial do backend (`backend/apps/core/canonical_json.py:64-80`) usa `sequencia`, `particao`, `payload_hash` (onde `{}`/`None`/`""` gera `EMPTY_PAYLOAD_HASH`) e calcula `SHA-256(f"{prev_hash or GENESIS_HASH}|{sequencia}|{timestamp_iso}|{usuario_id_str}|{tipo_evento}|{payload_hash}")`. 🟢
  3. O teste `verificador_script.test.ts` valida apenas a presença das funções no texto do script, sem validar equivalência com o algoritmo do backend; por isso, um JSON exportado diretamente da trilha `ForensicAuditLog` acusará adulteração falsa ao rodar o verificador independente baixado pela UI. 🟢
- **Severidade / Impacto:** Alta — **Defeito a corrigir (`questions.md#pergunta-11e`, 2026-12-16):** alinhar `SCRIPT_PYTHON_VERIFICADOR` com `backend/apps/core/canonical_json.py`. 🟢

---

### EC-FRONT-02 — Conflito de roteamento `/admin/` no Nginx e precedência de regex sobre `/media/` em `frontend/nginx.conf`
- **Evidência:** `frontend/nginx.conf:16-20, 33-51`, `nginx.prod.conf:16-64`, `frontend/src/App.tsx:64-76, 92-93` 🟢
- **Comportamento atual:**
  1. Tanto `frontend/nginx.conf:44-51` quanto `nginx.prod.conf:43-51` definem `location /admin/ { proxy_pass http://.../admin/; }` para expor o Django Admin. Porém, `App.tsx` declara 13 rotas SPA sob `/admin/*` (`/admin/dashboard`, `/admin/contratos`, `/admin/clientes`, `/admin/configuracoes/branding`, `/admin/configuracoes/calendar`, `/admin/configuracoes/notificacoes`, `/admin/auditoria/hash-chaining`, `/admin/pedidos/:id/analise`, `/admin/ciclos/:id/execucao`, etc.). Ao recarregar a página (F5) ou abrir um link direto para qualquer uma dessas rotas no container Nginx, a requisição é encaminhada ao Django (retornando Django Admin ou 404) em vez de cair no fallback SPA `/index.html`. 🟢
  2. Adicionalmente, em `frontend/nginx.conf:16-20`, o bloco `location ~* \.(?:css|js|woff2?|svg|gif|png|jpg|jpeg|ico)$` não usa `^~` em `location /media/` (`L34`), fazendo o Nginx priorizar a regra regex local (`/usr/share/nginx/html`) sobre o proxy `/media/` e retornar `404` para imagens enviadas (logos, assinaturas, anexos de imagem). *(Em `nginx.prod.conf:24`, o modificador `^~` já foi aplicado corretamente para `/media/` e `/static/`.)* 🟢
- **Severidade / Impacto:** Alta — **Defeito a corrigir (`questions.md#pergunta-11f`, 2026-12-16):** corrigir conflito de roteamento `/admin/` (interceptação SPA) e precedência regex sobre `/media/` em `frontend/nginx.conf`. 🟢

---

### EC-FRONT-03 — Violação de Rules of Hooks em `ConfiguracoesNotificacoesPage` e ausência de guards RBAC de rota em `/admin/*` operacionais
- **Evidência:** `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx:41-59`, `frontend/src/App.tsx:65-76`, `frontend/src/pages/AdminDashboardPage.tsx`, `AnalisePedidoPage.tsx`, `ExecucaoCicloPage.tsx` 🟢
- **Comportamento atual:**
  1. Em `ConfiguracoesNotificacoesPage.tsx:44-59`, o retorno antecipado `if (!isGerenteEmpresa) { return <Navigate to="/dashboard" replace /> }` ocorre **antes** das chamadas a `useToast()`, `useQueryClient()`, `useState()`, `useQuery()` e `useMutation()`, violando a regra fundamental de ordem constante de hooks do React caso `user` mude de não-gerente para gerente (ou durante hidratação/logout) no mesmo ciclo de montagem. 🟢
  2. As rotas `/admin/dashboard`, `/admin/contratos`, `/admin/clientes`, `/admin/pedidos/:id/analise` e `/admin/ciclos/:id/execucao` usam apenas `<ProtectedRoute>` em `App.tsx:65-67, 75-76` sem verificar `isEmpresa` na página (diferente de `LogHashChainingPage`, `ConfiguracoesBrandingPage`, `ConfiguracoesSistemaPage` e `ConfiguracoesNotificacoesPage`, que verificam `isGerenteEmpresa`). Embora o backend bloqueie operações indevidas via RBAC, um usuário de cliente consegue abrir o shell dessas rotas se navegar manualmente pela URL. 🟢
- **Severidade / Impacto:** Média / Alta — **Spec alvo (`questions.md#pergunta-11d, 19.2`, 2026-12-16):** corrigir violação de *Rules of Hooks* em `ConfiguracoesNotificacoesPage.tsx` e adicionar guard explícito contra usuários de cliente nas rotas `/admin/dashboard`, `/admin/pedidos/:id/analise` e `/admin/ciclos/:id/execucao`. 🟢

---

### EC-FRONT-04 — Sessão "zumbi" após falha do refresh JWT no interceptor Axios e tokens expostos em `localStorage`
- **Evidência:** `frontend/src/api/client.ts:66-88`, `frontend/src/contexts/AuthContext.tsx:23-62` 🟢
- **Comportamento atual:**
  1. Quando `POST /api/v1/auth/token/refresh/` falha ou `shm_refresh_token` está ausente, o interceptor em `api/client.ts:67-70, 84-87` remove `shm_access_token` e `shm_refresh_token` do `localStorage` e rejeita a Promise, mas não notifica `AuthContext` (`setUser(null)`) nem redireciona para `/login`. Como resultado, a SPA permanece montada em estado autenticado aparente ("sessão zumbi") enquanto todas as chamadas e pollings passam a falhar com HTTP `401` sem tentar novo refresh até o usuário recarregar a página manualmente. 🟢
  2. Os tokens `shm_access_token` e `shm_refresh_token` ficam armazenados em `localStorage` (`AuthContext.tsx:41-42`, `api/client.ts:43, 66`), tornando-os acessíveis a qualquer script em caso de vulnerabilidade XSS (ex.: `.svg` sem sanitização, `EC-CORE-03`). 🟢
- **Severidade / Impacto:** Média / Alta — **Spec alvo (`questions.md#pergunta-19.2`, 2026-12-16):** ao falhar o refresh JWT, limpar o `AuthContext` (`setUser(null)`) e redirecionar para `/login` eliminando a sessão "zumbi". 🟢

---

### EC-FRONT-05 — Divergência em `EXTENSOES_PROIBIDAS` (12 vs 14) e duplicação de validadores de upload
- **Evidência:** `frontend/src/components/pedidos/NovoPedidoModal.tsx:24-33`, `frontend/src/components/ciclos/CicloCarousel.tsx:39-62`, `backend/apps/core/validators.py:9-23` 🟢
- **Comportamento atual:**
  1. Ambos os arquivos frontend e o validador backend compartilham as mesmas 25 `EXTENSOES_PERMITIDAS` (incluindo `tar` e `gz`). Contudo, `EXTENSOES_PROIBIDAS` no frontend contém 12 extensões (`exe, bat, cmd, sh, bin, com, scr, vbs, js, msi, jar, apk`), omitindo `app` e `pif` que existem no backend (`validators.py:21-23`). Como nem `app` nem `pif` estão na whitelist, acabam bloqueados pela regra genérica de extensão não permitida, mas com mensagem menos específica (`extensão não permitida` em vez de `executável proibido`). 🟢
  2. As constantes `MAX_ARQUIVO_BYTES`, `EXTENSOES_PERMITIDAS`, `EXTENSOES_PROIBIDAS` e os helpers `formatarTamanho` e `validarArquivo` estão duplicados entre `NovoPedidoModal.tsx` e `CicloCarousel.tsx`. 🟢
- **Severidade / Impacto:** Baixa / Média — **Spec alvo (`questions.md#pergunta-19.2`, 2026-12-16):** sincronizar `EXTENSOES_PROIBIDAS` (adicionar `app` e `pif`, 14 itens) e unificar validador de upload. 🟢

---

### EC-FRONT-06 — Listener de `prefers-color-scheme` inoperante em `ThemeContext`
- **Evidência:** `frontend/src/contexts/ThemeContext.tsx:16-68` 🟢
- **Comportamento atual:**
  - No primeiro carregamento sem `shm_theme` salvo, `getInitialTheme()` (`L16-29`) lê `prefers-color-scheme: dark` para definir o estado inicial. Porém, o `useEffect` de sincronização (`L35-50`) executa imediatamente `localStorage.setItem('shm_theme', theme)` (`L46`). Com isso, o listener `mediaQuery.addEventListener('change', ...)` (`L53-68`), que checa `const saved = localStorage.getItem(STORAGE_KEY); if (!saved)` (`L57-58`), nunca encontra `saved` vazio e jamais reage a alterações de tema do sistema operacional. 🟢
- **Severidade / Impacto:** Baixa (preferência automática do SO congelada após a primeira visita devido ao `localStorage.setItem` na montagem em `frontend/src/contexts/ThemeContext.tsx:35-68`). 🟢

---

### EC-FRONT-07 — Acoplamento direto à API externa ViaCEP e fallback de MIME falso em `mp3Encoder`
- **Evidência:** `frontend/src/components/clientes/NovoClienteModal.tsx:200`, `frontend/src/utils/mp3Encoder.ts:90-107` 🟢
- **Comportamento atual:**
  1. `NovoClienteModal.tsx:200` consulta `https://viacep.com.br/ws/${limpo}/json/` diretamente do navegador via `fetch()`, sem proxy no backend e sem timeout explícito via `AbortController`, ficando sujeito a indisponibilidade de rede externa ou políticas de CSP/rede corporativa restrita. 🟢
  2. Em `createMp3FileFromBlob()` (`mp3Encoder.ts:92-97`), se `convertBlobToMp3()` falhar (ex.: `decodeAudioData` não suportar o codec capturado), o código cria um `File` nomeado `*.mp3` com `type: 'audio/mp3'` contendo os bytes brutos do container original (`audio/webm` ou `audio/ogg`). Embora navegadores baseados em Chromium costumem farejar o container no `<audio>`, players estritos ou ferramentas externas esperando MPEG-1 Layer III podem falhar ao reproduzir o anexo salvo. 🟢
- **Severidade / Impacto:** Média (dependência externa client-side sem timeout em `NovoClienteModal.tsx:200` e divergência entre extensão `.mp3` e conteúdo binário em fallback em `mp3Encoder.ts:95-96`). 🟢

---

### EC-FRONT-08 — Ausência de framework de testes no `package.json` e monólitos de UI acima de 1.200 linhas
- **Evidência:** `frontend/package.json:6-10`, `frontend/src/__tests__/NovoPedidoModal.test.ts`, `verificador_script.test.ts`, `CicloCarousel.tsx` (1.772 linhas), `ModalAgendamento.tsx` (1.589 linhas), `NovoClienteModal.tsx` (1.365 linhas), `SchedulePage.tsx` (1.281 linhas), `NovoContratoModal.tsx` (1.217 linhas) 🟢
- **Comportamento atual:**
  1. `frontend/package.json` define apenas `dev`, `build` (`tsc && vite build`) e `preview`, sem `vitest`, `jest` ou `playwright`. Os 2 arquivos em `src/__tests__/` contêm asserções top-level isoladas (e `NovoPedidoModal.test.ts` apenas checa `typeof NovoPedidoModal === 'function'`). 🟢
  2. Cinco componentes/páginas concentram entre 1.217 e 1.772 linhas cada, misturando estado de formulário, regras de validação, subcomponentes internos (`StarRating`, `AvaliacaoModal`, `CommentItem`), polling e marcação Tailwind extensa. 🟢
- **Severidade / Impacto:** Média — **Spec alvo (`questions.md#pergunta-19.2`, 2026-12-16):** adotar `vitest` no `package.json` e modularizar os 5 componentes > 1.200 linhas (`ThemeContext` também ajustado para acompanhar `prefers-color-scheme`). 🟢

---

### EC-FRONT-09 — Sobrecarga potencial de polling concorrente e cabeçalhos redundantes em `FormData`
- **Evidência:** `Header.tsx:178` (`10s`), `DashboardPage.tsx:56` (`5s`), `AdminDashboardPage.tsx:300,314` (`5s`), `DetalhePedidoPage.tsx:169,176` (`5s` + `10s`), `CicloCarousel.tsx:906` (`4s`), `ExtratoContratoPage.tsx:62` (`6s`), `SchedulePage.tsx:120` (`30s`); `api/client.ts:47-49, 123, 142, 240, 320` 🟢
- **Comportamento atual:**
  1. Em páginas como `DetalhePedidoPage`, executam simultaneamente o polling do `Header` (`10s`), do pedido (`5s`), do storage (`10s`) e dos comentários no `CicloCarousel` (`4s`), gerando até ~33 requisições por minuto por aba ativa (mitigado em abas ocultas apenas pelo padrão `refetchIntervalInBackground: false` do TanStack Query v5). 🟡
  2. Nos métodos `contratos.create/update/uploadDocumento`, `clientes.create/update/atualizarPerfil` e `pedidos.create/adicionarAnexos`, o código passa `{ 'Content-Type': 'multipart/form-data' }` por chamada enquanto o request interceptor (`client.ts:47-49`) deleta `config.headers['Content-Type']` para qualquer `FormData`, funcionando apenas porque o interceptor remove o header antes do envio. 🟢
- **Severidade / Impacto:** Baixa (tráfego recorrente por sessão ativa nos pollings de `Header.tsx:178`, `DetalhePedidoPage.tsx:169,176` e `CicloCarousel.tsx:906`, e configuração redundante de header multipart removida pelo interceptor em `api/client.ts:47-49`). 🟢

---

## Resumo de Severidade

| ID | Título Resumido | Severidade | Status |
|----|-----------------|------------|--------|
| `EC-FRONT-01` | Alinhar `SCRIPT_PYTHON_VERIFICADOR` com `canonical_json.py` | Alta | 🟢 Defeito a corrigir (`#11e`) |
| `EC-FRONT-02` | Corrigir roteamento `/admin/` e `/media/` no Nginx | Alta | 🟢 Defeito a corrigir (`#11f`) |
| `EC-FRONT-03` | Corrigir Rules of Hooks e guards em `/admin/*` | Média / Alta | 🟢 Validado (`#11d, #19.2`) |
| `EC-FRONT-04` | Limpar `AuthContext` e redirecionar `/login` em falha refresh JWT | Média / Alta | 🟢 Validado (`#19.2`) |
| `EC-FRONT-05` | Sincronizar `EXTENSOES_PROIBIDAS` (14 itens) e validador único | Baixa / Média | 🟢 Validado (`#19.2`) |
| `EC-FRONT-06` | Corrigir `ThemeContext` para acompanhar `prefers-color-scheme` | Baixa | 🟢 Validado (`#19.2`) |
| `EC-FRONT-07` | Dependência direta de ViaCEP sem timeout e fallback de MIME falso em `mp3Encoder` | Média | 🟢 Comportamento confirmado |
| `EC-FRONT-08` | Adotar `vitest` e modularizar 5 componentes > 1.200 linhas | Média | 🟢 Validado (`#19.2`) |
| `EC-FRONT-09` | Múltiplos pollings simultâneos por aba e header `Content-Type` redundante | Baixa | 🟢 Observação confirmada |
