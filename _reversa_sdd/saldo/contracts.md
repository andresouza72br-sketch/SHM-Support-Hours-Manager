# Módulo `saldo` — Contratos de Interface

> Gerado pelo **Reversa Writer** em 2026-12-16 (`doc_level: detalhado`)  
> Escala de Confiança: 🟢 **CONFIRMADO** | 🟡 **INFERIDO** | 🔴 **LACUNA**

## 1. Convenções Gerais
- **Base URL:** `/api/v1/saldo/` (`backend/config/urls.py:40`, `backend/apps/saldo/urls.py:4-7`) 🟢
- **Autenticação:** `Authorization: Bearer <access_token>` (`JWTAuthentication` ou `SessionAuthentication` em `backend/config/settings.py:185-192`) 🟢
- **Permissões (`backend/apps/saldo/views.py:15-174`):**
  - Leitura (`list`, `retrieve`): `IsAuthenticated` com isolamento multi-tenant em `get_queryset()` (`user.is_empresa` vê tudo; cliente vê apenas `contrato__cliente_id == user.cliente_id`; sem vínculo retorna vazio). 🟢
  - Actions (`transferir`, `reabastecer`, `contratos_elegiveis`, `migrar`, `contratos_devedores`, `compensar_debito`): `IsEmpresaAdmin` (`role == "EMPRESA_ADMIN"` ou `is_superuser` ou `is_staff`, em `backend/apps/core/permissions.py:3-8`). 🟢
- **Paginação padrão:** `PageNumberPagination` com `PAGE_SIZE = 20` em `GET /api/v1/saldo/` (`settings.py:194-195`). As actions `contratos_elegiveis` e `contratos_devedores` retornam array JSON direto sem paginação (`views.py:73, 135`). 🟢
- **Ordenação padrão:** `-criado_em` (`HistoricoSaldo.Meta.ordering = ["-criado_em"]`, `models.py:55`). 🟢
- **Tratamento de erros (`backend/apps/core/exceptions.py:9-26`):** `DjangoValidationError` lançado em `SaldoService` é convertido em HTTP 400 (`{"detail": [...]}` ou `message_dict`); `DRF ValidationError` retorna HTTP 400 padrão. 🟢

---

## 2. Endpoints HTTP

### 2.1 `GET /api/v1/saldo/` e `GET /api/v1/saldo/{id}/`
Lista paginada (ou detalhe por UUID) dos lançamentos do livro-razão (`HistoricoSaldoSerializer`), com filtro opcional `?contrato=<id>`. 🟢

- **Permissão:** `IsAuthenticated` + filtro multi-tenant (`views.py:19-29`) 🟢
- **Query Params (`list`):** `contrato` (opcional, ID inteiro do contrato), `page` (opcional). 🟢
- **Response `200 OK` — Lista Paginada (`GET /api/v1/saldo/?contrato=12`):**
  ```json
  {
    "count": 1,
    "next": null,
    "previous": null,
    "results": [
      {
        "id": "8b7d4c12-3f90-4a8e-b1c2-91f2a3e4d501",
        "tipo_operacao_display": "Consumo de Ciclo",
        "autor_nome": "Maria Silva",
        "contrato_numero": "CT-2026-001",
        "tipo_operacao": "consumo",
        "quantidade": "-8.00",
        "saldo_resultante": "92.00",
        "descricao": "Consumo referente ao aceite do Ciclo #15 (Pedido OS2026080001)",
        "operacao_original_id": null,
        "ip_origem": "198.51.100.77",
        "user_agent": "Mozilla/5.0",
        "metodo_aprovacao": "MAGIC_LINK",
        "criado_em": "2026-12-15T16:40:00-03:00",
        "contrato": 12,
        "autor": 5,
        "pedido": 9,
        "ciclo": 15
      }
    ]
  }
  ```
- **Response `200 OK` — Detalhe (`GET /api/v1/saldo/{uuid}/`):** Objeto único no formato acima (`results[0]`). 🟢
- **Erros:** `401 Unauthorized`, `404 Not Found` (UUID inexistente ou pertencente a outro cliente). 🟢

---

### 2.2 `POST /api/v1/saldo/transferir/`
Transfere horas entre dois contratos do mesmo cliente com lock pessimista ordenado por ID. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:31`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "contrato_origem": 10,
    "contrato_destino": 12,
    "quantidade": "15.00",
    "motivo": "Realocação de horas para novo projeto"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "detail": "Transferência realizada com sucesso.",
    "id": "a4f9c120-2b11-4c9a-9e01-123456789abc"
  }
  ```
- **Erros:** `400 Bad Request` (`quantidade <= 0`, mesmo contrato, clientes distintos, saldo insuficiente), `401`, `403`, `500` (`InvalidOperation` / `DoesNotExist` não tratados). 🟢

---

### 2.3 `POST /api/v1/saldo/reabastecer/`
Adiciona horas manualmente a um contrato com registro em `Reabastecimento`, `HistoricoSaldo` e trilha forense `N1`. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:40`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "contrato": 12,
    "quantidade": "25.00",
    "motivo": "Aditivo emergencial de horas"
  }
  ```
