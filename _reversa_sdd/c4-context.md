# Diagrama C4 — Nível 1: Contexto do Sistema — SHM 2.6

> Gerado pelo **Reversa Architect** em `2026-12-15` (Re-extração Completa — nível `detalhado`)  
> Sistema: **SHM — Support Hours Manager** (`v2.6.0` / `2.6 Branding`)  
> Escala de Confiança: 🟢 CONFIRMADO | 🟡 INFERIDO | 🔴 LACUNA

---

## 1. Visão de Contexto

O **SHM (Support Hours Manager)** é uma plataforma web B2B para governança de contratos de horas de suporte técnico, ordens de serviço (pedidos), ciclos orçados/executados, agendamentos de reuniões, armazenamento híbrido de evidências e trilha de auditoria forense criptográfica (`🟢 CONFIRMADO`).

No nível de contexto, o SHM centraliza a operação entre **4 perfis autenticados** (2 da empresa prestadora e 2 do cliente tomador), **signatários externos sem sessão** via Magic Links descartáveis e **auditores/peritos independentes**, integrando-se a **4 serviços externos** (Google OAuth2, Google Calendar & Meet API v3, Google Drive API v3 e Servidor SMTP / Mailpit).

---

## 2. Diagrama C4 — Contexto (Nível 1) 🟢 CONFIRMADO

```mermaid
flowchart TB
    subgraph Usuarios["Atores e Personas do Ecossistema"]
        EmpAdmin["Empresa — Gerente<br/>(EMPRESA_ADMIN)<br/>Gestão de clientes, contratos, saldo,<br/>auditoria forense, branding e configs"]
        EmpTec["Empresa — Analista<br/>(EMPRESA_TECNICO)<br/>Orçamentos, execução de ciclos,<br/>tarefas, comentários e reuniões"]
        CliGer["Cliente — Gerente<br/>(CLIENTE_GERENTE)<br/>Aprovação de orçamentos, aceite final,<br/>avaliação 1-5★, extratos e equipe"]
        CliAna["Cliente — Analista<br/>(CLIENTE_ANALISTA)<br/>Abertura de pedidos, comentários<br/>e agendamentos do próprio tenant"]
        ExtSign["Signatário Externo<br/>(Sem Sessão / Magic Link)<br/>Aceite cadastral, contrato,<br/>opt-in e-mail e ações de ciclo"]
        Perito["Auditor / Perito Independente<br/>Verificação offline de SHA-256<br/>e Hash Chaining RFC 8785"]
    end

    SHM[["SHM — Support Hours Manager (v2.6.0)<br/>Monólito Modular Django 5 + DRF<br/>& SPA React 19 + TypeScript"]]

    subgraph Externos["Sistemas Externos"]
        GAuth["Google OAuth2 (Identity)<br/>Validação de ID Token<br/>(google-auth / GOOGLE_CLIENT_ID)"]
        GCal["Google Calendar & Meet API v3<br/>Eventos corporativos e salas Meet<br/>(Service Account)"]
        GDrive["Google Drive API v3<br/>Espelhamento híbrido de anexos<br/>e extratos PDF (role: reader)"]
        SMTP["Servidor SMTP / Mailpit (Dev)<br/>Magic Links, extratos mensais,<br/>lembretes e alertas operacionais"]
    end

    EmpAdmin -->|"HTTPS / SPA / JWT"| SHM
    EmpTec -->|"HTTPS / SPA / JWT"| SHM
    CliGer -->|"HTTPS / SPA / JWT (Tenant)"| SHM
    CliAna -->|"HTTPS / SPA / JWT (Tenant)"| SHM
    ExtSign -->|"HTTPS / Magic Links UUID<br/>(7d, 15d, 30d, 90d)"| SHM
    Perito -->|"HTTPS / Download Script Python 3<br/>& Documentação Pericial"| SHM

    SHM -->|"HTTPS / OAuth2 ID Token"| GAuth
    SHM -->|"HTTPS / REST JSON (Service Account)"| GCal
    SHM -->|"HTTPS / REST Multipart + ACL (Service Account / OAuth)"| GDrive
    SHM -->|"SMTP / TLS (Porta 1025 Dev / 587 Prod)"| SMTP
    SMTP -.->|"E-mails transacionais, PDFs e Magic Links"| CliGer
    SMTP -.->|"Convites e Magic Links"| ExtSign
    SMTP -.->|"Alertas operacionais e lembretes"| EmpAdmin
```

---

## 3. Catálogo de Atores e Personas

