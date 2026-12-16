# Módulo `contratos` — Especificação de Requisitos

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## Visão Geral
O módulo `contratos` (`backend/apps/contratos/`) é o núcleo jurídico, contábil e pericial do **SHM — Support Hours Manager**. 🟢  
Ele gerencia o ciclo de vida completo de contratos de horas de suporte (`CT-YYYY-NNNN`), incluindo carência e aproveitamento/compensação de saldo na abertura, aceite eletrônico público via Magic Link de 30 dias, cofre documental com integridade SHA-256 (limite de 5 documentos e 25 MB), opt-in de destinatários de e-mail por Magic Link de 15 dias, apuração de extrato com **Raio-X em Tempo Real**, emissão de **Extrato Oficial em PDF** em arquitetura 3-tier com branding singleton e espelhamento no Google Drive, fechamento mensal automatizado via CLI (`enviar_extratos_mensais`) e a **Trilha de Auditoria Forense imutável** com Hash Chaining RFC 8785 e Selo Diário Pericial (`AuditDailySeal`). 🟢

## Responsabilidades
- Gerenciar contratos (`NOVO`, `ADITIVO`, `RENOVACAO`), numeração sequencial automática `CT-YYYY-NNNN`, carência, saldos devedores/remanescentes e transição controlada de status (`pendente_aceite`, `ativo`, `concluido`, `cancelado`, `suspenso`, `expirado`) (`backend/apps/contratos/models.py:16-173`, `services.py:18-193`, `views.py:51-166`). 🟢
- Conduzir o aceite eletrônico público do contrato via `AceiteLink` (validade de 30 dias, uso único, IP e User-Agent) com disparo automático de notificações in-app e e-mail corporativo (`backend/apps/contratos/services.py:422-523`, `views.py:570-620`, `email_service.py:394-930`). 🟢
- Administrar o cofre de documentos anexos (`ContratoDocumento`) com validação de quantidade, tamanho, whitelist de extensões, cálculo de `hash_sha256`, auditoria de upload/download/exclusão e verificação criptográfica de integridade sob demanda (`backend/apps/contratos/models.py:12-14, 174-208`, `services.py:724-883`, `views.py:168-273`). 🟢
- Gerenciar a lista de e-mails de notificação do contrato com fluxo opt-in/opt-out público de 15 dias (`ContratoEmailNotificacao`), mantendo sincronia com `contrato.emails_notificacao` e trilha de auditoria (`backend/apps/contratos/models.py:410-472`, `email_service.py:42-391`, `views.py:275-364, 623-707`). 🟢
- Consolidar o extrato contábil e **Raio-X em Tempo Real** (`obter_dados_extrato`), compilar o Extrato Oficial em PDF vetorial 3-tier (`WeasyPrint` → `ReportLab` → `pydyf`/PDF-1.4), persistir em `MEDIA_ROOT` + `ExtratoOficialGerado`, enfileirar espelhamento no Google Drive e executar o fechamento mensal automatizado (`backend/apps/contratos/services.py:526-721`, `pdf_service.py:27-818`, `management/commands/enviar_extratos_mensais.py:14-144`). 🟢
- Prover a camada de **Auditoria Forense Digital** (`ForensicAuditService`, `ForensicAuditLog`, `AuditDailySeal`) com encadeamento criptográfico SHA-256 particionado (RFC 8785), imutabilidade em 3 camadas (ORM + QuerySet + trigger PostgreSQL), escrita dupla reflexa nos logs legados, painel consolidado de integridade e selagem diária em `/api/v1/auditoria/` (`backend/apps/contratos/models.py:246-396`, `forensic_service.py:28-343`, `views.py:521-546, 710-845`, `migrations/0008_forensic_audit_trail_and_trigger.py:10-37`). 🟢

