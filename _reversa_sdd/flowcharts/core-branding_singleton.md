# Fluxograma — Branding Corporativo Singleton (`ConfiguracaoBranding`)

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/core/models.py:66-265`, `serializers.py:7-128`, `views.py:9-54`)

```mermaid
flowchart TD
    A["Requisição em /api/v1/branding/ ou /api/v1/admin/branding/"] --> B{"Endpoint"}
    B -->|"GET /api/v1/branding/ (AllowAny)"| C["ConfiguracaoBranding.get_instancia()"]
    C --> D{"Cache 'shm_configuracao_branding' ativo?"}
    D -->|"Sim"| E["Retorna instância em cache via BrandingPublicoSerializer"]
    D -->|"Não"| F["Busca/cria id=1 no banco e grava cache (TTL 3600s)"]
    F --> E
    B -->|"GET /api/v1/admin/branding/ (IsEmpresaAdmin)"| G["Retorna ConfiguracaoBrandingAdminSerializer completo"]
    B -->|"PUT/PATCH/POST /api/v1/admin/branding/ (IsEmpresaAdmin)"| H["Valida CNPJ (RFB) e imagens (5 MB + Pillow verify)"]
    H --> I{"remover_logotipo ou remover_assinatura?"}
    I -->|"Sim"| J["Exclui arquivo antigo do FieldFile e limpa campo"]
    I -->|"Não"| K["save() força id=1 e invalida cache"]
    J --> K
    K --> L["Grava atualizado_por = request.user e retorna HTTP 200"]
```
