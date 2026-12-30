# Trilha Oficial de Monitoria & Ficha Modular · Cajuí Fibra e Cajuí Móvel (v3.1)

> **Projeto:** Portfólio CX, Qualidade, Dados & IA Conversacional — **Jesica Sousa**  
> **Empresa 100% fictícia:** Cajuí Fibra & Cajuí Móvel (FTTH residencial em **22 cidades nos 9 estados do NE** + **Cajuí Móvel**). Nenhuma referência a empresas reais.  
> **Princípio de linguagem e rigor:** linguagem estritamente factual (*"observado / detectado / evidenciado"*), separando fatos de hipóteses, nunca confundindo associação com causalidade e separando falhas distintas (ex.: zeramento por registro vs. zeramento por conteúdo).

---

## 1. Pipeline de Qualidade & Auditoria Cajuí QA

```text
[1. Ingestão] Gravações (Genesys Cloud CX) + Chats (Blip WhatsApp/App) + E-mail/Ouvidoria + IXC Provedor + KB Salesforce (73 artigos) + Zabbix/Olos
       │
       ▼
[2. Triagem & Auditor IA] ("Machine draft, human check")
       │  • Transcrição real (STT) + separação automática (Produtivo / Improdutivo / Idioma EN-ES / Bot Caju / Agente IA)
       │  • Cobertura de 100% do gap não monitorado (>99% do volume humano em Nov/2026)
       │  • Pré-classificação nos 5 Pilares + detecção de alertas NCG, sinais de Fraude e Gaps de KB
       ▼
[3. Portal de Monitoria Cajuí QA] (plataforma QM estilo CYF — porta 8500)
       │  • Monitores (2 Digital + 1 Voz, 5x2), Analistas QA (Jesica Sousa e Yasmin Carolina) e Supervisores
       │  • Anexam áudio (.wav/.mp3/.m4a) ou chat (.txt/.json), auditam com Copiloto RAG (ON/OFF) e preenchem uma das 8 Fichas
       │  • Disparam Alertas / Comitê Disciplinar ou Backlog Scrum/LSS ("Situação Atual x Desejada")
       ▼
[4. Visão do Agente, BI & Fechamento de Ciclo ("Solicitado x Validado")]
          • Operador (240 ativos em funcionarios_cajui.csv) abre a ficha, contesta item a item ou aprova com senha única (CJ-XXXX)
          • Supervisor encerra o feedback formal e acompanha Rechamada 7 dias
          • Power BI calcula impacto por pilar em pontos percentuais (pp = casos ÷ amostra × taxa)
```

---

## 2. Governança de Indicadores, Equipes e Sistemas Oficiais

| Área / Papel | Responsabilidade Oficial na Cajuí (Fonte: `funcionarios_cajui.csv` + `cajui_fibra_empresa.html`) |
|---|---|
| **Qualidade (QA — 5 pessoas)** *(2 Analistas: Jesica Sousa e Yasmin Carolina + 3 Monitores: 2 Digital e 1 Voz · 5x2)* | Acompanha **Nota de Qualidade**, **FCR 24h**, **CSAT Detrator (1–2)**, **Controles de Fraude**, **Calibração (MSA/Kappa)**, **QA de IA (Bot Caju e Agente Pessoal de IA)** e **Melhorias da KB (Scrum/LSS)** |
| **Supervisão de Atendimento (14 supervisores · 240 operadores em 3 turnos · 6x1)** | Acompanha **Rechamada 7 dias**, fila/TMA/TPH, escala no **Genesys Cloud CX** e fechamento de feedbacks |
| **Setores da Cajuí (Alçada & Dependência)** | `Suporte Técnico (L1/L2)` · `Financeiro (L1/L2)` · `Vendas (L1)` · `Retenção (L1)` · `Vendas e Retenção (L2)` · `Ouvidoria e Casos Críticos (L3)` · `NOC / Engenharia de Rede (Zabbix)` · `Campo (130 Equipe Própria / 50 Fibra Rápida Serviços)` · `Operação Cajuí Móvel` |
| **Stack de Sistemas Oficiais** | **Genesys Cloud CX** (telefonia/URA/gravação/escala) · **Salesforce Service Cloud** (tickets/histórico/KB 73 artigos) · **Blip** (WhatsApp/chat/Bot Caju) · **Olos** (discador ativo) · **IXC Provedor** (cadastro/contrato/fatura/OS) · **Zabbix** (rede/NOC) |

---

## 3. Planos Oficiais & Regras Comerciais (`kbCajuiPlanos.js` + `KB-030` / `KB-032` / `KB-041`)

- **Internet Fibra (upload = 50% do download):**
  - **500 Mega** — R\$ 79,90 *(upload 250M · 1 a 2 pessoas)*
  - **700 Mega** — R\$ 89,90 *(upload 350M · 3 a 4 pessoas)*
  - **1 Giga** — R\$ 99,90 *(upload 500M · casa cheia, TVs 4K, jogos)*
  - **1,5 Giga** — R\$ 119,90 *(upload 750M · vários computadores no cabo com porta 2,5 Gb)*
