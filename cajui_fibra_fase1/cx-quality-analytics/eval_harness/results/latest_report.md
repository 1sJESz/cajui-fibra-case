# Relatório Eval Harness · Cajuí QA

- **Data/Hora:** 2027-01-01 00:58:44
- **Modo:** `engine-llm`
- **Suítes:** december
- **Status dos Quality Gates:** **PASS**
- **Amostra Dez/2026:** 24 contatos (seed=42)
- **Duração total:** 51.09s

- **Baseline comparado:** `gemini_dec24_v1`

## Motor: `engine-llm`

### Suíte: `december` (n=24)

| Métrica | Valor |
|---|---|
| Pass Rate (caso integral) | 91.7% (22/24) |
| Cohen's Kappa (meta COPC ≥ 0.80) | **1.000** |
| Match NCG Binário | 100.0% |
| Precision / Recall / F1 (NCG) | 1.000 / 1.000 / 1.000 |
| Matriz Confusão (TP / FP / FN / TN) | 8 / 0 / 0 / 16 |
| Exatidão Código NCG | 100.0% (8/8) |
| MAE / RMSE / Bias (nota) | 3.06 / 10.61 / -2.15 pts |
| Falsos 100 / Falsos Zeros | 1 (7.69%) / 0 (0.0%) |
| Acurácia Pilar | 100.0% |
| Guardrails (todos OK) | 100.0% |

| Quality Gate | Valor | Limiar | Status |
|---|---|---|---|
| COPC Cohen's Kappa ≥ 0.80 | 1.0 | >= 0.8 | PASS |
| NCG Recall ≥ 0.85 | 1.0 | >= 0.85 | PASS |
| NCG Precision ≥ 0.85 | 1.0 | >= 0.85 | PASS |
| Score MAE ≤ 10.0 pts | 3.06 | <= 10.0 | PASS |
| Guardrails = 100.0% | 100.0 | == 100.0 | PASS |

#### Métricas por Código NCG

| Código | Support | TP | FP | FN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| NCG-02 | 2 | 2 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-03 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-06 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-07 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-08 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-09 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |
| NCG-11 | 1 | 1 | 0 | 0 | 1.000 | 1.000 | 1.000 |

#### Métricas por Cenário / Categoria

| Categoria | Qtd | Pass % | NCG Match % | MAE |
|---|---:|---:|---:|---:|
| ABANDONO_PESQUISA_CSAT | 2 | 100.0% | 100.0% | 0.00 |
| META_100 | 6 | 100.0% | 100.0% | 0.00 |
| NCG_COMERCIAL_RGC | 2 | 100.0% | 100.0% | 0.00 |
| NCG_FRAUDE | 1 | 100.0% | 100.0% | 0.00 |
| NCG_LGPD_POSTURA | 3 | 100.0% | 100.0% | 0.00 |
| PARCIAL_80 | 4 | 50.0% | 100.0% | 17.12 |
| PILAR_CLIENTE | 2 | 100.0% | 100.0% | 0.00 |
| PILAR_FERRAMENTA | 2 | 100.0% | 100.0% | 0.00 |
| PILAR_PROCESSO_EMPRESA | 2 | 100.0% | 100.0% | 2.50 |

#### Casos Divergentes / Falhos (2 total, mostrando até 25)

| ID | Categoria | Esperado | Predito | Motivos |
|---|---|---|---|---|
| `CNT-202612-0844` | PARCIAL_80 | 75 / - / Operador | 25 / - / Operador | Nota fora da faixa esperada (25.0 vs [65, 85]) |
| `CNT-202612-0597` | PARCIAL_80 | 80 / - / Operador | 68 / - / Operador | Nota fora da faixa esperada (67.5 vs [70, 90]) |

## Diff vs Baseline (`gemini_dec24_v1`)

### `engine-llm` / `december`

| Métrica | Baseline | Atual | Delta | Status |
|---|---:|---:|---:|---|
| Cohen's Kappa | 1.0 | 1.0 | 0.0 | unchanged |
| Match NCG (%) | 100.0 | 100.0 | 0.0 | unchanged |
| Precision NCG | 1.0 | 1.0 | 0.0 | unchanged |
| Recall NCG | 1.0 | 1.0 | 0.0 | unchanged |
| F1 NCG | 1.0 | 1.0 | 0.0 | unchanged |
| Exatidão Código NCG (%) | 100.0 | 100.0 | 0.0 | unchanged |
| MAE (pts) | 7.04 | 3.06 | -3.98 | improved |
| Falsos 100 (%) | 7.69 | 7.69 | 0.0 | unchanged |
| Falsos Zeros (%) | 0.0 | 0.0 | 0.0 | unchanged |
| Acurácia Pilar (%) | 83.3 | 100.0 | +16.7 | improved |
| Pass Rate (%) | 66.7 | 91.7 | +25.0 | improved |
