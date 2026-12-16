# ADR 005: Fluxo de Onboarding e Aceite Cadastral de Clientes

## Status
Aprovado / Implementado

## Contexto
O cadastro de novas organizações tomadoras (PJ/PF) requer confirmação de dados fiscais pelo gestor responsável antes da emissão do primeiro contrato.

## Decisão
Criar clientes no estado `pendente_aprovacao` e enviar convite por e-mail com token Magic Link de 7 dias para o gestor validar os dados e formalizar o aceite cadastral.

## Alternativas Consideradas
- **Ativação imediata do cliente no momento do cadastro interno (`🟡 INFERIDO`):** Descartado por não garantir que o e-mail corporativo do gestor responsável seja válido nem comprovar ciência dos dados fiscais cadastrados.
- **Fluxo de aprovação apenas após login com senha criada manualmente (`🟡 INFERIDO`):** Descartado por atrasar o onboarding inicial do tomador antes mesmo do primeiro contrato.

## Consequências
- **Positivas:** Garante validação automática de e-mail (`email_verificado=True`) e prova auditável de aceite cadastral (IP, User-Agent e timestamp).
- **Trade-offs:** Requer reenvio de convite caso o link de 7 dias expire antes da confirmação do cliente.