# Fluxograma — Auditoria Forense, Hash Chaining e Script Pericial

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`LogHashChainingPage.tsx:35-587`, `TimelineAuditoriaContrato.tsx:1-637`, `DocumentacaoAuditoriaPage.tsx:16-247`, `verificador_script.ts:8-203`)

```mermaid
flowchart TD
    A["Acesso a Auditoria Forense"] --> B{"Rota"}
    B -->|"/admin/auditoria/hash-chaining"| C{"isGerenteEmpresa?"}
    C -->|"Não"| D["Redirect para /dashboard"]
    C -->|"Sim"| E["Carrega auditoria.painelIntegridade + auditoria.listarSelosDiarios"]
    E --> F["Filtra selos (todas / contratos / clientes / global) + busca texto"]
    E --> G["Ação manual: auditoria.executarAuditoriaDiaria() -> atualiza selos e painel"]
    B -->|"/contratos/:id/extrato"| H["TimelineAuditoriaContrato: trilhaForense + verificarIntegridade"]
    B -->|"/documentacao/auditoria-forense ou /publico/auditoria-forense"| I["TOC sincronizado + botão downloadScriptVerificador()"]
    I --> J["Gera Blob de SCRIPT_PYTHON_VERIFICADOR e baixa verificador_independente.py"]
    J --> K["ALERTA: script usa sequence_number/payload e difere do pipe-format do backend canonical_json.py"]
```
