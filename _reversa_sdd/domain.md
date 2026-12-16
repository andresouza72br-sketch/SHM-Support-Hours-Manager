# Regras de Negócio e Modelo de Domínio — SHM 2.6

> Gerado pelo **Reversa Detective** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Glossário de Termos de Domínio

- **Tomador / Cliente (`Cliente`):** Organização (Pessoa Jurídica — `PJ`) ou indivíduo (Pessoa Física — `PF`) contratante dos serviços de suporte técnico, identificado por CPF/CNPJ validado matematicamente (`🟢 CONFIRMADO` em `backend/apps/clientes/models.py`).
- **Contrato de Suporte (`CT-YYYY-NNNN`):** Instrumento jurídico que estabelece a franquia de horas contratadas, vigência, regras de carência, aditivo/renovação (`tipo`: `novo`, `aditivo`, `renovacao`; `contrato_referencia`) e saldo operacional (`🟢 CONFIRMADO` em `backend/apps/contratos/models.py`).
- **Carência Contratual:** Janela de tolerância definida por `data_fim_carencia` após o término da vigência na qual saldo positivo remanescente (`saldo_remanescente` com status `expirado` e `em_carencia`) ainda pode ser apurado e migrado (`🟢 CONFIRMADO` em `backend/apps/contratos/models.py:152-172`).
- **Pedido de Suporte (`OSYYYYMMNNNN`):** Ordem de serviço ou demanda técnica aberta sob um contrato, com protocolo sequencial mensal (`OS` + ano + mês + 4 dígitos), prioridade (`baixa`, `media`, `alta`, `urgente`) e até 10 anexos (`🟢 CONFIRMADO` em `backend/apps/pedidos/models.py` e `services.py`).
- **Ciclo Técnico (`Ciclo`):** Unidade atômica de trabalho e faturamento vinculada a um pedido, classificada por especialidade (`corretiva`, `evolutiva`, `preventiva`, `analise`, `consultoria`, `treinamento`, `teste`), com orçamento (`horas_estimadas`), apuração real (`horas_realizadas`) e fluxo próprio de aprovação e aceite (`🟢 CONFIRMADO` em `backend/apps/ciclos/models.py`).
- **Tarefa (`Tarefa`):** Apontamento operacional executado dentro de um ciclo por um operador técnico (`prevista`, `realizada`, `cancelada`), cuja soma das realizadas recalcula automaticamente `ciclo.horas_realizadas` (`🟢 CONFIRMADO` em `backend/apps/tarefas/models.py` e `services.py`).
- **Orçamento de Ciclo:** Estimativa prévia de horas necessárias para executar o ciclo, submetida pelo time técnico para aprovação formal do `CLIENTE_GERENTE` (via app ou Magic Link) antes do início da execução (`🟢 CONFIRMADO` em `backend/apps/ciclos/services.py`).
- **Trava de Tolerância (+30%):** Regra de governança (`limite = horas_estimadas * 1.30`) que intercepta o aceite formal quando `horas_realizadas > limite`, exigindo `justificativa_excedente` obrigatória e registrando auditoria crítica `N1` (`🟢 CONFIRMADO` em `backend/apps/ciclos/services.py:214-310`).
- **Aceite Formal de Ciclo:** Ato formal e auditado (com IP, User-Agent e método `APP` ou `MAGIC_LINK`) no qual o tomador homologa a entrega técnica do ciclo, disparando imediatamente o débito no ledger de saldo e gerando link de avaliação (`🟢 CONFIRMADO` em `backend/apps/ciclos/services.py:240-369`).
- **Avaliação de Satisfação (`AvaliacaoCiclo`):** Pesquisa pós-aceite com nota de 1 a 5 estrelas e comentário opcional, disponível via app ou Magic Link válido até o término do contrato ou 90 dias (`🟢 CONFIRMADO` em `backend/apps/ciclos/services.py:328-483`).
- **Ledger de Saldo (`HistoricoSaldo`):** Livro-razão append-only e imutável de todas as movimentações de horas (`consumo`, `transferencia_envio`, `transferencia_recebimento`, `reabastecimento`, `estorno`) com saldo resultante por lançamento (`🟢 CONFIRMADO` em `backend/apps/saldo/models.py`).
- **Migração de Saldo:** Procedimento contábil atômico que transfere saldo positivo remanescente de contrato vencido/concluído para um novo contrato ativo do mesmo cliente (`🟢 CONFIRMADO` em `backend/apps/saldo/services.py` e `views.py`).
- **Compensação de Débito:** Procedimento contábil que deduz horas da franquia de um novo contrato ativo para liquidar o saldo devedor (`saldo < 0`) de um contrato anterior do mesmo cliente (`🟢 CONFIRMADO` em `backend/apps/saldo/services.py` e `views.py`).
- **Magic Link / Magic Login:** Token criptográfico UUIDv4 de uso único e com expiração controlada para ações públicas sem senha: login sem senha (`15 min`), aprovação cadastral de cliente (`7 dias`), orçamento/aceite de ciclo (`7 dias`), avaliação de ciclo (até término do contrato ou `90 dias`), aceite de contrato (`30 dias`) e confirmação de e-mail de notificação (`15 dias`) (`🟢 CONFIRMADO`).
- **Trilha Forense RFC 8785 (`ForensicAuditLog`):** Cadeia criptográfica append-only por partição (`contrato:{id}`) com payload canonicalizado conforme RFC 8785 (JCS) e hash encadeado SHA-256, protegida por triggers físicos de imutabilidade no banco (`🟢 CONFIRMADO` em `backend/apps/contratos/models.py`, `forensic_service.py` e `core/canonical_json.py`).
- **Selo Diário Pericial (`AuditDailySeal`):** Consolidação diária do último hash e sequência de cada partição forense, conferindo tempestividade e verificação pericial offline (`🟢 CONFIRMADO` em `backend/apps/contratos/models.py` e `views.py`).
- **Storage Híbrido Local-First (`RegistroSincronizacaoDrive`):** Persistência síncrona imediata em disco local (`MEDIA_ROOT`) com checksum SHA-256 em streaming de 64KB, seguida de espelhamento assíncrono (`transaction.on_commit`) e expurgo em cascata no Google Drive corporativo (`🟢 CONFIRMADO` em `backend/apps/core/storage/`).
- **Extrato Oficial Dual-Engine e Raio-X (`ExtratoOficialGerado`):** Geração server-side de PDF vetorial A4 via `WeasyPrint` (com fallback automático para `ReportLab Platypus`), estampa de checksum SHA-256 no rodapé e projeção contábil `saldo_projetado = saldo_disponivel - horas_demandas_ativas` (`🟢 CONFIRMADO` em `backend/apps/contratos/pdf_service.py` e `services.py`).
- **Branding Corporativo Singleton (`ConfiguracaoBranding`):** Registro único (`id=1`) com identidade visual, dados fiscais (CNPJ validado), mídia até 5 MB e chancela do representante legal aplicados dinamicamente em PDFs, e-mails e interface (`🟢 CONFIRMADO` em `backend/apps/core/models.py` e `views.py`).
- **Agendamento e Lembretes Escalonados (`Agendamento` / `LembreteAgendamento`):** Compromissos de suporte integrados ao Google Calendar/Meet (`ConfiguracaoSchedule`) com disparo determinístico de lembretes nos marcos `24h`, `30m` e `15m` antes do início (`🟢 CONFIRMADO` em `backend/apps/schedule/`).