## Regras de Negócio
- **RN-CNT-01 — Numeração `CT-YYYY-NNNN` e inicialização do saldo:** Se `numero` não for informado na criação, `ContratoService.gerar_numero` gera `CT-{ano}-{seq:04d}` incremental com loop anti-colisão; se informado, normaliza com `.strip().upper()` e rejeita duplicidade via `ValidationError`. O saldo inicial é sempre igual a `horas_contratadas` (`services.py:18-62, 94-114`). 🟢
- **RN-CNT-02 — Abertura atômica com migração/compensação e emissão de vínculos:** `ContratoService.criar_contrato` (`@transaction.atomic`) grava `ContratoAuditLog(CRIACAO)`, opcionalmente executa `SaldoService.migrar_saldo_contratos_vencidos` (`resgatar_saldo_contrato_id`/`resgatar_saldo_horas`) e `SaldoService.compensar_debito_contrato_anterior` (`compensar_debito_contrato_id`/`compensar_debito_horas`), cria `AceiteLink` válido por 30 dias, envia `CONTRATO_ACEITE_SOLICITADO` e sincroniza os destinatários de `emails_notificacao` com tokens de 15 dias (`services.py:48-193`). 🟢
- **RN-CNT-03 — Bloqueio de exclusão e imutabilidade de contratos encerrados:** `DELETE /api/v1/contratos/{id}/` é permanentemente bloqueado (`ValidationError` HTTP 400), exigindo uso de `/cancelar/`. Contratos com status `concluido` ou `cancelado` também bloqueiam edição cadastral (`PUT`/`PATCH`) em `perform_update` (`views.py:70-93`). 🟢
- **RN-CNT-04 — Encerramento formal (`cancelar` e `concluir`):** Ambas as ações exigem `IsEmpresaAdmin` e gravam `ContratoAuditLog`. `cancelar` exige `justificativa` com mínimo de 5 caracteres após `.strip()`, rejeita se já estiver `cancelado` e registra `cancelado_por`/`cancelado_em`; `concluir` rejeita se já estiver `concluido` e registra `concluido_por`/`concluido_em` (`views.py:104-166`). 🟢
- **RN-CNT-05 — Formalização pública do aceite eletrônico (30 dias, uso único):** `GET/POST /api/v1/contratos/aceite/<uuid:token>/` desabilita autenticação (`authentication_classes = []`, `AllowAny`). No `POST`, `ContratoService.formalizar_aceite` (`@transaction.atomic`) retorna 404 se inexistente, 409 se `usado=True`, 410 se expirado (> 30 dias); quando válido, marca `usado=True` com IP/UA, promove `contrato.status = "ativo"` e `data_aceite = now()`, grava `ContratoAuditLog(ACEITE)`, cria `Notification` in-app via `NotificacaoConfigService("CONTRATO_ATIVADO")` e dispara `enviar_email_contrato_ativado` (`views.py:570-620`, `services.py:422-523`). 🟢
- **RN-CNT-06 — Gestão documental com integridade SHA-256:** Cada contrato aceita no máximo **5 documentos** (`ContratoDocumento`), até **25 MB** cada, restritos às 11 extensões `pdf, doc, docx, xls, xlsx, png, jpg, jpeg, ppt, pptx, mp3`. O upload calcula e persiste `hash_sha256` + `ContratoAuditLog(UPLOAD_DOCUMENTO)`. A remoção (`deletar_documento`) exige `EMPRESA_ADMIN` ou `is_superuser` e `justificativa`/`motivo` `>= 5` chars; o download grava `DOWNLOAD_DOCUMENTO`; `verificar_documento` recalcula o SHA-256 do arquivo em storage e compara com o hash registrado (`models.py:12-14, 174-208`, `services.py:724-883`, `views.py:168-273`). 🟢
- **RN-CNT-07 — Isolamento multi-tenant e regra de gerente titular (`_is_gerente_do_contrato`):** Em `get_queryset()`, usuários internos (`is_empresa`) enxergam todos os contratos; usuários de cliente enxergam apenas `cliente_id == user.cliente_id`; usuários sem vínculo recebem queryset vazio. A função `_is_gerente_do_contrato(user, contrato)` autoriza `is_superuser`, `is_staff`, ou `CLIENTE_GERENTE` do mesmo cliente cujo `email` coincida (case-insensitive) com `contrato.gestor_email` — ou qualquer `CLIENTE_GERENTE` do cliente se `gestor_email` estiver vazio (`views.py:34-48, 95-102`). 🟢
- **RN-CNT-08 — Fluxo opt-in de e-mails de notificação (15 dias):** `atualizar_emails` atualiza `contrato.emails_notificacao` e chama `sincronizar_destinatarios_contrato`, criando `ContratoEmailNotificacao` (`status=pendente`, expiração de 15 dias) e enviando convite; destinatários removidos da lista são excluídos do banco. O destinatário pode consultar `GET confirmar_email/<token>/`, confirmar via `POST confirmar_email/<token>/` (410 se expirado; marca `confirmado`, `ativo=True`, sincroniza JSON e grava `CONFIRMACAO_EMAIL`) ou recusar via `POST recusar_email/<token>/` (`recusado`, `ativo=False`, grava `RECUSA_EMAIL`) (`models.py:410-472`, `email_service.py:243-391`, `views.py:275-364, 623-707`). 🟢
- **RN-CNT-09 — Carência, saldo devedor, saldo remanescente e elegibilidade:** `em_carencia` é `True` quando `data_fim_carencia >= timezone.localdate()`; `saldo_devedor` retorna `abs(saldo)` se `saldo < 0`; `saldo_remanescente` retorna `saldo` apenas quando `saldo > 0`, `status == "expirado"` e `em_carencia` é `True`. `ContratoQuerySet.elegiveis_para_migracao` filtra contratos do cliente com `saldo > 0` que estejam `expirado`/`concluido` ou com `data_termino < hoje`; `.devedores` filtra `saldo < 0` (`models.py:61-80, 151-172`). 🟢
- **RN-CNT-10 — Extrato consolidado e Raio-X em Tempo Real:** `ContratoService.obter_dados_extrato` lista ciclos `ACEITO` ordenados por `-aceito_em`, calcula `conciliacao` a partir de `HistoricoSaldo` (`TRANSFERENCIA_RECEBIMENTO` e `TRANSFERENCIA_ENVIO`) e monta o Raio-X (`projecao_saldo` e `demandas_em_andamento`) agrupando ciclos ativos não aceitos/cancelados (`aguardando_orcamento`, `em_execucao`, `aguardando_entrega`) e pedidos abertos sem ciclos, calculando `saldo_projetado = saldo_atual - total_horas_comprometidas` e `previsao_estouro` (`services.py:526-721`, `views.py:549-568`). 🟢
- **RN-CNT-11 — Emissão de Extrato Oficial PDF 3-tier, branding singleton e Google Drive:** `ExtratoPdfService.gerar_extrato_pdf` carrega `ConfiguracaoBranding.get_instancia()`, compila o PDF via `WeasyPrint` com fallback para `ReportLab Platypus` e `pydyf`/PDF-1.4 mínimo, executa 2 passagens (preliminar para hash e final com hash embutido), salva em `MEDIA_ROOT/clientes/{cliente_id}/contratos/{contrato_id}/extratos/Extrato-{numero}-{MM-YYYY}.pdf`, registra `ExtratoOficialGerado` + `ContratoAuditLog` e agenda espelhamento no Google Drive via `agendar_sincronizacao_arquivo` (`pdf_service.py:619-818`, `views.py:425-512`). 🟢
- **RN-CNT-12 — Fechamento mensal automatizado de extratos:** O management command `enviar_extratos_mensais` seleciona contratos `ATIVO`, verifica se houve ciclos `ACEITO` (`aceito_em`) ou registros em `HistoricoSaldo` (`criado_em`) no mês de referência (padrão: mês anterior; ignorado com `--forcar`), gera PDF com `origem=MENSAL_AUTOMATICO` e despacha aos destinatários elegíveis (`gestor_email` + `ContratoEmailNotificacao` com `status=confirmado`) (`management/commands/enviar_extratos_mensais.py:14-144`, `email_service.py:1421-1545`). 🟢
- **RN-CNT-13 — Trilha de Auditoria Forense RFC 8785 e imutabilidade em 3 camadas:** `ForensicAuditService.registrar_evento` exige `justificativa >= 10` chars para nível `N1`, resolve partição (`particao` | `contrato:{id}` | `cliente:{id}` | `"global"`), normaliza payload e calcula `payload_hash` via `sha256_canonical_json`, trava o último elo com `select_for_update()` em `transaction.atomic()`, encadeia `GENESIS_HASH` → `previous_hash` → `current_hash`, persiste `ForensicAuditLog` e executa escrita dupla reflexa em `ContratoAuditLog`/`ClienteAuditLog`. Mutações (`update`/`delete`) são barradas em `ForensicAuditLog.save/delete`, `ForensicAuditLogQuerySet.update/delete` e no trigger PostgreSQL `trg_forensic_audit_immutable` (`models.py:246-372`, `forensic_service.py:28-207`, `migrations/0008_forensic_audit_trail_and_trigger.py:10-37`). 🟢
- **RN-CNT-14 — Verificação criptográfica e Selo Diário Pericial (`AuditDailySeal`):** `verificar_integridade_particao` percorre todos os elos do gênese ao topo validando `previous_hash`, `payload_hash` (RFC 8785) e `current_hash`, retornando `integro` (HTTP 200) ou `rompido` (HTTP 409) com `registro_falha_sequencia`. `selar_particao_diaria` grava/atualiza `AuditDailySeal` com `selo_digest = SHA256(particao|data|ultima_seq|ultimo_hash|total_eventos)`. O painel global, histórico de selos e execução manual em `/api/v1/auditoria/` são exclusivos de `IsEmpresaAdmin` (`forensic_service.py:210-343`, `views.py:521-546, 710-845`, `urls_auditoria.py:8-12`). 🟢
- **RN-CNT-15 — Notificações e supressão ao autor na migração e compensação:** `notificar_e_auditar_migracao_saldo` e `notificar_e_auditar_compensacao_debito` gravam `ContratoAuditLog` (origem e destino), chamam `ForensicAuditService` N1 em `try/except`, disparam e-mail corporativo e criam `Notification` in-app via `NotificacaoConfigService` removendo o próprio autor (`u.id == autor.id`) (`services.py:196-419`). 🟢
- **RN-CNT-16 — Governança declarativa de notificações (`NotificacaoConfigService`):** `CONTRATO_CONVITE_CONFIRMACAO`, `CONTRATO_ACEITE_SOLICITADO`, `CONTRATO_ATIVADO`, `CONTRATO_MIGRACAO_SALDO` e `CONTRATO_COMPENSACAO_DEBITO` consultam `NotificacaoConfigService` antes de enviar e-mail (`email_service.py:198-199, 590-591, 848-849, 1056-1057, 1251-1252`). **Spec alvo:** `NotificacaoConfigService` **deve governar também** `enviar_extrato_oficial_email`, respeitando `ativo=True` em `ContratoEmailNotificacao` e validando destinatários vinculados *(validado em `_reversa_sdd/questions.md#pergunta-16.1`, 2026-12-16)*. 🟢
- **RN-CNT-17 — Defeito a corrigir em `reenviar_convite_email`:** No legado (`views.py:1-32, 349, 360`), `ContratoViewSet.reenviar_convite_email` referencia `timedelta` e `ContratoEmailNotificacaoSerializer` sem importá-los, gerando `NameError`. **Spec alvo:** registrado como **defeito a corrigir** adicionando os imports ausentes *(validado em `_reversa_sdd/questions.md#pergunta-11`, 2026-12-16)*. 🟢
- **RN-CNT-18 — Política RBAC, sigilo de tokens e integridade terminal/forense (Spec alvo validada):** (1) Restringir a `EMPRESA_ADMIN` ações administrativas de `contratos` (e-mails, documentos, extrato), retirando `EMPRESA_TECNICO`; manter leitura de `auditoria`, `trilha_forense`, `verificar_integridade` e `extrato` para `CLIENTE_ANALISTA` do mesmo cliente (`questions.md#pergunta-5.2, 5.3`). (2) Ocultar `aceite_token` e `destinatarios[].token` quando `DEBUG=False` e para perfis não administrativos (`questions.md#pergunta-14.1`). (3) Estender `ForensicAuditService` (N1, *fail-closed*) para criação, edição, cancelamento, conclusão, aceite e documentos, e bloquear transições entre `concluido` ↔ `cancelado` ou com pedidos/ciclos em aberto (`questions.md#pergunta-14.2, 14.3`). (4) Definir código de verificação no PDF distinto do `hash_final` em disco, incluir timestamp/UUID no nome do arquivo em `MEDIA_ROOT` e unificar `creditos_migrados` (`questions.md#pergunta-13`). 🟢

