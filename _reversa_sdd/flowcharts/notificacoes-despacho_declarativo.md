# Fluxograma — `NotificacaoConfigService.resolver_destinatarios_evento` (Despacho Declarativo)

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/notificacoes/config_service.py:609-704`)

```mermaid
flowchart TD
    A["resolver_destinatarios_evento(codigo, pedido, ciclo, contrato, cliente, autor)"] --> B["obter_configuracao(codigo) (ou cria via CONFIGURACOES_PADRAO)"]
    B --> C{"cfg encontrada?"}
    C -->|"Não"| D["Retorna (True, True, set(), [])"]
    C -->|"Sim"| E{"ativo_email == False e ativo_in_app == False?"}
    E -->|"Sim"| F["Retorna (False, False, set(), [])"]
    E -->|"Não"| G["Resolve contrato_obj e cliente_obj pelo contexto"]
    G --> H["Coleta usuários ativos por flags: EMPRESA_ADMIN, EMPRESA_TECNICO, CLIENTE_GERENTE, CLIENTE_ANALISTA + ciclo.operador"]
    H --> I{"nao_enviar_autor e autor autenticado?"}
    I -->|"Sim"| J["destinatarios_usuarios.discard(autor)"]
    I -->|"Não"| K["Coleta CCs: gestor_email, contrato.emails_notificacao, cliente.emails_notificacao_padrao e emails_adicionais"]
    J --> K
    K --> L["Deduplica CCs e remove e-mails já presentes em destinatarios_usuarios"]
    L --> M{"nao_enviar_autor e autor.email existe?"}
    M -->|"Sim"| N["Remove autor.email dos CCs filtrados"]
    M -->|"Não"| O["Retorna (enviar_email, enviar_in_app, destinatarios_usuarios, emails_cc_filtrados)"]
    N --> O
```