| Ator / Perfil | Papel no Sistema (`UserRole` / Modo) | Responsabilidades e Fronteiras de Acesso | Evidência | Confiança |
|---|---|---|---|---|
| **Empresa — Gerente** | `EMPRESA_ADMIN` (`is_empresa=True`) | Visão global multi-tenant; CRUD de clientes e contratos; gestão contábil de saldo (transferências, reabastecimento, migração); painel de auditoria forense e execução de selos diários; configuração de branding singleton, Google Calendar e central de notificações. | `accounts/models.py`, `permissions.py` | 🟢 CONFIRMADO |
| **Empresa — Analista** | `EMPRESA_TECNICO` (`is_empresa=True`) | Operação de pedidos (Kanban), criação/orçamento/execução de ciclos, apontamento de tarefas, comentários, conversão de comentário em tarefa, upload de documentos e agendamentos de suporte. | `accounts/models.py`, `ciclos/views.py`, `tarefas/views.py` | 🟢 CONFIRMADO |
| **Cliente — Gerente** | `CLIENTE_GERENTE` (`is_cliente=True`, `can_approve=True`) | Escopo restrito ao próprio `cliente_id`; aprova/rejeita orçamentos, concede/recusa aceite formal de ciclos, registra avaliação `1–5★`, gerencia usuários e e-mails de notificação do próprio contrato/cliente e emite extratos PDF. | `accounts/models.py`, `clientes/views.py`, `contratos/views.py` | 🟢 CONFIRMADO |
| **Cliente — Analista** | `CLIENTE_ANALISTA` (`is_cliente=True`, `can_approve=False`) | Escopo restrito ao próprio `cliente_id`; abre pedidos, anexa evidências/áudio MP3, participa de threads de comentários e agenda reuniões de suporte. Não aprova nem aceita ciclos. | `accounts/models.py`, `pedidos/views.py` | 🟢 CONFIRMADO |
| **Signatário Externo** | Anônimo com Token UUID (`AllowAny`) | Executa ações pontuais sem login via Magic Links single-use: aceite cadastral de cliente (`7d`), aceite de contrato (`30d`), opt-in/recusa de e-mail (`15d`), aprovação/aceite/avaliação de ciclo (`/ciclos/acao/:token`) e login sem senha (`15m`). | `clientes/views.py`, `contratos/views.py`, `ciclos/services.py`, `accounts/views.py` | 🟢 CONFIRMADO |
| **Auditor / Perito Independente** | Anônimo (`/publico/auditoria-forense`) | Consulta documentação pericial e baixa script Python 3 autônomo (`verificador_script.ts`) para auditar offline a integridade SHA-256 e a cadeia RFC 8785 (JCS) exportada pelo SHM. | `frontend/src/App.tsx`, `frontend/src/utils/verificador_script.ts` | 🟢 CONFIRMADO |

---

## 4. Integrações com Sistemas Externos

| Sistema Externo | Direção | Protocolo / Formato | Mecanismo de Autenticação | Comportamento / Resiliência | Confiança |
|---|---|---|---|---|---|
| **Google OAuth2** | Bidirecional (via SPA + Backend) | HTTPS / JSON (`google-auth`) | Client ID (`GOOGLE_CLIENT_ID` / `VITE_GOOGLE_CLIENT_ID`) + validação de ID Token | Valida `email_verified` e exige usuário pré-cadastrado e ativo no SHM (`AuthService.autenticar_google`). | 🟢 CONFIRMADO |
| **Google Calendar & Meet API v3** | Saída (`SHM → Google`) | HTTPS / REST JSON (`googleapis.com/calendar/v3`) | Service Account (`google_credentials.json`) + `ConfiguracaoSchedule.calendar_id` | Cria, atualiza e cancela eventos com sala Google Meet; opera em **fallback simulado** (`mock_evt_<id>`) se sem credenciais. | 🟢 CONFIRMADO |
| **Google Drive API v3** | Saída (`SHM → Google`) | HTTPS / REST Multipart & JSON (`googleapis.com/drive/v3`) | Service Account ou OAuth dedicado (`google_oauth_client.json` via `autorizar_google_drive`) | Espelhamento **Local-First assíncrono** via `transaction.on_commit` + thread em segundo plano; compartilha pasta raiz com cliente (`role: reader`). | 🟢 CONFIRMADO |
| **Servidor SMTP / Mailpit** | Saída (`SHM → SMTP`) | SMTP (`EMAIL_HOST`, `EMAIL_PORT`, TLS/SSL) | Credenciais SMTP (`EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD`) ou sem auth no Mailpit (`1025`) | Envia e-mails HTML/texto transacionais (Magic Links, extratos PDF em anexo, lembretes 24h/30m/15m e alertas); em testes usa `locmem.EmailBackend`. | 🟢 CONFIRMADO |
