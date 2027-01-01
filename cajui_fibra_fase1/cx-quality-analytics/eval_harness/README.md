# Eval Harness de IA · Cajuí QA

Harness independente de avaliação automatizada (**pure Python 3.12 stdlib**, zero dependências externas) para medir qualidade, aderência regulatória, regressões de calibração COPC e recuperação RAG do motor de IA do **Projeto Cajuí Fibra & Cajuí Móvel**.

> **Princípio de Independência:** o harness **não altera** `ai_engine.py`, `ai_qa_batch.py` nem `portal_monitoria_app.py`. Ele avalia os motores como caixa-preta e expõe lacunas reais de forma transparente.

---

## Estrutura

```text
eval_harness/
├── golden_cases.json      # 22 casos Golden & Adversarial (NCGs, 5 regras de calibração, amostras reais por_ficha/)
├── rag_cases.json         # 15 consultas curadas contra os 86 docs do índice RAG
├── datasets.py            # Carregamento, amostragem estratificada determinística e normalização de pilares/fichas
├── evaluators.py          # Adapters para ai_engine (offline/LLM), ai_qa_batch (Layer 1/Híbrido) e RAG retrieval
├── metrics.py             # Matriz de confusão, Cohen's Kappa, Falsos 100/0, MAE, Guardrails, Quality Gates e Diff
├── reporters.py           # Terminal UTF-8, JSON, Markdown e Dashboard HTML offline (Verde Cajuí)
├── run_eval.py            # CLI principal
├── baselines/             # Baselines versionáveis (ex.: offline_v1.json)
└── results/               # latest.{json,html}, latest_report.md e histórico em runs/ (gitignored)
```

---

## Como Executar

No Windows (usando Python 3.12):

### 1. Benchmark offline completo (comparando `batch` × `engine-offline` + RAG) e salvar baseline
```powershell
& "C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" `
  cajui_fibra_fase1\cx-quality-analytics\eval_harness\run_eval.py `
  --mode compare-offline --suite all --save-baseline offline_v1
```

### 2. Amostra estratificada de Dezembro/2026 + diff contra baseline
```powershell
& "C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" `
  cajui_fibra_fase1\cx-quality-analytics\eval_harness\run_eval.py `
  --mode batch --suite all --sample 60 --seed 42 --compare-baseline offline_v1
```

### 3. Testar com LLM real (Gemini / Groq / Ollama)
> Em modos LLM, se `--sample` não for informado, o harness usa automaticamente **24 contatos estratificados** e `--delay-ms 250` para proteger cota e tempo de execução.

```powershell
# Apenas suíte Golden (22 casos)
& "C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" `
  cajui_fibra_fase1\cx-quality-analytics\eval_harness\run_eval.py `
  --mode engine-llm --suite golden --provider gemini --delay-ms 300 --open-html

# Híbrido (Layer 1 + LLM) nos 60 contatos com áudio .wav
& "C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" `
  cajui_fibra_fase1\cx-quality-analytics\eval_harness\run_eval.py `
  --mode batch-hybrid --suite all --only-wav --provider gemini
```

### 4. Uso em CI / Proteção contra Regressão
Use `--fail-on-gate` para encerrar com `exit code 1` se qualquer Quality Gate falhar:
```powershell
& "C:\Users\jesic\AppData\Local\Programs\Python\Python312\python.exe" `
  cajui_fibra_fase1\cx-quality-analytics\eval_harness\run_eval.py `
  --mode batch --suite golden --fail-on-gate
```

---

## Métricas & Quality Gates (COPC)

| Gate | Limiar | O que mede |
|---|---|---|
| **Cohen's Kappa** | `>= 0.80` | Concordância NCG ajustada ao acaso (meta COPC) |
| **NCG Recall** | `>= 0.85` | Capacidade de não deixar escapar erros graves (evita Falsos 100 / FN) |
| **NCG Precision** | `>= 0.85` | Capacidade de não zerar injustamente atendimentos conformes (evita Falsos Zeros / FP) |
| **Score MAE** | `<= 10.0 pts` | Erro médio absoluto da nota 0–100 |
| **Guardrails** | `= 100.0%` | Sem códigos internos na fala ao cliente, campos de feedback completos, sem zerar abertura tardia isolada, sem `NCG-02` de voz em canal digital assíncrono |
| **RAG Recall@3** | `>= 0.80` | Fração de consultas em que o artigo KB esperado está no top-3 |
| **RAG MRR** | `>= 0.65` | Qualidade do ranqueamento do artigo KB esperado |

---

## Como Adicionar Novos Casos Golden

Sempre que uma nova regra de calibração for aprovada pela Analista/Coordenação de Qualidade:

1. Adicione um objeto em `golden_cases.json` com `case_id`, `name`, `category`, `channel`, `scorecard_id`, `transcript` (ou `transcript_file`), `expected_ncg`, `expected_is_ncg`, `expected_score`, `expected_score_min`, `expected_score_max`, `expected_pillar`, `tags` e `rationale`.
2. Rode `--mode compare-offline --suite golden --compare-baseline offline_v1` (ou `--mode engine-llm`).
3. Após corrigir o motor ou prompt, gere um novo baseline (`--save-baseline v2`) e compare a evolução.
