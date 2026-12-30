"""
gerar_okr.py
------------
Monta o painel de OKR do projeto a partir dos KPIs que já existem na base
sintética da Cajuí Fibra (empresa fictícia).

Saídas:
    data/okr.json          ciclos, objetivos e resultados-chave (base, atual, meta, série)
    dashboard/okr.html     painel no estilo Espresso Editorial (abre direto no navegador)

Regras de cálculo:
    progresso do KR       = (atual - base) / (meta - base), limitado entre 0% e 100%
                            (vale para indicador que sobe e para indicador que desce)
    progresso do objetivo = média dos progressos dos seus KRs
    status                = verde a partir de 70%, amarelo de 40% a 69%, vermelho abaixo de 40%
    base                  = valor do primeiro mês do ciclo
    atual                 = valor do último mês fechado do ciclo

Como rodar (depois de gerar a base):
    python src/gerar_dados.py --sem-excel
    python src/gerar_okr.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"
SAIDA_JSON = DADOS / "okr.json"
SAIDA_HTML = RAIZ / "dashboard" / "okr.html"
FIM_DADOS = pd.Timestamp("2026-11-30")

CICLOS = {
    "T1 2026": ("2026-01-01", "2026-03-31"),
    "T2 2026": ("2026-04-01", "2026-06-30"),
    "T3 2026": ("2026-07-01", "2026-09-30"),
    "T4 2026": ("2026-10-01", "2026-12-31"),
}


# =============================================================================
# 1. Regras de progresso e status
# =============================================================================
def progresso(base, atual, meta, direcao="desce"):
    """Fração do caminho entre a base e a meta, entre 0 e 1.
    Funciona para meta que sobe (meta > base) e que desce (meta < base).
    Se a meta for igual à base (meta de manter), conta 100% enquanto o
    indicador não piorar."""
    if any(v is None or np.isnan(v) for v in (base, atual, meta)):
        return None
    if meta == base:
        manteve = atual <= meta if direcao == "desce" else atual >= meta
        return 1.0 if manteve else 0.0
    return float(min(max((atual - base) / (meta - base), 0.0), 1.0)) + 0.0


def status(p):
    if p is None:
        return "Sem dado"
    if p >= 0.70:
        return "No caminho"
    if p >= 0.40:
        return "Atenção"
    return "Em risco"


def testar_regras():
    """Casos de teste das regras (rodam sempre que o script roda)."""
    assert progresso(17.5, 16.25, 15.0) == 0.5            # desce, metade do caminho
    assert progresso(60, 90, 90) == 1.0                    # sobe, meta atingida
    assert progresso(60, 99, 90) == 1.0                    # passou da meta: limita em 100%
    assert progresso(17.5, 19.0, 15.0) == 0.0              # piorou: limita em 0%
    assert progresso(50, 50, 50) == 1.0                    # meta de manter, manteve
    assert progresso(50, 55, 50, "desce") == 0.0          # meta de manter, piorou
    assert progresso(50, 55, 50, "sobe") == 1.0           # meta de manter, melhorou
    assert status(0.70) == "No caminho" and status(0.69) == "Atenção"
    assert status(0.40) == "Atenção" and status(0.399) == "Em risco"


testar_regras()

# =============================================================================
# 2. Séries dos KPIs de origem (todas saem das tabelas do projeto)
# =============================================================================
at = pd.read_csv(DADOS / "atendimentos.csv", parse_dates=["data_hora"], low_memory=False)
cal = pd.read_csv(DADOS / "calibracao.csv", parse_dates=["data_sessao"])
os_ = pd.read_csv(DADOS / "ordens_servico.csv", parse_dates=["data_execucao"])

at["mes"] = at["data_hora"].dt.to_period("M")
at["semana"] = at["data_hora"].dt.to_period("W-SUN").dt.start_time
hum = at[at["atendido_por"] == "Operador"]

# Calibração: avaliação "calibrada" = nota do monitor a até 5 pontos do gabarito
gab = cal[cal["avaliador"].str.startswith("Gabarito")][["id_sessao", "id_atendimento", "nota_final"]]
mon = cal[~cal["avaliador"].str.startswith("Gabarito")].merge(
    gab, on=["id_sessao", "id_atendimento"], suffixes=("", "_gab"))
mon["calibrada"] = (mon["nota_final"] - mon["nota_final_gab"]).abs() <= 5
mon["mes"] = mon["data_sessao"].dt.to_period("M")

# Reincidência: só reparos com a janela de 30 dias completa até o fim dos dados
rep = os_[(os_["tipo"] == "Reparo") & (os_["status"] == "Executada")
          & (os_["data_execucao"] <= FIM_DADOS - pd.Timedelta(days=30))].copy()
rep["mes"] = rep["data_execucao"].dt.to_period("M")
rep["semana"] = rep["data_execucao"].dt.to_period("W-SUN").dt.start_time
rep["reinc"] = rep["reincidencia_30d"] == "S"


def taxa(df, col, chave):
    return df.groupby(chave)[col].mean() * 100


SERIES = {
    "rechamada": {
        "mensal": taxa(at.assign(r=at["rechamada_7d"] == "S"), "r", "mes"),
        "semanal": taxa(at.assign(r=at["rechamada_7d"] == "S"), "r", "semana"),
    },
    "calibracao": {
        "mensal": taxa(mon, "calibrada", "mes"),
        "semanal": None,                      # calibração é mensal (uma sessão por mês)
    },
    "reincidencia": {
        "mensal": taxa(rep, "reinc", "mes"),
        "semanal": taxa(rep, "reinc", "semana"),
    },
    "csat": {
        "mensal": at.groupby("mes")["csat"].mean(),
        "semanal": at.groupby("semana")["csat"].mean(),
    },
    "tme": {
        "mensal": hum.groupby("mes")["tme_seg"].mean(),
        "semanal": hum.groupby("semana")["tme_seg"].mean(),
    },
}

# =============================================================================
# 3. Objetivos e resultados-chave (o planejamento de metas é sintético).
#    Meta fixa nunca fica do lado errado da base: se a base já é melhor que a
#    meta da empresa, a meta do ciclo passa a ser manter a base.
# =============================================================================
OBJETIVOS = [
    {"id": "O1", "objetivo": "Reduzir a rechamada da operação", "krs": [
        {"id": "KR1", "serie": "rechamada", "kr": "Reduzir a rechamada em 7 dias",
         "kpi_origem": "Rechamada 7d (atendimentos.rechamada_7d)", "unidade": "%", "casas": 1,
         "direcao": "desce", "meta": lambda base: base - 2.5},
        {"id": "KR2", "serie": "calibracao", "kr": "Elevar as avaliações calibradas (até 5 pontos do gabarito)",
         "kpi_origem": "Calibração (calibracao.nota_final x gabarito)", "unidade": "%", "casas": 1,
         "direcao": "sobe", "meta": lambda base: max(90.0, base)},
        {"id": "KR3", "serie": "reincidencia", "kr": "Reduzir a reincidência técnica em 30 dias",
         "kpi_origem": "Reincidência 30d (ordens_servico.reincidencia_30d)", "unidade": "%", "casas": 1,
         "direcao": "desce", "meta": lambda base: min(10.0, base)},
    ]},
    {"id": "O2", "objetivo": "Melhorar a experiência do cliente no atendimento", "krs": [
        {"id": "KR4", "serie": "csat", "kr": "Elevar o CSAT médio",
         "kpi_origem": "CSAT (atendimentos.csat)", "unidade": "", "casas": 2,
         "direcao": "sobe", "meta": lambda base: max(4.0, base)},
        {"id": "KR5", "serie": "tme", "kr": "Reduzir o tempo de espera na fila humana",
         "kpi_origem": "TME (atendimentos.tme_seg)", "unidade": " s", "casas": 0,
         "direcao": "desce", "meta": lambda base: min(240.0, base)},
    ]},
]


def data_br(ts):
    return pd.Timestamp(ts).strftime("%d/%m/%Y")


ciclos_saida = []
for nome, (ini, fim) in CICLOS.items():
    ini, fim = pd.Timestamp(ini), pd.Timestamp(fim)
    fim_efetivo = min(fim, FIM_DADOS)
    em_andamento = fim > FIM_DADOS
    meses = pd.period_range(ini, fim_efetivo, freq="M")
    objetivos = []
    for obj in OBJETIVOS:
        krs = []
        for k in obj["krs"]:
            mensal = SERIES[k["serie"]]["mensal"].reindex(meses).dropna()
            if mensal.empty:
                continue
            base, atual = float(mensal.iloc[0]), float(mensal.iloc[-1])
            meta = float(k["meta"](base))
            p = progresso(base, atual, meta, k["direcao"])
            sem = SERIES[k["serie"]]["semanal"]
            if sem is not None:
                s = sem[(sem.index >= ini) & (sem.index <= fim_efetivo)].dropna()
                # semana precisa ter começado dentro do ciclo
                pontos = [{"data": data_br(d), "valor": round(float(v), 4)} for d, v in s.items()]
                granularidade = "semanal"
            else:
                pontos = [{"data": data_br(m.start_time), "valor": round(float(v), 4)} for m, v in mensal.items()]
                granularidade = "mensal"
            krs.append({
                "id": k["id"], "resultado_chave": k["kr"], "kpi_origem": k["kpi_origem"],
                "unidade": k["unidade"], "casas": k["casas"], "direcao": k["direcao"],
                "base": round(base, 4), "atual": round(atual, 4), "meta": round(meta, 4),
                "mes_base": data_br(mensal.index[0].start_time),
                "mes_atual": data_br(mensal.index[-1].start_time),
                "progresso": None if p is None else round(p, 4), "status": status(p),
                "granularidade": granularidade, "serie": pontos,
            })
        ps = [k["progresso"] for k in krs if k["progresso"] is not None]
        p_obj = float(np.mean(ps)) if ps else None
        objetivos.append({"id": obj["id"], "objetivo": obj["objetivo"],
                          "progresso": None if p_obj is None else round(p_obj, 4),
                          "status": status(p_obj), "resultados_chave": krs})
    ciclos_saida.append({"ciclo": nome, "inicio": data_br(ini), "fim": data_br(fim),
                         "dados_ate": data_br(fim_efetivo), "em_andamento": em_andamento,
                         "objetivos": objetivos})

okr = {
    "aviso": "Dados sintéticos para demonstração. Empresa fictícia.",
    "regras": {
        "progresso_kr": "(atual - base) / (meta - base), limitado entre 0% e 100%",
        "progresso_objetivo": "média dos resultados-chave",
        "status": "verde a partir de 70%, amarelo de 40% a 69%, vermelho abaixo de 40%",
        "base": "valor do primeiro mês do ciclo", "atual": "valor do último mês fechado do ciclo",
    },
    "gerado_com_dados_ate": data_br(FIM_DADOS),
    "ciclos": ciclos_saida,
}
SAIDA_JSON.write_text(json.dumps(okr, ensure_ascii=False, indent=2), encoding="utf-8")

# =============================================================================
# 4. Painel HTML (dados embutidos, sem servidor e sem bibliotecas externas)
# =============================================================================
modelo = (RAIZ / "dashboard" / "okr_modelo.html").read_text(encoding="utf-8")
logo = (RAIZ / "img" / "logo_cajui_escuro.svg").read_text(encoding="utf-8")
logo = logo.replace('width="330" height="84"', 'width="150" height="38"')
html = modelo.replace("/*__DADOS_OKR__*/null", json.dumps(okr, ensure_ascii=False)).replace("<!--__LOGO__-->", logo)
SAIDA_HTML.write_text(html, encoding="utf-8")

for c in ciclos_saida:
    resumo = " | ".join(f"{o['id']} {o['progresso'] * 100:.0f}% {o['status']}".replace(".", ",")
                        if o["progresso"] is not None else f"{o['id']} sem dado" for o in c["objetivos"])
    print(f"{c['ciclo']}: {resumo}")
print(f"\nSalvo: {SAIDA_JSON.relative_to(RAIZ)} e {SAIDA_HTML.relative_to(RAIZ)}")
