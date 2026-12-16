# Fluxograma Geral — Módulo `ciclos`

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`backend/apps/ciclos/services.py`, `views.py`, `models.py`)

```mermaid
flowchart TD
    A["CicloService.criar_ciclo -> status = ORCADO"] --> B["apresentar_orcamento (horas > 0) -> AGUARDANDO_APROVACAO + Magic Link 7d"]
    B --> C{"Decisão do Cliente Gerente (App ou Magic Link)"}
    C -->|"rejeitar (apenas App, exige justificativa)"| A
    C -->|"aprovar"| D["status = APROVADO (grava IP/UA/método)"]
    D --> E["iniciar_execucao -> EM_EXECUCAO"]
    E --> F["solicitar_aceite -> AGUARDANDO_ACEITE + Magic Link 7d"]
    F --> G{"Decisão de Aceite"}
    G -->|"recusar (apenas App, exige justificativa)"| E
    G -->|"aceitar"| H["validar_tolerancia_horas (+30%) -> ACEITO"]
    H --> I["SaldoService.consumir (se horas_realizadas > 0)"]
    I --> J["Gera Magic Link AVALIACAO_CICLO + e-mail de avaliação"]
    J --> K["registrar_avaliacao (nota 1-5) -> AvaliacaoCiclo + ContratoAuditLog"]
```
