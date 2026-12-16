# ADR 019: Autorização OAuth no Google Drive, Rotação de Permissões e Central de Governança Cloud Storage

## Status
Aceito e Implementado (`2026-09-16`) 🟢

## Contexto
Embora o Storage Híbrido Local-First (ADR 015) tenha introduzido espelhamento via Google Service Account, contas Google pessoais/Workspace sem Shared Drive dedicado possuem limitações de cota de armazenamento para Service Accounts puras, além da necessidade operacional de trocar com segurança o `email_google_drive` de clientes e documentar procedimentos de governança para até 5 TB de arquivos.

## Decisão
1. Implementar suporte a autorização OAuth2 de conta Google corporativa no `GoogleDriveStorageService` com template versionado (`backend/config/google_credentials.json.template`) e comando CLI `autorizar_google_drive` (commit `7a3830d`).
2. Criar o comando CLI `gerenciar_storage_drive` e o endpoint `POST /api/v1/clientes/{id}/trocar_email_drive/` (além de sincronização em `perform_update`) para rotação segura e auditada (`ClienteAuditLog` + notificação in-app aos admins) de permissões da pasta no Drive (`backend/apps/clientes/views.py:68-201`).
3. Publicar manuais técnico e prático (`docs/MANUAL_PRATICO_STORAGE_DRIVE.md`, `docs/MANUAL_TECNICO_ADMIN_STORAGE_DRIVE.md`, commit `56c271a`) e central dedicada na SPA (`/documentacao/storage`, `DocumentacaoStoragePage.tsx`, commit `82a32f3`).

## Alternativas Consideradas
- **Operar exclusivamente com Service Account sem OAuth delegado (`🟢 CONFIRMADO`):** Descartado pelas restrições de cota de armazenamento de Service Accounts fora de Shared Drives corporativos.
- **Gerenciar compartilhamentos do Drive manualmente fora do SHM (`🟡 INFERIDO`):** Descartado por perder rastreabilidade forense em `ClienteAuditLog` e risco de permissões órfãs após troca de gestor do cliente.

## Consequências
- **Positivas:** Aproveitamento integral de cota de armazenamento corporativo Google (5 TB), rotação auditada de acesso por cliente e documentação integrada ao painel administrativo.
- **Trade-offs:** Requer guarda segura de tokens OAuth e credenciais JSON fora do controle de versão (`.gitignore`, commit `1ec382a`).
