# Módulo `contratos` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-15 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URLs:**
  - Gestão Contratual: `/api/v1/contratos/` (`backend/config/urls.py:36`, `backend/apps/contratos/urls.py:10-17`) 🟢
  - Auditoria Forense Global: `/api/v1/auditoria/` (`backend/config/urls.py:43`, `backend/apps/contratos/urls_auditoria.py:8-12`) 🟢
- **Autenticação padrão:** Header `Authorization: Bearer <access_token>` (JWT). As rotas públicas `/api/v1/contratos/aceite/<uuid:token>/`, `/confirmar_email/<uuid:token>/` e `/recusar_email/<uuid:token>/` usam `authentication_classes = []` e `AllowAny` (`views.py:571-572, 627-628, 691-692`). 🟢
- **Parsers aceitos no `ContratoViewSet`:** `multipart/form-data`, `application/x-www-form-urlencoded`, `application/json` (`views.py:58`). 🟢
- **Paginação:** Padrão DRF (`PAGE_SIZE = 20`) na listagem `/api/v1/contratos/` e em `trilha_forense` (`views.py:531-534`); sem paginação em `/auditoria/` e com limite máximo padrão de 100 itens em `/api/v1/auditoria/selos_diarios/` (`views.py:765-769`). 🟢

---

## 2. Endpoints HTTP — Gestão de Contratos e Ciclo de Vida

### 2.1 `GET /api/v1/contratos/` e `POST /api/v1/contratos/`
Listagem multi-tenant paginada e criação atômica de contrato com geração automática de `CT-YYYY-NNNN`, migração/compensação opcional de saldo, `AceiteLink` de 30 dias e convites de e-mail de 15 dias (`views.py:51-68, 95-102`, `services.py:48-193`). 🟢

- **Permissão:**
  - `GET`: `IsAuthenticated` (`is_empresa` vê todos; usuário de cliente vê apenas `cliente_id = user.cliente_id`) 🟢
  - `POST`: `IsEmpresaAdmin` 🟢
- **`POST` Request (`ContratoService.criar_contrato`, `services.py:49-168`):**
  ```json
  {
    "numero": "string (opcional; se vazio gera CT-YYYY-NNNN)",
    "tipo": "novo | aditivo | renovacao (default: novo)",
    "contrato_referencia": "int | null",
    "cliente": "int (obrigatório)",
    "data_inicio": "YYYY-MM-DD (default: hoje)",
    "data_termino": "YYYY-MM-DD | null",
    "horas_contratadas": "decimal (ex: '100.00')",
    "data_fim_carencia": "YYYY-MM-DD | null",
    "descricao_servicos": "string",
    "valor_mensal": "decimal | null",
    "dia_faturamento": "int | null",
    "gestor_nome": "string",
    "gestor_email": "string (email)",
    "gestor_telefone": "string",
    "emails_notificacao": [{"email": "string", "nome": "string", "ativo": true}],
    "observacoes": "string",
    "status": "pendente_aceite | ativo | ... (default: pendente_aceite)",
    "resgatar_saldo_contrato_id": "int (opcional — aproveitamento de saldo vencido)",
    "resgatar_saldo_horas": "decimal (opcional)",
    "compensar_debito_contrato_id": "int (opcional — compensação de saldo devedor)",
    "compensar_debito_horas": "decimal (opcional)"
  }
  ```
- **Response `200 OK` (`GET`) / `201 Created` (`POST`) — Objeto `ContratoSerializer` (`serializers.py:132-235`):**
  ```json
  {
    "id": 10,
    "numero": "CT-2026-0001",
    "tipo": "novo",
    "tipo_display": "Novo",
    "contrato_referencia": null,
    "cliente": 3,
    "cliente_nome": "Acme Tech",
    "cliente_logo": "https://host/media/clientes/logos/acme.png",
    "data_inicio": "2026-12-01",
    "data_termino": "2027-11-30",
    "horas_contratadas": "100.00",
    "saldo": "100.00",
    "horas_consumidas": "0.00",
    "data_fim_carencia": null,
    "em_carencia": false,
    "saldo_devedor": "0.00",
    "saldo_remanescente": "0.00",
    "descricao_servicos": "Suporte técnico N2/N3",
    "valor_mensal": "5000.00",
    "dia_faturamento": 10,
    "gestor_nome": "João Silva",
    "gestor_email": "joao@acme.com",
    "gestor_telefone": "(11) 99999-0000",
    "emails_notificacao": [{"email": "fin@acme.com", "nome": "Financeiro", "ativo": true}],
    "observacoes": "",
    "status": "pendente_aceite",
    "status_display": "Pendente de Aceite",
    "data_aceite": null,
    "justificativa_cancelamento": null,
    "cancelado_por": null,
    "cancelado_por_nome": null,
    "cancelado_em": null,
    "concluido_por": null,
    "concluido_por_nome": null,
    "concluido_em": null,
    "criado_por": 1,
    "criado_por_nome": "Admin SHM",
    "total_documentos": 0,
    "documentos": [],
    "destinatarios": [],
    "pdfs": [],
    "aceite_token": "uuid",
    "aceite_expira_em": "2027-01-14T18:00:00+00:00",
    "aceite_usado": false,
    "creditos_migrados": 0.0,
    "debitos_compensados": 0.0,
    "criado_em": "2026-12-15T18:00:00Z",
    "atualizado_em": "2026-12-15T18:00:00Z"
  }
  ```

