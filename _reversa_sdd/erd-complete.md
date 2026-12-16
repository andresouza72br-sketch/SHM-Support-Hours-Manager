# ERD Completo do Sistema — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fonte: `_reversa_sdd/data-dictionary.md` e `backend/apps/*/models.py`  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão Geral do Modelo de Dados

O modelo relacional do SHM é composto por **35 tabelas Django explícitas** (`shm_*`) distribuídas pelos 11 apps de domínio em `backend/apps/`, além da tabela associativa M2M implícita `shm_ciclo_anexos_pedido` (entre `shm_ciclo` e `shm_anexo_pedido`) (`🟢 CONFIRMADO`).

| App | Qtd. Tabelas | Entidades |
|---|---:|---|
| `accounts` | 2 | `shm_user`, `shm_passwordless_login_token` |
| `clientes` | 3 | `shm_cliente`, `shm_cliente_aceite_link`, `shm_cliente_audit_log` |
| `contratos` | 9 | `shm_contrato`, `shm_contrato_documento`, `shm_contrato_pdf`, `shm_contrato_audit_log`, `shm_forensic_audit_trail`, `shm_audit_daily_seal`, `shm_aceite_link`, `shm_contrato_email_notificacao`, `shm_extratos_oficiais` |
| `pedidos` | 2 | `shm_pedido`, `shm_anexo_pedido` |
| `ciclos` | 3 | `shm_ciclo`, `shm_ciclo_magic_link`, `shm_avaliacao_ciclo` (+ M2M `shm_ciclo_anexos_pedido`) |
| `tarefas` | 1 | `shm_tarefa` |
| `saldo` | 3 | `shm_historico_saldo`, `shm_transferencia_saldo`, `shm_reabastecimento` |
| `comunicacao` | 3 | `shm_comentario`, `shm_anexo_comentario`, `shm_reacao_comentario` |
| `notificacoes` | 3 | `shm_timeline_event`, `shm_notification`, `shm_configuracao_notificacao` |
| `schedule` | 4 | `shm_agendamento`, `shm_participante_agendamento`, `shm_lembrete_agendamento`, `shm_configuracao_schedule` |
| `core` | 2 | `shm_registro_sincronizacao_drive`, `shm_configuracao_branding` |
| **Total** | **35** | **100% mapeadas em `data-dictionary.md`** |

---

## 2. Diagrama ERD Completo (35 Entidades) 🟢 CONFIRMADO