## Requisitos Funcionais

| ID | Requisito | Prioridade | Critério de Aceite |
|----|-----------|-----------|-------------------|
| RF-01 | CRUD administrativo de contratos (`GET/POST /api/v1/contratos/`, `GET/PUT/PATCH /api/v1/contratos/{id}/`) com isolamento multi-tenant na leitura, bloqueio de exclusão (`DELETE` → 400) e bloqueio de edição em status `concluido`/`cancelado`. 🟢 | Must | `IsEmpresaAdmin` cria e edita; `CT-YYYY-NNNN` gerado automaticamente se omitido; `DELETE` retorna 400; `PUT/PATCH` em contrato encerrado retorna 400. |
| RF-02 | Aproveitamento de saldo remanescente (`resgatar_saldo_*`) e compensação de saldo devedor (`compensar_debito_*`) na abertura do contrato com auditoria dupla e notificações. 🟢 | Should | Ao informar contrato origem/devedor e horas na criação, aciona `SaldoService`, grava `ContratoAuditLog`, `ForensicAuditLog` N1, envia e-mail e cria `Notification` suprimindo o autor. |
| RF-03 | Encerramento formal de contratos via `POST /api/v1/contratos/{id}/cancelar/` (justificativa >= 5 chars) e `POST /api/v1/contratos/{id}/concluir/`. 🟢 | Must | Restritos a `IsEmpresaAdmin`; atualizam status e autor/timestamp, gravam `ContratoAuditLog` e rejeitam re-execução no mesmo status (HTTP 400). |
| RF-04 | Aceite eletrônico público via Magic Link de 30 dias (`GET/POST /api/v1/contratos/aceite/<uuid:token>/`) e reenvio administrativo (`POST /api/v1/contratos/{id}/reenviar_aceite/`). 🟢 | Must | `GET` retorna dados do contrato sem login; `POST` ativa o contrato (`ativo`), grava IP/UA e retorna 200 (ou 409 se usado, 410 se expirado, 404 se inválido). |
| RF-05 | Upload (`upload_documento`), exclusão (`DELETE/POST documentos/{doc_id}/`), download auditado (`documentos/{doc_id}/download/`) e verificação SHA-256 (`documentos/{doc_id}/verificar/`) de documentos anexos. 🟢 | Must | Respeita limite de 5 arquivos, 25 MB e 11 extensões; exclusão exige `EMPRESA_ADMIN` e justificativa >= 5 chars; download e verificação restritos a empresa ou gerente titular. |
| RF-06 | Gestão de e-mails de notificação opt-in (`PATCH/POST atualizar_emails/`, `POST reenviar_convite_email/`) e fluxo público de 15 dias (`GET/POST confirmar_email/<token>/`, `POST recusar_email/<token>/`). 🟢 | Should | Sincroniza `ContratoEmailNotificacao` e JSON do contrato; confirmação/recusa pública atualiza status e grava `ContratoAuditLog`; confirmação expirada retorna HTTP 410. |
| RF-07 | Apuração de extrato JSON consolidado com **Raio-X em Tempo Real** (`GET /api/v1/contratos/{id}/extrato/`). 🟢 | Must | Retorna `contrato`, `historico_ciclos`, `auditoria`, `conciliacao`, `projecao_saldo` e `demandas_em_andamento` (incluindo pedidos sem ciclos e previsão de estouro). |
| RF-08 | Emissão de Extrato Oficial em PDF 3-tier (`GET /api/v1/contratos/{id}/extrato_pdf/`), registro em `ExtratoOficialGerado` e espelhamento no Google Drive. 🟢 | Must | Retorna `application/pdf` com `Content-Disposition` e `X-SHA256-Checksum`, salva arquivo local em `MEDIA_ROOT`, grava `ContratoAuditLog` e agenda sync Drive. |
| RF-09 | Consulta de destinatários elegíveis (`GET /destinatarios_extrato/`), envio sob demanda do extrato PDF por e-mail (`POST /enviar_extrato_email/`) e registro manual de emissão (`POST /auditar_relatorio/`). 🟢 | Should | Inclui `gestor_email` e destinatários `CONFIRMADO`; envia e-mail com PDF anexado e atualiza `destinatarios_notificados`; erro sem destinatários retorna HTTP 400. |
| RF-10 | Rotina CLI de fechamento mensal (`python manage.py enviar_extratos_mensais [--mes] [--ano] [--contrato-id] [--forcar]`). 🟢 | Should | Itera contratos `ATIVO` com ciclos `ACEITO` ou `HistoricoSaldo` no período (ou todos com `--forcar`), gera PDF `MENSAL_AUTOMATICO` e despacha aos elegíveis. |
| RF-11 | Consulta à auditoria legada (`GET /auditoria/`) e à trilha forense paginada (`GET /trilha_forense/?nivel=N1\|N2\|N3`). 🟢 | Must | `auditoria` retorna `ContratoAuditLog` ordenado por `-timestamp`; `trilha_forense` filtra partição `contrato:{id}` por `-sequencia` com filtro opcional de nível. |
| RF-12 | Verificação criptográfica da cadeia RFC 8785 por contrato (`GET/POST /api/v1/contratos/{id}/verificar_integridade/`). 🟢 | Must | Recalcula `previous_hash`, `payload_hash` e `current_hash`; retorna HTTP 200 (`status: integro`) ou HTTP 409 (`status: rompido`) apontando sequência e hashes divergentes. |
| RF-13 | Governança forense global (`/api/v1/auditoria/painel_integridade/`, `/selos_diarios/`, `/executar_diaria/`) exclusiva de `IsEmpresaAdmin`. 🟢 | Must | Painel verifica todas as partições; `selos_diarios` filtra por `particao` e `limite` (padrão 100); `executar_diaria` lavra `AuditDailySeal` e audita todas as partições. |