### 2.2 `GET / PUT / PATCH / DELETE /api/v1/contratos/{id}/`
- `GET`: retorna `ContratoSerializer` no escopo do tenant (`200`, `404`). 🟢
- `PUT / PATCH` (`IsEmpresaAdmin`): bloqueia se `status` atual for `concluido` ou `cancelado` (`400`); caso contrário atualiza e cria `ContratoAuditLog(alteracao)` (`views.py:70-88`). 🟢
- `DELETE` (`IsEmpresaAdmin`): sempre retorna `400 Bad Request` (`{"detail": "Contratos não podem ser excluídos do sistema..."}`) (`views.py:90-93`). 🟢

### 2.3 `POST /api/v1/contratos/{id}/cancelar/` e `POST /api/v1/contratos/{id}/concluir/`
Encerramento formal restrito a `IsEmpresaAdmin` (`views.py:104-166`). 🟢
- **`cancelar` Request:** `{"justificativa": "string (>= 5 caracteres)"}`
  - `200 OK`: `{"detail": "Contrato CT-... cancelado com sucesso!", "contrato": {...}}` (grava `ContratoAuditLog(cancelamento)`). 🟢
  - `400 Bad Request`: justificativa ausente/`< 5` chars ou contrato já `cancelado`. 🟢
- **`concluir` Request:** corpo vazio `{}`.
  - `200 OK`: `{"detail": "Contrato CT-... marcado como concluído com sucesso!", "contrato": {...}}` (grava `ContratoAuditLog(conclusao)`). 🟢
  - `400 Bad Request`: contrato já `concluido`. 🟢

### 2.4 `POST /api/v1/contratos/{id}/reenviar_aceite/`
Reenvia solicitação de aceite eletrônico (`IsEmpresaAdmin`) reaproveitando `AceiteLink` válido não usado ou criando novo de 30 dias (`views.py:366-391`). 🟢
- **Response `200 OK`:** `{"detail": "string", "token": "uuid", "expira_em": "ISO-8601"}`
- **Erros:** `400` se o envio de e-mail retornar `False`. 🟢

---

## 3. Endpoints HTTP — Documentos do Contrato

### 3.1 `POST /api/v1/contratos/{id}/upload_documento/`
- **Permissão:** `IsEmpresaAdmin` (`views.py:168-182`). 🟢
- **Request (`multipart/form-data`):** `arquivo` (max 25 MB, extensões `pdf, doc, docx, xls, xlsx, png, jpg, jpeg, ppt, pptx, mp3`), `tipo_documento` (`proposta | contrato_assinado | aditivo | distrato | outro`). Limite de 5 documentos por contrato (`services.py:739-762`). 🟢
- **Response `201 Created` (`ContratoDocumentoSerializer`):**
  ```json
  {
    "id": 15,
    "nome_original": "proposta.pdf",
    "tipo_documento": "proposta",
    "tipo_documento_display": "Proposta Comercial",
    "tamanho_bytes": 102400,
    "tamanho_formatado": "100.0 KB",
    "hash_sha256": "64-hex-chars",
    "algoritmo_hash": "SHA-256",
    "url": "https://host/media/contratos/documentos/2026/12/proposta.pdf",
    "enviado_por": 1,
    "enviado_por_nome": "Admin SHM",
    "criado_em": "2026-12-15T18:05:00Z"
  }
  ```