---

## 2. Invariantes e Regras de Negócio Fundamentais

### RN-01: Débito Exclusivo no Aceite Formal 🟢 CONFIRMADO
- A aprovação do orçamento (`CicloService.aprovar_orcamento`) autoriza o início do trabalho técnico, mas **não** debita horas do contrato (`backend/apps/ciclos/services.py:76-110`).
- O débito no contrato ocorre **única e exclusivamente** quando o ciclo recebe o aceite formal (`CicloService.aceitar_ciclo`), debitando estritamente as **horas realizadas** (`ciclo.horas_realizadas`) via `SaldoService.consumir` quando `horas_realizadas > 0` (`backend/apps/ciclos/services.py:314-324`).

### RN-02: Imutabilidade do Livro-Razão (Ledger) 🟢 CONFIRMADO
- Registros em `HistoricoSaldo` (`shm_historico_saldo`) são estritamente append-only para preservar a rastreabilidade contábil.
- Correções são registradas por novas entradas do tipo `ESTORNO` (`TipoOperacaoSaldo.ESTORNO`), mantendo o `saldo_resultante` em cada lançamento para conciliação matemática (`backend/apps/saldo/models.py`).

### RN-03: Trava de Tolerância de Horas Excedentes (+30%) 🟢 CONFIRMADO
- Implementado em `CicloService.validar_tolerancia_horas` (`backend/apps/ciclos/services.py:214-236`):
  - O limite é calculado como `limite = horas_estimadas * Decimal("1.30")` (no resumo de visualização de Magic Link é arredondado em 2 casas: `round(horas_estimadas * 1.30, 2)`).
  - Quando `horas_estimadas > 0` e `horas_realizadas > limite`:
    1. O aceite **sem** `justificativa_excedente` preenchida (não vazia após `.strip()`) é bloqueado com `ValidationError`.
    2. Com justificativa válida, o sistema formaliza o aceite de exceção debitando integralmente `horas_realizadas`, grava registro em `ContratoAuditLog` (`ACEITE`) e registra evento crítico `CICLO_ACEITE_EXCECAO_TOLERANCIA` (`NivelRelevanciaAudit.N1`) no `ForensicAuditLog` (`backend/apps/ciclos/services.py:271-310`).
