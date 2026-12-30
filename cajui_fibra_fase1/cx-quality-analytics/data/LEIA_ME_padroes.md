# Padrões injetados nos dados sintéticos (gabarito interno)

> Documento interno do gerador. **Não** é citado no README: a análise deve
> *descobrir* esses problemas com as metodologias. Números conferidos após rodar
> `python src/gerar_dados.py` (seed 42). Empresa e dados 100% fictícios.

## Operação simulada: Cajuí Fibra, 01/01 a 30/11/2026

| Item | Valor |
|---|---|
| Clientes | 63.000 ativos em 01/01 → 74.429 ativos em 30/11 (85.564 no cadastro, 11.135 cancelados no ano) |
| Cidades | Fortaleza, Aracati, Mossoró (RN), Russas, Limoeiro do Norte, Icapuí, Beberibe, Cascavel |
| Central | 1 site, 3 habilidades (Suporte técnico 7 dias/semana; Financeiro e Comercial/Retenção seg–sáb), escala 6x1 |
| Pessoas | 68 operadores no cadastro (55 ativos), 7 supervisores, 3 monitores + coordenação de Qualidade, 32 técnicos (20 próprios, 12 terceirizados) |
| Atendimentos | 403.281 (URA 13.955 · assistente virtual 64.960 · operador 324.366) |
| Ordens de serviço | 76.016 (47.011 reparos, 22.256 instalações, 6.749 mudanças de endereço) |
| Monitorias | 4.879 (8 por operador/mês: 5 aleatórias + 3 direcionadas) |
| Calibração | 11 sessões × 8 contatos × (3 monitores × 2 rodadas + gabarito) = 616 linhas |
| Indicadores gerais | Rechamada 7d 20,4% (FCR 79,6%) · CSAT 3,78 · absenteísmo 4,9% · aderência 97,7% · retenção 30,5% |

## Problemas para resolver (e a metodologia que cada um pede)

| # | Problema | Como foi injetado | Conferência nos dados |
|---|---|---|---|
| P1 | **Reincidência técnica** (DMAIC / Black Belt) | ONT Velox VX-200 (lote fev–jun) com 3,2× mais "sem conexão"; técnico terceirizado com mais reincidência (conector/emenda) | Reincidência 30d: VX-200 **28,5%** x 10,7–11,4% nos outros modelos; terceirizada **19,2%** x própria 12,5% |
| P2 | **Visita improdutiva** (antes x depois / Controle) | Cliente ausente em 14% das visitas; confirmação de agenda por WhatsApp a partir de 04/08 | Improdutiva **13,9% → 5,5%** |
| P3 | **Fatura não chegou** (PDCA) | Migração do sistema de cobrança em 02/03; correção em 13/04 | Contatos de fatura: ~6,2 mil/mês → **17.342 em março** → 10.129 em abril → ~6 mil/mês |
| P4 | **Lentidão em Mossoró** (Ishikawa + 5 Porquês) | Base cresce sem ampliar a OLT a partir de maio; operador abre OS que não resolve | Contatos de lentidão em Mossoró: ~950/mês → **~4.300/mês** a partir de jul; "sem defeito encontrado" nas OS de Mossoró: ~25% → **~49%** |
| P5 | **Assistente virtual não sabe da massiva** (Pareto + 5W2H, ligado a IA) | URA avisa a queda; o bot do WhatsApp/app não, e transfere para humano | Contenção na massiva: voz **54,4%** x digital **4,2%**; TME na massiva **2.338 s** x 255 s normal; CSAT digital na massiva 2,70 x 3,19 na voz |
| P6 | **Diagnóstico remoto falho** (causa raiz / qualidade) | Item "diagnóstico correto" falha mais em lentidão; diagnóstico errado abre OS desnecessária | 27,6% dos reparos terminam em "sem defeito encontrado" |
| P7 | **Monitor leniente** (MSA: Kappa / Gage R&R por atributos) | Raquel Helena Macedo Ferreira perdoa ~70% das falhas; calibração com 2 rodadas por monitor | Monitorias: 96,2 x 87,4–87,6 (**+8,7**); calibração **+6,8** sobre o gabarito |
| P8 | **Churn** (análise de cancelamento) | Cancelamento mais provável com VX-200, terceirizada e Mossoró após jul | Cancelados no ano: VX-200 **19,1%** x 12,0% N2; Mossoró 15,7% x 12,3% |

## Comportamentos de realismo (não são achados principais)
- Segunda-feira +15% de demanda; financeiro e comercial fecham domingo e a segunda absorve.
- Picos de pagamento/desbloqueio após os vencimentos (dias 5, 10, 15, 20, 25).
- TME sobe com a carga da hora; TME > 5 min, retorno e transferência derrubam o CSAT.
- Curva de aprendizado: operador com menos de 90 dias erra mais e tem TMA 15% maior nos primeiros 60 dias.
- Tabulação "Resolvido no contato" nem sempre é verdade (parte volta em 7 dias).
- Marcos do ano registrados na tabela `marcos_operacao` (base para o antes x depois).