### 3.2 `DELETE / POST /api/v1/contratos/{id}/documentos/{doc_id}/`
- **Permissão:** `IsEmpresaAdmin` + verificação explícita de `role == EMPRESA_ADMIN` ou `is_superuser` (`views.py:184-187`). 🟢
- **Request:** `{"justificativa": "string (>= 5 chars)"}` ou `"motivo"` (também aceito via `query_params`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Documento 'proposta.pdf' removido com sucesso e auditado no log forense.",
    "documento_nome": "proposta.pdf",
    "documento_hash": "64-hex-chars",
    "hash_sha256": "64-hex-chars",
    "justificativa": "Substituído por versão assinada",
    "motivo": "Substituído por versão assinada"
  }
  ```

### 3.3 `GET /api/v1/contratos/{id}/documentos/{doc_id}/download/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`403` para outros perfis) (`views.py:220-230`). 🟢
- **Comportamento:** Grava `ContratoAuditLog(download_documento)` e retorna stream binário (`FileResponse` com `as_attachment=True`) ou fallback `{"url": "..."}` (`views.py:241-255`). 🟢

### 3.4 `GET / POST /api/v1/contratos/{id}/documentos/{doc_id}/verificar/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:257-266`). 🟢
- **Response `200 OK` (`ContratoDocumentoService.verificar_integridade`, `services.py:870-883`):**
  ```json
  {
    "doc_id": 15,
    "nome_original": "proposta.pdf",
    "integro": true,
    "hash_registrado": "64-hex-chars",
    "hash_calculado": "64-hex-chars",
    "algoritmo": "SHA-256",
    "tamanho_bytes": 102400,
    "mensagem": "Arquivo 100% íntegro e autêntico em conformidade com o hash criptográfico.",
    "verificado_em": "2026-12-15T18:10:00+00:00"
  }
  ```
- **Erros:** `404` se `doc.arquivo` ausente; `500` em falha de leitura no storage (`services.py:829-861`). 🟢

---

## 4. Endpoints HTTP — E-mails de Notificação Opt-in (15 dias)

### 4.1 `PATCH / POST /api/v1/contratos/{id}/atualizar_emails/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:275-283`). 🟢
- **Request:** `{"emails_notificacao": [{"email": "string", "nome": "string", "ativo": true}]}` (`400` se ausente ou não for `list`). 🟢
- **Response `200 OK`:** `{"detail": "Lista de e-mails de notificação atualizada com sucesso!", "emails_notificacao": [...], "contrato": {...}}`. Sincroniza `ContratoEmailNotificacao` e dispara convites de 15 dias para novos e-mails (`views.py:292-324`). 🟢

### 4.2 `POST /api/v1/contratos/{id}/reenviar_convite_email/`
- **Permissão (spec alvo):** `EMPRESA_ADMIN` ou `_is_gerente_do_contrato` (retirando `EMPRESA_TECNICO`; `questions.md#pergunta-5.2`). 🟢
- **Request:** `{"destinatario_id": 5}` ou `{"email": "user@acme.com"}`. 🟢
- **Response esperada `200 OK`:** `{"detail": "string", "destinatario": ContratoEmailNotificacaoSerializer}` (`400` se não encontrado; `500` se falha SMTP). 🟢 *(Defeito a corrigir no legado: em `views.py:349, 360` ocorria `NameError` por falta de import de `timedelta` e `ContratoEmailNotificacaoSerializer`; registrado como defeito a corrigir em `_reversa_sdd/questions.md#pergunta-11`, 2026-12-16.)*

### 4.3 `GET / POST /api/v1/contratos/confirmar_email/<uuid:token>/` e `POST /recusar_email/<uuid:token>/`
- **Permissão:** Pública (`authentication_classes = []`, `AllowAny`) (`views.py:623-707`). 🟢
- **`GET confirmar_email` (`200 OK`):** retorna `token`, `email`, `nome`, `contrato_id`, `contrato_numero`, `cliente_nome`, `cliente_logo`, `convidado_por_nome`, `convidado_por_papel`, `status`, `status_display`, `ativo`, `is_expirado`, `dias_restantes`, `expira_em`, `confirmado_em` (`404` se inválido). 🟢
- **`POST confirmar_email` (`200 OK`):** `{"detail", "codigo": "confirmado", "email", "contrato_numero", "confirmado_em"}` (`410 Gone` se expirado `> 15 dias`; `404` se inválido). 🟢
- **`POST recusar_email` (`200 OK`):** `{"detail", "codigo": "recusado", "email", "contrato_numero"}` (`404` se inválido). 🟢

---

## 5. Endpoints HTTP — Aceite Eletrônico Público (30 dias)

