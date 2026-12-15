---
name: SHM — Support Hours Manager
description: Engenharia de Software de Alta Integridade para Gestão de Contratos, Horas Técnicas e Auditoria Forense
colors:
  primary: "#4f46e5"
  primary-hover: "#4338ca"
  primary-light: "#eef2ff"
  forensic-emerald: "#059669"
  forensic-emerald-hover: "#047857"
  forensic-emerald-light: "#ecfdf5"
  warning-amber: "#d97706"
  warning-amber-light: "#fffbeb"
  danger-rose: "#e11d48"
  danger-rose-light: "#fff1f2"
  vault-slate-bg: "#f8fafc"
  vault-slate-surface: "#ffffff"
  vault-slate-border: "#e2e8f0"
  vault-slate-text: "#0f172a"
  vault-slate-muted: "#64748b"
  obsidian-bg: "#0b0f19"
  obsidian-surface: "#0f172a"
  obsidian-border: "#1e293b"
  obsidian-text: "#f8fafc"
  obsidian-muted: "#94a3b8"
typography:
  display:
    fontFamily: "Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    lineHeight: 1.3
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 700
    lineHeight: 1.4
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 500
    lineHeight: 1.5
    letterSpacing: "0em"
  label:
    fontFamily: "JetBrains Mono, monospace"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.025em"
rounded:
  sm: "6px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#ffffff"
    rounded: "{rounded.md}"
    padding: "10px 18px"
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
  button-secondary:
    backgroundColor: "{colors.vault-slate-surface}"
    textColor: "{colors.vault-slate-text}"
    rounded: "{rounded.md}"
    padding: "10px 16px"
  input-text:
    backgroundColor: "{colors.vault-slate-bg}"
    textColor: "{colors.vault-slate-text}"
    rounded: "{rounded.md}"
    padding: "12px 14px"
  badge-forensic:
    backgroundColor: "{colors.forensic-emerald-light}"
    textColor: "{colors.forensic-emerald}"
    rounded: "{rounded.sm}"
    padding: "4px 8px"
---

# Design System: SHM — Support Hours Manager

<!-- impeccable:design-map -->
Name: SHM — Support Hours Manager
Colors: primary: primary #4f46e5; secondary: forensic-emerald #059669; tertiary: warning-amber #d97706; neutral: vault-slate-bg #f8fafc; tertiary: danger-rose #e11d48; neutral: obsidian-bg #0b0f19
Fonts: Plus Jakarta Sans (display, headline, title, body); JetBrains Mono (label)
Type sizes: display 2.25rem, headline 1.5rem, title 1.125rem, body 0.875rem, label 0.75rem
Spacing: xs 4px, sm 8px, md 16px, lg 24px, xl 32px
Radius: sm 6px, md 12px, lg 16px, xl 24px, full 9999px
North Star: "The Forensic Vault" (O Cofre Pericial)
Rules:
- The Forensic Rarity Rule. A cor Esmeralda (`#059669`) é estritamente proibida em elementos puramente decorativos.
- The Dual-Mode Parity Rule. Qualquer componente ou tela criada deve possuir contraste auditado e fidelidade estrita em ambos os modos (Light e Dark).
- The Monospace Proof Rule. Qualquer dado que pertença à cadeia de custódia pericial (hashes, UUIDs de magic links, valores monetários/horas e carimbos de tempo) deve ser obrigatoriamente tipografado em `JetBrains Mono`.
- The Structural Border Rule. Todo card, tabela, barra de busca ou contêiner operacional deve possuir uma borda explícita de `1px` (`border-slate-200` no light / `border-slate-800` no dark).
Elevation:
- Modal Depth: 0 25px 50px -12px rgba(0, 0, 0, 0.25)
- Primary Action Glow: 0 4px 14px 0 rgba(79, 70, 229, 0.25)
- Glass Panel Surface: backdrop-filter: blur(16px)
Don't:
- Don't aplicar sombras escuras ou difusas pesadas fora dos diálogos modais; o sistema baseia-se em camadas tonais e bordas estruturais.
- Don't truncar hashes criptográficos SHA-256 sem oferecer botão imediato de cópia do valor integral para a área de transferência.
- Don't criar elementos puramente decorativos em gradientes chamativos que desviem a atenção dos dados de governança do contrato.
- Don't utilizar classes utilitárias de cores arbitrárias fora da escala Slate / Indigo / Emerald / Amber / Rose definida.
Do:
- Do utilizar tipografia `JetBrains Mono` em qualquer exibição de hashes SHA-256, números de contratos, saldos de franquia e datas ISO-8601.
- Do manter bordas explícitas de 1px (`border-slate-200` / `border-slate-800`) em todos os cards, modais e tabelas operacionais.
- Do verificar paridade e contraste tanto no tema claro quanto no tema escuro em todo novo componente.
- Do reservar o tom Esmeralda (`#059669`) exclusivamente para atestados de integridade, aceites concedidos e validações com êxito.
- Do utilizar raios de curvatura de 12px (`rounded-xl`) para botões e inputs, e 24px (`rounded-3xl`) para diálogos modais.
Components (5): Buttons, Primary Action Button, Secondary Ghost Button, Vault Text Input, Forensic Verified Badge
Full: .impeccable/design-full.md (read a section when you need its detail)
