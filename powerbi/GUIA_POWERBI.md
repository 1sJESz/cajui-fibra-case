# Projeto Power BI Desktop · Cajuí Fibra & Cajuí Móvel (`Cajui_CX_Quality_BI.pbip`)

> **Modelo Dimensional Star Schema (8 tabelas + 10 relacionamentos) + 61 Medidas DAX + 7 Páginas Visuais** pronto para abrir diretamente no **Power BI Desktop**.

## Como Abrir em 2 Passos

1. Dê duplo clique em **[Cajui_CX_Quality_BI.pbip](Cajui_CX_Quality_BI.pbip)** (ou abra o Power BI Desktop → *Arquivo → Abrir → Procurar relatórios* e selecione `Cajui_CX_Quality_BI.pbip`).
2. Na faixa superior do Power BI Desktop, clique em **Atualizar (Refresh)** para carregar os CSVs locais da pasta `star_schema_csv/`.
   - *Dica:* Todas as consultas M já usam cultura `"en-US"` na tipagem numérica para evitar qualquer erro de vírgula/ponto em Windows PT-BR. Se um dia mover o projeto de pasta, basta editar o parâmetro **`PastaDados`** em *Transformar Dados → Gerenciar Parâmetros*.
   - *Tema alternativo:* o tema **Verde Cajuí** já vem aplicado; se preferir o modo escuro **Espresso Editorial**, basta clicar em *Exibição → Temas → Procurar temas* e selecionar `cajui_fibra_fase1/cx-quality-analytics/estilo/tema_powerbi_espresso.json`.

---

## Modelo Dimensional (Star Schema)

```mermaid
erDiagram
    dColaboradores ||--o| dOperadores : "matricula (650 -> 240)"
    dOperadores ||--o{ fKPIs_Mensal_12M : "matricula"
    dOperadores ||--o{ fKPIs_Semanal_NovDez : "matricula"
    dOperadores ||--o{ fAtendimentos_Dez2026 : "matricula"
    dOperadores ||--o{ fMonitoria_IA_Dez2026 : "id_funcionario"
    dCalendario ||--o{ fKPIs_Mensal_12M : "ano_mes"
    dSemanas ||--o{ fKPIs_Semanal_NovDez : "semana_codigo"
    dSemanas ||--o{ fAtendimentos_Dez2026 : "semana_pbi"
    dSemanas ||--o{ fMonitoria_IA_Dez2026 : "semana_pbi"
    fAtendimentos_Dez2026 ||..o| fMonitoria_IA_Dez2026 : "id_contato (inativo)"
```

| Tabela | Tipo | Linhas | Chave / Vínculo | Descrição |
|---|---|---:|---|---|
| **`dColaboradores`** | Dimensão | 650 | `matricula` | Matriz completa da Cajuí (CPF Módulo 11, nome, e-mail, supervisor, coordenador, gerente, diretor, tempo de empresa, escala, horários, site) |
| **`dOperadores`** | Dimensão | 240 | `matricula` / `id_funcionario` | Operadores L1/L2/L3 com hora média de log, pausas NR-17 (`10+20+10 = 40 min`), site, regime e **exclusividade total de canal** (0 sobreposição Voz × Chat) |
| **`dCalendario`** | Dimensão | 12 | `ano_mes` | 12 meses de 2026 (`Jan/26` a `Dez/26`) com marcos reais da operação Cajuí |
| **`dSemanas`** | Dimensão | 9 | `semana_codigo` | 4 semanas de Novembro/26 + 5 semanas de Dezembro/26 (até 30/12) |
| **`fKPIs_Mensal_12M`** | Fato | 2556 | `matricula` + `ano_mes` | Histórico mensal de 12 meses de todos os KPIs (respeitando `data_admissao`) |
| **`fKPIs_Semanal_NovDez`** | Fato | 2160 | `matricula` + `semana_codigo` | Histórico semanal reconciliado de Nov/26 e Dez/26 |
| **`fAtendimentos_Dez2026`** | Fato | 1200 | `matricula` + `semana_pbi` | 1.200 contatos correlacionados de Dez/26 (`100` cadeias FCR, telemetria de silêncio, carga Salesforce `600/600` e classificação controlada) |
| **`fMonitoria_IA_Dez2026`** | Fato | 1200 | `agent_employee_id` + `semana_pbi` | Auditoria em lote por IA (semáforo 🔴/🟡/🟢, `NCG-02` abandono CSAT, impacto em `pp`, revisão humana, Kappa MSA e `60` áudios `.wav`) |
| **`_Medidas_DAX`** | Medidas | 61 | — | Catálogo organizado em 6 pastas: Headcount & Escala, KPIs 12M, KPIs Semanais Nov-Dez, Metas & Quartis, Monitoria IA (Auto-QA), Atendimentos Dez/26 & FCR |

> *Nota de modelagem:* O relacionamento `rel_ai_to_atend` (`fMonitoria_IA_Dez2026[contact_id]` → `fAtendimentos_Dez2026[id_contato]`) está configurado como **`isActive: false`** para manter o Star Schema livre de caminhos ambíguos; a medida `Kappa MSA (IA x Gabarito)` usa `LOOKUPVALUE` direto sobre `fAtendimentos_Dez2026[ncg_codigo]`.

---

## Páginas Prontas no Relatório (`report.json`)

1. **`1. Visão Executiva (12 Meses)`:** 6 cards executivos, slicers de Site/Modalidade/Hierarquia, combo Volume × Nota QA (12m), curva CSAT × FCR (12m), ranking por Supervisão e Recontato 24h por Canal Exclusivo.
2. **`2. Matriz Colaboradores (650)`:** Headcount por área, regime de trabalho e tabela matriz completa (CPF, matrícula, e-mail, supervisor, coordenador, gerente, tempo de casa, horários e site).
3. **`3. Operadores, Sites & Pausas`:** Exclusividade de canal (Voz 119 · Digital 84 · L2 30 · L3 7), distribuição por Site no Nordeste e tabela de hora média de log + pausas NR-17 (`10 + 20 + 10 = 40 min`).
4. **`4. Semanal Nov & Dez`:** Evolução semana a semana (4 semanas de Novembro + 5 semanas de Dezembro até 30/12) de Nota QA, CSAT, Recontato 24h, FCR e TMA + tabela detalhada por operador.
5. **`5. Correlação KPIs & Quartis`:** Dispersão `Nota QA × CSAT` por Quartil BPO (`Q1`–`Q4`), dispersão `Recontato 24h × CSAT` e matriz completa de cruzamento KPI × Qualidade × Senioridade.
6. **`6. Monitoria IA (Auto-QA)`:** 6 cards de IA (`1.200` auditorias, Cobertura IA %, Nota Média IA, **Kappa MSA IA × Humano**, Abandonos CSAT `NCG-02`, Horas Salvas/Mês), Semáforo 🔴/🟡/🟢, Pareto de NCGs, Impacto por Pilar em `pp` e tabela detalhada da fila de auditoria com flag `.wav`.
7. **`7. Contatos Dez/26, FCR & SF`:** 6 cards operacionais (`1.200` contatos, carga Salesforce, Classificação SF Correta %, Cadeias FCR únicas, CSAT Médio Dez/26, Áudios `.wav`), aderência de classificação Salesforce, mix de cenários de qualidade, combo Volume × Nota IA por semana e tabela de protocolos/FCR/silêncio.