- **Response `200 OK`:**
  ```json
  {
    "detail": "Reabastecimento realizado com sucesso.",
    "id": "c71e2345-8a09-4e11-8f22-abcdef012345"
  }
  ```
- **Erros:** `400 Bad Request` (`quantidade <= 0`), `401`, `403`, `500` (`InvalidOperation` / `DoesNotExist`). 🟢

---

### 2.4 `GET /api/v1/saldo/contratos_elegiveis/`
Lista contratos do cliente com `saldo > 0` e status `expirado`/`concluido` ou `data_termino < hoje`, excluindo `destino_id`. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:48`) 🟢
- **Query Params:** `cliente_id` (obrigatório), `destino_id` (opcional). 🟢
- **Response `200 OK`:**
  ```json
  [
    {
      "id": 7,
      "numero": "CT-2025-001",
      "saldo": "15.50",
      "horas_contratadas": "100.00",
      "horas_consumidas": "84.50",
      "status": "expirado",
      "status_display": "Expirado",
      "data_inicio": "2025-11-10",
      "data_termino": "2026-11-10",
      "data_fim_carencia": "2026-12-10",
      "em_carencia": false
    }
  ]
  ```
- **Erros:** `400 Bad Request` (`{"cliente_id": "Parâmetro obrigatório."}`), `401`, `403`. 🟢

---

### 2.5 `POST /api/v1/saldo/migrar/`
Migra saldo positivo (total ou parcial) de um contrato para outro do mesmo cliente com auditoria dupla e notificações. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:75`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "contrato_origem": 7,
    "contrato_destino": 12,
    "quantidade": "10.00",
    "motivo": "Aproveitamento de horas acordadas"
  }
  ```
  - `quantidade` opcional (`null`, `""`, `0`, `"0"` ou omitido migra todo `c_origem.saldo`); `motivo` opcional. 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Migração e aproveitamento de saldo executados com sucesso!",
    "transferencia_id": "f92a1100-1c22-4d33-a444-556677889900",
    "quantidade": "10.00",
    "saldo_origem": "5.50",
    "saldo_destino": "70.00"
  }
  ```
- **Erros:** `400 Bad Request` (origem/destino ausentes, clientes distintos, mesmo contrato, `saldo <= 0`, `quantidade > saldo`), `401`, `403`, `500` (`InvalidOperation` / `DoesNotExist`). 🟢

---

