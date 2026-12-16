# Adendo de Convergência SDD — 003: Correção de Defeitos Técnicos Objetivos (`Pergunta 11` e `DT-05`)

> **Feature:** `003-correcao-defeitos-p11-dt05`  
> **Data:** `2026-12-16`  
> **Cenário:** `legado`

---

## Vigência

Vigente desde 2026-12-16.
Superado pela re-extração de 2026-12-16.

---

## Resumo da entrega

Esta entrega corrigiu os defeitos técnicos objetivos de runtime, integridade de máquina de estados, configuração, auditoria forense e roteamento homologados na **Pergunta 11** de `_reversa_sdd/questions.md`, além de fechar a dívida técnica **`DT-05`** de `_reversa_sdd/architecture.md`. As correções abrangeram os módulos backend (`contratos`, `ciclos`, `notificacoes` e `backend/config/urls.py`), o frontend React (`ConfiguracoesNotificacoesPage.tsx`, `verificador_script.ts` e 8 chamadas diretas `queryFn: clientService.*.list`) e as configurações de proxy reverso Nginx (`frontend/nginx.conf` e `nginx.prod.conf`), sem alterações de schema ou novas dependências. Total de **20 ações concluídas** (`T001`–`T020`, 0 abertas).

---

## Impacto por artefato da extração

| Artefato | Seção | Tipo de impacto | Delta |
|---|---|---|---|
| `_reversa_sdd/domain.md` | `#rn-23-blindagem-de-contratos-encerrados-duplicidade-e-opt-in-de-e-mails` | `regra-alterada` | `POST /api/v1/contratos/{id}/reenviar_convite_email/` passou a importar explicitamente `timedelta` e `ContratoEmailNotificacaoSerializer` no topo de `backend/apps/contratos/views.py`, eliminando `NameError` (HTTP `500`) e restaurando o reenvio operacional (`200 OK`), ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-01-debito-exclusivo-no-aceite-formal` | `regra-alterada` | Todos os 7 métodos de transição de `CicloService` passaram a impor guardas explícitas de `StatusCiclo` de origem (impedindo transições inválidas e duplo aceite/débito), e `CicloMagicLinkService.processar_acao` passou a validar estritamente `acao` ↔ `magic_link.tipo_acao` sem consumir o token em caso de erro, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/state-machines.md` | `#1-ciclo-tecnico-statusciclo--shm_ciclo` | `delta-de-contrato-externo` | As actions de transição de `CicloViewSet` (`apresentar_orcamento`, `aprovar`, `rejeitar`, `iniciar_execucao`, `recusar`) passaram a capturar `ValidationError` e `InvalidOperation`/`ValueError`/`TypeError`, retornando HTTP `400` estruturado em vez de HTTP `500`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-09-supressao-declarativa-de-e-mail-para-o-autor-da-acao` | `regra-alterada` | `NotificacaoConfigService.garantir_configuracoes_padrao()` deixou de sobrescrever `nao_enviar_autor` em registros existentes (mantendo apenas `get_or_create`), preservando customizações administrativas entre reinícios/deploys e restringindo a restauração de fábrica a `POST /resetar-padroes/`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-07-central-declarativa-de-notificacoes-7-categorias-e-35-eventos` | `delta-de-contrato-externo` | `ConfiguracaoNotificacaoViewSet` passou a usar `pagination_class = None` (expondo todos os 35 eventos sem truncamento em 20) e apenas mixins `List`/`Retrieve`/`Update` + `GenericViewSet`, bloqueando `POST` e `DELETE` com HTTP `405`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-14-desacoplamento-da-estacao-pericial-e-governanca-de-notificacoes` | `regra-alterada` | `ConfiguracoesNotificacoesPage.tsx` deixou de violar *Rules of Hooks*, movendo o retorno condicional `<Navigate to="/dashboard" replace />` para depois de todos os hooks React e condicionando `useQuery` com `enabled: isGerenteEmpresa`, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/domain.md` | `#rn-12-trilha-forense-imutavel-com-encadeamento-criptografico-hash-chaining` | `regra-alterada` | `SCRIPT_PYTHON_VERIFICADOR` em `frontend/src/utils/verificador_script.ts` passou a espelhar integralmente `backend/apps/core/canonical_json.py` (RFC 8785, `EMPTY_PAYLOAD_HASH`, delimitador `|` e campos `sequencia`/`particao`/`payload_hash`/`dados_payload`), ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#31-apis-produzidas-pelo-shm-backendconfigurlspy` | `delta-de-contrato-externo` | A rota do Django Admin foi movida de `/admin/` para `/django-admin/` em `backend/config/urls.py`, eliminando a colisão com as rotas SPA `/admin/*` do frontend React, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/deployment.md` | `#4-regras-de-roteamento-nginx-nginxprodconf-vs-frontendnginxconf` | `delta-de-contrato-externo` | `frontend/nginx.conf` e `nginx.prod.conf` trocaram `location /admin/` por `location /django-admin/` (liberando `/admin/*` para o fallback SPA `/index.html`), e `frontend/nginx.conf` passou a aplicar `^~` em `location ^~ /media/` e `location ^~ /static/` para impedir HTTP `404` por regex de extensões, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#5-catalogo-consolidado-de-dividas-tecnicas-riscos-e-lacunas` (`DT-05`) | `regra-alterada` | Dívida técnica `DT-05` passa a ser lida como fechada: todas as 8 chamadas diretas `queryFn: clientService.*.list` em 7 arquivos de `frontend/src/` foram encapsuladas em arrow functions, eliminando o vazamento de `QueryFunctionContext` como query params, ver `legacy-impact.md` da feature. |
| `_reversa_sdd/architecture.md` | `#5-catalogo-consolidado-de-dividas-tecnicas-riscos-e-lacunas` | `componente-novo` | Criadas as suítes `backend/tests/test_defeitos_p11_contratos_notificacoes.py`, `backend/tests/test_defeitos_p11_ciclos.py` e `backend/tests/test_verificador_forense_paridade.py` cobrindo `RF-01`, `RF-02`, `RF-03` e paridade end-to-end do verificador forense (`RF-05`), além do alinhamento dos testes existentes em `backend/tests/` e `frontend/src/__tests__/verificador_script.test.ts`, ver `legacy-impact.md` da feature. |

---

## Regras sob vigilância

Watch items criados para a próxima re-extração em `_reversa_forward/003-correcao-defeitos-p11-dt05/regression-watch.md`:
- `W001`
- `W002`
- `W003`
- `W004`
- `W005`
- `W006`
- `W007`

---

## Fontes

- `_reversa_forward/003-correcao-defeitos-p11-dt05/requirements.md`
- `_reversa_forward/003-correcao-defeitos-p11-dt05/actions.md`
- `_reversa_forward/003-correcao-defeitos-p11-dt05/legacy-impact.md`
- `_reversa_forward/003-correcao-defeitos-p11-dt05/regression-watch.md`
- `_reversa_forward/003-correcao-defeitos-p11-dt05/progress.jsonl`