```mermaid
erDiagram
    shm_user {
        bigint id PK
        varchar username UK
        varchar email
        varchar role
        varchar telefone
        varchar avatar_url
        boolean is_active
        boolean is_staff
        boolean is_superuser
        bigint cliente_id FK
    }

    shm_passwordless_login_token {
        uuid id PK
        bigint user_id FK
        uuid token UK
        datetime expira_em
        boolean usado
        datetime usado_em
        varchar ip_origem
        datetime criado_em
    }

    shm_cliente {
        bigint id PK
        varchar tipo
        varchar razao_social
        varchar nome_fantasia
        varchar cnpj
        varchar nome_completo
        varchar cpf
        varchar email_contato
        varchar status
        boolean email_verificado
        varchar email_google_drive
        varchar gdrive_folder_id
        json emails_notificacao_padrao
    }

    shm_cliente_aceite_link {
        bigint id PK
        bigint cliente_id FK
        uuid token UK
        datetime data_expiracao
        boolean usado
        datetime usado_em
        varchar usado_ip
    }

    shm_cliente_audit_log {
        bigint id PK
        int cliente_id
        varchar cliente_nome
        varchar tipo_evento
        text justificativa
        bigint usuario_id FK
        varchar ip_origem
        datetime timestamp
    }

    shm_contrato {
        bigint id PK
        varchar numero UK
        varchar tipo
        bigint contrato_referencia_id FK
        bigint cliente_id FK
        date data_inicio
        date data_termino
        date data_fim_carencia
        decimal horas_contratadas
        decimal saldo
        decimal horas_consumidas
        decimal valor_mensal
        varchar gestor_email
        json emails_notificacao
        varchar status
        bigint criado_por_id FK
        bigint cancelado_por_id FK
        bigint concluido_por_id FK
    }

    shm_contrato_documento {
        bigint id PK
        bigint contrato_id FK
        varchar arquivo
        varchar nome_original
        varchar tipo_documento
        bigint tamanho_bytes
        varchar hash_sha256
        varchar algoritmo_hash
        bigint enviado_por_id FK
    }

    shm_contrato_pdf {
        bigint id PK
        bigint contrato_id FK
        varchar arquivo
        varchar nome_original
        datetime criado_em
    }

    shm_contrato_audit_log {
        bigint id PK
        bigint contrato_id FK
        varchar tipo_evento
        text descricao
        text justificativa
        varchar documento_nome
        varchar documento_hash
        bigint usuario_id FK
        varchar ip_origem
        datetime timestamp
    }

    shm_forensic_audit_trail {
        uuid id PK
        varchar particao
        bigint contrato_id FK
        bigint cliente_id FK
        bigint sequencia
        varchar tipo_evento
        varchar nivel_relevancia
        text justificativa
        bigint usuario_id FK
        json dados_payload
        varchar payload_hash
        varchar previous_hash
        varchar current_hash UK
        datetime timestamp
    }

    shm_audit_daily_seal {
        uuid id PK
        date data_referencia
        varchar particao
        uuid ultimo_registro_id
        bigint ultima_sequencia
        varchar ultimo_hash
        int total_eventos_dia
        varchar selo_digest
        datetime selado_em
    }

    shm_aceite_link {
        bigint id PK
        bigint contrato_id FK
        uuid token UK
        datetime data_expiracao
        boolean usado
        datetime usado_em
        varchar usado_ip
    }

    shm_contrato_email_notificacao {
        bigint id PK
        bigint contrato_id FK
        varchar email
        varchar nome
        boolean ativo
        varchar status
        uuid token UK
        bigint convidado_por_id FK
        datetime expira_em
        datetime confirmado_em
    }

    shm_extratos_oficiais {
        bigint id PK
        bigint contrato_id FK
        varchar arquivo
        varchar periodo_referencia
        varchar hash_sha256
        decimal horas_contratadas
        decimal horas_consumidas
        decimal saldo_disponivel
        varchar origem
        bigint gerado_por_id FK
        varchar gdrive_file_id
    }

    shm_pedido {
        bigint id PK
        varchar protocolo UK
        bigint cliente_id FK
        bigint contrato_id FK
        varchar assunto
        text descricao
        varchar status
        varchar prioridade
        bigint criado_por_id FK
    }

    shm_anexo_pedido {
        bigint id PK
        bigint pedido_id FK
        varchar arquivo
        varchar nome_original
        int tamanho
        varchar hash_sha256
        bigint criado_por_id FK
    }

    shm_ciclo {
        bigint id PK
        bigint pedido_id FK
        varchar tipo
        text contexto
        bigint operador_id FK
        varchar status
        decimal horas_estimadas
        decimal horas_realizadas
        bigint aprovado_por_id FK
        bigint aceito_por_id FK
        uuid token_acesso UK
    }

    shm_ciclo_magic_link {
        uuid id PK
        bigint ciclo_id FK
        varchar tipo_acao
        uuid token UK
        datetime expira_em
        boolean usado
        datetime usado_em
    }

    shm_avaliacao_ciclo {
        bigint id PK
        bigint ciclo_id UK
        bigint avaliador_id FK
        int nota
        text comentario
        datetime criado_em
    }

    shm_tarefa {
        bigint id PK
        bigint ciclo_id FK
        text descricao
        decimal horas_estimadas
        decimal horas_realizadas
        varchar status
        bigint operador_id FK
    }

    shm_historico_saldo {
        uuid id PK
        bigint contrato_id FK
        varchar tipo_operacao
        decimal quantidade
        decimal saldo_resultante
        bigint autor_id FK
        bigint pedido_id FK
        bigint ciclo_id FK
        uuid operacao_original_id
        varchar metodo_aprovacao
        datetime criado_em
    }

    shm_transferencia_saldo {
        uuid id PK
        bigint contrato_origem_id FK
        bigint contrato_destino_id FK
        decimal quantidade
        text motivo
        bigint autor_id FK
        datetime criado_em
    }

    shm_reabastecimento {
        uuid id PK
        bigint contrato_id FK
        decimal quantidade
        text motivo
        bigint autor_id FK
        datetime criado_em
    }

    shm_comentario {
        uuid id PK
        bigint ciclo_id FK
        bigint tarefa_id FK
        bigint autor_id FK
        text texto
        uuid parent_id FK
        bigint tarefa_convertida_id FK
        datetime criado_em
    }

    shm_anexo_comentario {
        uuid id PK
        uuid comentario_id FK
        varchar arquivo
        varchar nome_original
        int tamanho
        varchar hash_sha256
    }

    shm_reacao_comentario {
        bigint id PK
        uuid comentario_id FK
        bigint autor_id FK
        varchar tipo
        datetime criado_em
    }

    shm_timeline_event {
        bigint id PK
        bigint pedido_id FK
        bigint ciclo_id FK
        uuid agendamento_id FK
        varchar tipo
        varchar descricao
        bigint autor_id FK
        datetime timestamp
    }

    shm_notification {
        bigint id PK
        bigint usuario_id FK
        varchar titulo
        text mensagem
        varchar url
        boolean lida
        datetime criado_em
    }

    shm_configuracao_notificacao {
        bigint id PK
        varchar codigo UK
        varchar categoria
        varchar nome
        boolean ativo_email
        boolean ativo_in_app
        boolean nao_enviar_autor
        boolean bloqueado_edicao
        json emails_adicionais
    }

    shm_agendamento {
        uuid id PK
        bigint cliente_id FK
        bigint pedido_id FK
        bigint ciclo_id FK
        bigint tarefa_id FK
        bigint organizador_id FK
        varchar titulo
        varchar tipo
        varchar status
        datetime data_inicio
        datetime data_fim
        int duracao_minutos
        varchar google_event_id
        varchar google_meet_link
    }

    shm_participante_agendamento {
        uuid id PK
        uuid agendamento_id FK
        bigint usuario_id FK
        varchar nome
        varchar email
        varchar tipo
        varchar status_presenca
    }

    shm_lembrete_agendamento {
        uuid id PK
        uuid agendamento_id FK
        varchar marco
        varchar status
        datetime data_prevista
        datetime disparado_em
    }

    shm_configuracao_schedule {
        int id PK
        varchar calendar_id
        bigint atualizado_por_id FK
        datetime atualizado_em
    }

    shm_registro_sincronizacao_drive {
        uuid id PK
        bigint cliente_id FK
        varchar origem_modelo
        varchar origem_id
        varchar caminho_local
        varchar hash_sha256
        varchar gdrive_file_id
        varchar status
        int tentativas
    }

    shm_configuracao_branding {
        bigint id PK
        varchar razao_social
        varchar nome_fantasia
        varchar cnpj
        varchar logotipo
        varchar url_shm
        varchar representante_assinatura
        varchar cor_primaria_hex
        bigint atualizado_por_id FK
    }

    %% Accounts e Clientes
    shm_cliente ||--o{ shm_user : "vincula (usuarios)"
    shm_user ||--o{ shm_passwordless_login_token : "emite"
    shm_cliente ||--o{ shm_cliente_aceite_link : "aceite_links"
    shm_user ||--o{ shm_cliente_audit_log : "audita_cliente"

    %% Contratos e Auditoria Forense
    shm_cliente ||--o{ shm_contrato : "possui"
    shm_contrato ||--o{ shm_contrato : "aditivos (contrato_referencia)"
    shm_user ||--o{ shm_contrato : "cria/conclui/cancela"
    shm_contrato ||--o{ shm_contrato_documento : "anexa"
    shm_user ||--o{ shm_contrato_documento : "envia"
    shm_contrato ||--o{ shm_contrato_pdf : "gera_pdf_legado"
    shm_contrato ||--o{ shm_contrato_audit_log : "audita"
    shm_user ||--o{ shm_contrato_audit_log : "origina"
    shm_contrato ||--o{ shm_forensic_audit_trail : "trilha_forense"
    shm_cliente ||--o{ shm_forensic_audit_trail : "trilha_forense"
    shm_user ||--o{ shm_forensic_audit_trail : "opera"
    shm_forensic_audit_trail }o..|| shm_audit_daily_seal : "selado_por_particao"
    shm_contrato ||--o{ shm_aceite_link : "aceite_links"
    shm_contrato ||--o{ shm_contrato_email_notificacao : "destinatarios"
    shm_user ||--o{ shm_contrato_email_notificacao : "convida"
    shm_contrato ||--o{ shm_extratos_oficiais : "extratos_gerados"
    shm_user ||--o{ shm_extratos_oficiais : "emite"

    %% Pedidos, Ciclos e Tarefas
    shm_cliente ||--o{ shm_pedido : "solicita"
    shm_contrato ||--o{ shm_pedido : "custeia"
    shm_user ||--o{ shm_pedido : "abre"
    shm_pedido ||--o{ shm_anexo_pedido : "anexa"
    shm_user ||--o{ shm_anexo_pedido : "envia"
    shm_pedido ||--o{ shm_ciclo : "decompoe_em"
    shm_ciclo }o--o{ shm_anexo_pedido : "referencia_M2M"
    shm_user ||--o{ shm_ciclo : "opera/aprova/aceita"
    shm_ciclo ||--o{ shm_ciclo_magic_link : "magic_links"
    shm_ciclo ||--o| shm_avaliacao_ciclo : "avaliacao (1:1)"
    shm_user ||--o{ shm_avaliacao_ciclo : "avalia"
    shm_ciclo ||--o{ shm_tarefa : "executa"
    shm_user ||--o{ shm_tarefa : "aponta"

    %% Saldo (Ledger Imutável)
    shm_contrato ||--o{ shm_historico_saldo : "movimenta"
    shm_user ||--o{ shm_historico_saldo : "autoriza"
    shm_pedido ||--o{ shm_historico_saldo : "origina"
    shm_ciclo ||--o{ shm_historico_saldo : "debita"
    shm_contrato ||--o{ shm_transferencia_saldo : "origem/destino"
    shm_user ||--o{ shm_transferencia_saldo : "executa"
    shm_contrato ||--o{ shm_reabastecimento : "credita"
    shm_user ||--o{ shm_reabastecimento : "executa"

    %% Comunicação
    shm_ciclo ||--o{ shm_comentario : "discute"
    shm_tarefa ||--o{ shm_comentario : "comenta/converte"
    shm_user ||--o{ shm_comentario : "publica"
    shm_comentario ||--o{ shm_comentario : "respostas (parent)"
    shm_comentario ||--o{ shm_anexo_comentario : "anexa"
    shm_comentario ||--o{ shm_reacao_comentario : "recebe"
    shm_user ||--o{ shm_reacao_comentario : "reage"

    %% Notificações e Timeline
    shm_pedido ||--o{ shm_timeline_event : "timeline"
    shm_ciclo ||--o{ shm_timeline_event : "registra"
    shm_agendamento ||--o{ shm_timeline_event : "registra"
    shm_user ||--o{ shm_timeline_event : "causa"
    shm_user ||--o{ shm_notification : "recebe"

    %% Schedule
    shm_cliente ||--o{ shm_agendamento : "agenda"
    shm_pedido ||--o{ shm_agendamento : "vincula"
    shm_ciclo ||--o{ shm_agendamento : "vincula"
    shm_tarefa ||--o{ shm_agendamento : "vincula"
    shm_user ||--o{ shm_agendamento : "organiza"
    shm_agendamento ||--o{ shm_participante_agendamento : "convida"
    shm_user ||--o{ shm_participante_agendamento : "participa"
    shm_agendamento ||--o{ shm_lembrete_agendamento : "programa"
    shm_user ||--o{ shm_configuracao_schedule : "configura"

    %% Core (Storage Híbrido e Branding)
    shm_cliente ||--o{ shm_registro_sincronizacao_drive : "espelha_drive"
    shm_user ||--o{ shm_configuracao_branding : "configura"
```