### 5.1 `GET / POST /api/v1/contratos/aceite/<uuid:token>/`
- **Permissão:** Pública (`authentication_classes = []`, `AllowAny`) (`views.py:570-620`). 🟢
- **`GET` Response `200 OK`:**
  ```json
  {
    "contrato": "ContratoSerializer",
    "cliente_nome": "Acme Tech",
    "cliente_cnpj_cpf": "11222333000181",
    "expirado": false,
    "expira_em": "2027-01-14T18:00:00+00:00",
    "usado": false,
    "usado_em": null
  }
  ```
- **`POST` Response `200 OK`:**
  ```json
  {
    "detail": "Aceite do Contrato CT-2026-0001 formalizado com sucesso! Os trabalhos técnicos e o uso do sistema estão autorizados.",
    "contrato_numero": "CT-2026-0001",
    "cliente_nome": "Acme Tech",
    "data_aceite": "2026-12-15T18:15:00+00:00",
    "ip_origem": "203.0.113.10"
  }
  ```
- **Erros:** `404` (`token_invalido`), `409` (`ja_usado`), `410` (`expirado`), `400` (outros erros). 🟢

---

## 6. Endpoints HTTP — Extrato Oficial, Raio-X e Relatórios

### 6.1 `GET /api/v1/contratos/{id}/extrato/`
- **Permissão:** `IsAuthenticated` (escopo tenant) (`views.py:549-568`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "contrato": "ContratoSerializer",
    "historico_ciclos": [
      {
        "id": 12,
        "pedido_protocolo": "OS-2026-0004",
        "tipo": "Desenvolvimento",
        "contexto": "Ajuste relatório",
        "horas_realizadas": 12.5,
        "aceito_em": "2026-12-10T14:00:00Z"
      }
    ],
    "auditoria": ["ContratoAuditLogSerializer"],
    "conciliacao": {
      "franquia_contratada": 100.0,
      "creditos_migrados": 10.0,
      "debitos_compensados": 0.0,
      "consumo_acumulado": 12.5,
      "saldo_disponivel": 97.5,
      "tem_ajustes": true
    },
    "projecao_saldo": {
      "saldo_atual": 97.5,
      "horas_pendentes_orcamento": 8.0,
      "horas_em_execucao": 15.0,
      "horas_pendentes_entrega": 4.0,
      "total_horas_comprometidas": 27.0,
      "saldo_projetado": 70.5,
      "previsao_estouro": false,
      "horas_estouro": 0.0
    },
    "demandas_em_andamento": {
      "aguardando_orcamento": [],
      "em_execucao": [],
      "aguardando_entrega": [],
      "todas": [],
      "total_demandas": 0
    }
  }
  ```

### 6.2 `GET /api/v1/contratos/{id}/extrato_pdf/?periodo=YYYY-MM`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:425-455`). 🟢
- **Response `200 OK`:** binário PDF (`Content-Type: application/pdf`), headers `Content-Disposition: attachment; filename="Extrato-{numero}-{MM-YYYY}.pdf"` e `X-SHA256-Checksum: <hash_final>`. 🟢

