# Dicionário Completo de Dados — SHM (Support Hours Manager)

> Gerado pelo **Reversa Archaeologist** em 2026-12-15 (Re-extração Completa do Zero)  
> Base de Dados: PostgreSQL (produção) / SQLite3 (desenvolvimento local)  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## Módulo `accounts`

### 1. Tabela `shm_user` (`apps.accounts.models.User`) 🟢
> Herda todos os campos padrão de `django.contrib.auth.models.AbstractUser` (`id`, `password`, `last_login`, `is_superuser`, `username`, `first_name`, `last_name`, `email`, `is_staff`, `is_active`, `date_joined`).

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária (`DEFAULT_AUTO_FIELD`) |
| `username` | CharField(150) | Não | - | UNIQUE | Nome de usuário único (herdado de `AbstractUser`) |
| `email` | EmailField(254) | Não | `""` | - | E-mail utilizado em Google OAuth2 (`iexact`) e Magic Login |
| `first_name` | CharField(150) | Não | `""` | - | Primeiro nome (preenchido pelo Google se vazio) |
| `last_name` | CharField(150) | Não | `""` | - | Sobrenome (preenchido pelo Google se vazio) |
| `password` | CharField(128) | Não | - | - | Hash PBKDF2 da senha (mín. 6 chars em `UserCreateSerializer`) |
| `is_superuser` | BooleanField | Não | False | - | Superusuário Django (concede `is_empresa` e `can_approve_cycles`) |
| `is_staff` | BooleanField | Não | False | - | Acesso ao Django Admin |
| `is_active` | BooleanField | Não | True | - | Bloqueia login Google (`403`) e emissão de Magic Link (`404`) se `False` |
| `role` | CharField(20) | Não | `"CLIENTE_GERENTE"` | `db_index=True`, Choices `UserRole` | `EMPRESA_ADMIN`, `EMPRESA_TECNICO`, `CLIENTE_GERENTE`, `CLIENTE_ANALISTA` |
| `telefone` | CharField(20) | Sim | NULL | `blank=True` | Telefone de contato do usuário |
| `avatar_url` | URLField(500) | Sim | NULL | `blank=True` | URL da foto de perfil sincronizada via Google OAuth2 |
| `cliente_id` | BigInt (FK) | Sim | NULL | FK → `shm_cliente(id)`, `ON DELETE SET NULL` | Empresa/cliente vinculado (`related_name="usuarios"`) |

### 2. Tabela `shm_passwordless_login_token` (`apps.accounts.models.PasswordlessLoginToken`) 🟢
> Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do registro |
| `user_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE CASCADE` | Usuário dono do token (`related_name="magic_login_tokens"`) |
| `token` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `db_index=True`, `editable=False` | Token enviado na URL `${FRONTEND_URL}/magic-link/{token}` |
| `expira_em` | DateTimeField | Não | - | `db_index=True` | Expiração calculada como `now() + 15 min` |
| `usado` | BooleanField | Não | `False` | `db_index=True` | Garante consumo único do token |
| `usado_em` | DateTimeField | Sim | NULL | `blank=True` | Data/hora em que o token foi consumido |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | IP do cliente capturado em `PasswordlessVerifyView` |
| `user_agent` | TextField | Sim | NULL | `blank=True` | Cabeçalho User-Agent capturado no consumo |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Timestamp de criação do token |

---

## Módulo `clientes`