---

## 3. Regras de Integridade Referencial, Constraints e Singularidades 🟢 CONFIRMADO

### 3.1 Chaves Únicas Compostas e Índices Críticos

| Tabela | Constraint / Índice | Finalidade |
|---|---|---|
| `shm_forensic_audit_trail` | `UNIQUE(particao, sequencia)` e `UNIQUE(particao, current_hash)` | Garante cadeia linear sem bifurcação ou colisão dentro de cada partição (`contrato:{id}`, `cliente:{id}`, `global`). |
| `shm_audit_daily_seal` | `UNIQUE(data_referencia, particao)` | Garante no máximo um selo diário por partição por data de referência. |
| `shm_contrato_email_notificacao` | `UNIQUE(contrato_id, email)` | Impede convite duplicado para o mesmo e-mail em um contrato. |
| `shm_reacao_comentario` | `UNIQUE(comentario_id, autor_id, tipo)` | Garante toggle idempotente de reação por usuário e tipo em um comentário. |
| `shm_participante_agendamento` | `UNIQUE(agendamento_id, email)` | Impede duplicação de participante pelo e-mail no mesmo agendamento. |
| `shm_lembrete_agendamento` | `UNIQUE(agendamento_id, marco)` | Garante no máximo um registro por marco (`24h`, `30m`, `15m`) por agendamento. |
| `shm_avaliacao_ciclo` | `ONE-TO-ONE(ciclo_id)` | Restringe a no máximo uma avaliação de satisfação (`1–5★`) por ciclo aceito. |
| `shm_registro_sincronizacao_drive` | `INDEX(origem_modelo, origem_id)` e `INDEX(status, tentativas)` | Otimiza a fila de sincronização e reprocessamento no Google Drive. |