### 6.3 `GET /api/v1/contratos/{id}/destinatarios_extrato/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:457-469`, `email_service.py:1421-1457`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "gestor": {
      "nome": "João Silva",
      "email": "joao@acme.com",
      "cargo": "Gestor Titular",
      "tipo": "gestor_titular",
      "selecionado_padrao": true
    },
    "destinatarios": [
      {
        "id": 7,
        "nome": "Financeiro",
        "email": "fin@acme.com",
        "cargo": "Destinatário Homologado",
        "status": "confirmado",
        "selecionado_padrao": true
      }
    ],
    "total_elegiveis": 2
  }
  ```

### 6.4 `POST /api/v1/contratos/{id}/enviar_extrato_email/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:471-512`). 🟢
- **Request:** `{"destinatarios": ["email@dominio.com"] (opcional; padrão = todos elegíveis), "mensagem_adicional": "string (opcional)"}`
- **Response `200 OK`:** `{"sucesso": true, "mensagem", "extrato_id", "hash_sha256", "destinatarios_enviados": [...], "audit_log_id"}` (`400` se `sucesso=False`). 🟢

### 6.5 `POST /api/v1/contratos/{id}/auditar_relatorio/`
- **Permissão:** `is_empresa` ou `_is_gerente_do_contrato` (`views.py:393-423`). 🟢
- **Response `200 OK`:** `{"detail": "string", "log_id": 42, "timestamp": "ISO-8601"}` (grava `ContratoAuditLog(download_relatorio)`). 🟢

---

## 7. Endpoints HTTP — Auditoria Operacional e Auditoria Forense RFC 8785

### 7.1 `GET /api/v1/contratos/{id}/auditoria/`
- **Permissão:** `IsAuthenticated` (escopo tenant) (`views.py:514-519`). 🟢
- **Response `200 OK`:** Lista `ContratoAuditLogSerializer` ordenada por `-timestamp`. 🟢

### 7.2 `GET /api/v1/contratos/{id}/trilha_forense/?nivel=N1|N2|N3`
- **Permissão:** `IsAuthenticated` (escopo tenant) (`views.py:521-537`). 🟢
- **Response `200 OK`:** Lista paginada (quando paginação ativa) de `ForensicAuditLogSerializer` da partição `contrato:{id}`, ordenada por `-sequencia`. 🟢

### 7.3 `GET / POST /api/v1/contratos/{id}/verificar_integridade/`
- **Permissão:** `IsAuthenticated` (escopo tenant) (`views.py:539-546`, `forensic_service.py:210-305`). 🟢
- **Response `200 OK` (íntegro):**
  ```json
  {
    "status": "integro",
    "particao": "contrato:10",
    "contrato_numero": "CT-2026-0001",
    "total_registros_verificados": 5,
    "tempo_verificacao_ms": 2.41,
    "ultimo_hash": "64-hex-chars",
    "mensagem": "Trilha pericial 100% íntegra. Nenhuma violação matemática detectada.",
    "verificado_em": "2026-12-15T18:20:00+00:00"
  }
  ```
- **Response `409 Conflict` (rompido):** inclui `status: "rompido"`, `registro_falha_sequencia`, `registro_falha_id`, `hash_calculado`, `hash_armazenado`, `mensagem`, `contrato_numero`. 🟢

### 7.4 `GET /api/v1/auditoria/painel_integridade/`
- **Permissão:** `IsAuthenticated` + `IsEmpresaAdmin` (`views.py:710-747`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "total_particoes": 4,
    "particoes_integras": 4,
    "particoes_rompidas": 0,
    "total_eventos_auditados": 38,
    "ultimo_selo_diario": {
      "data_referencia": "2026-12-15",
      "selado_em": "2026-12-15T18:25:00+00:00",
      "selo_digest": "64-hex-chars"
    }
  }
  ```

### 7.5 `GET /api/v1/auditoria/selos_diarios/?particao=&limite=`
- **Permissão:** `IsAuthenticated` + `IsEmpresaAdmin` (`views.py:750-771`). 🟢
- **Response `200 OK`:** Lista `AuditDailySealSerializer` (`limite` default `100`, filtro `particao__icontains`). 🟢

### 7.6 `POST /api/v1/auditoria/executar_diaria/`
- **Permissão:** `IsAuthenticated` + `IsEmpresaAdmin` (`views.py:774-845`). 🟢
- **Response `200 OK`:**
  ```json
  {
    "sucesso": true,
    "mensagem": "Auditoria diária executada com 100% de integridade...",
    "data_referencia": "2026-12-15",
    "data_execucao": "2026-12-15T18:30:00+00:00",
    "total_particoes": 4,
    "selos_gerados": 4,
    "particoes_rompidas": 0,
    "latencia_ms": 14,
    "detalhes": [
      {
        "particao": "contrato:10",
        "status": "integro",
        "ultima_sequencia": 5,
        "total_eventos_dia": 2,
        "selo_digest": "64-hex-chars",
        "tempo_ms": 1.85
      }
    ]
  }
  ```

---

## 8. Contratos de Serviços Internos e Eventos de Notificação
- **`ForensicAuditService.registrar_evento(...)`** (`forensic_service.py:65-207`): contrato cross-module consumido por `clientes`, `ciclos`, `saldo` e `contratos`; lança `ValidationError` se `nivel_relevancia == "N1"` e `len(justificativa.strip()) < 10`. 🟢
- **`ContratoService.notificar_e_auditar_migracao_saldo(...)`** e **`notificar_e_auditar_compensacao_debito(...)`** (`services.py:196-419`): acionados por `saldo.services.SaldoService` e `criar_contrato`. 🟢
- **Códigos em `NotificacaoConfigService`:**
  - `CONTRATO_CONVITE_CONFIRMACAO` (`email_service.py:199`) 🟢
  - `CONTRATO_ACEITE_SOLICITADO` (`email_service.py:591`) 🟢
  - `CONTRATO_ATIVADO` (`services.py:485`, `email_service.py:849`) 🟢
  - `CONTRATO_MIGRACAO_SALDO` (`services.py:280`, `email_service.py:1057`) 🟢
  - `CONTRATO_COMPENSACAO_DEBITO` (`services.py:393`, `email_service.py:1252`) 🟢
