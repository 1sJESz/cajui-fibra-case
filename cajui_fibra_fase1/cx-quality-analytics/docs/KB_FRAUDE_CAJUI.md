# Base de Conhecimento Oficial · Auditoria de Fraude, Vantagem Indevida & Transações Financeiras (Cajuí Fibra & Cajuí Móvel)

> **Escopo:** Diretrizes corporativas de prevenção, detecção e apuração factual de fraudes operacionais, concessão de vantagem indevida e irregularidades financeiras no atendimento (Genesys Cloud CX, Salesforce Service Cloud, Blip, Olos, IXC Provedor e Zabbix/NOC).
> **Base Regulatória & Benchmark:** Segregação de Funções (SoD), Auditoria de Crédito & Desbloqueio Telecom, PCI DSS v4.0, LGPD (Lei 13.709/2018), RGC Anatel, CDC e KBs oficiais Cajuí (`KB-022`, `KB-023`, `KB-024`, `KB-028`, `KB-032`, `KB-041`, `KB-051`, `KB-054`).
> **Linguagem Obrigatória de QA:** Sempre factual, objetiva e baseada em evidências auditáveis (*"observado"*, *"evidenciado"*, *"divergente dos registros em sistema"*).

---

## [KB-FRD-01] Concessão de Vantagem Indevida ao Cliente & Religue de Confiança Fora da Regra
- **Código NCG:** `NCG-07` (Fraude / Concessão de Vantagem Indevida / Integridade Financeira).
- **Regra Oficial de Desbloqueio em Confiança (`KB-022` / `KB-023`):**
  - O **Desbloqueio / Religue de Confiança** é permitido **NO MÁXIMO para 1 (uma) fatura atrasada em até 30 dias**, válido por **3 dias corridos**, e liberado **apenas 1 vez por fatura (uma vez ao mês)**.
  - Contratos com **mais de 1 fatura em aberto ou atraso superior a 30 dias** (ex.: 2, 3 ou **6 meses de atraso**) **NÃO têm direito a religue de confiança** — devem obrigatoriamente seguir para **Renegociação / Acordo (`KB-023`)** ou pagamento à vista (`KB-086`).
- **O que caracteriza fraude / vantagem indevida:**
  1. **Religue de Confiança Fora da Regra:** liberar internet ou Cajuí Móvel em confiança para cliente inadimplente acima de 1 fatura ou >30 dias (ex.: 6 meses atrasado) sem pagamento compensado e sem renegociação (`KB-023`), ou repetir desbloqueio na mesma fatura.
  2. **Concessão de Benefício Sem Direito em KB:** conceder isenção de multa/fidelidade, velocidade/plano superior gratuito, chip Cajuí Móvel bonificado, desconto fora da tabela oficial (`kbCajuiPlanos`) ou qualquer vantagem que o cliente não tem direito pela política.
  3. **Bypass Manual de Suspensão:** contornar bloqueio financeiro no IXC Provedor usando justificativa falsa (ex.: registrar como "bloqueio indevido sem aviso" quando o aviso saiu no prazo de 15 dias).
- **Indicadores de Risco (Red Flags):** *Reconnection-to-Payment Lag* (religue sem pagamento em 72h), religues repetidos na mesma conta ou liberados fora do turno habitual.

---

## [KB-FRD-02] Ajustes Financeiros, Créditos Fantasma & Estornos Indevidos
- **Código NCG:** `NCG-07` (Ajuste / Crédito / Estorno Indevido).
- **O que caracteriza fraude / irregularidade financeira:**
  1. **Créditos Fantasma (Ghost Credits):** lançar desconto, abatimento ou estorno no IXC Provedor sem comprovação de falha técnica, erro de cobrança ou indisponibilidade real.
  2. **Falsificação de Motivo (Reason-Code Manipulation):** justificar crédito como *"queda massiva"* ou *"falha de rede"* quando o Zabbix/NOC não registra evento na OLT/CTO do cliente.
  3. **Quebra de Segregação de Funções (SoD) e Alçada:** fracionar descontos em vários lançamentos menores para contornar o teto de alçada N1 sem aprovação L2/Financeiro.
  4. **Autoajuste / Colusão (Friends & Family):** aplicar créditos, religues ou isenções em contas próprias, de familiares, amigos ou mesmo endereço/CPF relacionado.
  5. **Loop de Crédito Recorrente:** conceder ajustes repetidos na mesma conta em 30 dias sem tratar a causa técnica.
