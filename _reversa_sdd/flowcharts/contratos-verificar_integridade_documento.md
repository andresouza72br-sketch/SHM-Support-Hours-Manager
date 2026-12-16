# Fluxograma por Função — `ContratoDocumentoService.verificar_integridade`

> Arquivo: `backend/apps/contratos/services.py:826-883`  
> Confiança: 🟢 CONFIRMADO

```mermaid
flowchart TD
    A["verificar_integridade(doc: ContratoDocumento)"] --> B{"doc.arquivo existe?"}
    B -->|"Não"| C["Retorna 404 integro=False (arquivo não encontrado)"]
    B -->|"Sim"| D["calcular_hash_sha256(doc.arquivo)"]
    D -->|"Exceção de I/O"| E["Retorna 500 integro=False (erro ao acessar storage)"]
    D -->|"Hash calculado"| F{"doc.hash_sha256 estava vazio?"}
    F -->|"Sim"| G["Preenche doc.hash_sha256 = hash_calculado e salva"]
    F -->|"Não"| H["Mantém hash registrado original"]
    G --> I["integro = (hash_calculado == doc.hash_sha256)"]
    H --> I
    I --> J["Retorna 200 payload com integro, hash_registrado, hash_calculado"]
```
