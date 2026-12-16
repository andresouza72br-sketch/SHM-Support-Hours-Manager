# User Story: Extrato Oficial Dual-Engine (PDF), Raio-X em Tempo Real e Branding Corporativo Singleton

> **Módulos Relacionados:** `contratos`, `core`, `notificacoes`, `frontend`  
> **ADRs / Features:** `ADR 016`, `ADR 017` (`012-extrato-contrato-weasyprint`, `013-branding-empresa-suporte`)  
> **Gerado pelo:** Reversa Writer em `2026-12-16` (`doc_level: detalhado`)  
> **Escala de Confiança:** 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. História de Usuário

**Como** Gestor do Cliente (`CLIENTE_GERENTE`) ou Administrador da Prestadora (`EMPRESA_ADMIN`),  
**Quero** consultar o Raio-X em tempo real do contrato (saldo disponível vs. projeção pós-aceites), emitir e enviar o Extrato Oficial em PDF vetorial A4 com hash SHA-256 e configurar a identidade visual corporativa em registro único,  
**Para que** a prestação de contas tenha transparência contábil imediata, alerta antecipado de estouro de franquia e chancela institucional não retroativa. 🟢

---

## 2. Personas e Permissões Envolvidas

| Persona / Papel | Código RBAC / Escopo | Responsabilidades e Permissões no Fluxo |
|---|---|---|
| **Administrador da Prestadora** | `EMPRESA_ADMIN` (`IsEmpresaAdmin`) | Configura o Singleton de branding em `/admin/configuracoes/branding` (`GET/PUT/PATCH/POST /api/v1/admin/branding/`), visualiza Raio-X, emite PDF e envia extrato por e-mail. 🟢 |
| **Técnico da Prestadora** | `EMPRESA_TECNICO` (`is_empresa`) | Consulta Raio-X (`/extrato/`), baixa PDF (`/extrato_pdf/`), lista destinatários e envia extrato por e-mail (`/enviar_extrato_email/`); bloqueado (`403`) em `/api/v1/admin/branding/`. 🟢 |
| **Gestor do Contrato (Cliente)** | `CLIENTE_GERENTE` (`_is_gerente_do_contrato`) | Consulta Raio-X, baixa PDF oficial, consulta `destinatarios_extrato` e envia extrato por e-mail nos contratos onde é gestor (ou de seu tenant se `gestor_email` vazio). 🟢 |
| **Analista do Cliente** | `CLIENTE_ANALISTA` (escopo `user.cliente_id`) | Consulta o Raio-X (`GET /api/v1/contratos/{id}/extrato/`) do próprio tenant, mas é bloqueado (`403`) em `extrato_pdf`, `destinatarios_extrato` e `enviar_extrato_email`. 🟢 |
| **Visitante / Qualquer Tela** | Público (`AllowAny`) | Lê metadados públicos de identidade visual via `GET /api/v1/branding/` (login, cabeçalho, páginas públicas). 🟢 |

---

## 3. Fluxo Operacional

### 3.1 Diagrama de Sequência — Raio-X, Extrato PDF Dual-Engine e Branding Singleton

```mermaid
sequenceDiagram
    autonumber
    actor Admin as EMPRESA_ADMIN
    actor Gestor as CLIENTE_GERENTE / Empresa
    participant SPA as ExtratoContratoPage / ConfiguracoesBrandingPage
    participant Core as Core (BrandingAdminView / ConfiguracaoBranding)
    participant API as Contratos (ContratoViewSet / ExtratoPdfService)
    participant PDF as WeasyPrint (fallback ReportLab)
    participant DB as SQLite (ExtratoOficialGerado / AuditLog)

    Admin->>SPA: Acessa /admin/configuracoes/branding
    SPA->>Core: PUT/PATCH /api/v1/admin/branding/ (CNPJ, logo/rubrica <= 5 MB)
    Core->>Core: Valida CNPJ (DV), Pillow Image.verify() e salva Singleton id=1
    Core-->>SPA: HTTP 200 (invalida cache ['branding-publico'])
    Gestor->>SPA: Acessa /contratos/{id}/extrato (polling 6s)
    SPA->>API: GET /api/v1/contratos/{id}/extrato/
    API-->>SPA: Conciliação, projecao_saldo (previsao_estouro) e demandas ativas
    Gestor->>SPA: Clica em "Baixar Extrato Oficial (PDF)"
    SPA->>API: GET /api/v1/contratos/{id}/extrato_pdf/?periodo=YYYY-MM
    API->>PDF: Compila A4 via WeasyPrint (ou ReportLab em contingência) com Branding id=1
    PDF-->>API: Bytes PDF + SHA-256 estampado no rodapé
    API->>DB: Grava ExtratoOficialGerado + ContratoAuditLog(DOWNLOAD_RELATORIO)
    API-->>SPA: PDF binário + headers Content-Disposition e X-SHA256-Checksum
```

