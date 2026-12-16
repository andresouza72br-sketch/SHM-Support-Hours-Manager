# ADR 003: Magic Links Criptográficos de Uso Único para Aprovações

## Status
Aprovado / Implementado

## Contexto
Diretores e gestores tomadores frequentemente demoram para aprovar orçamentos por esquecerem senhas ou não quererem acessar sistemas web complexos em dispositivos móveis.

## Decisão
Criar Magic Links públicos contendo tokens UUIDv4 com validade de 7 dias para:
1. Aprovação de orçamentos de ciclos (`7 dias`).
2. Concessão de aceite formal de ciclos (`7 dias`; recusa/rejeição exige autenticação no app via `403` no Magic Link).
3. Aceite de cadastro de novos clientes (`7 dias`) e aceite de contratos (`30 dias`).
4. Confirmação ou recusa de e-mails de notificação (`15 dias`).
5. Avaliação de satisfação pós-aceite (até término do contrato ou `90 dias`).

## Alternativas Consideradas
- **Exigir login tradicional com usuário e senha para todas as aprovações (`🟡 INFERIDO`):** Descartado por gerar alto atrito para gestores e diretores externos em dispositivos móveis.
- **Links com payload JWT embutido sem persistência em banco (`🟡 INFERIDO`):** Descartado por dificultar invalidação imediata após uso único (`usado=True`) e auditoria de IP/User-Agent.

## Consequências
- **Positivas:** Redução drástica do lead time de aprovação; aprovação em 1 clique no smartphone.
- **Segurança:** Tokens de uso único, expiração temporal curta e registro forense de IP e User-Agent.