## Requisitos Não Funcionais

| Tipo | Requisito inferido | Evidência no código | Confiança |
|------|--------------------|---------------------|-----------|
| Integridade / Atomicidade | Criação de contrato, formalização de aceite, upload/exclusão de documentos e gravação na trilha forense executam dentro de `@transaction.atomic` (com `select_for_update()` no último elo da partição em `ForensicAuditService`). | `services.py:48, 422, 726, 789`, `forensic_service.py:113-120` | 🟢 |
| Segurança / Imutabilidade | Proteção *append-only* em 3 camadas para `ForensicAuditLog`: métodos `save`/`delete` do Model, `update`/`delete` do QuerySet e trigger PostgreSQL `trg_forensic_audit_immutable` (`BEFORE UPDATE OR DELETE`). | `models.py:252-261, 359-371`, `migrations/0008_forensic_audit_trail_and_trigger.py:10-27` | 🟢 |
| Segurança / Criptografia | Hashing SHA-256 para documentos (`calcular_hash_sha256`), selos diários (`selar_particao_diaria`) e encadeamento canônico RFC 8785 (`sha256_canonical_json`, `calculate_current_hash`). | `services.py:763, 846`, `forensic_service.py:110-141, 328-330` | 🟢 |
| Segurança / Rotas Públicas | `AceiteContratoView`, `ConfirmarEmailNotificacaoView` e `RecusarEmailNotificacaoView` anulam `authentication_classes = []` e usam `AllowAny`, evitando bloqueio por JWT expirado no navegador do cliente. | `views.py:571-572, 627-628, 691-692` | 🟢 |
| Disponibilidade / Resiliência PDF | Compilação de extrato PDF em 3 níveis com fallback automático (`WeasyPrint` → `ReportLab Platypus` → `pydyf` / PDF-1.4 mínimo) caso bibliotecas C/GTK não estejam instaladas. | `pdf_service.py:50-636` | 🟢 |
| Capacidade / Upload | Limite explícito de 5 documentos por contrato, 25 MB (`25 * 1024 * 1024` bytes) por arquivo e whitelist de 11 extensões. | `models.py:12-14`, `services.py:739-761` | 🟢 |
| Observabilidade | Medição de latência em milissegundos nas verificações forenses (`tempo_verificacao_ms`, `latencia_ms`), logging estruturado em `pdf_service`/`email_service`/`services` e gravação de `ip_origem`/`user_agent` nos logs. | `forensic_service.py:218, 296`, `views.py:783, 826`, `models.py:232-233, 305-306` | 🟢 |
| Performance (Débito Técnico) | `ContratoViewSet` usa `select_related`/`prefetch_related` para documentos, PDFs e auditoria, mas `ContratoSerializer` dispara queries adicionais por contrato (`aceite_links.order_by().first()` 3x e 2 agregações em `HistoricoSaldo`). | `views.py:52-55`, `serializers.py:201-235` | 🟢 |

