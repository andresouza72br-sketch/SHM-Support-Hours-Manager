# Matriz de Rastreabilidade Código vs Especificação (Code/Spec Matrix) — SHM 2.6

> Gerado pelo **Reversa Writer** em `2026-12-16` (Re-extração Completa — nível `detalhado`, modo `per_unit`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Fontes: `.reversa/context/surface.json`, `_reversa_sdd/inventory.md`, `_reversa_sdd/<unit>/legacy-mapping.md` (12 units) e especificações SDD em `_reversa_sdd/`  
> Escala de Confiança: 🟢 **CONFIRMADO** (extraído e referenciado diretamente no código/legacy-mapping) | 🟡 **INFERIDO** (derivado de padrões, schemas finais ou testes correlatos) | 🔴 **LACUNA** (requer validação humana) | `n/a` (sem unit correspondente)

---

## 1. Resumo Executivo de Cobertura 🟢 CONFIRMADO

### 1.1 Visão por Recorte de Superfície

| Recorte | Total de Arquivos | 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA | Total Mapeado | % Cobertura | `n/a` (% sem unit) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Código-fonte de Aplicação, Config Central e Testes** (`backend/apps/` código + `backend/tests/test_*.py` + `settings.py`/`urls.py` + `frontend/src/`) | 202 | 201 | 1 | 0 | **202** | **100,0%** | 0 (0,0%) |
| **Escopo Completo `backend/` + `frontend/`** (inclui migrations, `__init__.py`, configs, Docker e lockfiles) | 305 | 238 | 47 | 0 | **285** | **93,4%** | 20 (6,6%) |
| **Inventário Completo do Repositório** (reconciliado com `.reversa/context/surface.json`) | 356 | 238 | 47 | 0 | **285** | **80,1%** | 71 (19,9%) |

### 1.2 Distribuição por Unit (12 Units + Globais / `n/a`)

| Unit | Diretório / Escopo Primário | 🟢 CONFIRMADO | 🟡 INFERIDO | Total Mapeado | Artefatos da Unit (`_reversa_sdd/<unit>/`) |
|---|---|---:|---:|---:|---|
| `accounts/` | `backend/apps/accounts/` | 8 | 5 | 13 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `clientes/` | `backend/apps/clientes/` | 9 | 7 | 16 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `contratos/` | `backend/apps/contratos/` | 15 | 12 | 27 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `pedidos/` | `backend/apps/pedidos/` | 9 | 2 | 11 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `ciclos/` | `backend/apps/ciclos/` | 13 | 2 | 15 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `tarefas/` | `backend/apps/tarefas/` | 8 | 2 | 10 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `saldo/` | `backend/apps/saldo/` | 9 | 2 | 11 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `comunicacao/` | `backend/apps/comunicacao/` | 11 | 2 | 13 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `notificacoes/` | `backend/apps/notificacoes/` | 16 | 4 | 20 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `schedule/` | `backend/apps/schedule/` | 11 | 4 | 15 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `core/` | `backend/apps/core/` + `backend/config/{settings,urls,google_oauth_client}` | 26 | 4 | 30 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| `frontend/` | `frontend/src/` + configurações SPA em `frontend/` | 75 | 0 | 75 | `requirements.md`, `design.md`, `tasks.md`, `contracts.md`, `edge-cases.md`, `legacy-mapping.md` |
| *(Suítes de Teste Backend)* | `backend/tests/test_*.py` (mapeados às units de domínio) | 28 | 1 | 29 | Referenciados em `tasks.md` / `design.md` / `edge-cases.md` das respectivas units |
| `n/a` (`backend/` + `frontend/`) | Infraestrutura Docker, `.env`, lockfiles, `manage.py`, WSGI/ASGI | 0 | 0 | 0 (20 `n/a`) | Cobertura arquitetural em `deployment.md` e `dependencies.md` |
| `n/a` (Raiz / `tools/` / `docs/` / Locais) | Compose, Nginx prod, `dev.sh`, `tools/`, `docs/`, logs e metadados | 0 | 0 | 0 (51 `n/a`) | Cobertura global parcial em `deployment.md` e `inventory.md` |
| **Total Reconciliado** | **356 arquivos do repositório (`225` backend + `80` frontend + `51` raiz/outros)** | **238** | **47** | **285 mapeados + 71 `n/a`** | **72/72 artefatos do Redator + artefatos do Scout/Archaeologist/Detective/Architect** |

---

## 2. Matriz Completa — `backend/` (225 arquivos)

### 2.1 Módulos de Domínio e Infraestrutura (`backend/apps/` — 178 arquivos)

#### Módulo `accounts/` (13 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/accounts/__init__.py` | `accounts/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/accounts/admin.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/apps.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/migrations/0001_initial.py` | `accounts/` | 🟢 CONFIRMADO | Migration inicial referenciada nas specs de `accounts/` |
| `backend/apps/accounts/migrations/0002_passwordlesslogintoken.py` | `accounts/` | 🟡 INFERIDO | Migration incremental refletida em `accounts/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/accounts/migrations/0003_user_avatar_url.py` | `accounts/` | 🟡 INFERIDO | Migration incremental refletida em `accounts/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/accounts/migrations/0004_alter_user_role.py` | `accounts/` | 🟡 INFERIDO | Migration incremental refletida em `accounts/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/accounts/migrations/__init__.py` | `accounts/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/accounts/models.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/serializers.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/services.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/urls.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |
| `backend/apps/accounts/views.py` | `accounts/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `accounts/legacy-mapping.md` |

#### Módulo `clientes/` (16 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/clientes/__init__.py` | `clientes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/clientes/admin.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/apps.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/email_service.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/migrations/0001_initial.py` | `clientes/` | 🟢 CONFIRMADO | Migration inicial referenciada nas specs de `clientes/` |
| `backend/apps/clientes/migrations/0002_cliente_emails_notificacao_padrao_cliente_logo.py` | `clientes/` | 🟡 INFERIDO | Migration incremental refletida em `clientes/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/clientes/migrations/0003_cliente_cargo_contato_cliente_celular_whatsapp_and_more.py` | `clientes/` | 🟡 INFERIDO | Migration incremental refletida em `clientes/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/clientes/migrations/0004_cliente_aprovado_em_cliente_aprovado_ip_and_more.py` | `clientes/` | 🟡 INFERIDO | Migration incremental refletida em `clientes/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/clientes/migrations/0005_clienteauditlog.py` | `clientes/` | 🟡 INFERIDO | Migration incremental refletida em `clientes/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/clientes/migrations/0006_cliente_email_google_drive_cliente_gdrive_folder_id_and_more.py` | `clientes/` | 🟡 INFERIDO | Migration incremental refletida em `clientes/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/clientes/migrations/__init__.py` | `clientes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/clientes/models.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/serializers.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/services.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/urls.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |
| `backend/apps/clientes/views.py` | `clientes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `clientes/legacy-mapping.md` |

#### Módulo `contratos/` (27 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/contratos/__init__.py` | `contratos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/contratos/admin.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/apps.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/email_service.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/forensic_service.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/management/__init__.py` | `contratos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/contratos/management/commands/__init__.py` | `contratos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/contratos/management/commands/enviar_extratos_mensais.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/migrations/0001_initial.py` | `contratos/` | 🟢 CONFIRMADO | Migration inicial referenciada nas specs de `contratos/` |
| `backend/apps/contratos/migrations/0002_aceitelink_usado_ip_aceitelink_usado_user_agent.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0003_contrato_cancelado_em_contrato_cancelado_por_and_more.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0004_alter_contratoauditlog_tipo_evento_and_more.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0005_contratoauditlog_documento_hash_and_more.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0006_alter_contratoauditlog_tipo_evento.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0007_alter_contratodocumento_arquivo.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0008_forensic_audit_trail_and_trigger.py` | `contratos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/migrations/0009_alter_forensicauditlog_dados_payload.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/0010_alter_contratoauditlog_tipo_evento_and_more.py` | `contratos/` | 🟡 INFERIDO | Migration incremental refletida em `contratos/models.py` e `_reversa_sdd/data-dictionary.md` |
| `backend/apps/contratos/migrations/__init__.py` | `contratos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/contratos/models.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/pdf_service.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/serializers.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/services.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/templates/contratos/extrato_oficial.html` | `contratos/` | 🟢 CONFIRMADO | Template HTML oficial de extrato PDF (`WeasyPrint`); referenciado em `contratos/` e `inventory.md` |
| `backend/apps/contratos/urls.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/urls_auditoria.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |
| `backend/apps/contratos/views.py` | `contratos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `contratos/legacy-mapping.md` |

#### Módulo `pedidos/` (11 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/pedidos/__init__.py` | `pedidos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/pedidos/admin.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/apps.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/migrations/0001_initial.py` | `pedidos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/migrations/0002_remove_pedido_contrato_anexopedido_hash_sha256_and_more.py` | `pedidos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/migrations/__init__.py` | `pedidos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/pedidos/models.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/serializers.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/services.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/urls.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |
| `backend/apps/pedidos/views.py` | `pedidos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `pedidos/legacy-mapping.md` |

#### Módulo `ciclos/` (15 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/ciclos/__init__.py` | `ciclos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/ciclos/admin.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/apps.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0001_initial.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0002_ciclo_aceito_ip_ciclo_aceito_metodo_and_more.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0003_avaliacaociclo.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0004_alter_avaliacaociclo_atualizado_em_and_more.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0005_alter_ciclo_tipo.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/0006_ciclo_anexos_pedido.py` | `ciclos/` | 🟢 CONFIRMADO | Migration listada explicitamente em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/migrations/__init__.py` | `ciclos/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/ciclos/models.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/serializers.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/services.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/urls.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |
| `backend/apps/ciclos/views.py` | `ciclos/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `ciclos/legacy-mapping.md` |

#### Módulo `tarefas/` (10 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/tarefas/__init__.py` | `tarefas/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/tarefas/admin.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/apps.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/migrations/0001_initial.py` | `tarefas/` | 🟢 CONFIRMADO | Migration listada explicitamente em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/migrations/__init__.py` | `tarefas/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/tarefas/models.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/serializers.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/services.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/urls.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |
| `backend/apps/tarefas/views.py` | `tarefas/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `tarefas/legacy-mapping.md` |

#### Módulo `saldo/` (11 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/saldo/__init__.py` | `saldo/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/saldo/admin.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/apps.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/migrations/0001_initial.py` | `saldo/` | 🟢 CONFIRMADO | Migration listada explicitamente em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/migrations/0002_historicosaldo_ip_origem_and_more.py` | `saldo/` | 🟢 CONFIRMADO | Migration listada explicitamente em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/migrations/__init__.py` | `saldo/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/saldo/models.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/serializers.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/services.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/urls.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |
| `backend/apps/saldo/views.py` | `saldo/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `saldo/legacy-mapping.md` |

#### Módulo `comunicacao/` (13 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/comunicacao/__init__.py` | `comunicacao/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/comunicacao/admin.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/apps.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/migrations/0001_initial.py` | `comunicacao/` | 🟢 CONFIRMADO | Migration listada explicitamente em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/migrations/0002_comentario_parent_reacaocomentario.py` | `comunicacao/` | 🟢 CONFIRMADO | Migration listada explicitamente em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/migrations/0003_alter_reacaocomentario_atualizado_em_and_more.py` | `comunicacao/` | 🟢 CONFIRMADO | Migration listada explicitamente em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/migrations/0004_alter_reacaocomentario_options_and_more.py` | `comunicacao/` | 🟢 CONFIRMADO | Migration listada explicitamente em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/migrations/__init__.py` | `comunicacao/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/comunicacao/models.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/serializers.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/services.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/urls.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |
| `backend/apps/comunicacao/views.py` | `comunicacao/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `comunicacao/legacy-mapping.md` |

#### Módulo `notificacoes/` (20 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/notificacoes/__init__.py` | `notificacoes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/notificacoes/admin.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/apps.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/config_service.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/email_templates.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/management/__init__.py` | `notificacoes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/notificacoes/management/commands/__init__.py` | `notificacoes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/notificacoes/management/commands/seed_notificacoes_config.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/management/commands/verificar_expiracao_contratos.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/0001_initial.py` | `notificacoes/` | 🟢 CONFIRMADO | Migration listada explicitamente em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/0002_timelineevent_ip_origem_timelineevent_user_agent.py` | `notificacoes/` | 🟢 CONFIRMADO | Migration listada explicitamente em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/0003_configuracaonotificacao.py` | `notificacoes/` | 🟢 CONFIRMADO | Migration listada explicitamente em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/0004_configuracaonotificacao_nao_enviar_autor.py` | `notificacoes/` | 🟢 CONFIRMADO | Migration listada explicitamente em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/0005_timelineevent_agendamento_and_more.py` | `notificacoes/` | 🟢 CONFIRMADO | Migration listada explicitamente em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/migrations/__init__.py` | `notificacoes/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/notificacoes/models.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/serializers.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/services.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/urls.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |
| `backend/apps/notificacoes/views.py` | `notificacoes/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `notificacoes/legacy-mapping.md` |

#### Módulo `schedule/` (15 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/schedule/__init__.py` | `schedule/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/schedule/admin.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/apps.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/google_service.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/management/__init__.py` | `schedule/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/schedule/management/commands/__init__.py` | `schedule/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/schedule/management/commands/processar_lembretes_schedule.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/migrations/0001_initial.py` | `schedule/` | 🟢 CONFIRMADO | Migration listada explicitamente em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/migrations/0002_configuracaoschedule.py` | `schedule/` | 🟢 CONFIRMADO | Migration listada explicitamente em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/migrations/__init__.py` | `schedule/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/schedule/models.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/serializers.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/services.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/urls.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |
| `backend/apps/schedule/views.py` | `schedule/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `schedule/legacy-mapping.md` |

#### Módulo `core/` (27 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/apps/core/__init__.py` | `core/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/core/apps.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/canonical_json.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/exceptions.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/__init__.py` | `core/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/core/management/commands/__init__.py` | `core/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/core/management/commands/audit_seal_daily.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/audit_verify_integrity.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/autorizar_google_drive.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/gerenciar_storage_drive.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/run_mail_server.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/seed_demo_data.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/management/commands/sincronizar_storage_drive.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/migrations/0001_initial.py` | `core/` | 🟢 CONFIRMADO | Migration listada explicitamente em `core/legacy-mapping.md` |
| `backend/apps/core/migrations/0002_configuracaobranding.py` | `core/` | 🟢 CONFIRMADO | Migration listada explicitamente em `core/legacy-mapping.md` |
| `backend/apps/core/migrations/__init__.py` | `core/` | 🟡 INFERIDO | Marcador de pacote Python do módulo (sem lógica de domínio) |
| `backend/apps/core/models.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/permissions.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/serializers.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/storage/__init__.py` | `core/` | 🟢 CONFIRMADO | Reexportações públicas do submódulo `storage`; mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/storage/google_drive_service.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/storage/paths.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/storage/sync.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/urls.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/utils.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/validators.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |
| `backend/apps/core/views.py` | `core/` | 🟢 CONFIRMADO | Código-fonte de domínio mapeado em `core/legacy-mapping.md` |

### 2.2 Suíte de Testes Backend (`backend/tests/` — 30 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/tests/__init__.py` | n/a | n/a | Marcador de pacote da suíte global de testes backend |
| `backend/tests/test_anexos_validations.py` | `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `core/` |
| `backend/tests/test_api_endpoints.py` | `contratos/`, `saldo/`, `notificacoes/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/`, `saldo/`, `notificacoes/` |
| `backend/tests/test_audit_api_endpoints.py` | `contratos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/` |
| `backend/tests/test_audit_daily_seal_api.py` | `contratos/`, `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/`, `core/` |
| `backend/tests/test_audit_immutability_trigger.py` | `contratos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/` |
| `backend/tests/test_audit_integrity_verifier.py` | `contratos/`, `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/`, `core/` |
| `backend/tests/test_branding.py` | `contratos/`, `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/`, `core/` |
| `backend/tests/test_canonical_json_hashing.py` | `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `core/` |
| `backend/tests/test_ciclos_anexos_referencias.py` | `ciclos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `ciclos/` |
| `backend/tests/test_clientes_e_usuarios.py` | `accounts/`, `clientes/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `accounts/`, `clientes/` |
| `backend/tests/test_comentarios_anexos_storage.py` | `comunicacao/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `comunicacao/` |
| `backend/tests/test_comentarios_e_permissoes.py` | `tarefas/`, `comunicacao/`, `notificacoes/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `tarefas/`, `comunicacao/`, `notificacoes/` |
| `backend/tests/test_configuracoes_notificacoes.py` | `saldo/`, `notificacoes/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `saldo/`, `notificacoes/` |
| `backend/tests/test_contratos_features.py` | `contratos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/` |
| `backend/tests/test_extrato_pdf.py` | `contratos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/` |
| `backend/tests/test_forensic_hash_chaining.py` | `contratos/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/` |
| `backend/tests/test_google_auth.py` | `accounts/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `accounts/` |
| `backend/tests/test_google_calendar_diagnostico.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_google_calendar_service.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_migracao_saldo.py` | `contratos/`, `saldo/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `contratos/`, `saldo/` |
| `backend/tests/test_schedule_api.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_schedule_configuracao_models.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_schedule_configuracao_views.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_schedule_lembretes.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_schedule_models.py` | `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `schedule/` |
| `backend/tests/test_schedule_notificacoes_e_auditoria.py` | `notificacoes/`, `schedule/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `notificacoes/`, `schedule/` |
| `backend/tests/test_storage_hibrido_drive.py` | `clientes/`, `contratos/`, `core/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `clientes/`, `contratos/`, `core/` |
| `backend/tests/test_verificador_independente_offline.py` | `contratos/`, `frontend/` | 🟡 INFERIDO | Valida `SCRIPT_PYTHON_VERIFICADOR` (`frontend/src/utils/verificador_script.ts`) para trilha forense de `contratos/` |
| `backend/tests/test_workflow_e_ciclos.py` | `ciclos/`, `tarefas/`, `saldo/` | 🟢 CONFIRMADO | Suíte Pytest referenciada nas specs de `ciclos/`, `tarefas/`, `saldo/` |

### 2.3 Configuração Central Django (`backend/config/` — 8 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/config/__init__.py` | n/a | n/a | Marcador de pacote de configuração raiz Django |
| `backend/config/asgi.py` | n/a | n/a | Entrypoint WSGI/ASGI de servidor (`deployment.md`) |
| `backend/config/google_credentials.json` | n/a | n/a | Arquivo/template de credenciais Google de ambiente (`deployment.md`) |
| `backend/config/google_credentials.json.template` | n/a | n/a | Arquivo/template de credenciais Google de ambiente (`deployment.md`) |
| `backend/config/google_oauth_client.json` | `core/` | 🟢 CONFIRMADO | Credencial OAuth2 Google Drive referenciada em `core/` (item sensível local) |
| `backend/config/settings.py` | `core/` | 🟢 CONFIRMADO | Configuração central Django/DRF/JWT/DB/SMTP/Storage referenciada em `core/` e transversal aos 11 apps |
| `backend/config/urls.py` | `core/` | 🟢 CONFIRMADO | Roteador raiz `/api/v1/*`, `/admin/` e `/api/docs/` referenciado em `core/` e demais units |
| `backend/config/wsgi.py` | n/a | n/a | Entrypoint WSGI/ASGI de servidor (`deployment.md`) |

### 2.4 Raiz do Backend — Docker, CLI e Dependências (`backend/` — 9 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `backend/.dockerignore` | n/a | n/a | Regras de exclusão de build Docker backend (`deployment.md`) |
| `backend/.env` | n/a | n/a | Variáveis de ambiente locais do backend — dado sensível local |
| `backend/.env.example` | n/a | n/a | Template de variáveis de ambiente do backend (`deployment.md`) |
| `backend/Dockerfile` | n/a | n/a | Imagem Python 3.12 + WeasyPrint + Gunicorn (`deployment.md`) |
| `backend/entrypoint.sh` | n/a | n/a | Script de inicialização de container: espera DB, migrate, collectstatic (`deployment.md`) |
| `backend/manage.py` | n/a | n/a | CLI administrativa Django (`inventory.md` / `deployment.md`) |
| `backend/pyproject.toml` | n/a | n/a | Configuração Pytest e Ruff (`dependencies.md` / `inventory.md`) |
| `backend/requirements.txt` | n/a | n/a | Dependências Python do backend (`dependencies.md`) |
| `backend/uv.lock` | n/a | n/a | Lockfile de dependências Python (`uv`) |

---

## 3. Matriz Completa — `frontend/` (80 arquivos)

### 3.1 Código-Fonte da SPA e Testes (`frontend/src/` — 67 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `frontend/src/App.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/__tests__/NovoPedidoModal.test.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/__tests__/verificador_script.test.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/api/client.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/auth/GoogleLoginButton.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `accounts/` |
| `frontend/src/components/ciclos/CicloCarousel.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `ciclos/` |
| `frontend/src/components/clientes/ClienteUsuariosModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/` |
| `frontend/src/components/clientes/NovoClienteModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/` |
| `frontend/src/components/clientes/RemoverClienteModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/` |
| `frontend/src/components/contratos/CancelarContratoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/DocumentosContratoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/EnviarExtratoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/GerenteClienteEmailsModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/`, `contratos/` |
| `frontend/src/components/contratos/MigracaoSaldoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/NovoContratoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/RemoverDocumentoContratoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/contratos/TimelineAuditoriaContrato.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/dashboard/ProximaReuniaoWidget.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `schedule/` |
| `frontend/src/components/documentacao-storage/DocumentacaoStoragePratico.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `core/` |
| `frontend/src/components/documentacao-storage/DocumentacaoStorageTOC.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `core/` |
| `frontend/src/components/documentacao-storage/DocumentacaoStorageTecnico.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `core/` |
| `frontend/src/components/documentacao/DocumentacaoConteudoGeral.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/documentacao/DocumentacaoConteudoPericial.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/documentacao/DocumentacaoSidebarTOC.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/kanban/KanbanBoard.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/components/layout/AppLayout.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/layout/Header.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/layout/SidebarContratos.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/components/pedidos/GravadorAudio.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/components/pedidos/NovoPedidoModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/components/schedule/ManualGoogleCalendarModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `schedule/` |
| `frontend/src/components/schedule/ModalAgendamento.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `schedule/` |
| `frontend/src/components/ui/ConfirmModal.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/ui/ErrorBoundary.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/ui/ScrollToTopButton.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/components/ui/ThemeToggle.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/contexts/AuthContext.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `accounts/` |
| `frontend/src/contexts/ThemeContext.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/contexts/ToastContext.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/index.css` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/main.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/pages/AceiteClientePage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/` |
| `frontend/src/pages/AceiteContratoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/pages/AdminDashboardPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/pages/AnalisePedidoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/pages/ClientesPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `clientes/` |
| `frontend/src/pages/ConfiguracoesBrandingPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `core/` |
| `frontend/src/pages/ConfiguracoesNotificacoesPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `notificacoes/` |
| `frontend/src/pages/ConfiguracoesSistemaPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/pages/ConfirmarNotificacaoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `notificacoes/` |
| `frontend/src/pages/ContratosPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/pages/DashboardPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/pages/DetalhePedidoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/pages/DocumentacaoAuditoriaPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/pages/DocumentacaoStoragePage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `core/` |
| `frontend/src/pages/ExecucaoCicloPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `ciclos/` |
| `frontend/src/pages/ExtratoContratoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/pages/LogHashChainingPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/pages/LoginPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `accounts/` |
| `frontend/src/pages/MagicLinkPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `ciclos/` |
| `frontend/src/pages/NovoPedidoPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/pages/PerfilPage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `accounts/` |
| `frontend/src/pages/SchedulePage.tsx` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `schedule/` |
| `frontend/src/types/index.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |
| `frontend/src/utils/mp3Encoder.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `pedidos/` |
| `frontend/src/utils/verificador_script.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md`; integra com `contratos/` |
| `frontend/src/vite-env.d.ts` | `frontend/` | 🟢 CONFIRMADO | Mapeado em `frontend/legacy-mapping.md` |

### 3.2 Configuração, Build, Proxy e Docker (`frontend/` raiz — 13 arquivos)

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `frontend/.dockerignore` | n/a | n/a | Exclusões de build Docker frontend (`deployment.md`) |
| `frontend/.env` | n/a | n/a | Variáveis de ambiente locais do frontend — dado sensível local |
| `frontend/.env.example` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/Dockerfile` | n/a | n/a | Build multi-stage Node 22 + Nginx 1.27 (`deployment.md`) |
| `frontend/bun.lock` | n/a | n/a | Lockfile de dependências frontend (`bun`) |
| `frontend/index.html` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/nginx.conf` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/package-lock.json` | n/a | n/a | Lockfile de dependências frontend (`npm`) |
| `frontend/package.json` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/postcss.config.js` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/tailwind.config.js` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/tsconfig.json` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |
| `frontend/vite.config.ts` | `frontend/` | 🟢 CONFIRMADO | Configuração/proxy/build SPA mapeado em `frontend/legacy-mapping.md` |

---

## 4. Matriz Complementar — Raiz, Infraestrutura, `tools/`, `docs/` e Arquivos Locais (51 arquivos)

> Todos os itens abaixo pertencem ao entorno operacional, documentação ou estado local de desenvolvimento e ficam marcados como `n/a` por não integrarem uma unit de domínio isolada. Os artefatos de deploy/orquestração (`docker-compose*.yml`, `nginx.prod.conf`, `dev.sh`) são documentados globalmente em `_reversa_sdd/deployment.md` e `_reversa_sdd/inventory.md`.

| Arquivo do Legado | Unit Correspondente | Cobertura | Artefatos / Observação |
|---|---|---|---|
| `.ag-kit-backups/20260904-014343-093/backup.json` | n/a | n/a | Backup interno de configuração de ferramentas de agente |
| `.codex/hooks.json` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `.env` | n/a | n/a | Variáveis de ambiente globais do projeto (`deployment.md`) |
| `.env.example` | n/a | n/a | Variáveis de ambiente globais do projeto (`deployment.md`) |
| `.gemini/settings.json` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `.gitattributes` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `.gitignore` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `.impeccable/config.json` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.impeccable/critique/.gitignore` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.impeccable/critique/2026-11-18T07-36-08Z__frontend-src-pages-extratocontratopage-tsx.md` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.impeccable/critique/2026-11-18T08-10-31Z__frontend-src-pages-extratocontratopage-tsx.md` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.impeccable/design-full.md` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.impeccable/design.json` | n/a | n/a | Metadado/crítica de design UI do plugin Impeccable |
| `.logs/backend.err.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/backend.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/frontend.err.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/frontend.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/mail.err.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/mail.log` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.logs/pids.json` | n/a | n/a | Log/PID efêmero de execução local em desenvolvimento |
| `.worktree-copy` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `AGENTS.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `ARCHITECTURE.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `CLAUDE.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `CONTRIBUTING.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `DESIGN.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `GEMINI.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `Manifesto/manifesto.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `PRODUCT.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `README.md` | n/a | n/a | Documentação/governança na raiz do repositório |
| `credenciais-google-app-web-vps/client_secret_770138983697-0b34vad88gfrr3pc33vr3sp0ubrdk803.apps.googleusercontent.com.json` | n/a | n/a | Credencial OAuth Google de VPS — dado sensível local |
| `dev.sh` | n/a | n/a | Orquestração Docker/Nginx/Dev local (`deployment.md`) |
| `docker-compose.prod.yml` | n/a | n/a | Orquestração Docker/Nginx/Dev local (`deployment.md`) |
| `docker-compose.yml` | n/a | n/a | Orquestração Docker/Nginx/Dev local (`deployment.md`) |
| `docs/API.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/BUSINESS_RULES_REVIEW.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/MANUAL_GOOGLE_CALENDAR.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/MANUAL_PRATICO_STORAGE_DRIVE.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/MANUAL_TECNICO_ADMIN_STORAGE_DRIVE.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/MVP_DEPLOY_CHECKLIST.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/WORKFLOW.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `docs/manuals-topics-scroll-and-admin-menu-bugfix.md` | n/a | n/a | Documentação técnica/operacional legada do repositório |
| `nginx.prod.conf` | n/a | n/a | Orquestração Docker/Nginx/Dev local (`deployment.md`) |
| `pyproject.toml` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |
| `tools/database/README.md` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `tools/database/reset_db.sh` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `tools/database/seed_base_limpa.py` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `tools/mail-server/dev_mail_server.py` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `tools/scripts/git-hooks/post-checkout` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `tools/scripts/git-hooks/post-merge` | n/a | n/a | Script utilitário de apoio (seed, reset DB, mail server local, git hooks) |
| `uv.lock` | n/a | n/a | Configuração de tooling/workspace na raiz do repositório |

---

## 5. Candidatos `n/a` para Análise Adicional e Alertas de Higiene/Segurança

### 5.1 Candidatos Técnicos / Operacionais (`n/a` com Lógica Executável) 🟢 CONFIRMADO

| Arquivo | Relevância Operacional | Recomendação |
|---|---|---|
| `dev.sh` | Orquestrador CLI de desenvolvimento local (start/stop/status/logs/backup-db/reset-db) | Manter referência em `deployment.md` / `runbook` operacional |
| `backend/entrypoint.sh` | Script de boot em produção/Docker (espera PostgreSQL, `migrate`, `collectstatic`) | Validar cobertura completa na Fase 5 contra `deployment.md` |
| `tools/database/seed_base_limpa.py` & `tools/database/reset_db.sh` | Scripts de reset e carga limpa de base de dados | Avaliar na fase de revisão se há regras de seed divergentes de `core/management/commands/seed_demo_data.py` |
| `tools/mail-server/dev_mail_server.py` | Servidor SMTP de desenvolvimento local (espelhado pelo command `run_mail_server`) | Coberto operacionalmente em `inventory.md`; sem regra de domínio |
| `tools/scripts/git-hooks/post-checkout` & `post-merge` | Hooks Git auxiliares do repositório | Revisão pontual caso haja automação de ambiente |
| `backend/config/wsgi.py` & `backend/config/asgi.py` | Entrypoints de servidor web Python (`config.wsgi:application`) | Cobertos em `deployment.md`; avaliar apenas se houver migração para WebSockets ASGI |

### 5.2 Observações de Segurança e Segredos Locais Detectados 🟢 CONFIRMADO

- **Arquivos sensíveis presentes no workspace local:** `.env`, `backend/.env`, `frontend/.env`, `backend/config/google_credentials.json`, `backend/config/google_oauth_client.json` e `credenciais-google-app-web-vps/client_secret_770138983697-0b34vad88gfrr3pc33vr3sp0ubrdk803.apps.googleusercontent.com.json`.
- **Recomendação (fora do escopo de escrita do Reversa):** Verificar no `.gitignore` se nenhum arquivo `.env` ou credencial JSON está rastreado no Git e garantir rotação de chaves antes de qualquer publicação/deploy externo.