- **Cajuí Móvel (somado à fatura da fibra):** **10 GB (+R\$ 29,90)** · **25 GB (+R\$ 39,90)** · **40 GB (+R\$ 49,90)** · **100 GB (+R\$ 79,90)**.
- **Regras obrigatórias de transparência comercial:**
  1. **Menor plano que atende:** nunca empurrar plano acima do uso real; se o plano atual já atende, informar ao cliente.
  2. **O que NÃO muda no upgrade (Falha Crítica `KB-032` se ocultado):** alcance do Wi-Fi no quarto, quedas/defeitos técnicos, ping em jogos e fidelidade (não recomeça).
  3. **Limites técnicos & equipamento:** cabo em porta comum de 1 Gb limita a **940 Mega** por aparelho; ONT **`Nexon N1`** exige troca com visita técnica para planos **≥ 1 Giga**; próxima fatura vem proporcional aos dias de cada plano.
  4. **Transparência em redução (`KB-041`):** falha crítica se o operador **esconder que existe plano menor mais barato**.

---

## 4. As 8 Fichas Oficiais do Portal Cajuí QA

1. **`SC-VOICE` — Monitoria de Voz (0800 · Genesys Cloud CX):** conformidade RGC Anatel/CDC/LGPD, Jeito Cajuí, consulta em sistemas (Genesys, Salesforce, IXC, Zabbix, Olos), 73 artigos da KB, teste final e convite CSAT (1 a 5).
2. **`SC-CHAT` — Monitoria de Chat (WhatsApp / Site / App · Blip):** comunicação leve sem paredão de texto, uso de foto/comprovante, aviso de espera >5 min, sistemas e CSAT.
3. **`SC-FCR24` — Monitoria FCR 24h (Rechamada QA):** escopo exclusivo da Qualidade (<24h; 7 dias fica com Supervisão), checagem do protocolo anterior, ataque à causa raiz definitiva e dossiê completo.
4. **`SC-CSAT` — Monitoria CSAT Detrator (Notas 1 e 2):** acolhimento emocional, clareza sem termos mecânicos, reversão e separação entre falha operacional (`B+K`) vs. processo/ferramenta/cliente.
5. **`SC-COMMERCIAL` — Comercial, Retenção & Cajuí Móvel:** aceite expresso (`NCG-06`), cancelamento imediato sem barreira (`NCG-09`) e todas as regras transparentes de `kbCajuiPlanos.js` (`KB-030`, `KB-032`, `KB-041`).
6. **`SC-FRAUD` — Auditoria de Fraude & Transações Financeiras:** apuração factual de fraude de fila (falsa muda/trote `NCG-03`, call drop `NCG-01`, excesso de callbacks >3), estorno/crédito indevido (`NCG-07`), confirmação passiva LGPD (`NCG-08`) e integridade de tabulação.
7. **`SC-AI-QA` — QA de IA · Assistente Virtual Caju ("Contenção não é resolução"):** separa contenção aparente de resolução confirmada pelo cliente/sistema, audita abandono silencioso, recontato pós-bot, transbordo com contexto completo e ausência de alucinação (`NCG-IA-01`).
8. **`SC-AI-CLIENT` — Atendimento a Agente Pessoal de IA ("Sem código, sem alteração na conta"):** verifica Tríade de Segurança — **Identidade** (código OTP obrigatório, recusa de chute de dados), **Autorização** (limites claros do que agente terceiro pode pedir), **Registro** auditável e bloqueio de exceção forçada multi-chat sem punir o operador por cumprir o protocolo.

---

## 5. Os 5 Pilares de Causa Raiz (ACR Cascata: Pilar → Motivo → Submotivo)

| # | Pilar Oficial Cajuí | Agrupamento Gerencial | Escopo |
|---|---|---|---|
| 1 | **Comportamento (`Behavior`)** | **Falha Operacional (`B + K`)** | Postura, empatia, call drop, abandono >1 min, fraude de fila, confirmação passiva, omissão de registro/CSAT |
| 2 | **Conhecimento (`Knowledge`)** | **Falha Operacional (`B + K`)** | Erro de diagnóstico, procedimento KB, regra de planos (`kbCajuiPlanos.js`), Cajuí Móvel, RGC Anatel ou CDC |
| 3 | **Processo & Regra de Negócio** | Estrutural / Melhoria Contínua | Processo inexistente (`Gap de KB`), regra desatualizada, política/alçada, exceção de idioma (`EXC-IDIOMA`) |
| 4 | **Ferramenta** | Tecnologia / Rede | Genesys, Salesforce, IXC, Blip/Bot Caju, Olos, Zabbix/NOC, lote ONT Velox VX-200, OLT Mossoró |
| 5 | **Cliente** | Fator Externo (Cliente) | Recusa de teste, aparelho particular (`KB-071`), ausência em visita, decisão comercial, terceiro sem código OTP |

> **Fórmula padrão de impacto (Cajuí Analytics):** `pp do pilar = (casos do pilar ÷ amostra total) × taxa do indicador`, garantindo que a soma dos pilares feche exatamente na taxa do indicador.