> Inferido a partir do código. Validar requisitos de SLA e volumetria da varredura forense síncrona com a equipe de operações.

## Critérios de Aceitação

```gherkin
# Fluxo 1: Criação de Contrato e Proteção contra Exclusão/Edição Encerrada
Dado um administrador autenticado (EMPRESA_ADMIN) informando cliente válido e horas_contratadas "100.00" sem número
Quando envia POST /api/v1/contratos/
Então o sistema cria o contrato com número "CT-YYYY-NNNN", saldo "100.00", status "pendente_aceite", gera AceiteLink válido por 30 dias, grava ContratoAuditLog(criacao), dispara e-mail e retorna HTTP 201

Dado um contrato existente no sistema
Quando um administrador envia DELETE /api/v1/contratos/{id}/
Então a API recusa a exclusão com HTTP 400 orientando a utilizar o cancelamento com justificativa

Dado um contrato com status "concluido" ou "cancelado"
Quando um administrador envia PATCH /api/v1/contratos/{id}/
Então a API bloqueia a alteração cadastral com HTTP 400 preservando a integridade histórica

# Fluxo 2: Aceite Eletrônico Público via Magic Link (30 dias)
Dado um AceiteLink válido, não usado e dentro do prazo de 30 dias
Quando um gestor não autenticado envia POST /api/v1/contratos/aceite/{token}/
Então o link é marcado como usado com IP e User-Agent, o contrato muda para status "ativo" com data_aceite, grava ContratoAuditLog(aceite), notifica destinatários de CONTRATO_ATIVADO e retorna HTTP 200

Dado um AceiteLink já utilizado ou com data_expiracao vencida
Quando ocorre POST /api/v1/contratos/aceite/{token}/
Então a API retorna HTTP 409 Conflict (se já usado) ou HTTP 410 Gone (se expirado)

# Fluxo 3: Cofre Documental com Integridade SHA-256
Dado um contrato com menos de 5 documentos
Quando EMPRESA_ADMIN envia arquivo ".pdf" de até 25 MB para POST /api/v1/contratos/{id}/upload_documento/
Então o sistema calcula o SHA-256, persiste ContratoDocumento, grava ContratoAuditLog(upload_documento) e retorna HTTP 201

Dado um contrato que já possui 5 documentos ou upload de extensão ".exe" / tamanho > 25 MB
Quando EMPRESA_ADMIN envia POST /api/v1/contratos/{id}/upload_documento/
Então a API rejeita com HTTP 400

Dado um documento salvo cujo arquivo em disco não foi alterado
Quando usuário interno ou gerente titular do contrato solicita GET /api/v1/contratos/{id}/documentos/{doc_id}/verificar/
Então a API retorna HTTP 200 com "integro": true e hash_calculado igual ao hash_registrado

# Fluxo 4: Opt-in de E-mails de Notificação (15 dias)
Dado um ContratoEmailNotificacao pendente dentro do prazo de 15 dias
Quando o destinatário envia POST /api/v1/contratos/confirmar_email/{token}/
Então o status passa para "confirmado", o JSON contrato.emails_notificacao é sincronizado, é gravado ContratoAuditLog(confirmacao_email) e retorna HTTP 200

Dado um ContratoEmailNotificacao expirado (> 15 dias)
Quando o destinatário envia POST /api/v1/contratos/confirmar_email/{token}/
Então o registro é marcado como "expirado" e a API retorna HTTP 410 Gone

# Fluxo 5: Extrato Oficial PDF, Raio-X e Envio por E-mail
Dado um contrato com ciclos aceitos e demandas em andamento
Quando o gerente titular do contrato ou usuário da empresa solicita GET /api/v1/contratos/{id}/extrato_pdf/
Então o sistema compila o PDF (WeasyPrint/ReportLab/fallback), grava ExtratoOficialGerado + arquivo em MEDIA_ROOT, enfileira sync no Google Drive, grava ContratoAuditLog e retorna HTTP 200 com Content-Type "application/pdf" e header "X-SHA256-Checksum"

Dado um contrato sem nenhum destinatário elegível e sem e-mails informados
Quando é enviado POST /api/v1/contratos/{id}/enviar_extrato_email/
Então a API retorna HTTP 400 informando ausência de destinatário válido

# Fluxo 6: Auditoria Forense RFC 8785, Imutabilidade e Selo Diário
Dado uma partição "contrato:{id}" com registros encadeados íntegros
Quando é solicitado GET /api/v1/contratos/{id}/verificar_integridade/
Então a API recalcula previous_hash, payload_hash e current_hash de toda a cadeia e retorna HTTP 200 com "status": "integro"

Dado que qualquer registro da partição teve seu payload ou hash adulterado
Quando é solicitado GET /api/v1/contratos/{id}/verificar_integridade/
Então a API detecta a divergência e retorna HTTP 409 Conflict com "status": "rompido" e "registro_falha_sequencia"

Dado um registro já persistido em ForensicAuditLog
Quando qualquer código tenta executar .save() de atualização, .delete() ou QuerySet.update()/delete()
Então o sistema lança ValidationError proibindo mutação na trilha append-only
```