### 2.6 `GET /api/v1/saldo/contratos_devedores/`
Lista contratos do cliente com `saldo < 0` (independente de status), ordenados por `["saldo", "-criado_em"]`. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:107`) 🟢
- **Query Params:** `cliente_id` (obrigatório). 🟢
- **Response `200 OK`:**
  ```json
  [
    {
      "id": 8,
      "numero": "CT-2025-009",
      "saldo": "-12.00",
      "valor_devedor": "12.00",
      "horas_contratadas": "40.00",
      "horas_consumidas": "52.00",
      "status": "expirado",
      "status_display": "Expirado",
      "data_inicio": "2025-06-01",
      "data_termino": "2026-06-01",
      "descricao_servicos": "Suporte N2"
    }
  ]
  ```
- **Erros:** `400 Bad Request` (`{"cliente_id": "Parâmetro obrigatório."}`), `401`, `403`. 🟢

---

### 2.7 `POST /api/v1/saldo/compensar_debito/`
Abate horas de um novo contrato para quitar (total ou parcialmente) o saldo devedor de contrato anterior do mesmo cliente. 🟢

- **Permissão:** `IsEmpresaAdmin` (`views.py:137`) 🟢
- **Request (`application/json`):**
  ```json
  {
    "contrato_origem": 12,
    "contrato_destino": 8,
    "quantidade": "12.00",
    "motivo": "Compensação contratual na renovação"
  }
  ```
  - `contrato_origem` = novo contrato (saldo positivo); `contrato_destino` = contrato antigo devedor (`saldo < 0`); `quantidade` obrigatório; `motivo` opcional. 🟢
- **Response `200 OK`:**
  ```json
  {
    "detail": "Compensação de débito contratual executada com sucesso!",
    "transferencia_id": "11223344-5566-4777-8888-99aabbccddeeff",
    "quantidade": "12.00",
    "saldo_novo": "48.00",
    "saldo_devedor": "0.00"
  }
  ```
- **Erros:** `400 Bad Request` (campos ausentes, clientes distintos, `c_devedor.saldo >= 0`, `quantidade <= 0`, `quantidade > abs(c_devedor.saldo)`, `c_novo.saldo < quantidade`), `401`, `403`, `500` (`InvalidOperation` / `DoesNotExist`). 🟢

---

## 3. Contratos Internos (Service Layer)

| Função / Método | Assinatura e Contrato | Efeito Colateral |
|-----------------|-----------------------|------------------|
| `_obter_par_contratos_com_lock_ordenado` | `(contrato_origem_id, contrato_destino_id) -> tuple[Contrato, Contrato]` (`services.py:11-29`) | Valida `str(origem) != str(destino)` e adquire lock pessimista ordenado por `str(id)` em query única `select_for_update()` 🟢 |
| `_executar_transferencia_contabil_atomica` | `(contrato_origem, contrato_destino, quantidade, autor, motivo, descricao_envio=None, descricao_recebimento=None, ip_origem=None, user_agent=None) -> TransferenciaSaldo` (`services.py:32-86`) | Cria `TransferenciaSaldo`, atualiza `saldo` de origem e destino (`update_fields`) e grava 2 `HistoricoSaldo` (`TRANSFERENCIA_ENVIO` e `TRANSFERENCIA_RECEBIMENTO`) 🟢 |
| `SaldoService.consumir` | `@transaction.atomic`; `(contrato, horas, pedido=None, ciclo=None, autor=None, ip_origem=None, user_agent=None, metodo_aprovacao="APP") -> HistoricoSaldo \| None` (`services.py:92-163`) | Lock em `Contrato`; debita `saldo`, soma `horas_consumidas`, grava `HistoricoSaldo(CONSUMO)`, evento `N2` `SALDO_CONSUMO_CICLO` e alertas `80_porcento`/`saldo_esgotado` 🟢 |
| `SaldoService.transferir` | `@transaction.atomic`; `(contrato_origem_id, contrato_destino_id, quantidade, autor, motivo) -> TransferenciaSaldo` (`services.py:168-186`) | Valida `quantidade > 0`, mesmo cliente e `saldo >= quantidade`; chama `_executar_transferencia_contabil_atomica` 🟢 |
| `SaldoService.reabastecer` | `@transaction.atomic`; `(contrato_id, quantidade, autor, motivo) -> Reabastecimento` (`services.py:190-232`) | Valida `quantidade > 0`, lock em `Contrato`, cria `Reabastecimento`, credita `saldo`, grava `HistoricoSaldo(REABASTECIMENTO)` e evento `N1` `SALDO_REABASTECIMENTO` 🟢 |
| `SaldoService.migrar_saldo_contratos_vencidos` | `@transaction.atomic`; `(contrato_origem_id, contrato_destino_id, quantidade=None, autor=None, motivo=None, ip_origem=None, user_agent=None) -> dict` (`services.py:236-292`) | Valida mesmo cliente, `saldo > 0`, `qtd <= saldo`; chama `_executar_transferencia_contabil_atomica` e `ContratoService.notificar_e_auditar_migracao_saldo` 🟢 |
| `SaldoService.compensar_debito_contrato_anterior` | `@transaction.atomic`; `(contrato_novo_id, contrato_devedor_id, quantidade, autor, motivo=None, ip_origem="", user_agent="") -> dict` (`services.py:296-357`) | Valida mesmo cliente, `c_devedor.saldo < 0`, `0 < quantidade <= abs(c_devedor.saldo)` e `c_novo.saldo >= quantidade`; chama `_executar_transferencia_contabil_atomica` e `ContratoService.notificar_e_auditar_compensacao_debito` 🟢 |

---

## 4. Contratos de Integração Cruzada
- **`ciclos` (`backend/apps/ciclos/services.py:313-324`):** `CicloService.aceitar_ciclo` invoca `SaldoService.consumir` exclusivamente quando `ciclo.horas_realizadas > 0`, repassando `ip_origem`, `user_agent` e `metodo_aprovacao` (`APP` ou `MAGIC_LINK`). 🟢
- **`contratos` (`contratos/models.py:62-79`, `contratos/services.py:129-167, 196-419, 532-563`, `contratos/serializers.py:213-235`, `enviar_extratos_mensais.py:88-92`):**
  - `ContratoQuerySet.elegiveis_para_migracao` e `ContratoQuerySet.devedores` alimentam `contratos_elegiveis` e `contratos_devedores`. 🟢
  - `ContratoService.criar_contrato` invoca `migrar_saldo_contratos_vencidos` e `compensar_debito_contrato_anterior` quando solicitados na criação de contrato. 🟢
  - `ContratoSerializer.get_creditos_migrados` agrega `TRANSFERENCIA_RECEBIMENTO + REABASTECIMENTO`, enquanto `ContratoService.obter_dados_extrato` agrega `TRANSFERENCIA_RECEBIMENTO` para `creditos_migrados` e `abs(TRANSFERENCIA_ENVIO)` para `debitos_compensados`. 🟢
  - `enviar_extratos_mensais` verifica `HistoricoSaldo.objects.filter(contrato=..., criado_em__date__range=...)` para decidir geração automática do extrato mensal. 🟢
- **`notificacoes` (`services.py:151-161`, `contratos/services.py:279-298, 392-411`):** `NotificacaoService.notificar_alerta_saldo` recebe `tipo_alerta="80_porcento"` ou `"saldo_esgotado"`; `ContratoService` dispara os códigos declarativos `CONTRATO_MIGRACAO_SALDO` e `CONTRATO_COMPENSACAO_DEBITO`. 🟢
- **Frontend (`frontend/src/api/client.ts:414-432`, `NovoContratoModal.tsx:99-105`):** `clientService.saldo` expõe `list`, `contratosElegiveis`, `contratosDevedores`, `migrar`, `compensarDebito`, `transferir` e `reabastecer`. 🟢