- **Spec alvo validada (`questions.md#pergunta-12.2`, 2026-12-16):** A trava de tolerância de +30% deve ser exigida **também em `solicitar_aceite`** (além de `aceitar_ciclo`). 🟢 **Observação de divergência documental (`🟡 INFERIDO`):** Em [_reversa_sdd/questions.md](file:///home/andre/Work/active/shm/_reversa_sdd/questions.md) (decisão histórica `Q-01` de `2026-08-27`), havia menção a exigir aditivo/reorçamento prévio acima de 30%; no código atual vigente (`2026-12-15`), o mecanismo efetivamente implementado é a exigência de **justificativa obrigatória de aprovação de exceção** + auditoria forense N1 (reconciliação conceitual mantida em `_reversa_sdd/gaps.md`).

### RN-04: Migração Atômica de Saldo Entre Contratos 🟢 CONFIRMADO
- A migração de saldo (`SaldoService.migrar_saldo_contratos_vencidos`) ocorre em transação atômica com locks pessimistas (`select_for_update`), operando estritamente entre contratos do mesmo cliente e utilizando contratos elegíveis (`status` em `expirado` ou `concluido`, com `saldo > 0`) para um contrato de destino ativo (`backend/apps/contratos/models.py:66-74` e `backend/apps/saldo/views.py:48-105`).
- Gera lançamentos pareados de `TRANSFERENCIA_ENVIO` e `TRANSFERENCIA_RECEBIMENTO` no ledger, além de trilha em `ContratoAuditLog`.

### RN-05: Compensação de Saldo Devedor Anterior 🟢 CONFIRMADO
- Contratos com saldo negativo (`saldo < 0`, consultáveis via `Contrato.objects.devedores` e `/api/v1/saldo/contratos_devedores/`) podem ter o débito liquidado abatendo horas da franquia inicial de um novo contrato ativo do mesmo cliente (`SaldoService.compensar_debito_contrato_anterior`, `backend/apps/saldo/views.py:107-174`).
- O valor compensado é limitado ao valor absoluto da dívida (`abs(saldo_devedor)`) e à disponibilidade de saldo no contrato novo. Tanto migração quanto compensação podem ser executadas atomicamente durante a criação do contrato (`ContratoService.criar_contrato`, commit `587ef41`).

### RN-06: Integridade Documental Criptográfica SHA-256 🟢 CONFIRMADO
- Documentos contratuais (`ContratoDocumento`) e anexos de pedidos/comentários têm resumo `SHA-256` calculado via streaming (chunks de 64KB) no momento da persistência.
- O endpoint `POST/GET /api/v1/contratos/{id}/documentos/{doc_id}/verificar/` recalcula o hash do arquivo físico em disco e compara com o valor armazenado (`backend/apps/contratos/views.py:257-273`).

### RN-07: Central Declarativa de Notificações (7 Categorias e 35 Eventos) 🟢 CONFIRMADO
- O sistema organiza os eventos configuráveis em **7 categorias de domínio** em `CategoriaNotificacao` (`backend/apps/notificacoes/models.py:45-53`): `autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos` e `schedule`.
- O catálogo `CONFIGURACOES_PADRAO` (`backend/apps/notificacoes/config_service.py`) mantém **35 eventos declarativos** com toggles independentes por canal (`ativo_email`, `ativo_in_app`), matriz por perfil (`notificar_empresa_admin`, `notificar_empresa_tecnico`, `notificar_cliente_gerente`, `notificar_cliente_comum`, `notificar_gestor_contrato`, `notificar_emails_cc`) e trava `bloqueado_edicao=True` no evento essencial `AUTH_MAGIC_LOGIN` (impedindo desativação do envio de e-mail via API).

### RN-08: Invariante Universal In-App — Sininho sem Auto-Alerta 🟢 CONFIRMADO
- O autor autenticado da ação nunca recebe notificações no sininho in-app (`Notification`) geradas pela própria ação (`destinatarios_in_app.discard(autor)`), independentemente da matriz RBAC habilitada para o evento (`backend/apps/notificacoes/config_service.py`).

### RN-09: Supressão Declarativa de E-mail para o Autor da Ação 🟢 CONFIRMADO
- Cada evento em `ConfiguracaoNotificacao` possui a flag `nao_enviar_autor`:
  - Nos **35 eventos** padrão de `CONFIGURACOES_PADRAO`, **19 eventos operacionais** têm `nao_enviar_autor=True` e **16 eventos** (autenticação, convites, aprovação cadastral, lembretes de agenda, alertas de saldo/expiração e exclusão de cliente) têm `nao_enviar_autor=False` (`backend/apps/notificacoes/config_service.py`).
- Quando `nao_enviar_autor=True`, a resolução de destinatários remove o usuário autor dos destinatários diretos e expurga seu e-mail da lista `emails_cc` de forma case-insensitive (`backend/apps/notificacoes/config_service.py:659-699`).

### RN-10: Agendamento de Reuniões, Google Meet e Lembretes Escalonados 🟢 CONFIRMADO
- Reuniões (`Agendamento`) são vinculadas a um `Cliente` (com isolamento multi-tenant na criação e consulta por clientes), criam até **3 lembretes determinísticos** (`24h`, `30m`, `15m` antes — marcados como `ignorado` se já fora da janela no momento da criação/remarcação) e integram opcionalmente com Google Calendar/Meet (`backend/apps/schedule/services.py` e `views.py`).
- O cancelamento exige `motivo` obrigatório, marca lembretes `pendente` como `cancelado` e registra evento na trilha de auditoria.

### RN-11: Captura e Gravação de Áudio no Navegador com Encode MP3 🟢 CONFIRMADO
- O frontend captura áudio diretamente pelo microfone via Web Audio API e realiza encode PCM → MP3 no cliente usando `@breezystack/lamejs`, enviando `audio/mp3` pronto no upload multipart (`frontend/package.json` e `frontend/src/utils/`).

### RN-12: Trilha Forense Imutável com Encadeamento Criptográfico (Hash Chaining) 🟢 CONFIRMADO
- Eventos críticos gravam blocos sequenciais em `shm_forensic_audit_trail` (`ForensicAuditLog`) particionados por contrato (`contrato:{id}`), com payload serializado segundo **RFC 8785 (JCS)** (`backend/apps/core/canonical_json.py`) e hash encadeado ao `previous_hash` do bloco anterior (`backend/apps/contratos/forensic_service.py`).
- A tabela é protegida contra `UPDATE`/`DELETE` por triggers nativos de imutabilidade no banco de dados (testados para SQLite e verificados em migrations de `contratos`).

### RN-13: Selo Diário Pericial de Integridade Forense 🟢 CONFIRMADO
- `AuditDailySeal` (`shm_audit_daily_seal`) consolida os blocos diários de cada partição (`selar_particao_diaria`), permitindo auditoria consolidada via `/api/v1/auditoria/painel_integridade/`, `/api/v1/auditoria/selos_diarios/`, `/api/v1/auditoria/executar_diaria/` e verificação por scripts autônomos offline (`backend/apps/contratos/views.py:710-845`).

### RN-14: Desacoplamento da Estação Pericial e Governança de Notificações 🟢 CONFIRMADO
- A estação pericial de Hash Chaining opera em `/auditoria/hash-chaining` (`LogHashChainingPage.tsx`) com leitura consolidada, a configuração do Google Calendar fica isolada em `ConfiguracoesSistemaPage.tsx`, e a matriz de notificações em `ConfiguracoesNotificacoesPage.tsx` (`frontend/src/App.tsx`).

### RN-15: Armazenamento Híbrido Local-First com Espelhamento Google Drive 🟢 CONFIRMADO
- Anexos são gravados primeiro em `MEDIA_ROOT` local com hash SHA-256 calculado em chunks de 64KB; após commit (`transaction.on_commit`), `agendar_sincronizacao_arquivo` dispara thread background que espelha o arquivo na pasta do cliente no Google Drive (`[SHM] {Nome} (ID: {id})`) via `RegistroSincronizacaoDrive` (`backend/apps/core/storage/sync.py`).
- Signals `post_delete` disparam remoção espelhada no Google Drive; falhas ficam com status `erro`/`pendente` para retentativa via CLI `sincronizar_storage_drive` ou endpoint `/api/v1/pedidos/{id}/sincronizar_storage/`.

### RN-16: Emissão do Extrato Oficial de Contrato em PDF Vetorial (Dual-Engine) 🟢 CONFIRMADO
- A geração server-side (`ExtratoPdfService.gerar_extrato_pdf`) utiliza `WeasyPrint` (HTML/CSS Paged Media) com fallback automático para `ReportLab Platypus`, calculando checksum SHA-256 do PDF emitido, gravando em `ExtratoOficialGerado` e auditando em `ContratoAuditLog` (`DOWNLOAD_RELATORIO`, `ENVIO_RELATORIO`, `ENVIO_MENSAL_RELATORIO`).
- Suporta download síncrono (`GET .../extrato_pdf/`), disparo manual por e-mail (`POST .../enviar_extrato_email/`) e comando mensal CLI `enviar_extratos_mensais` (`backend/apps/contratos/views.py:425-513` e `management/commands/enviar_extratos_mensais.py`).

### RN-17: Raio-X Contínuo em Tempo Real e Saldo Projetado Pós-Aceites 🟢 CONFIRMADO
- `ContratoService.obter_dados_extrato` apura todas as demandas ativas em andamento (ciclos aguardando aprovação, em execução e aguardando aceite) e calcula `saldo_projetado = saldo_disponivel - horas_demandas_ativas`, destacando alertas de estouro de franquia quando negativo (`backend/apps/contratos/services.py` e `views.py:550-568`).

### RN-18: Parametrização Institucional e Identidade Corporativa (Branding Singleton) 🟢 CONFIRMADO
- `ConfiguracaoBranding` (`shm_configuracao_branding`) impõe registro único `id=1`, com validação de CNPJ de 14 dígitos (dígitos verificadores da Receita Federal), validação de imagens via Pillow com teto de **5.0 MB** (`validar_imagem_branding`) e suporte a remoção explícita de logotipo/assinatura (`backend/apps/core/models.py` e `views.py`).

### RN-19: Princípio da Não-Retroatividade e Chancela Pericial 🟢 CONFIRMADO
- Alterações em `ConfiguracaoBranding` aplicam-se apenas a relatórios emitidos posteriormente; PDFs históricos já arquivados preservam integralmente seu conteúdo e checksum SHA-256 (`backend/apps/core/views.py` e `contratos/pdf_service.py`).

### RN-20: Validação Cadastral PF/PJ, Aceite de Cliente e Trava de Exclusão 🟢 CONFIRMADO
- O cadastro de `Cliente` valida dígitos verificadores oficiais de CPF (11 dígitos) e CNPJ (14 dígitos) (`backend/apps/clientes/models.py`).
- Todo cliente criado inicia com status `pendente_aprovacao` e gera `ClienteAceiteLink` válido por **7 dias** (`ClienteViewSet.perform_create`). A aprovação pública via `AceiteClienteView` (`POST`) ativa o cliente (`status = ativo`) e marca `email_verificado = True` atomicamente (`backend/apps/clientes/services.py:23-120`).
- A exclusão definitiva de cliente (`ClienteService.excluir_cliente`, `backend/apps/clientes/services.py:124-210`) exige justificativa obrigatória e **bloqueia a operação caso o cliente possua qualquer contrato vinculado**, preservando integridade fiscal e registrando evento em `ClienteAuditLog` (`EXCLUSAO`).

### RN-21: Sincronização Automática de Pedido e Recálculo de Horas por Tarefas 🟢 CONFIRMADO
- Um `Pedido` não possui transição manual direta de fluxo de trabalho via estado do ciclo: `PedidoService.sincronizar_status_pedido` (`backend/apps/pedidos/services.py:121-141`) recalcula deterministicamente `pedido.status` por ordem de precedência dos ciclos vinculados:
  1. Sem ciclos → `aberto`
  2. Algum ciclo `aguardando_aprovacao` → `aguardando_aprovacao`
  3. Algum ciclo `aguardando_aceite` → `aguardando_aceite`
  4. Algum ciclo `em_execucao` ou `aprovado` → `em_execucao`
  5. Algum ciclo `orcado` → `em_orcamento`
  6. Todos os ciclos em `{aceito, cancelado}` → `concluido`
- `TarefaService.recalcular_horas_ciclo` (`backend/apps/tarefas/services.py:16-32`) soma exclusivamente `horas_realizadas` das tarefas com `status == "realizada"` e atualiza `ciclo.horas_realizadas`.

### RN-22: Comunicação Contextual em Árvore, Reações e Conversão em Tarefa 🟢 CONFIRMADO
- `Comentario` suporta respostas aninhadas via auto-relacionamento `parent`, anexos híbridos (`AnexoComentario`, remoção exclusiva pelo autor), toggle idempotente de reações (`reagir` — cria ou remove like) e conversão direta de comentário vinculado a um ciclo em `Tarefa` (`status="prevista"`, exclusiva para equipe da empresa via `IsEmpresaUser`) (`backend/apps/comunicacao/views.py`).

### RN-23: Blindagem de Contratos Encerrados, Duplicidade e Opt-In de E-mails 🟢 CONFIRMADO
- Contratos com status `concluido` ou `cancelado` **não permitem edição cadastral** (`ContratoViewSet.perform_update`, commit `0601f5e`), e exclusão (`DELETE /contratos/{id}/`) é sempre proibida (`ContratoViewSet.destroy`), exigindo cancelamento com justificativa mínima de 5 caracteres (`backend/apps/contratos/views.py:70-137`).
- Números de contrato duplicados recebem validação explícita na camada de serviço para evitar erro 500 de banco (`commit 6292934`).
- Destinatários adicionais de notificação do contrato (`ContratoEmailNotificacao`) recebem convite opt-in por Magic Link válido por **15 dias**, podendo confirmar (`confirmado`) ou recusar (`recusado`) sem autenticação (`backend/apps/contratos/views.py:346-352`, `623-708`).

### RN-24: Hardening de Segurança em Produção e Autenticação Tri-Modal 🟢 CONFIRMADO
- Em produção (`DEBUG=False`), `backend/config/settings.py:17-31` aborta a inicialização (`RuntimeError`) se `SECRET_KEY` estiver ausente/padrão/iniciada por `django-insecure-` ou se `ALLOWED_HOSTS` estiver vazio ou contiver `*` (`commit e7f6403`).
- `SIMPLE_JWT` opera com Access Token de `60 min`, Refresh Token de `7 dias`, rotação automática e `BLACKLIST_AFTER_ROTATION=True` (`commit 6f47ae5`).
- O sistema suporta 3 métodos de login: senha tradicional (`/api/v1/auth/token/`), Magic Login sem senha (`/api/v1/auth/magic-link/request|verify/`, validade **15 min**, token só retornado no payload se `DEBUG=True`) e Google OAuth2 (`/api/v1/auth/google/`, importação defensiva de `google-auth`, sem botões demo em produção — `commits 4f4a82e`, `fc9a8bf`).
- Uploads de documentos e anexos passam por validadores de extensão e limite de tamanho (máx. 10 anexos por pedido — `backend/apps/pedidos/services.py:57-59`).

### RN-25: Governança Cloud Storage Google Drive e Rotação de Permissões 🟢 CONFIRMADO
- Além do Service Account padrão, o módulo `core/storage/` suporta autorização OAuth dedicada (`autorizar_google_drive`), gerenciamento CLI (`gerenciar_storage_drive`), sincronização em lote (`sincronizar_storage_drive`) e rotação auditada do `email_google_drive` do cliente (`POST /api/v1/clientes/{id}/trocar_email_drive/` e atualização automática via `perform_update`), registrando `ClienteAuditLog` e notificando administradores in-app (`commits 7a3830d`, `82a32f3`).

### RN-26: Padrão Operacional de Interface (Kanban Modal, Confirmações e Filtros) 🟢 CONFIRMADO
- A criação de novos pedidos no dashboard Kanban ocorre por modal sobreposto (`NovoPedidoModal.tsx`, `commit 6acbb62`) com sincronização de filtros de contrato via `searchParams` (`commit e4df6e8`).
- Decisões destrutivas ou formais utilizam modal padronizado `ConfirmModal` (`commit 0400abe`), eliminando diálogos nativos inconsistentes.

---

## 3. Constantes e Parâmetros Críticos de Negócio

| Constante / Parâmetro | Valor | Arquivo / Localização | Confiança |
|---|---|---|---|
| `MAGIC_LOGIN_EXPIRATION_MINUTES` | `15` minutos | `backend/apps/accounts/views.py:24` | 🟢 CONFIRMADO |
| Validade `ClienteAceiteLink` | `7` dias | `backend/apps/clientes/views.py:175` | 🟢 CONFIRMADO |
| Validade `CicloMagicLink` (Orçamento / Aceite) | `7` dias | `backend/apps/ciclos/services.py:19` | 🟢 CONFIRMADO |
| Validade `CicloMagicLink` (Avaliação) | `data_termino` do contrato ou `90` dias | `backend/apps/ciclos/services.py:330-335` | 🟢 CONFIRMADO |
| Validade `ContratoEmailNotificacao` | `15` dias | `backend/apps/contratos/views.py:349, 625` | 🟢 CONFIRMADO |
| Validade `AceiteLink` (Contrato) | `30` dias | `backend/apps/contratos/views.py:378` | 🟢 CONFIRMADO |
| Tolerância de horas excedentes no Ciclo | `+30%` (`horas_estimadas * 1.30`) | `backend/apps/ciclos/services.py:227` | 🟢 CONFIRMADO |
| Teto de anexos por Pedido | `10` arquivos | `backend/apps/pedidos/services.py:58, 102` | 🟢 CONFIRMADO |
| Teto de imagem de Logo / Branding | `5 MB` (`5 * 1024 * 1024`) | `backend/apps/clientes/views.py:264` e `core/models.py` | 🟢 CONFIRMADO |
| Tamanho máximo de justificativa (mínimo) | `5` caracteres (cancelar contrato / excluir doc) | `backend/apps/contratos/views.py:109, 201` | 🟢 CONFIRMADO |
| Marcos de lembrete de Agendamento | `24h`, `30m`, `15m` | `backend/apps/schedule/models.py:157-160` | 🟢 CONFIRMADO |
| Marcos padrão de alerta de expiração de Contrato | `30`, `15`, `7` dias antes | `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py:18` | 🟢 CONFIRMADO |
| `SIMPLE_JWT` Access / Refresh | `60 min` / `7 dias` (com rotação + blacklist) | `backend/config/settings.py:200-206` | 🟢 CONFIRMADO |
| `PAGE_SIZE` padrão DRF | `20` itens | `backend/config/settings.py:195` | 🟢 CONFIRMADO |

---

## 4. Análise de Logs Operacionais e TODOs/FIXMEs

### 4.1 Evidências em `.logs/` 🟢 CONFIRMADO
Arquivos inspecionados em `/home/andre/Work/active/shm/.logs/`: `backend.err.log` (629 linhas, último registro em `18/Sep/2026`), `backend.log` (0 bytes), `frontend.err.log`, `frontend.log`, `mail.err.log`, `mail.log`.

1. **Vazamento de `QueryFunctionContext` na listagem de contratos (`backend.err.log`):**
   - Padrão recorrente observado em múltiplas datas (`17/Sep/2026` e `18/Sep/2026`):
     `GET /api/v1/contratos/?client=%5Bobject+Object%5D&queryKey%5B%5D=contratos&signal=%5Bobject+AbortSignal%5D HTTP/1.1" 200`
   - **Causa raiz técnica (`🟢 CONFIRMADO`):** A função `clientService.contratos.list` ([client.ts:118](file:///home/andre/Work/active/shm/frontend/src/api/client.ts#L118)) é passada diretamente como `queryFn: clientService.contratos.list` em chamadas `useQuery` do TanStack Query (ex.: `ContratosPage.tsx:60`, `AdminDashboardPage.tsx:299`, `NovoContratoModal.tsx:88`, `NovoPedidoModal.tsx:165` e `AppLayout.tsx:37`; padrão análogo também ocorre com `clientService.clientes.list`, `clientService.notificacoes.list` e `clientService.configuracoesNotificacoes.list`), fazendo o TanStack Query injetar `{ client, queryKey, signal, meta }` como primeiro argumento (`params`) na chamada Axios. O backend retorna `200` ignorando os parâmetros desconhecidos, mas polui requisições e impede caching/filtragem corretos.
2. **Fluxo esperado de refresh JWT (`backend.err.log` em `18/Sep/2026 17:46`):**
   - `GET /api/v1/auth/me/` retorna `401`, seguido imediatamente por `POST /api/v1/auth/token/refresh/` retornando `200` e repetição bem-sucedida das requisições autenticadas (`200`), comprovando o funcionamento do interceptor Axios de refresh.
3. **Erros transitórios de inicialização (`frontend.err.log`):**
   - `[vite] http proxy error: ... Error: connect ECONNREFUSED 127.0.0.1:8001` durante o boot simultâneo antes de o servidor Django aceitar conexões na porta `8001`.

### 4.2 TODOs / FIXMEs no Código 🟢 CONFIRMADO
- Varredura em `backend/apps/` e `frontend/src/` não encontrou marcadores `TODO`, `FIXME`, `HACK` ou `XXX` pendentes em lógica de negócio (apenas strings de placeholder de máscara em `ConfiguracoesBrandingPage.tsx`).

---

## 5. Pontos de Atenção e Decisões Reconciliadas (`🟢 CONFIRMADO` / `🟡 INFERIDO`)

1. **Trava de Tolerância de +30% em `solicitar_aceite` e `aceitar_ciclo` (`🟢 CONFIRMADO` / `🟡 INFERIDO`):** Validado em `_reversa_sdd/questions.md#pergunta-12.2` (`2026-12-16`) que a trava de +30% deve ser exigida **também em `solicitar_aceite`** (além de `aceitar_ciclo`). A reconciliação conceitual entre `justificativa_excedente` + auditoria N1 (código atual) vs aditivo prévio (`Q-01`), bem como o fluxo formal de `StatusCiclo.CANCELADO` + recálculo no `DELETE`, permanecem registrados como observações moderadas (`🟡`) em `_reversa_sdd/gaps.md`.
2. **Scheduler / Serviço Periódico em Produção para Comandos Periódicos (`🟢 CONFIRMADO`):** Validado em `_reversa_sdd/questions.md#pergunta-18.1` (`2026-12-16`) adotar serviço de agendamento periódico dedicado no `docker-compose.prod.yml` (`cron`/worker dedicado ou Celery Beat) para `enviar_extratos_mensais`, `verificar_expiracao_contratos`, `processar_lembretes_schedule` e `sincronizar_storage_drive`, substituindo a thread daemon de `NotificacoesConfig.ready()`. (Escolha específica de orquestrador cron vs Celery Beat mantida como `🟡` em `_reversa_sdd/gaps.md`.)
3. **Transições de `StatusAgendamento` (`em_andamento` / `realizado`) e `StatusPresenca` (`🟢 CONFIRMADO` / `🟡 INFERIDO`):** Validado em `_reversa_sdd/questions.md#pergunta-17.2` (`2026-12-16`) que esses estados serão implementados com rotinas/endpoints próprios de transição (detalhamento específico de payloads registrado em `_reversa_sdd/gaps.md`).