## Prioridade (MoSCoW)

| Requisito | MoSCoW | Justificativa |
|-----------|--------|---------------|
| RF-01, RF-03 e RF-04 (CRUD, bloqueio exclusão, cancelar/concluir, aceite 30d) | Must | Núcleo contratual consumido por `pedidos`, `ciclos`, `saldo`, `clientes` e `notificacoes`. 🟢 |
| RF-05 (Cofre documental e verificação SHA-256) | Must | Requisito jurídico/contratual central com suíte dedicada (`test_contratos_features.py`). 🟢 |
| RF-07 e RF-08 (Extrato Raio-X e PDF 3-tier + Drive) | Must | Principal entregável de transparência para o cliente (`test_extrato_pdf.py`, `test_branding.py`). 🟢 |
| RF-11, RF-12 e RF-13 (Auditoria forense RFC 8785, verificação e selo diário) | Must | Garantia pericial e de conformidade do sistema (`test_forensic_hash_chaining.py`, `test_audit_*`). 🟢 |
| RF-02, RF-06, RF-09 e RF-10 (Migração/compensação na abertura, opt-in 15d, envio de extrato e fechamento mensal CLI) | Should | Fluxos relevantes de automação e transparência com operação manual alternativa disponível. 🟢 |

> Prioridade inferida por posição na cadeia de dependências entre módulos, criticidade contábil/pericial e cobertura de testes observada.