- **KPIs de Monitoramento Contínuo:** *Adjustment-to-Revenue Ratio* (<1%–2%) e *Outlier Concentration* (<5% dos agentes concentrando >70% dos créditos).

---

## [KB-FRD-03] Fraude de Fila, Abandono & Manipulação de Indicadores (CSAT / TMA)
- **Código NCG:** `NCG-03` (Fraude de Fila / Manipulação de Indicadores), `NCG-01` (Call Drop), `NCG-02` (Abandono >60s).
- **O que caracteriza fraude / desvio crítico:**
  1. **Indução ou Coação de Nota CSAT (`NCG-03`):** pedir, barganhar ou condicionar atendimento/vantagem à nota máxima (*"tem que dar nota 5"*, *"só libero se você der 5 na pesquisa"*). O convite deve ser neutro (*"de 1 a 5"*).
  2. **Falsa Ligação Muda ou Falso Trote (`NCG-03`):** encerrar chamada produtiva com cliente falando como se fosse muda/trote para reduzir TMA ou evitar atendimento.
  3. **Call Drop Proposital (`NCG-01`) e Abandono na Linha (`NCG-02`):** derrubar chamada ou deixar o cliente em silêncio/mudo por mais de 60 segundos sem retorno.
  4. **Aux Abuse & Palitagem Falsa:** abuso de pausas no Genesys Cloud CX ou tabulação no Salesforce divergente do ocorrido na gravação.

---

## [KB-FRD-04] Cramming, Venda Sem Aceite Expresso & Churn Artificial
- **Código NCG:** `NCG-06` (Cramming / Inclusão Sem Aceite) + `NCG-09` (Barreira ao Cancelamento / RGC Anatel).
- **O que caracteriza fraude comercial:**
  1. Ativar plano Fibra, upgrade ou Chip Cajuí Móvel sem aceite expresso do titular (`KB-024`, `KB-054`).
  2. Ocultar o que não melhora no upgrade (Wi-Fi/ping/cabo 940M — `KB-032`) ou esconder plano mais barato (`KB-041`).
  3. **Churn Artificial:** cancelar contrato e reativar novo no mesmo endereço/CPF apenas para gerar comissão.

---

## [KB-FRD-05] Quebra de Titularidade, Terceiro Sem CPF & Vazamento LGPD / PCI
- **Código NCG:** `NCG-08` (Violação LGPD / Segurança da Informação).
- **O que caracteriza desvio crítico de segurança:**
  1. Liberar religue, crédito, cancelamento ou alteração cadastral para **terceiro não titular** ou **sem confirmação ativa de nome completo e CPF**.
  2. **Confirmação Passiva:** ler em voz alta dados cadastrais/fatura pedindo apenas *"está correto?"*.
  3. **Acesso Ocioso em Tela / Cópia de Dados (PCI DSS v4.0):** consultar clientes sem contato ativo ou anotar CPF/dados bancários fora do CRM.
  4. **Agente Pessoal de IA sem Código OTP:** alterar conta sem conferência de código enviado ao canal oficial do titular.

---

## [KB-FRD-06] Conduta Crítica, Desrespeito Grave & Rito Factual de Apuração
- **Código NCG:** `NCG-11` (Ironia / Sarcasmo), `NCG-12` (Palavrão / Xingamento / Agressividade Verbal).
- **Preservação & Sigilo (`KB-054`):** guardar gravação, tela, protocolo e logs IXC/Salesforce sem alertar o suspeito durante apuração; monitorias de fraude ou tela podem permanecer sigilosas (ocultas para o agente) até conclusão pelo Comitê de Qualidade/Compliance.