### 3.2 Passo a Passo Operacional

1. **Raio-X em Tempo Real (`GET /api/v1/contratos/{id}/extrato/`):** Na página `/contratos/:id/extrato` (`ExtratoContratoPage.tsx`, polling `6000ms`), `ContratoService.obter_dados_extrato` retorna `conciliacao` (`franquia_contratada`, `creditos_migrados`, `debitos_compensados`, `consumo_acumulado`, `saldo_disponivel`), `demandas_em_andamento` (`aguardando_orcamento`, `em_execucao`, `aguardando_entrega`) e `projecao_saldo` (`saldo_projetado = saldo_disponivel - total_horas_comprometidas`, sinalizando `previsao_estouro` quando negativo) (`_reversa_sdd/contratos/contracts.md:239-282`). 🟢
2. **Emissão Dual-Engine de PDF (`GET /api/v1/contratos/{id}/extrato_pdf/?periodo=YYYY-MM`):** `ExtratoPdfService.gerar_extrato_pdf` renderiza o relatório A4 via **WeasyPrint** (HTML/CSS Paged Media) com fallback automático para **ReportLab Platypus**, injeta dinamicamente os dados fiscais, logotipo e rubrica de `ConfiguracaoBranding` (`id=1`), calcula o `SHA-256` do arquivo, grava `ExtratoOficialGerado` e `ContratoAuditLog(DOWNLOAD_RELATORIO)`, e retorna o stream com header `X-SHA256-Checksum` (`contratos/views.py:425-455`, `pdf_service.py`). 🟢
3. **Envio Sob Demanda e Mensal:** Pelo `EnviarExtratoModal`, a UI consulta `GET .../destinatarios_extrato/` (gestor titular + destinatários de `ContratoEmailNotificacao` com `status="confirmado"`) e dispara `POST .../enviar_extrato_email/`, gravando `ContratoAuditLog(ENVIO_RELATORIO)` (`contratos/views.py:457-512`). Para envios automáticos, existe o comando CLI `python manage.py enviar_extratos_mensais` (`ENVIO_MENSAL_RELATORIO`). 🟢
4. **Branding Singleton (`ConfiguracaoBranding` `id=1`):** Em `/admin/configuracoes/branding` (`ConfiguracoesBrandingPage.tsx`), o `EMPRESA_ADMIN` atualiza dados fiscais e mídias via `PUT/PATCH/POST /api/v1/admin/branding/`. O backend valida dígitos verificadores de CNPJ (14 dígitos), valida imagens com `Pillow` (`Image.verify()`) em `{png, jpg, jpeg, webp, svg}` até **5.0 MB** (`validar_imagem_branding`), suporta `remover_logotipo` / `remover_assinatura` e invalida o cache `shm_configuracao_branding` (e `['branding-publico']` no frontend) (`core/views.py:25-54`, `core/serializers.py:33-128`). 🟢

---

## 4. Regras de Negócio e Parâmetros Críticos

- **RN-16 / RN-17 — Extrato Dual-Engine e Raio-X (`🟢 CONFIRMADO`):** Fallback transparente `WeasyPrint → ReportLab Platypus`, registro em `ExtratoOficialGerado` com `SHA-256`, e projeção contábil `saldo_projetado = saldo_disponivel - horas_demandas_ativas` (`backend/apps/contratos/pdf_service.py`, `services.py`).
- **RN-18 — Branding Singleton e Validações (`🟢 CONFIRMADO`):** Registro único `id=1`, CNPJ validado pela Receita Federal, imagens validadas via Pillow com teto de **5.0 MB** (`5 * 1024 * 1024` bytes) (`backend/apps/core/models.py`, `views.py`).
- **RN-19 — Princípio da Não-Retroatividade (`🟢 CONFIRMADO`):** Mudanças no `ConfiguracaoBranding` afetam apenas PDFs e e-mails emitidos após a alteração; extratos históricos já emitidos preservam seu conteúdo e checksum SHA-256.
- **Lacuna de Scheduler em Produção (🟢 resolvida — `questions.md#pergunta-18.1`: serviço periódico dedicado):** `docker-compose.prod.yml` não declara cron/beat para disparo automático do comando CLI `enviar_extratos_mensais` (`_reversa_sdd/domain.md:191`).