## Rastreabilidade de Código

| Arquivo | Função / Classe | Cobertura |
|---------|-----------------|-----------|
| `backend/apps/contratos/models.py` | Enums (`StatusContrato`, `TipoContrato`, `TipoDocumentoContrato`, `StatusConfirmacaoEmail`, `TipoEventoContratoAudit`, `NivelRelevanciaAudit`, `OrigemExtrato`), `ContratoQuerySet`, `Contrato`, `ContratoDocumento`, `ContratoPDF`, `ContratoAuditLog`, `ForensicAuditLogQuerySet`, `ForensicAuditLog`, `AuditDailySeal`, `AceiteLink`, `ContratoEmailNotificacao`, `ExtratoOficialGerado`, `caminho_extrato_contrato` | 🟢 |
| `backend/apps/contratos/services.py` | `ContratoService` (`gerar_numero`, `criar_contrato`, `notificar_e_auditar_migracao_saldo`, `notificar_e_auditar_compensacao_debito`, `formalizar_aceite`, `obter_dados_extrato`), `ContratoDocumentoService` (`adicionar_documento`, `excluir_documento`, `verificar_integridade`) | 🟢 |
| `backend/apps/contratos/forensic_service.py` | `ForensicAuditService` (`validar_justificativa_n1`, `resolver_particao`, `registrar_evento`, `verificar_integridade_particao`, `selar_particao_diaria`) | 🟢 |
| `backend/apps/contratos/pdf_service.py` | `ExtratoPdfService` (`_obter_logo_base64`, `_compilar_pdf_reportlab`, `_compilar_pdf_fallback`, `compilar_html_para_pdf`, `gerar_extrato_pdf`) | 🟢 |
| `backend/apps/contratos/email_service.py` | `ContratoEmailNotificacaoService` (branding, convite 15d, aceite 30d, ativação, migração saldo, compensação débito, extrato oficial) | 🟢 |
| `backend/apps/contratos/serializers.py` | `ContratoPDFSerializer`, `ContratoDocumentoSerializer`, `ContratoAuditLogSerializer`, `ContratoEmailNotificacaoSerializer`, `ContratoSerializer`, `ForensicAuditLogSerializer`, `AuditDailySealSerializer` | 🟢 |
| `backend/apps/contratos/views.py` | `_is_gerente_do_contrato`, `ContratoViewSet`, `AceiteContratoView`, `ConfirmarEmailNotificacaoView`, `RecusarEmailNotificacaoView`, `PainelIntegridadeAuditoriaView`, `AuditDailySealListView`, `ExecutarAuditoriaDiariaView` | 🟢 |
| `backend/apps/contratos/urls.py` | Rotas `/api/v1/contratos/` (`aceite/`, `confirmar_email/`, `recusar_email/`, router DRF) | 🟢 |
| `backend/apps/contratos/urls_auditoria.py` | Rotas `/api/v1/auditoria/` (`painel_integridade/`, `selos_diarios/`, `executar_diaria/`) | 🟢 |
| `backend/apps/contratos/management/commands/enviar_extratos_mensais.py` | `Command` (`enviar_extratos_mensais`) | 🟢 |
| `backend/apps/contratos/migrations/0008_forensic_audit_trail_and_trigger.py` | `apply_immutable_trigger`, `remove_immutable_trigger`, `ForensicAuditLog`, `AuditDailySeal` | 🟢 |
| `backend/apps/contratos/admin.py` | `ContratoAdmin`, `ContratoPDFAdmin`, `AceiteLinkAdmin`, `ContratoPDFInline`, `AceiteLinkInline` | 🟢 |
| `backend/apps/contratos/apps.py` | `ContratosConfig` | 🟢 |