### 3. Tabela `shm_cliente` (`apps.clientes.models.Cliente`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `tipo` | CharField(2) | Não | `"PJ"` | `db_index=True`, Choices `TipoCliente` | `PF` ou `PJ` |
| `razao_social` | CharField(200) | Sim | NULL | `blank=True` | Obrigatório em `clean()` e serializer se `tipo == "PJ"` |
| `nome_fantasia` | CharField(200) | Sim | NULL | `blank=True` | Nome fantasia da empresa |
| `cnpj` | CharField(18) | Sim | NULL | `db_index=True`, `blank=True` | Obrigatório se `PJ`; validado por `validar_cnpj` no serializer |
| `inscricao_estadual` | CharField(30) | Sim | NULL | `blank=True` | Inscrição estadual |
| `inscricao_municipal` | CharField(30) | Sim | NULL | `blank=True` | Inscrição municipal |
| `ramo_atividade` | CharField(100) | Sim | NULL | `blank=True` | Segmento / ramo de atividade |
| `nome_completo` | CharField(200) | Sim | NULL | `blank=True` | Obrigatório em `clean()` e serializer se `tipo == "PF"` |
| `cpf` | CharField(14) | Sim | NULL | `db_index=True`, `blank=True` | Obrigatório se `PF`; validado por `validar_cpf` no serializer |
| `rg` | CharField(20) | Sim | NULL | `blank=True` | RG da pessoa física |
| `data_nascimento` | DateField | Sim | NULL | `blank=True` | Data de nascimento (PF) |
| `email_contato` | EmailField(254) | Não | - | - | E-mail principal para envio do Magic Link de aprovação |
| `telefone` | CharField(20) | Sim | NULL | `blank=True` | Telefone fixo |
| `celular_whatsapp` | CharField(20) | Sim | NULL | `blank=True` | Celular / WhatsApp |
| `pessoa_contato` | CharField(150) | Sim | NULL | `blank=True` | Nome do ponto focal / gestor |
| `cargo_contato` | CharField(100) | Sim | NULL | `blank=True` | Cargo do ponto focal |
| `site_url` | CharField(255) | Sim | NULL | `blank=True` | Site ou domínio institucional |
| `cep` | CharField(9) | Sim | NULL | `blank=True` | CEP |
| `logradouro` | CharField(200) | Sim | NULL | `blank=True` | Logradouro |
| `numero` | CharField(20) | Sim | NULL | `blank=True` | Número |
| `complemento` | CharField(100) | Sim | NULL | `blank=True` | Complemento |
| `bairro` | CharField(100) | Sim | NULL | `blank=True` | Bairro |
| `cidade` | CharField(100) | Sim | NULL | `blank=True` | Cidade |
| `estado` | CharField(2) | Sim | NULL | `blank=True` | UF |
| `pais` | CharField(50) | Não | `"Brasil"` | `blank=True` | País |
| `logo` | ImageField | Sim | NULL | `upload_to="clientes/logos/"` | Logo do cliente (máx. 5 MB na view `atualizar_perfil`) |
| `cor_primaria_hex` | CharField(7) | Sim | NULL | `blank=True` | Cor primária em hexadecimal |
| `emails_notificacao_padrao` | JSONField | Não | `list` | `blank=True` | Lista padrão de e-mails para notificações |
| `status` | CharField(25) | Não | `"pendente_aprovacao"` | `db_index=True`, Choices `StatusCliente` | `pendente_aprovacao`, `ativo`, `suspenso`, `inativo` |
| `motivo_bloqueio` | TextField | Sim | NULL | `blank=True` | Motivo de bloqueio ou inativação |
| `observacoes_internas` | TextField | Sim | NULL | `blank=True` | Observações internas da equipe |
| `email_verificado` | BooleanField | Não | `False` | - | Confirmado automaticamente ao formalizar aceite |
| `email_verificado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da verificação de e-mail |
| `aprovado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da aprovação cadastral |
| `aprovado_por_nome` | CharField(150) | Sim | NULL | `blank=True` | Nome capturado na aprovação |
| `aprovado_por_email` | EmailField(254) | Sim | NULL | `blank=True` | E-mail capturado na aprovação |
| `aprovado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP de origem da aprovação |
| `aprovado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent da aprovação |
| `email_google_drive` | EmailField(254) | Sim | NULL | `blank=True` | Conta Google compartilhada na pasta do Drive |
| `gdrive_folder_id` | CharField(128) | Sim | NULL | `db_index=True`, `blank=True` | ID da pasta raiz do cliente no Google Drive |
| `gdrive_folder_url` | URLField(500) | Sim | NULL | `blank=True` | URL direta da pasta no Google Drive |
| `gdrive_shared_at` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do compartilhamento no Drive |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 4. Tabela `shm_cliente_aceite_link` (`apps.clientes.models.ClienteAceiteLink`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `cliente_id` | BigInt (FK) | Não | - | FK → `shm_cliente(id)`, `ON DELETE CASCADE` | Cliente alvo (`related_name="aceite_links"`) |
| `token` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `editable=False` | Token público do Magic Link de aceite (7 dias) |
| `data_expiracao` | DateTimeField | Não | - | - | Data limite de validade do link |
| `usado` | BooleanField | Não | `False` | - | Flag de consumo único |
| `usado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do aceite |
| `usado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP do aprovador |
| `usado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent do aprovador |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 5. Tabela `shm_cliente_audit_log` (`apps.clientes.models.ClienteAuditLog`) 🟢
> Ordenação padrão: `-timestamp`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `cliente_id` | IntegerField | Sim | NULL | `db_index=True`, `blank=True` | ID preservado após exclusão do registro `Cliente` |
| `cliente_nome` | CharField(255) | Não | - | - | Snapshot do nome / razão social |
| `cliente_documento` | CharField(50) | Sim | NULL | `blank=True` | Snapshot de CNPJ ou CPF |
| `tipo_evento` | CharField(40) | Não | `"EXCLUSAO"` | `db_index=True`, Choices `TipoEventoClienteAudit` | `CRIACAO`, `ALTERACAO`, `APROVACAO`, `EXCLUSAO` |
| `descricao` | TextField | Não | - | - | Descrição detalhada do evento |
| `justificativa` | TextField | Sim | NULL | `blank=True` | Motivo (obrigatório >= 10 chars na exclusão) |
| `usuario_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Usuário autor (`related_name="auditorias_cliente"`) |
| `usuario_nome` | CharField(150) | Sim | NULL | `blank=True` | Snapshot do nome do autor |
| `usuario_email` | EmailField(254) | Sim | NULL | `blank=True` | Snapshot do e-mail do autor |
| `usuario_role` | CharField(50) | Sim | NULL | `blank=True` | Snapshot do papel/perfil do autor |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | IP da requisição |
| `user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent da requisição |
| `timestamp` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Data e hora do evento |

---

## Módulo `contratos`

### 6. Tabela `shm_contrato` (`apps.contratos.models.Contrato`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Manager customizado: `ContratoQuerySet`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `numero` | CharField(30) | Não | - | UNIQUE, `db_index=True` | Padrão `CT-YYYY-NNNN` gerado por `ContratoService.gerar_numero` |
| `tipo` | CharField(15) | Não | `"novo"` | Choices `TipoContrato` | `novo`, `aditivo`, `renovacao` |
| `contrato_referencia_id` | BigInt (FK) | Sim | NULL | FK → `shm_contrato(id)`, `ON DELETE SET NULL` | Contrato pai em aditivos (`related_name="aditivos"`) |
| `cliente_id` | BigInt (FK) | Não | - | FK → `shm_cliente(id)`, `ON DELETE PROTECT` | Cliente tomador (`related_name="contratos"`) |
| `data_inicio` | DateField | Não | - | - | Início da vigência |
| `data_termino` | DateField | Sim | NULL | `blank=True` | Término da vigência |
| `horas_contratadas` | Decimal(10,2) | Não | - | - | Franquia contratada de horas |
| `saldo` | Decimal(10,2) | Não | `0.00` | - | Saldo disponível (inicializado = `horas_contratadas`) |
| `horas_consumidas` | Decimal(10,2) | Não | `0.00` | - | Total de horas consumidas |
| `data_fim_carencia` | DateField | Sim | NULL | `blank=True` | Data limite do período de carência |
| `descricao_servicos` | TextField | Sim | NULL | `blank=True` | Escopo dos serviços contratados |
| `valor_mensal` | Decimal(12,2) | Sim | NULL | `blank=True` | Valor mensal contratual |
| `dia_faturamento` | PositiveSmallIntegerField | Sim | NULL | `blank=True` | Dia de faturamento |
| `gestor_nome` | CharField(150) | Sim | NULL | `blank=True` | Nome do gestor responsável |
| `gestor_email` | EmailField(254) | Sim | NULL | `blank=True` | E-mail destinatário exclusivo do aceite contratual |
| `gestor_telefone` | CharField(30) | Sim | NULL | `blank=True` | Telefone do gestor |
| `emails_notificacao` | JSONField | Não | `list` | `blank=True` | Lista JSON espelho dos destinatários |
| `observacoes` | TextField | Sim | NULL | `blank=True` | Observações |
| `status` | CharField(20) | Não | `"pendente_aceite"` | `db_index=True`, Choices `StatusContrato` | `pendente_aceite`, `ativo`, `concluido`, `cancelado`, `suspenso`, `expirado` |
| `data_aceite` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do aceite via Magic Link |
| `justificativa_cancelamento` | TextField | Sim | NULL | `blank=True` | Obrigatório (>= 5 chars) no cancelamento |
| `cancelado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Operador que cancelou |
| `cancelado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do cancelamento |
| `concluido_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Operador que concluiu |
| `concluido_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da conclusão |
| `criado_por_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Usuário criador |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 7. Tabela `shm_contrato_documento` (`apps.contratos.models.ContratoDocumento`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Limite funcional: máx. 5 documentos e 25 MB/arquivo.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE` | Contrato pai (`related_name="documentos"`) |
| `arquivo` | FileField | Não | - | `upload_to="contratos/documentos/%Y/%m/"`, `FileExtensionValidator` | Extensões: `pdf, doc, docx, xls, xlsx, png, jpg, jpeg, ppt, pptx, mp3` |
| `nome_original` | CharField(255) | Não | - | - | Nome original do arquivo enviado |
| `tipo_documento` | CharField(30) | Não | `"outro"` | Choices `TipoDocumentoContrato` | `proposta`, `contrato_assinado`, `aditivo`, `distrato`, `outro` |
| `tamanho_bytes` | BigIntegerField | Não | `0` | - | Tamanho do arquivo em bytes |
| `hash_sha256` | CharField(64) | Não | `""` | `db_index=True`, `blank=True` | Hash SHA-256 calculado no upload |
| `algoritmo_hash` | CharField(20) | Não | `"SHA-256"` | - | Algoritmo criptográfico |
| `enviado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Usuário que realizou upload |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 8. Tabela `shm_contrato_pdf` (`apps.contratos.models.ContratoPDF`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE` | Contrato pai (`related_name="pdfs"`) |
| `arquivo` | FileField | Não | - | `upload_to="contratos/%Y/%m/"` | Arquivo PDF |
| `nome_original` | CharField(255) | Não | - | - | Nome original |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 9. Tabela `shm_contrato_audit_log` (`apps.contratos.models.ContratoAuditLog`) 🟢
> Ordenação padrão: `-timestamp`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE` | Contrato auditado (`related_name="auditoria"`) |
| `tipo_evento` | CharField(40) | Não | - | Choices `TipoEventoContratoAudit` | `criacao`, `aceite`, `alteracao`, `conclusao`, `cancelamento`, `*_documento`, `*_email`, `*_relatorio`, `avaliacao_ciclo` |
| `descricao` | TextField | Não | - | - | Descrição do evento |
| `justificativa` | TextField | Sim | NULL | `blank=True` | Motivo/justificativa |
| `documento_nome` | CharField(255) | Sim | NULL | `blank=True` | Nome do documento/relatório associado |
| `documento_hash` | CharField(64) | Sim | NULL | `blank=True` | Hash SHA-256 do documento/relatório |
| `usuario_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Usuário autor |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | IP de origem |
| `user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent |
| `timestamp` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Data e hora do log |

### 10. Tabela `shm_forensic_audit_trail` (`apps.contratos.models.ForensicAuditLog`) 🟢
> Append-only estrito: bloqueado por ORM (`save`, `delete`, `ForensicAuditLogQuerySet`) e no PostgreSQL pelo trigger `trg_forensic_audit_immutable` (`BEFORE UPDATE OR DELETE`). Ordenação padrão: `particao, sequencia`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador UUID |
| `particao` | CharField(64) | Não | - | `db_index=True`, `UNIQUE(particao, sequencia)`, `UNIQUE(particao, current_hash)` | Ex.: `contrato:{id}`, `cliente:{id}`, `global` |
| `contrato_id` | BigInt (FK) | Sim | NULL | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato relacionado (`related_name="trilha_forense"`) |
| `cliente_id` | BigInt (FK) | Sim | NULL | FK → `shm_cliente(id)`, `ON DELETE PROTECT` | Cliente relacionado (`related_name="trilha_forense"`) |
| `sequencia` | BigIntegerField | Não | - | `db_index=True`, `UNIQUE(particao, sequencia)` | Sequência monotônica por partição (inicia em 1) |
| `tipo_evento` | CharField(60) | Não | - | `db_index=True` | Código do evento pericial |
| `nivel_relevancia` | CharField(10) | Não | `"N1"` | `db_index=True`, Choices `NivelRelevanciaAudit` | `N1` (Crítico, exige justificativa >= 10 chars), `N2`, `N3` |
| `descricao` | TextField | Não | - | - | Descrição do evento |
| `justificativa` | TextField | Sim | NULL | `blank=True` | Obrigatória para `N1` |
| `usuario_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Operador |
| `usuario_nome` | CharField(150) | Sim | NULL | `blank=True` | Snapshot do nome do operador |
| `usuario_email` | EmailField(254) | Sim | NULL | `blank=True` | Snapshot do e-mail do operador |
| `usuario_role` | CharField(50) | Sim | NULL | `blank=True` | Snapshot do papel do operador |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | IP de origem |
| `user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent |
| `dados_payload` | JSONField | Não | `dict` | `encoder=DjangoJSONEncoder` | Carga útil canônica normalizada |
| `payload_hash` | CharField(64) | Não | - | - | SHA-256 do JSON canônico RFC 8785 |
| `previous_hash` | CharField(64) | Não | - | `db_index=True` | Hash do elo anterior (`GENESIS_HASH` no seq=1) |
| `current_hash` | CharField(64) | Não | - | UNIQUE, `db_index=True`, `UNIQUE(particao, current_hash)` | SHA-256 encadeado deste registro |
| `timestamp` | DateTimeField | Não | `timezone.now` | `db_index=True` | Carimbo UTC usado no cálculo do hash |

### 11. Tabela `shm_audit_daily_seal` (`apps.contratos.models.AuditDailySeal`) 🟢
> Ordenação padrão: `-data_referencia, particao`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador UUID |
| `data_referencia` | DateField | Não | - | `db_index=True`, `UNIQUE(data_referencia, particao)` | Data de referência do selo |
| `particao` | CharField(64) | Não | - | `db_index=True`, `UNIQUE(data_referencia, particao)` | Partição selada |
| `ultimo_registro_id` | UUIDField | Sim | NULL | `blank=True` | UUID do último `ForensicAuditLog` até `data_referencia` |
| `ultima_sequencia` | BigIntegerField | Não | `0` | - | Última sequência selada |
| `ultimo_hash` | CharField(64) | Não | - | - | `current_hash` do último registro |
| `total_eventos_dia` | PositiveIntegerField | Não | `0` | - | Quantidade de eventos na `data_referencia` |
| `selo_digest` | CharField(64) | Não | - | - | SHA-256 de `particao\|data\|seq\|hash\|total` |
| `selado_em` | DateTimeField | Não | `auto_now_add=True` | - | Timestamp da lavratura do selo |

### 12. Tabela `shm_aceite_link` (`apps.contratos.models.AceiteLink`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE` | Contrato alvo (`related_name="aceite_links"`) |
| `token` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `editable=False` | Token público do Magic Link (30 dias) |
| `data_expiracao` | DateTimeField | Não | - | - | Expiração (+30 dias) |
| `usado` | BooleanField | Não | `False` | - | Consumo único |
| `usado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do aceite |
| `usado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP do aprovador |
| `usado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent do aprovador |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 13. Tabela `shm_contrato_email_notificacao` (`apps.contratos.models.ContratoEmailNotificacao`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE`, `UNIQUE(contrato, email)` | Contrato (`related_name="destinatarios_notificacao"`) |
| `email` | EmailField(254) | Não | - | `db_index=True`, `UNIQUE(contrato, email)` | E-mail convidado |
| `nome` | CharField(150) | Sim | NULL | `blank=True` | Nome ou cargo do destinatário |
| `ativo` | BooleanField | Não | `True` | - | Flag de envio ativo |
| `status` | CharField(20) | Não | `"pendente"` | `db_index=True`, Choices `StatusConfirmacaoEmail` | `pendente`, `confirmado`, `recusado`, `expirado` |
| `token` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `editable=False` | Token de opt-in/opt-out (15 dias) |
| `convidado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Usuário que convidou |
| `convidado_em` | DateTimeField | Não | `auto_now_add=True` | - | Data do convite |
| `expira_em` | DateTimeField | Não | - | - | Data de expiração (+15 dias) |
| `confirmado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da confirmação |
| `confirmado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP da confirmação |
| `confirmado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent da confirmação |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 14. Tabela `shm_extratos_oficiais` (`apps.contratos.models.ExtratoOficialGerado`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE CASCADE` | Contrato (`related_name="extratos_gerados"`) |
| `arquivo` | FileField(500) | Não | - | `upload_to=caminho_extrato_contrato` | `clientes/{cliente_id}/contratos/{contrato_id}/extratos/{nome}` |
| `periodo_referencia` | CharField(7) | Não | - | - | Formato `YYYY-MM` |
| `hash_sha256` | CharField(64) | Não | - | `db_index=True` | Hash SHA-256 do binário PDF gerado |
| `horas_contratadas` | Decimal(10,2) | Não | - | - | Snapshot da franquia |
| `horas_consumidas` | Decimal(10,2) | Não | - | - | Snapshot do consumo acumulado |
| `saldo_disponivel` | Decimal(10,2) | Não | - | - | Snapshot do saldo disponível |
| `creditos_migrados` | Decimal(10,2) | Não | `0.00` | - | Créditos migrados apurados |
| `debitos_compensados` | Decimal(10,2) | Não | `0.00` | - | Débitos compensados apurados |
| `quantidade_ciclos` | IntegerField | Não | `0` | - | Quantidade de ciclos aceitos |
| `origem` | CharField(30) | Não | `"manual_download"` | Choices `OrigemExtrato` | `manual_download`, `manual_email`, `mensal_automatico` |
| `gerado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL` | Usuário emissor |
| `destinatarios_notificados` | JSONField | Não | `list` | `blank=True` | Lista ordenada dos e-mails notificados |
| `gdrive_file_id` | CharField(150) | Não | `""` | `blank=True` | ID no Google Drive após sincronização |
| `gdrive_file_url` | URLField | Não | `""` | `blank=True` | URL no Google Drive |
| `sincronizado_drive_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da sincronização com Google Drive |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

---

## Módulo `pedidos`

### 15. Tabela `shm_pedido` (`apps.pedidos.models.Pedido`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `protocolo` | CharField(20) | Não | - | UNIQUE, `db_index=True` | Protocolo mensal `OSYYYYMMNNNN` gerado por `PedidoService.gerar_protocolo` |
| `cliente_id` | BigInt (FK) | Não | - | FK → `shm_cliente(id)`, `ON DELETE PROTECT` | Cliente titular do pedido (`related_name="pedidos"`) |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato de suporte vinculado (`related_name="pedidos"`) |
| `assunto` | CharField(200) | Não | - | - | Título resumido da solicitação |
| `descricao` | TextField | Não | - | - | Descrição detalhada do pedido |
| `status` | CharField(25) | Não | `"aberto"` | `db_index=True`, Choices `StatusPedido` | `aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido`, `cancelado` (sincronizado pelos ciclos) |
| `prioridade` | CharField(10) | Não | `"media"` | `db_index=True`, Choices `PrioridadePedido` | `baixa`, `media`, `alta`, `urgente` |
| `criado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário solicitante (`related_name="pedidos_criados"`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 16. Tabela `shm_anexo_pedido` (`apps.pedidos.models.AnexoPedido`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Máximo de 10 anexos por pedido na camada de serviço.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `pedido_id` | BigInt (FK) | Não | - | FK → `shm_pedido(id)`, `ON DELETE CASCADE` | Pedido pai (`related_name="anexos"`) |
| `arquivo` | FileField(100) | Não | - | `upload_to=caminho_anexo_pedido` | Caminho relativo em `MEDIA_ROOT`; espelhado via signal `post_save` no Google Drive |
| `nome_original` | CharField(255) | Não | - | - | Nome original do arquivo enviado |
| `tamanho` | IntegerField | Não | `0` | - | Tamanho em bytes |
| `hash_sha256` | CharField(64) | Não | `""` | `blank=True` | SHA-256 calculado no signal `disparar_sincronizacao_anexo_pedido` |
| `criado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário que enviou o anexo |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

---

## Módulo `ciclos`

### 17. Tabela `shm_ciclo` (`apps.ciclos.models.Ciclo`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `-criado_em`. Possui também a tabela associativa M2M `shm_ciclo_anexos_pedido` (`ciclo_id` → `shm_ciclo`, `anexopedido_id` → `shm_anexo_pedido`).

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `pedido_id` | BigInt (FK) | Não | - | FK → `shm_pedido(id)`, `ON DELETE CASCADE` | Pedido agrupador (`related_name="ciclos"`) |
| `tipo` | CharField(20) | Não | `"analise"` | Choices `TipoCiclo` | `corretiva`, `evolutiva`, `preventiva`, `analise`, `consultoria`, `treinamento`, `teste` |
| `contexto` | TextField | Sim | NULL | `blank=True` | Escopo ou descrição técnica do ciclo |
| `operador_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Operador responsável (`related_name="ciclos_atribuidos"`) |
| `status` | CharField(25) | Não | `"orcado"` | `db_index=True`, Choices `StatusCiclo` | `orcado`, `aguardando_aprovacao`, `aprovado`, `em_execucao`, `aguardando_aceite`, `aceito`, `cancelado` |
| `horas_estimadas` | Decimal(8,2) | Não | `0.00` | - | Orçamento de horas informado pela equipe |
| `horas_realizadas` | Decimal(8,2) | Não | `0.00` | - | Total recalculado automaticamente pelas tarefas `realizada` |
| `apresentado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp de envio do orçamento |
| `aprovado_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp da aprovação do orçamento |
| `aprovado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário aprovador (`related_name="ciclos_aprovados"`) |
| `aprovado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP registrado na aprovação |
| `aprovado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent registrado na aprovação |
| `aprovado_metodo` | CharField(20) | Não | `"APP"` | - | `"APP"` ou `"MAGIC_LINK"` |
| `aceito_em` | DateTimeField | Sim | NULL | `blank=True` | Timestamp do aceite final |
| `aceito_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário que concedeu aceite (`related_name="ciclos_aceitos"`) |
| `aceito_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP registrado no aceite |
| `aceito_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent registrado no aceite |
| `aceito_metodo` | CharField(20) | Não | `"APP"` | - | `"APP"` ou `"MAGIC_LINK"` |
| `token_acesso` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `editable=False` | Token legado / ponteiro para o último Magic Link gerado |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 18. Tabela `shm_ciclo_magic_link` (`apps.ciclos.models.CicloMagicLink`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único |
| `ciclo_id` | BigInt (FK) | Não | - | FK → `shm_ciclo(id)`, `ON DELETE CASCADE` | Ciclo alvo (`related_name="magic_links"`) |
| `tipo_acao` | CharField(30) | Não | - | `db_index=True`, Choices `TipoAcaoMagicLink` | `aprovacao_orcamento`, `aceite_ciclo`, `avaliacao_ciclo` |
| `token` | UUIDField | Não | `uuid.uuid4` | UNIQUE, `db_index=True`, `editable=False` | Token público single-use |
| `expira_em` | DateTimeField | Não | - | `db_index=True` | 7 dias (aprovação/aceite) ou `data_termino`/90 dias (avaliação) |
| `usado` | BooleanField | Não | `False` | `db_index=True` | Garante uso único (`409` se reutilizado) |
| `usado_em` | DateTimeField | Sim | NULL | `blank=True` | Data/hora de consumo |
| `usado_ip` | GenericIPAddressField | Sim | NULL | `blank=True` | IP de consumo |
| `usado_user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent de consumo |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 19. Tabela `shm_avaliacao_ciclo` (`apps.ciclos.models.AvaliacaoCiclo`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `ciclo_id` | BigInt (FK) | Não | - | ONE-TO-ONE → `shm_ciclo(id)`, `ON DELETE CASCADE` | Ciclo avaliado (`related_name="avaliacao"`, apenas `status=aceito`) |
| `avaliador_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Usuário avaliador (`related_name="avaliacoes_ciclos"`) |
| `nota` | PositiveSmallIntegerField | Não | - | `MinValueValidator(1)`, `MaxValueValidator(5)` | Nota de satisfação de 1 a 5 estrelas |
| `comentario` | TextField(2000) | Não | `""` | `blank=True` | Feedback textual opcional |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

---

## Módulo `tarefas`

### 20. Tabela `shm_tarefa` (`apps.tarefas.models.Tarefa`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária |
| `ciclo_id` | BigInt (FK) | Não | - | FK → `shm_ciclo(id)`, `ON DELETE CASCADE` | Ciclo pai (`related_name="tarefas"`) |
| `descricao` | TextField | Não | - | - | Descrição do serviço executado (`validate_descricao` aplica `.strip()` e proíbe vazio) |
| `horas_estimadas` | Decimal(8,2) | Não | `0.00` | `>= 0.00` no serializer | Horas previstas para a tarefa |
| `horas_realizadas` | Decimal(8,2) | Não | `0.00` | `>= 0.00` no serializer | Horas efetivamente apontadas; somadas ao ciclo apenas quando `status == "realizada"` |
| `status` | CharField(15) | Não | `"prevista"` | Choices `StatusTarefa` | `prevista`, `realizada`, `cancelada` |
| `operador_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Técnico executor (`related_name="tarefas_executadas"`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | - | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `saldo`

### 21. Tabela `shm_historico_saldo` (`apps.saldo.models.HistoricoSaldo`) 🟢
> Ordenação padrão: `-criado_em`. Ledger imutável por convenção (sem `atualizado_em`).

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do lançamento no ledger |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato movimentado (`related_name="historico_saldo"`) |
| `tipo_operacao` | CharField(30) | Não | - | `db_index=True`, Choices `TipoOperacaoSaldo` | `consumo`, `transferencia_envio`, `transferencia_recebimento`, `reabastecimento`, `estorno` |
| `quantidade` | Decimal(8,2) | Não | - | - | Delta de horas (negativo em consumo/envio, positivo em recebimento/reabastecimento) |
| `saldo_resultante` | Decimal(10,2) | Não | - | - | Snapshot do saldo do contrato imediatamente após a operação |
| `autor_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário que originou/aprovou a movimentação (`related_name="operacoes_saldo"`) |
| `descricao` | TextField | Sim | NULL | `blank=True` | Descrição textual ou justificativa da operação |
| `pedido_id` | BigInt (FK) | Sim | NULL | FK → `shm_pedido(id)`, `ON DELETE SET NULL`, `blank=True` | Pedido vinculado ao consumo (`related_name="consumos_saldo"`) |
| `ciclo_id` | BigInt (FK) | Sim | NULL | FK → `shm_ciclo(id)`, `ON DELETE SET NULL`, `blank=True` | Ciclo aceito que gerou o consumo (`related_name="consumos_saldo"`) |
| `operacao_original_id` | UUIDField | Sim | NULL | `blank=True` | Referência prevista para estornos de operação anterior (ainda sem fluxo ativo) |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | Endereço IP capturado em consumo, migração e compensação (adicionado na migration `0002`) |
| `user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent do cliente na operação (adicionado na migration `0002`) |
| `metodo_aprovacao` | CharField(50) | Não | `"APP"` | - | Origem da aprovação (ex.: `"APP"`, `"MAGIC_LINK"`, `"ADMIN"`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Timestamp imutável de criação do registro |

### 22. Tabela `shm_transferencia_saldo` (`apps.saldo.models.TransferenciaSaldo`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único da transferência |
| `contrato_origem_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato debitado (`related_name="transferencias_enviadas"`) |
| `contrato_destino_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato creditado (`related_name="transferencias_recebidas"`) |
| `quantidade` | Decimal(8,2) | Não | - | - | Quantidade de horas transferida (`> 0`) |
| `motivo` | TextField | Não | - | - | Justificativa da transferência/migração/compensação |
| `autor_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Usuário administrador responsável pela operação |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 23. Tabela `shm_reabastecimento` (`apps.saldo.models.Reabastecimento`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do reabastecimento |
| `contrato_id` | BigInt (FK) | Não | - | FK → `shm_contrato(id)`, `ON DELETE PROTECT` | Contrato creditado (`related_name="reabastecimentos"`) |
| `quantidade` | Decimal(8,2) | Não | - | - | Quantidade de horas adicionada (`> 0`) |
| `motivo` | TextField | Não | - | - | Justificativa obrigatória (também gravada como justificativa N1 forense) |
| `autor_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Usuário administrador autor do reabastecimento |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `comunicacao`

### 24. Tabela `shm_comentario` (`apps.comunicacao.models.Comentario`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do comentário |
| `ciclo_id` | BigInt (FK) | Sim | NULL | FK → `shm_ciclo(id)`, `ON DELETE CASCADE`, `blank=True` | Ciclo associado à thread (`related_name="comentarios"`) |
| `tarefa_id` | BigInt (FK) | Sim | NULL | FK → `shm_tarefa(id)`, `ON DELETE SET NULL`, `blank=True` | Tarefa opcional associada (`related_name="comentarios"`) |
| `autor_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Autor do comentário (`related_name="comentarios"`) |
| `texto` | TextField(4000) | Não | - | `max_length=4000` | Conteúdo textual do comentário/resposta |
| `parent_id` | UUID (FK) | Sim | NULL | FK → `shm_comentario(id)`, `ON DELETE CASCADE`, `blank=True` | Comentário pai quando for resposta em thread (`related_name="respostas"`, adicionado na migration `0002`) |
| `tarefa_convertida_id` | BigInt (FK) | Sim | NULL | FK → `shm_tarefa(id)`, `ON DELETE SET NULL`, `blank=True` | Tarefa técnica criada a partir deste comentário (`related_name="comentarios_origem"`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 25. Tabela `shm_anexo_comentario` (`apps.comunicacao.models.AnexoComentario`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do anexo |
| `comentario_id` | UUID (FK) | Não | - | FK → `shm_comentario(id)`, `ON DELETE CASCADE` | Comentário pai (`related_name="anexos"`) |
| `arquivo` | FileField | Não | - | `upload_to=caminho_anexo_comentario` | Caminho relativo em `MEDIA_ROOT` (sincronizado ao Drive via `post_save`) |
| `nome_original` | CharField(255) | Não | - | - | Nome original do arquivo enviado |
| `tamanho` | IntegerField | Não | `0` | - | Tamanho do arquivo em bytes |
| `hash_sha256` | CharField(64) | Não | `""` | `blank=True` | Digest SHA-256 calculado no signal `post_save` (migration `0004`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 26. Tabela `shm_reacao_comentario` (`apps.comunicacao.models.ReacaoComentario`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária (`DEFAULT_AUTO_FIELD`) |
| `comentario_id` | UUID (FK) | Não | - | FK → `shm_comentario(id)`, `ON DELETE CASCADE`, UNIQUE `(comentario, autor, tipo)` | Comentário reagido (`related_name="reacoes"`) |
| `autor_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE CASCADE`, UNIQUE `(comentario, autor, tipo)` | Usuário autor da reação (`related_name="reacoes_comentarios"`) |
| `tipo` | CharField(20) | Não | `"curtir"` | UNIQUE `(comentario, autor, tipo)` | Identificador da reação (`"curtir"` no model, `"like"` na API/service) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `notificacoes`

### 27. Tabela `shm_timeline_event` (`apps.notificacoes.models.TimelineEvent`) 🟢
> Ordenação padrão: `-timestamp`. Log cronológico de eventos do pedido, ciclo e agendamento.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária (`DEFAULT_AUTO_FIELD`) |
| `pedido_id` | BigInt (FK) | Não | - | FK → `shm_pedido(id)`, `ON DELETE CASCADE` | Pedido relacionado (`related_name="timeline"`) |
| `ciclo_id` | BigInt (FK) | Sim | NULL | FK → `shm_ciclo(id)`, `ON DELETE SET NULL`, `blank=True` | Ciclo relacionado (`related_name="timeline"`) |
| `agendamento_id` | UUID/BigInt (FK) | Sim | NULL | FK → `shm_agendamento(id)`, `ON DELETE SET NULL`, `blank=True` | Agendamento vinculado (migration `0005`) |
| `tipo` | CharField(30) | Não | - | Choices `TipoEventoTimeline` | `pedido_criado`, `orcamento_*`, `execucao_iniciada`, `aceite_*`, `ciclo_aceito`, `agendamento_*` |
| `descricao` | CharField(255) | Não | - | - | Descrição resumida do evento para exibição na timeline |
| `autor_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário autor da ação |
| `ip_origem` | GenericIPAddressField | Sim | NULL | `blank=True` | IP de origem forense (migration `0002`) |
| `user_agent` | TextField | Sim | NULL | `blank=True` | User-Agent do cliente (migration `0002`) |
| `timestamp` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Data/hora do evento |

### 28. Tabela `shm_notification` (`apps.notificacoes.models.Notification`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária (`DEFAULT_AUTO_FIELD`) |
| `usuario_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE CASCADE` | Usuário destinatário (`related_name="notificacoes"`) |
| `titulo` | CharField(200) | Não | - | - | Título curto exibido no sino/notificações |
| `mensagem` | TextField | Não | - | - | Conteúdo completo da notificação |
| `url` | CharField(255) | Sim | NULL | `blank=True` | Rota frontend de redirecionamento |
| `lida` | BooleanField | Não | `False` | `db_index=True` | Indica se já foi lida pelo usuário |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 29. Tabela `shm_configuracao_notificacao` (`apps.notificacoes.models.ConfiguracaoNotificacao`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `categoria, codigo`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField / BigInt | Não | Auto | PK | Chave primária (`DEFAULT_AUTO_FIELD`) |
| `codigo` | CharField(60) | Não | - | UNIQUE, `db_index=True` | Identificador único do evento (35 códigos em `CONFIGURACOES_PADRAO`) |
| `categoria` | CharField(30) | Não | - | `db_index=True`, Choices `CategoriaNotificacao` | `autenticacao`, `clientes`, `contratos`, `saldo`, `pedidos`, `ciclos`, `schedule` |
| `nome` | CharField(150) | Não | - | - | Nome amigável exibido no painel administrativo |
| `descricao` | TextField | Não | - | - | Descrição detalhada do gatilho |
| `ativo_email` | BooleanField | Não | `True` | - | Habilita disparo por e-mail (não pode ser `False` se `bloqueado_edicao=True`) |
| `ativo_in_app` | BooleanField | Não | `True` | - | Habilita geração de `Notification` in-app |
| `notificar_empresa_admin` | BooleanField | Não | `True` | - | Inclui usuários `EMPRESA_ADMIN` ativos |
| `notificar_empresa_tecnico` | BooleanField | Não | `True` | - | Inclui usuários `EMPRESA_TECNICO` ativos |
| `notificar_cliente_gerente` | BooleanField | Não | `True` | - | Inclui usuários `CLIENTE_GERENTE` ativos do cliente |
| `notificar_cliente_comum` | BooleanField | Não | `False` | - | Inclui usuários `CLIENTE_ANALISTA` ativos do cliente |
| `notificar_gestor_contrato` | BooleanField | Não | `True` | - | Inclui `contrato.gestor_email` em CC |
| `notificar_emails_cc` | BooleanField | Não | `True` | - | Inclui `contrato.emails_notificacao` e `cliente.emails_notificacao_padrao` em CC |
| `nao_enviar_autor` | BooleanField | Não | `True` | - | Exclui o autor da ação dos destinatários (migration `0004`) |
| `emails_adicionais` | JSONField | Não | `[]` | `blank=True` | Lista fixa de endereços adicionais em CC |
| `bloqueado_edicao` | BooleanField | Não | `False` | - | Impede desativação de `ativo_email` via API (`AUTH_MAGIC_LOGIN`) |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `schedule`

### 30. Tabela `shm_agendamento` (`apps.schedule.models.Agendamento`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `data_inicio`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do agendamento |
| `cliente_id` | BigInt (FK) | Não | - | FK → `shm_cliente(id)`, `ON DELETE CASCADE` | Cliente da reunião (`related_name="agendamentos"`) |
| `pedido_id` | BigInt (FK) | Sim | NULL | FK → `shm_pedido(id)`, `ON DELETE SET NULL`, `blank=True` | Pedido/chamado vinculado (`related_name="agendamentos"`) |
| `ciclo_id` | BigInt (FK) | Sim | NULL | FK → `shm_ciclo(id)`, `ON DELETE SET NULL`, `blank=True` | Ciclo técnico vinculado (`related_name="agendamentos"`) |
| `tarefa_id` | BigInt (FK) | Sim | NULL | FK → `shm_tarefa(id)`, `ON DELETE SET NULL`, `blank=True` | Tarefa técnica vinculada (`related_name="agendamentos"`) |
| `organizador_id` | BigInt (FK) | Não | - | FK → `shm_user(id)`, `ON DELETE PROTECT` | Usuário criador/organizador (`related_name="agendamentos_organizados"`) |
| `titulo` | CharField(150) | Não | - | - | Título do compromisso |
| `descricao` | TextField | Não | `""` | `blank=True` | Pauta / descrição da reunião |
| `tipo` | CharField(30) | Não | `"alinhamento"` | Choices `TipoEventoSchedule` | `alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso` |
| `status` | CharField(20) | Não | `"agendado"` | `db_index=True`, Choices `StatusAgendamento` | `agendado`, `em_andamento`, `realizado`, `cancelado` |
| `data_inicio` | DateTimeField | Não | - | `db_index=True` | Data e hora de início prevista |
| `data_fim` | DateTimeField | Não | - | - | Data e hora de término (calculada no `save()` se omitida) |
| `duracao_minutos` | PositiveIntegerField | Não | `45` | - | Duração em minutos (sincronizada no `save()` com `data_fim - data_inicio`) |
| `google_event_id` | CharField(255) | Sim | NULL | `db_index=True`, `blank=True` | ID do evento no Google Calendar (ou `mock_evt_<id>`) |
| `google_meet_link` | URLField(500) | Sim | NULL | `blank=True` | Link da sala Google Meet |
| `google_sincronizado` | BooleanField | Não | `False` | - | Indica se o evento foi sincronizado com Google Calendar |
| `motivo_cancelamento` | TextField | Sim | NULL | `blank=True` | Justificativa registrada no cancelamento |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 31. Tabela `shm_participante_agendamento` (`apps.schedule.models.ParticipanteAgendamento`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do participante |
| `agendamento_id` | UUID (FK) | Não | - | FK → `shm_agendamento(id)`, `ON DELETE CASCADE`, UNIQUE `(agendamento, email)` | Agendamento pai (`related_name="participantes"`) |
| `usuario_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Usuário do SHM associado (quando existente) |
| `nome` | CharField(100) | Não | - | - | Nome do participante |
| `email` | EmailField(254) | Não | - | UNIQUE `(agendamento, email)` | E-mail do participante (normalizado em minúsculas no service) |
| `tipo` | CharField(20) | Não | `"cliente"` | Choices `TipoParticipante` | `organizador`, `tecnico`, `cliente`, `convidado` |
| `status_presenca` | CharField(20) | Não | `"pendente"` | Choices `StatusPresenca` | `pendente`, `confirmado`, `recusado` |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 32. Tabela `shm_lembrete_agendamento` (`apps.schedule.models.LembreteAgendamento`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Ordenação padrão: `data_prevista`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do lembrete |
| `agendamento_id` | UUID (FK) | Não | - | FK → `shm_agendamento(id)`, `ON DELETE CASCADE`, UNIQUE `(agendamento, marco)` | Agendamento pai (`related_name="lembretes"`) |
| `marco` | CharField(10) | Não | - | Choices `MarcoLembrete`, UNIQUE `(agendamento, marco)` | `24h`, `30m`, `15m` |
| `status` | CharField(20) | Não | `"pendente"` | `db_index=True`, Choices `StatusLembrete` | `pendente`, `enviado`, `ignorado`, `cancelado`, `falha` |
| `data_prevista` | DateTimeField | Não | - | - | Timestamp calculado (`data_inicio - delta`) |
| `disparado_em` | DateTimeField | Sim | NULL | `blank=True` | Data/hora efetiva do disparo |
| `erro_mensagem` | TextField | Sim | NULL | `blank=True` | Mensagem de erro em caso de falha |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 33. Tabela `shm_configuracao_schedule` (`apps.schedule.models.ConfiguracaoSchedule`) 🟢
> Herda `criado_em` e `atualizado_em` de `apps.core.models.TimeStampedModel`. Padrão Singleton (`id=1`, `get_solo()`, migration `0002`).

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | IntegerField | Não | `1` | PK, `editable=False` | Chave fixa do registro Singleton |
| `calendar_id` | CharField(255) | Não | `"suporte-SHM"` | - | ID do Google Calendar corporativo compartilhado |
| `atualizado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Último administrador que alterou o `calendar_id` |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `core`

> **Modelo Abstrato Transversal:** `apps.core.models.TimeStampedModel` 🟢 não gera tabela própria; fornece os campos `criado_em` (`DateTimeField(auto_now_add=True, db_index=True)`) e `atualizado_em` (`DateTimeField(auto_now=True)`) herdados pelas entidades do sistema.

### 34. Tabela `shm_registro_sincronizacao_drive` (`apps.core.models.RegistroSincronizacaoDrive`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Ordenação padrão: `-criado_em`.

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | UUIDField | Não | `uuid.uuid4` | PK, `editable=False` | Identificador único do registro de espelhamento |
| `cliente_id` | BigInt (FK) | Sim | NULL | FK → `shm_cliente(id)`, `ON DELETE CASCADE`, `blank=True` | Cliente proprietário do arquivo (`related_name="arquivos_drive"`) |
| `origem_modelo` | CharField(100) | Não | - | `db_index=True`, INDEX `(origem_modelo, origem_id)` | Rótulo do modelo de origem (ex.: `pedidos.AnexoPedido`) |
| `origem_id` | CharField(100) | Não | - | `db_index=True`, INDEX `(origem_modelo, origem_id)` | ID da entidade de origem (UUID ou inteiro serializado) |
| `caminho_local` | CharField(500) | Não | - | - | Caminho relativo sob `MEDIA_ROOT` na VPS |
| `nome_arquivo` | CharField(255) | Não | - | - | Nome do arquivo armazenado |
| `tamanho_bytes` | BigIntegerField | Não | `0` | - | Tamanho do arquivo em bytes |
| `hash_sha256` | CharField(64) | Não | - | `db_index=True` | Digest SHA-256 do conteúdo binário |
| `gdrive_file_id` | CharField(128) | Sim | NULL | `db_index=True`, `blank=True` | ID do arquivo criado no Google Drive |
| `gdrive_web_view_link` | URLField(500) | Sim | NULL | `blank=True` | Link de visualização do arquivo no Google Drive |
| `status` | CharField(20) | Não | `"pendente"` | `db_index=True`, INDEX `(status, tentativas)`, Choices `StatusSincronizacaoDrive` | `pendente`, `sincronizando`, `sincronizado`, `erro`, `excluido` |
| `tentativas` | IntegerField | Não | `0` | INDEX `(status, tentativas)` | Quantidade de tentativas de envio |
| `ultimo_erro` | TextField | Sim | NULL | `blank=True` | Mensagem de erro da última falha |
| `sincronizado_em` | DateTimeField | Sim | NULL | `blank=True` | Data/hora de conclusão do upload no Drive |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |

### 35. Tabela `shm_configuracao_branding` (`apps.core.models.ConfiguracaoBranding`) 🟢
> Herda `criado_em` e `atualizado_em` de `TimeStampedModel`. Padrão Singleton (`id=1`, `save()` força `id=1`, cache `"shm_configuracao_branding"` TTL `3600s`).

| Campo | Tipo (Django / SQL) | Nulo | Padrão | Índices / Restrições | Descrição / Regras |
|---|---|---|---|---|---|
| `id` | BigAutoField | Não | `1` | PK, `editable=False` | Chave fixa do registro Singleton institucional |
| `razao_social` | CharField(200) | Não | `"SHM Tecnologia e Gestão de Contratos Ltda."` | - | Razão social da empresa prestadora |
| `nome_fantasia` | CharField(150) | Não | `"SHM Tecnologia"` | - | Nome fantasia exibido na UI e relatórios |
| `cnpj` | CharField(20) | Não | `""` | `blank=True` | CNPJ validado por `validar_cnpj` no `clean()` e serializer |
| `logotipo` | FileField | Sim | NULL | `upload_to="branding/logos/"`, `blank=True` | Logotipo corporativo validado por `validar_imagem_branding` (5 MB) |
| `telefone_suporte` | CharField(25) | Não | `""` | `blank=True` | Telefone institucional de suporte |
| `email_suporte` | EmailField(254) | Não | `""` | `blank=True` | E-mail institucional de suporte |
| `url_shm` | URLField(255) | Não | `"https://shm.empresa.com.br"` | - | URL base do portal SHM |
| `slogan` | CharField(255) | Não | `"Suporte Sob Medida e Gestão de Horas"` | `blank=True` | Slogan institucional |
| `endereco_completo` | CharField(300) | Não | `""` | `blank=True` | Endereço completo da sede |
| `representante_nome_completo` | CharField(150) | Não | `""` | `blank=True` | Nome do representante legal para chancela de PDFs |
| `representante_cargo` | CharField(100) | Não | `"Responsável Técnico"` | `blank=True` | Cargo do representante legal |
| `representante_documento` | CharField(50) | Não | `""` | `blank=True` | CPF ou registro profissional do representante |
| `representante_assinatura` | FileField | Sim | NULL | `upload_to="branding/assinaturas/"`, `blank=True` | Rubrica/assinatura digitalizada validada por `validar_imagem_branding` |
| `mensagem_rodape_relatorio` | TextField | Não | `""` | `blank=True` | Texto institucional do rodapé dos extratos (migration `0002` preenche padrão) |
| `cor_primaria_hex` | CharField(7) | Não | `"#4F46E5"` | - | Cor primária institucional em hexadecimal |
| `atualizado_por_id` | BigInt (FK) | Sim | NULL | FK → `shm_user(id)`, `ON DELETE SET NULL`, `blank=True` | Último administrador que atualizou o branding |
| `criado_em` | DateTimeField | Não | `auto_now_add=True` | `db_index=True` | Herdado de `TimeStampedModel` |
| `atualizado_em` | DateTimeField | Não | `auto_now=True` | - | Herdado de `TimeStampedModel` |


---

## Módulo `frontend` (`frontend/src/types/index.ts` & Contextos)

### 36. Tipos e Interfaces de Domínio TypeScript (`frontend/src/types/index.ts:1-663`) 🟢

| Tipo / Interface | Categoria | Campos / Valores Principais | Origem / Observações |
|---|---|---|---|
| `UserRole` | Union Type | `'EMPRESA_ADMIN' \| 'EMPRESA_TECNICO' \| 'CLIENTE_GERENTE' \| 'CLIENTE_ANALISTA'` | Papéis RBAC do portal (`L1`) |
| `User` | Interface | `id`, `username`, `email`, `first_name`, `last_name`, `avatar_url?`, `role`, `role_display`, `telefone?`, `cliente?`, `cliente_nome?`, `is_staff`, `is_superuser?`, `can_approve_cycles?`, `is_empresa?`, `is_cliente?` | DTO de `/auth/me/` e `/auth/users/` (`L3-20`) |
| `UserRoleBadgeInfo` | Interface | `org: 'Cliente' \| 'Empresa'`, `roleType: 'Gerente' \| 'Analista'`, `fullLabel: string` | Retorno de `getUserRoleBadgeInfo()` (`L22-76`) |
| `EmailNotificacao` | Interface | `id?`, `email`, `nome?`, `ativo`, `status?` (`pendente`/`confirmado`/`recusado`/`expirado`), `token?`, `expira_em?`, `confirmado_em?`, `is_expirado?`, `dias_restantes?` | Destinatários de e-mail em cliente/contrato (`L78-92`) |
| `StatusCliente` | Union Type | `'pendente_aprovacao' \| 'ativo' \| 'suspenso' \| 'inativo'` | Ciclo de vida do cliente (`L94`) |
| `Cliente` | Interface | `id`, `tipo` (`'PF' \| 'PJ'`), `razao_social?`, `nome_fantasia?`, `nome_completo?`, `display_name`, `cnpj?`, `cpf?`, `email_contato`, `emails_notificacao_padrao?`, `status`, `aceite_token?`, `email_google_drive?`, `gdrive_folder_id?`, `gdrive_folder_url?`, `gdrive_shared_at?` | Espelho completo de `ClienteSerializer` (`L96-151`) |
| `ClienteUser` | Interface | `id`, `username`, `email`, `first_name`, `last_name`, `role`, `is_active`, `can_approve_cycles?`, `date_joined?`, `last_login?` | Usuários vinculados a um cliente (`L153-168`) |
| `TipoDocumentoContrato` | Union Type | `'proposta' \| 'contrato_assinado' \| 'aditivo' \| 'distrato' \| 'outro'` | Classificação documental (`L170`) |
| `ContratoDocumento` | Interface | `id`, `nome_original`, `tipo_documento`, `tamanho_bytes`, `tamanho_formatado`, `hash_sha256?`, `algoritmo_hash?`, `url`, `enviado_por_nome?`, `criado_em` | Anexo contratual com integridade (`L172-185`) |
| `ContratoAuditLog` | Interface | `id`, `contrato`, `tipo_evento`, `descricao`, `justificativa?`, `documento_nome?`, `documento_hash?`, `usuario_nome?`, `ip_origem?`, `timestamp` | Log de auditoria legado do contrato (`L187-201`) |
| `ContratoPDF` | Interface | `id`, `nome_original`, `url`, `criado_em` | Histórico de extratos PDF (`L203-208`) |
| `Contrato` | Interface | `id`, `numero`, `tipo` (`'novo' \| 'aditivo' \| 'renovacao'`), `cliente`, `data_inicio`, `data_termino?`, `horas_contratadas`, `saldo`, `horas_consumidas`, `status`, `em_carencia`, `saldo_devedor`, `saldo_remanescente`, `documentos?`, `destinatarios?`, `pdfs?`, `aceite_token?` | DTO principal de contratos (`L210-249`) |
| `Tarefa` | Interface | `id`, `ciclo`, `descricao`, `horas_estimadas`, `horas_realizadas`, `status` (`'prevista' \| 'realizada' \| 'cancelada'`), `operador?`, `operador_nome?` | Tarefa de execução do ciclo (`L251-261`) |
| `TipoCiclo` / `StatusCiclo` | Union Types | `TipoCiclo`: 7 tipos (`corretiva`..`teste`); `StatusCiclo`: 7 estados (`orcado`..`cancelado`) | Máquina de estados do ciclo (`L263-264`) |
| `AvaliacaoCiclo` | Interface | `id`, `ciclo`, `avaliador`, `avaliador_nome`, `nota` (1–5), `comentario?`, `criado_em` | Avaliação do cliente (`L266-275`) |
| `Ciclo` | Interface | `id`, `pedido`, `tipo`, `contexto?`, `operador`, `status`, `horas_estimadas`, `horas_realizadas`, `token_acesso`, `tarefas: Tarefa[]`, `avaliacao?`, `anexos_referenciados?` | DTO do ciclo (`L277-300`) |
| `AnexoPedido` / `AnexoComentario` | Interfaces | `AnexoPedido`: `id: number`, `nome_original`, `tamanho`, `url`, `hash_sha256?`, `drive_status?`, `drive_url?`; `AnexoComentario`: `id: string`, `nome_original`, `tamanho`, `url`, `hash_sha256?` | Anexos com status de espelhamento Drive (`L302-320`) |
| `PrioridadePedido` / `StatusPedido` | Union Types | `PrioridadePedido`: `baixa \| media \| alta \| urgente`; `StatusPedido`: 7 status (`aberto`..`cancelado`) | Classificação Kanban (`L322-323`) |
| `PedidoResumoCiclo` / `Pedido` | Interfaces | `Pedido`: `id`, `protocolo`, `assunto`, `descricao`, `prioridade`, `status`, `cliente`, `contrato`, `contrato_saldo?`, `ciclos_resumo?`, `ciclos?`, `anexos?` | DTO de pedido no Kanban e detalhe (`L325-355`) |
| `Comentario` | Interface | `id: string`, `ciclo?`, `tarefa?`, `parent?`, `autor`, `autor_role`, `texto`, `tarefa_convertida?`, `anexos?`, `respostas?: Comentario[]`, `reacoes_count?`, `user_reacted?` | Árvore recursiva de comentários (`L357-375`) |
| `TimelineEvent` / `Notification` | Interfaces | `TimelineEvent`: eventos do pedido; `Notification`: `id`, `titulo`, `mensagem`, `url?`, `lida`, `criado_em` | Timeline e notificações in-app (`L377-395`) |
| `CategoriaNotificacao` / `ConfiguracaoNotificacao` | Union / Interface | `codigo`, `categoria`, `ativo_email`, `ativo_in_app`, flags por papel (`notificar_empresa_admin`, etc.), `nao_enviar_autor`, `emails_adicionais: string[]`, `bloqueado_edicao` | Matriz declarativa de notificações (`L397-419`) |
| `NivelRelevanciaAudit` / `ForensicAuditLog` | Union / Interface | `NivelRelevanciaAudit`: `'N1' \| 'N2' \| 'N3'`; `ForensicAuditLog`: `id`, `sequencia`, `tipo_evento`, `payload_hash`, `previous_hash`, `current_hash`, `particao?`, `contrato?`, `cliente?` | Elo imutável da cadeia Hash Chaining (`L421-442`) |
| `AuditIntegrityVerification` / `AuditDailySeal` / `AuditPanelIntegrity` / `ExecucaoAuditoriaResult` | Interfaces | Estruturas de verificação matemática (`status: 'integro' \| 'rompido'`), selo diário (`selo_digest`, `ultima_sequencia`) e execução manual | DTOs da página `LogHashChainingPage` (`L444-499`) |
| `NivelDocumentacao` / `TopicoDocumentacao` | Union / Interface | `NivelDocumentacao`: `'visao-geral' \| 'tecnico-pericial'`; `TopicoDocumentacao`: `id`, `numero`, `titulo`, `nivel` | Índice lateral (TOC) das páginas de docs (`L501-509`) |
| `TipoEventoSchedule` / `StatusAgendamento` / `TipoParticipanteSchedule` / `StatusPresencaSchedule` | Union Types | 5 tipos de reunião, 5 status de agendamento, 4 tipos de participante, 3 status de presença | Enums de `schedule` (`L515-538`) |
| `ParticipanteAgendamento` / `Agendamento` / `CriarAgendamentoPayload` | Interfaces | `Agendamento`: `id`, `cliente`, `pedido?`, `ciclo?`, `titulo`, `tipo`, `status`, `data_inicio`, `data_fim`, `duracao_minutos`, `google_event_id?`, `google_meet_link?`, `google_calendar_status?`, `participantes?` | DTOs de agendamento e Google Meet (`L540-604`) |
| `ConfiguracaoScheduleDiagnostico` / `TesteConexaoGoogleResult` | Interfaces | `calendar_id`, `modo_operacao` (`ativo`/`simulacao`/`erro`), `service_account_configurada`, `latencia_ms`, `detalhes?` | Diagnóstico Google Calendar (`L606-631`) |
| `BrandingPublico` / `ConfiguracaoBrandingAdmin` | Interfaces | `BrandingPublico`: 7 campos públicos; `ConfiguracaoBrandingAdmin`: 19 campos incluindo `cnpj`, `representante_*`, `mensagem_rodape_relatorio`, `atualizado_por_nome` | DTOs do Singleton de branding (`L633-663`) |

### 37. Estado Global, Armazenamento Local e Constantes de UI (`frontend`) 🟢

| Elemento | Localização | Estrutura / Chaves | Finalidade |
|---|---|---|---|
| `AuthContextType` | `frontend/src/contexts/AuthContext.tsx:5-15` | `user`, `loading`, `login`, `loginGoogle`, `logout`, `isEmpresa`, `isEmpresaGerente`, `isCliente`, `canApprove` | Sessão JWT e flags derivadas de RBAC |
| `ThemeContextType` | `frontend/src/contexts/ThemeContext.tsx:5-10` | `theme` (`'light' \| 'dark'`), `isDark`, `toggleTheme`, `setTheme` | Alternância Light/Dark com `.dark` no `<html>` |
| `ToastContextValue` | `frontend/src/contexts/ToastContext.tsx:13-18` | `showToast`, `success`, `error`, `info` (`ToastItem`: `id`, `type`, `message`, `title?`) | Notificações transitórias (3000ms) |
| `localStorage` | `AuthContext.tsx`, `client.ts`, `ThemeContext.tsx` | `shm_access_token`, `shm_refresh_token`, `shm_theme` | Persistência de credenciais JWT e tema |
| `COLUNAS` | `frontend/src/components/kanban/KanbanBoard.tsx:13-20` | 6 colunas: `aberto`, `em_orcamento`, `aguardando_aprovacao`, `em_execucao`, `aguardando_aceite`, `concluido` | Mapeamento visual do Kanban (exclui `cancelado`) |
| `PRESETS_REUNIAO` | `frontend/src/components/schedule/ModalAgendamento.tsx:70-140` | `alinhamento`, `orcamento`, `homologacao`, `suporte_emergencial`, `avulso` | Geradores dinâmicos de título e pauta de reunião |
| `QueryClient` defaults | `frontend/src/main.tsx:8-16` | `refetchOnWindowFocus: false`, `staleTime: 120000`, `retry: 1` | Configuração global do cache TanStack Query |