---

## 5. Critérios de Aceitação (Gherkin)

```gherkin
# Cenário 1: Raio-X em tempo real com alerta de estouro projetado
Dado um contrato com saldo_disponivel de 10.00h e demandas ativas somando 15.00h
Quando um usuário autorizado acessa /contratos/{id}/extrato (GET /api/v1/contratos/{id}/extrato/)
Então o backend retorna conciliacao e projecao_saldo com saldo_projetado -5.00 e previsao_estouro=true
E a interface exibe os cards de métricas, a barra de conciliação e o alerta de previsão de estouro.

# Cenário 2: Download do Extrato Oficial em PDF com X-SHA256-Checksum e registro histórico
Dado que o usuário possui permissão de empresa ou _is_gerente_do_contrato
Quando solicita GET /api/v1/contratos/{id}/extrato_pdf/
Então o servidor gera o PDF vetorial via WeasyPrint (ou ReportLab em fallback) com o Branding vigente
E responde HTTP 200 com Content-Type application/pdf, header X-SHA256-Checksum e registro em ExtratoOficialGerado.

# Cenário 3: Envio sob demanda apenas para gestor e destinatários confirmados
Dado um contrato com gestor titular e dois e-mails CC (um "confirmado" e outro "pendente")
Quando o modal EnviarExtratoModal consulta GET /api/v1/contratos/{id}/destinatarios_extrato/ e envia POST .../enviar_extrato_email/
Então apenas o gestor e os destinatários com status="confirmado" são listados e recebem o PDF em anexo
E um registro ContratoAuditLog(ENVIO_RELATORIO) é gravado com o hash_sha256 do extrato.

# Cenário 4: Parametrização do Branding Singleton, validações e não-retroatividade
Dado que o EMPRESA_ADMIN acessa /admin/configuracoes/branding
Quando envia PATCH /api/v1/admin/branding/ com CNPJ válido e logotipo PNG de até 5.0 MB
Então o registro id=1 é atualizado, o cache público é invalidado e apenas emissões futuras adotam a nova identidade
Mas se enviar CNPJ inválido ou imagem > 5.0 MB/corrompida, a API retorna HTTP 400 Bad Request
E se um EMPRESA_TECNICO ou cliente tentar editar /api/v1/admin/branding/, a API retorna HTTP 403 Forbidden.
```

---

## 6. Rastreabilidade

- **Specs Relacionadas:**
  - [_reversa_sdd/contratos/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/requirements.md) e [_reversa_sdd/contratos/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/contratos/contracts.md)
  - [_reversa_sdd/core/requirements.md](file:///home/andre/Work/active/shm/_reversa_sdd/core/requirements.md) e [_reversa_sdd/core/contracts.md](file:///home/andre/Work/active/shm/_reversa_sdd/core/contracts.md)
  - [_reversa_sdd/adrs/016-extrato-contrato-dual-engine-pdf-e-raio-x.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/016-extrato-contrato-dual-engine-pdf-e-raio-x.md), [_reversa_sdd/adrs/017-branding-corporativo-singleton-e-validacao-5mb.md](file:///home/andre/Work/active/shm/_reversa_sdd/adrs/017-branding-corporativo-singleton-e-validacao-5mb.md)
- **Arquivos-Fonte Principais:**
  - `backend/apps/contratos/pdf_service.py`, `backend/apps/contratos/services.py`, `backend/apps/contratos/views.py`, `backend/apps/contratos/management/commands/enviar_extratos_mensais.py`
  - `backend/apps/core/models.py`, `backend/apps/core/views.py`, `backend/apps/core/serializers.py`
  - `frontend/src/pages/ExtratoContratoPage.tsx`, `frontend/src/pages/ConfiguracoesBrandingPage.tsx`
