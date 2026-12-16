# Fluxograma por Função — `ExtratoPdfService.gerar_extrato_pdf` (3-Tier PDF + Raio-X + Drive)

> Arquivo: `backend/apps/contratos/pdf_service.py:619-818` e `services.py:526-721`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["gerar_extrato_pdf(contrato, periodo, origem, usuario, salvar=True)"] --> B["ContratoService.obter_dados_extrato(contrato)"]
    B --> C["Apura ciclos ACEITO, concilia HistoricoSaldo e calcula Raio-X / saldo_projetado"]
    C --> D["Carrega ConfiguracaoBranding.get_instancia() e logos em Base64"]
    D --> E["Passagem 1: render_to_string(extrato_oficial.html) com hash placeholder"]
    E --> F{"compilar_html_para_pdf"}
    F -->|"Sucesso"| G["WeasyPrint write_pdf()"]
    F -->|"Erro / OSError"| H["_compilar_pdf_reportlab() (ReportLab Platypus)"]
    H -->|"Erro"| I["_compilar_pdf_fallback() (pydyf ou PDF-1.4 mínimo)"]
    G --> J["Calcula hash_sha256 preliminar do binário"]
    H --> J
    I --> J
    J --> K["Passagem 2: re-renderiza com hash_sha256 e recompila pdf_bytes"]
    K --> L["Recalcula hash_final = SHA256(pdf_bytes)"]
    L --> M{"salvar == True?"}
    M -->|"Não"| N["Retorna (pdf_bytes, None, nome_arquivo)"]
    M -->|"Sim"| O["Grava em MEDIA_ROOT/clientes/cli/contratos/id/extratos/nome"]
    O --> P["Cria ExtratoOficialGerado + ContratoAuditLog"]
    P --> Q["agendar_sincronizacao_arquivo -> espelhamento Google Drive"]
    Q --> R["Retorna (pdf_bytes, extrato_registro, nome_arquivo)"]
```