### 3.2 Políticas de Deleção (`ON DELETE`) e Proteções de Domínio

- **`ON DELETE PROTECT` (bloqueio físico contra remoção em cascata):** utilizado em relações financeiras, contratuais e de autoria crítica (`shm_contrato.cliente_id`, `shm_contrato.criado_por_id`, `shm_pedido.cliente_id`, `shm_pedido.contrato_id`, `shm_ciclo.operador_id`, `shm_avaliacao_ciclo.avaliador_id`, `shm_historico_saldo.contrato_id`, `shm_transferencia_saldo.*`, `shm_reabastecimento.*`, `shm_forensic_audit_trail.contrato_id`, `shm_forensic_audit_trail.cliente_id`, `shm_comentario.autor_id`, `shm_agendamento.organizador_id`).
- **Exclusão física de cliente com trava de negócio (`ClienteService.excluir_cliente`):** bloqueia exclusão quando há contratos vinculados; se permitido, grava snapshot desnormalizado em `shm_cliente_audit_log` (`cliente_id` inteiro sem FK) antes de deletar.
- **Imutabilidade Forense (`shm_forensic_audit_trail`):** bloqueada na camada ORM (`save`, `delete`, `ForensicAuditLogQuerySet`) e fisicamente no PostgreSQL pelo trigger `trg_forensic_audit_immutable` (`BEFORE UPDATE OR DELETE`). *(Em SQLite de dev/compose atual, a proteção depende da camada ORM — `🟡 INFERIDO`.)*
- **Singletons Institucionais (`id = 1`):** `shm_configuracao_schedule` (`get_solo()`) e `shm_configuracao_branding` (`get_instancia()`, com cache em memória de `3600s` na chave `"shm_configuracao_branding"`).
- **Tabela associativa M2M implícita:** `shm_ciclo_anexos_pedido` liga `shm_ciclo(id)` e `shm_anexo_pedido(id)` permitindo referenciar anexos do pedido dentro de ciclos específicos (`referenciar_anexo` / `desvincular_anexo`).
