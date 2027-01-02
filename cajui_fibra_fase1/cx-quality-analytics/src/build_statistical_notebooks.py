"""
Builds, executes, and exports HTML pages for the Cajuí Fibra & Cajuí Móvel statistical notebooks:
  - 01_Panorama_CX_Pareto_PDCA.ipynb        -> dashboard/notebooks/01_Panorama_CX_Pareto_PDCA.html
  - 02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb -> dashboard/notebooks/02_DMAIC_BlackBelt_Reincidencia_Tecnica.html
  - 03_MSA_Kappa_Eval_Harness_IA.ipynb      -> dashboard/notebooks/03_MSA_Kappa_Eval_Harness_IA.html (export only, preserves executed outputs)

Uses only Python 3.12 stdlib + numpy + pandas (no scipy/matplotlib/nbconvert required).
All code identifiers in English; narrative copy, charts, and tables in Brazilian Portuguese (Verde Cajuí palette).
"""

from __future__ import annotations

import html
import io
import json
import re
import traceback
import uuid
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = BASE_DIR.parent.parent
NOTEBOOKS_DIR = BASE_DIR / "notebooks"
HTML_OUT_DIR = BASE_DIR / "dashboard" / "notebooks"

GITHUB_REPO_URL = "https://github.com/1sJESz/cajui-fibra-case"


# ==================== NOTEBOOK BUILDER & EXECUTOR ====================
def md_cell(text: str) -> dict[str, Any]:
    return {
        "cell_type": "markdown",
        "id": uuid.uuid4().hex[:12],
        "metadata": {},
        "source": _to_lines(text),
    }


def code_cell(code: str) -> dict[str, Any]:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": uuid.uuid4().hex[:12],
        "metadata": {},
        "outputs": [],
        "source": _to_lines(code),
    }


def _to_lines(text: str) -> list[str]:
    stripped = text.strip("\n") + "\n"
    return stripped.splitlines(keepends=True)


def execute_notebook(cells: list[dict[str, Any]], label: str) -> dict[str, Any]:
    """Executes every code cell sequentially, capturing stdout and inline SVG HTML via show_svg()."""
    env: dict[str, Any] = {"__name__": "__main__"}
    exec_count = 0

    for idx, cell in enumerate(cells):
        if cell["cell_type"] != "code":
            continue
        exec_count += 1
        cell["execution_count"] = exec_count
        outputs: list[dict[str, Any]] = []

        def show_svg(svg_markup: str, caption: str = "") -> None:
            block = svg_markup.strip()
            if caption:
                block = (
                    '<figure style="margin:12px 0;padding:12px;background:#FFFFFF;'
                    'border:1px solid #D5E2DF;border-radius:14px;">'
                    f"{block}"
                    f'<figcaption style="font-size:12px;color:#4B635E;margin-top:8px;text-align:center;">{html.escape(caption)}</figcaption>'
                    "</figure>"
                )
            outputs.append({
                "output_type": "display_data",
                "metadata": {},
                "data": {"text/html": _to_lines(block)},
            })

        env["show_svg"] = show_svg
        src = "".join(cell["source"])
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                # Static offline notebook builder (trusted repository cell sources)
                exec(compile(src, f"{label}:cell_{exec_count}", "exec"), env)  # nosec B102
        except Exception as exc:
            tb = traceback.format_exc()
            raise RuntimeError(f"Execution failed in {label} cell #{exec_count} (index {idx}):\n{tb}") from exc

        text_out = buf.getvalue()
        if text_out:
            outputs.insert(0, {
                "output_type": "stream",
                "name": "stdout",
                "text": text_out.splitlines(keepends=True),
            })
        cell["outputs"] = outputs

    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3.12",
                "language": "python",
                "name": "python3",
            },
            "language_info": {
                "name": "python",
                "version": "3.12",
            },
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


# ==================== SHARED STATS & SVG HELPERS (EMBEDDED IN NOTEBOOKS) ====================
COMMON_HELPERS_CODE = r'''
import html as _html
import math
from pathlib import Path
import numpy as np
import pandas as pd

pd.set_option("display.max_columns", 20)
pd.set_option("display.width", 150)

cwd = Path.cwd().resolve()
if (cwd / "data" / "marcos_operacao.csv").exists():
    BASE_DIR = cwd
elif (cwd.parent / "data" / "marcos_operacao.csv").exists():
    BASE_DIR = cwd.parent
else:
    BASE_DIR = cwd / "cajui_fibra_fase1" / "cx-quality-analytics"

WORKSPACE_ROOT = BASE_DIR.parent.parent
DATA_DIR = BASE_DIR / "data"
PBI_DIR = WORKSPACE_ROOT / "powerbi" / "star_schema_csv"

# Verde Cajuí Palette
C_DARK = "#11302A"
C_PRIMARY = "#1F7A6E"
C_ACCENT = "#32A89C"
C_WARM = "#E8924C"
C_RED = "#C83A3A"
C_SLATE = "#5F7873"
C_GRID = "#E3ECE9"
C_BG = "#FFFFFF"


def two_prop_ztest(x1: int, n1: int, x2: int, n2: int):
    """Exact two-sided two-proportion Z-test + Pearson chi-square (df=1)."""
    p1 = x1 / n1 if n1 else 0.0
    p2 = x2 / n2 if n2 else 0.0
    p_pool = (x1 + x2) / (n1 + n2) if (n1 + n2) else 0.0
    se = math.sqrt(max(p_pool * (1.0 - p_pool) * ((1.0 / max(n1, 1)) + (1.0 / max(n2, 1))), 1e-18))
    z = (p1 - p2) / se
    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    return p1, p2, z, z * z, p_val


def norm_inv_cdf(p: float) -> float:
    """Acklam's rational approximation for standard normal inverse CDF (error < 1.15e-9)."""
    p = min(max(p, 1e-12), 1.0 - 1e-12)
    a = [-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02, 1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00]
    b = [-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02, 6.680131188771972e01, -1.328068155288572e01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00, -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00]
    pl, ph = 0.02425, 1.0 - 0.02425
    if p < pl:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)
    if p <= ph:
        q = p - 0.5
        r = q * q
        return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1.0)
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1.0)


def fmt_pval(p: float) -> str:
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def fmt_brl(val: float) -> str:
    s = f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def svg_wrap(w: int, h: int, title: str, subtitle: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'style="width:100%;height:auto;max-width:{w}px;display:block;margin:0 auto;font-family:Montserrat,Segoe UI,Arial,sans-serif;">'
        f'<rect width="{w}" height="{h}" rx="12" fill="{C_BG}"/>'
        f'<text x="26" y="30" font-size="15" font-weight="800" fill="{C_DARK}">{_html.escape(title)}</text>'
        f'<text x="26" y="49" font-size="11.5" fill="{C_SLATE}">{_html.escape(subtitle)}</text>'
        f"{body}</svg>"
    )


if "show_svg" not in globals():
    def show_svg(svg_markup: str, caption: str = "") -> None:
        print(f"[SVG Chart: {caption or 'gráfico inline'}]")
'''


# ==================== NOTEBOOK 01: PANORAMA CX, PARETO & PDCA ====================
def build_notebook_01_cells() -> list[dict[str, Any]]:
    return [
        md_cell(r"""# Notebook 01 · Panorama de CX, Pareto de Rechamada, PDCA (P3) & Bot Caju (P5)

> **Projeto Cajuí Fibra & Cajuí Móvel** — *CX & Quality Analytics · QA de IA*  
> **Problemas Conectados:** **P3** (Pico de faturas pós-migração — **PDCA**) · **P5** (Assistente virtual Caju em queda massiva — **Pareto + 5W2H**)  
> **Autora:** Jesica Sousa | **Dados:** 100% sintéticos (LGPD)

## Objetivo Analítico

Diagnosticar os principais ofensores de contato e rechamada na operação de **Jan–Nov/2026** (`403.281` atendimentos simulados) e conectar os achados à trajetória desafiadora de **Out → Nov → Dez/2026** (`240` operadores do modelo Power BI Star Schema), aplicando:

1. **Princípio de Pareto (80/20)** sobre motivos de contato e impacto em rechamada 7d (`pp`).
2. **Ciclo PDCA + Teste Z de duas proporções** para medir a eficácia da correção de envio de faturas por WhatsApp (`13/04/2026`).
3. **Comparação Controlada (Massiva × Normal)** entre **URA (Voz)** e **Assistente Virtual Caju (Digital)** + plano **5W2H** conectado à ficha `SC-AI-QA`.
4. **Matriz de Correlação de Pearson**, penalidade de CSAT por espera/transferência e decomposição de causas raiz (`B+K = Falha Operacional`)."""),

        code_cell(COMMON_HELPERS_CODE + r'''
at_path = DATA_DIR / "atendimentos.csv"
marcos = pd.read_csv(DATA_DIR / "marcos_operacao.csv")
pilares_pp = pd.read_csv(DATA_DIR / "impacto_pilares_pp.csv")
backlog = pd.read_csv(DATA_DIR / "backlog_scrum_lss.csv")
f_mensal = pd.read_csv(PBI_DIR / "fKPIs_Mensal_12M.csv")
f_dez = pd.read_csv(PBI_DIR / "fAtendimentos_Dez2026.csv")

HAS_FULL_AT = at_path.exists()
if HAS_FULL_AT:
    at = pd.read_csv(
        at_path,
        usecols=[
            "data_hora", "cidade", "canal", "atendido_por", "motivo", "submotivo",
            "em_massiva", "tme_seg", "tma_seg", "transferido", "retencao",
            "rechamada_7d", "csat",
        ],
    )
    at["dt"] = pd.to_datetime(at["data_hora"])
    at["ano_mes"] = at["dt"].dt.strftime("%Y-%m")
    at["mes_num"] = at["dt"].dt.month
    at["recham_num"] = (at["rechamada_7d"] == "S").astype(int)
    at["transf_num"] = (at["transferido"] == "S").astype(int)
    at["csat_num"] = pd.to_numeric(at["csat"], errors="coerce")
    print(f"Base completa carregada: atendimentos.csv = {len(at):,} linhas (Jan–Nov/2026)")
else:
    at = pd.DataFrame()
    print("atendimentos.csv local não encontrado (gitignored). Usando Power BI Star Schema.")

print(f"fKPIs_Mensal_12M.csv: {len(f_mensal):,} linhas | fAtendimentos_Dez2026.csv: {len(f_dez):,} linhas")
print(f"Marcos da operação: {len(marcos)} eventos registrados")
print(marcos.to_string(index=False))
'''),

        md_cell("""## 2. Panorama Geral CX (Jan–Nov/2026) & Trajetória de Desafio (Out → Nov → Dez/26)

Visão consolidada do volume mensal por camada de atendimento (**URA**, **Assistente virtual Caju** e **Operador humano**), além dos KPIs consolidados dos **240 operadores** no modelo Power BI Star Schema (`fKPIs_Mensal_12M.csv`)."""),

        code_cell(r'''
if HAS_FULL_AT:
    tot = len(at)
    by_att = at["atendido_por"].value_counts()
    print("=== VOLUME TOTAL JAN–NOV/2026 POR CAMADA DE ATENDIMENTO ===")
    for k, v in by_att.items():
        print(f"  {k:22s}: {v:>9,} ({100*v/tot:5.1f}%)")
    print(f"  {'TOTAL':22s}: {tot:>9,} (100.0%)")

    hum = at[at["atendido_por"] == "Operador"]
    ret_df = hum[hum["retencao"].notna()]
    ret_rate = 100.0 * (ret_df["retencao"] == "Retido").mean() if len(ret_df) else 0.0
    print("\n=== INDICADORES GERAIS (OPERAÇÃO ATENDIDA) ===")
    print(f"  Rechamada 7d (geral)  : {100*at['recham_num'].mean():.1f}%  |  FCR 7d: {100*(1-at['recham_num'].mean()):.1f}%")
    print(f"  CSAT médio (1 a 5)    : {at['csat_num'].mean():.2f}")
    print(f"  TME médio (operador)  : {hum['tme_seg'].mean():.0f} s  |  TMA médio: {hum['tma_seg'].mean():.0f} s")
    print(f"  Taxa de transferência : {100*hum['transf_num'].mean():.1f}%  |  Retenção: {ret_rate:.1f}%")

    monthly = (
        at.groupby("ano_mes", as_index=False)
        .agg(
            volume=("ano_mes", "count"),
            ura=("atendido_por", lambda s: int((s == "URA").sum())),
            bot=("atendido_por", lambda s: int((s == "Assistente virtual").sum())),
            operador=("atendido_por", lambda s: int((s == "Operador").sum())),
            rechamada_7d_pct=("recham_num", lambda s: round(100.0 * s.mean(), 1)),
            csat_medio=("csat_num", lambda s: round(s.mean(), 2)),
            tme_seg=("tme_seg", lambda s: round(s.mean(), 0)),
        )
    )
    print("\n=== SÉRIE MENSAL JAN–NOV/2026 (atendimentos.csv) ===")
    print(monthly.to_string(index=False))

    # Inline SVG: stacked monthly volume + CSAT trend
    W, H = 900, 320
    ml, mr, mt, mb = 64, 56, 70, 52
    pw, ph = W - ml - mr, H - mt - mb
    n = len(monthly)
    step = pw / n
    bw = step * 0.62
    max_v = max(monthly["volume"].max() * 1.12, 1)
    cs_min, cs_max = 2.8, 4.4
    parts = [
        f'<rect x="{ml}" y="{mt+ph}" width="{pw}" height="1" fill="{C_DARK}"/>',
        f'<text x="{ml}" y="66" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_PRIMARY}">■</tspan> Operador   <tspan fill="{C_ACCENT}">■</tspan> Assistente Caju   <tspan fill="{C_DARK}">■</tspan> URA   <tspan fill="{C_WARM}">●—</tspan> CSAT (eixo dir.)</text>',
    ]
    for g in range(5):
        gy = mt + ph - (g / 4.0) * ph
        gv = max_v * g / 4.0
        parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
        parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{gv/1000:.0f}k</text>')
    line_pts = []
    for i, r in monthly.iterrows():
        cx = ml + i * step + step / 2
        x0 = cx - bw / 2
        y_top = mt + ph
        for col, color in (("operador", C_PRIMARY), ("bot", C_ACCENT), ("ura", C_DARK)):
            bh = (r[col] / max_v) * ph
            y_top -= bh
            parts.append(f'<rect x="{x0:.1f}" y="{y_top:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{color}" rx="1.5"/>')
        lbl = r["ano_mes"][5:] + "/26"
        parts.append(f'<text x="{cx:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="10" fill="{C_DARK}">{lbl}</text>')
        cy = mt + ph - ((r["csat_medio"] - cs_min) / (cs_max - cs_min)) * ph
        cy = max(mt, min(mt + ph, cy))
        line_pts.append((cx, cy, r["csat_medio"]))
    d_path = " ".join(f"{'M' if i==0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py, _) in enumerate(line_pts))
    parts.append(f'<path d="{d_path}" fill="none" stroke="{C_WARM}" stroke-width="2.6"/>')
    for px, py, val in line_pts:
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{C_WARM}" stroke="#FFF" stroke-width="1.5"/>')
        parts.append(f'<text x="{px:.1f}" y="{py-9:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#9C4E12">{val:.2f}</text>')
    show_svg(
        svg_wrap(W, H, "Volume Mensal por Camada de Atendimento × CSAT (Jan–Nov/2026)", "Pico em Março/Abril (migração cobrança P3) e queda de CSAT em Jul–Ago (Mossoró + massivas)", "".join(parts)),
        "Figura 1 — Panorama mensal de volume e CSAT (Cajuí Fibra, Jan–Nov/2026).",
    )

# 240-operator operational challenge trajectory (Power BI Star Schema)
k_q4 = f_mensal[f_mensal["ano_mes"].isin(["2026-10", "2026-11", "2026-12"])].groupby("ano_mes", as_index=False).agg(
    nota_qa=("nota_qa", lambda s: round(s.mean(), 1)),
    csat=("csat", lambda s: round(s.mean(), 2)),
    recontato_24h_pct=("recontato_24h_pct", lambda s: round(s.mean(), 2)),
    fcr_pct=("fcr_pct", lambda s: round(s.mean(), 1)),
    tma_seg=("tma_seg", lambda s: round(s.mean(), 0)),
    tph=("tph", lambda s: round(s.mean(), 2)),
    escalon_l2_pct=("escalonamento_l2_pct", lambda s: round(s.mean(), 1)),
)
print("\n=== TRAJETÓRIA DE DESAFIO · 240 OPERADORES (OUT → NOV → DEZ/2026 · POWER BI STAR SCHEMA) ===")
print(k_q4.to_string(index=False))
'''),

        md_cell("""## 3. Pareto 80/20 de Motivos & Impacto na Rechamada 7d

Identifica quais poucos motivos concentram a maior fatia do volume e de **rechamadas em até 7 dias**, permitindo priorização objetiva de ações na **KB Salesforce** e no **Portal Cajuí QA**."""),

        code_cell(r'''
if HAS_FULL_AT:
    par = (
        at.groupby("motivo", as_index=False)
        .agg(
            volume=("motivo", "count"),
            rechamadas=("recham_num", "sum"),
            rechamada_7d_pct=("recham_num", lambda s: round(100.0 * s.mean(), 1)),
            csat_medio=("csat_num", lambda s: round(s.mean(), 2)),
        )
        .sort_values("volume", ascending=False)
        .reset_index(drop=True)
    )
    tot_vol = par["volume"].sum()
    tot_rec = par["rechamadas"].sum()
    par["pct_vol"] = (100.0 * par["volume"] / tot_vol).round(1)
    par["pct_acum"] = par["pct_vol"].cumsum().round(1)
    par["impacto_rec_pp"] = (100.0 * par["rechamadas"] / tot_vol).round(2)
    par["share_recham_pct"] = (100.0 * par["rechamadas"] / tot_rec).round(1)

    top4_pct = par.iloc[:4]["pct_vol"].sum()
    print(f"=== PARETO 80/20 DE MOTIVOS (n={tot_vol:,} | Top 4 = {top4_pct:.1f}% do volume) ===")
    print(par[["motivo", "volume", "pct_vol", "pct_acum", "rechamada_7d_pct", "impacto_rec_pp", "csat_medio"]].to_string(index=False))

    # Inline SVG: Dual-Axis Pareto Chart
    W, H = 900, 360
    ml, mr, mt, mb = 64, 56, 70, 96
    pw, ph = W - ml - mr, H - mt - mb
    n = len(par)
    step = pw / n
    bw = step * 0.60
    max_v = par["volume"].max() * 1.15
    parts = [
        f'<rect x="{ml}" y="{mt+ph}" width="{pw}" height="1" fill="{C_DARK}"/>',
        f'<text x="{ml}" y="66" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_PRIMARY}">■</tspan> Motivos Vitais (≤ 80% acum.)   <tspan fill="#9BB6B0">■</tspan> Demais motivos   <tspan fill="{C_WARM}">●—</tspan> % Acumulado   <tspan fill="{C_RED}">--</tspan> Linha 80%</text>',
    ]
    for g in range(5):
        gy = mt + ph - (g / 4.0) * ph
        parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
        parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{max_v*g/4000:.0f}k</text>')
        parts.append(f'<text x="{ml+pw+8}" y="{gy+4:.1f}" font-size="10" fill="{C_WARM}">{g*25}%</text>')
    y80 = mt + ph * 0.20
    parts.append(f'<line x1="{ml}" y1="{y80:.1f}" x2="{ml+pw}" y2="{y80:.1f}" stroke="{C_RED}" stroke-width="1.3" stroke-dasharray="5,4"/>')
    pts = []
    for i, r in par.iterrows():
        cx = ml + i * step + step / 2
        bh = (r["volume"] / max_v) * ph
        col = C_PRIMARY if r["pct_acum"] <= 82.0 else "#9BB6B0"
        parts.append(f'<rect x="{cx-bw/2:.1f}" y="{mt+ph-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}" rx="3"/>')
        parts.append(f'<text x="{cx:.1f}" y="{mt+ph-bh-5:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{C_DARK}">{r["volume"]/1000:.1f}k</text>')
        lbl = r["motivo"] if len(r["motivo"]) <= 18 else r["motivo"][:17] + "…"
        parts.append(f'<text transform="translate({cx:.1f},{mt+ph+12}) rotate(28)" text-anchor="start" font-size="9.8" fill="{C_DARK}">{_html.escape(lbl)}</text>')
        py = mt + ph - (min(r["pct_acum"], 100.0) / 100.0) * ph
        pts.append((cx, py, r["pct_acum"]))
    d_path = " ".join(f"{'M' if i==0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _) in enumerate(pts))
    parts.append(f'<path d="{d_path}" fill="none" stroke="{C_WARM}" stroke-width="2.6"/>')
    for x, y, val in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.8" fill="{C_WARM}" stroke="#FFF" stroke-width="1.4"/>')
        parts.append(f'<text x="{x:.1f}" y="{y-8:.1f}" text-anchor="middle" font-size="9" font-weight="700" fill="#9C4E12">{val:.0f}%</text>')
    show_svg(
        svg_wrap(W, H, "Pareto 80/20 · Volume por Motivo de Atendimento (Jan–Nov/2026)", "Os 4 primeiros motivos concentram ~76% de todo o volume e direcionam as prioridades da KB e da IA", "".join(parts)),
        "Figura 2 — Diagrama de Pareto 80/20 por motivo de contato.",
    )
'''),

        md_cell("""## 4. Ciclo PDCA · Problema P3 (*"Fatura não chegou"*)

- **PLAN:** Em `02/03/2026`, a migração do sistema de cobrança gerou falha no envio de faturas por e-mail.
- **DO:** Em `13/04/2026`, implantou-se envio redundante por WhatsApp + reprocessamento automático dos e-mails.
- **CHECK:** Comparação estatística (Teste Z de duas proporções) entre **Baseline (Jan–Fev)**, **Pico (Mar)** e **Pós-PDCA (Mai–Nov)**.
- **ACT:** Padronização do disparo multicanal e criação de alerta automático em `KB-021` / `SC-CHAT`."""),

        code_cell(r'''
if HAS_FULL_AT:
    is_bill = at["submotivo"].fillna("").str.contains("não chegou|Fatura|2ª via", case=False) | (at["motivo"] == "Fatura e 2ª via")
    bill_sub = at[at["submotivo"].fillna("").str.contains("não chegou", case=False)]
    target_df = bill_sub if len(bill_sub) > 5000 else at[is_bill]
    target_lbl = 'Submotivo "Fatura não chegou"' if target_df is bill_sub else 'Motivo "Fatura e 2ª via"'

    m_tot = at.groupby("ano_mes").size().rename("total_mes")
    m_bill = target_df.groupby("ano_mes").size().rename("fatura_mes")
    pdca = pd.concat([m_tot, m_bill], axis=1).fillna(0).reset_index()
    pdca["fatura_mes"] = pdca["fatura_mes"].astype(int)
    pdca["share_pct"] = (100.0 * pdca["fatura_mes"] / pdca["total_mes"]).round(2)

    base = pdca[pdca["ano_mes"].isin(["2026-01", "2026-02"])]
    pico = pdca[pdca["ano_mes"] == "2026-03"]
    pos = pdca[pdca["ano_mes"].isin(["2026-05", "2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"])]

    p_pico, p_pos, z_p3, chi2_p3, pv_p3 = two_prop_ztest(
        int(pico["fatura_mes"].sum()), int(pico["total_mes"].sum()),
        int(pos["fatura_mes"].sum()), int(pos["total_mes"].sum()),
    )
    avg_base = base["fatura_mes"].mean()
    avg_pico = pico["fatura_mes"].mean()
    avg_pos = pos["fatura_mes"].mean()
    red_pct = 100.0 * (avg_pico - avg_pos) / avg_pico
    tma_bill_min = target_df[target_df["atendido_por"] == "Operador"]["tma_seg"].mean() / 60.0
    hours_saved_mo = (avg_pico - avg_pos) * tma_bill_min / 60.0

    print(f"=== PDCA P3 · {target_lbl} ===")
    print(pdca.to_string(index=False))
    print("\n=== TESTE DE EFICÁCIA DO PDCA (PICO MAR/26 × PÓS-CORREÇÃO MAI–NOV/26) ===")
    print(f"  Baseline (Jan–Fev): {avg_base:,.0f} contatos/mês")
    print(f"  Pico (Março/26)   : {avg_pico:,.0f} contatos/mês ({100*p_pico:.2f}% da demanda)")
    print(f"  Pós-PDCA (Mai–Nov): {avg_pos:,.0f} contatos/mês ({100*p_pos:.2f}% da demanda)")
    print(f"  Redução no volume : -{red_pct:.1f}%  |  Horas evitadas/mês (est.): {hours_saved_mo:,.0f} h")
    print(f"  Teste Z (2 prop.) : z = {z_p3:.2f} | χ² = {chi2_p3:.2f} | p-valor {fmt_pval(pv_p3)}")

    # Inline SVG: PDCA Timeline with Milestone Markers
    W, H = 900, 320
    ml, mr, mt, mb = 64, 30, 74, 52
    pw, ph = W - ml - mr, H - mt - mb
    max_y = pdca["fatura_mes"].max() * 1.18
    n = len(pdca)
    step = pw / (n - 1) if n > 1 else pw
    parts = [f'<rect x="{ml}" y="{mt+ph}" width="{pw}" height="1" fill="{C_DARK}"/>']
    for g in range(5):
        gy = mt + ph - (g / 4.0) * ph
        parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
        parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{max_y*g/4000:.0f}k</text>')
    # Milestones vertical lines: Mar (idx=2) and Apr (idx=3)
    x_mar = ml + 2 * step
    x_apr = ml + 3 * step
    parts.append(f'<rect x="{x_mar-10:.1f}" y="{mt}" width="{(x_apr-x_mar)+20:.1f}" height="{ph}" fill="#FCEADE" opacity="0.55"/>')
    parts.append(f'<line x1="{x_mar:.1f}" y1="{mt}" x2="{x_mar:.1f}" y2="{mt+ph}" stroke="{C_RED}" stroke-dasharray="4,3" stroke-width="1.4"/>')
    parts.append(f'<text x="{x_mar:.1f}" y="{mt-10}" text-anchor="middle" font-size="9.2" font-weight="700" fill="{C_RED}">02/03 Migração</text>')
    parts.append(f'<line x1="{x_apr:.1f}" y1="{mt}" x2="{x_apr:.1f}" y2="{mt+ph}" stroke="{C_PRIMARY}" stroke-dasharray="4,3" stroke-width="1.4"/>')
    parts.append(f'<text x="{x_apr+12:.1f}" y="{mt-10}" text-anchor="middle" font-size="9.2" font-weight="700" fill="{C_PRIMARY}">13/04 PDCA WPP</text>')
    pts = []
    for i, r in pdca.iterrows():
        x = ml + i * step
        y = mt + ph - (r["fatura_mes"] / max_y) * ph
        pts.append((x, y, r["fatura_mes"], r["ano_mes"][5:] + "/26"))
    d_path = " ".join(f"{'M' if i==0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _, _) in enumerate(pts))
    parts.append(f'<path d="{d_path}" fill="none" stroke="{C_PRIMARY}" stroke-width="3"/>')
    for x, y, v, lbl in pts:
        col = C_RED if lbl == "03/26" else (C_WARM if lbl == "04/26" else C_PRIMARY)
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.8" fill="{col}" stroke="#FFF" stroke-width="1.5"/>')
        parts.append(f'<text x="{x:.1f}" y="{y-9:.1f}" text-anchor="middle" font-size="9.2" font-weight="700" fill="{C_DARK}">{v/1000:.1f}k</text>')
        parts.append(f'<text x="{x:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="10" fill="{C_DARK}">{lbl}</text>')
    show_svg(
        svg_wrap(W, H, f'Ciclo PDCA · Problema P3 ({target_lbl})', f"Pico de {avg_pico:,.0f} em Março reduzido em {red_pct:.1f}% após envio redundante via WhatsApp (p {fmt_pval(pv_p3)})", "".join(parts)),
        "Figura 3 — Linha do tempo PDCA (P3) com marcos de migração (02/03) e correção (13/04).",
    )
'''),

        md_cell("""## 5. Problema P5 · Assistente Virtual Caju na Queda Massiva & Plano 5W2H

Na operação normal, o **Assistente Virtual Caju** (WhatsApp/App) absorve demanda de forma saudável. Porém, durante **quedas massivas de rede (`em_massiva = 'S'`)**, a **URA (Voz)** informa o incidente enquanto o bot digital não consulta a API de massivas — gerando **falsa contenção, transbordo massivo para humano, TME extremo e queda de CSAT**."""),

        code_cell(r'''
if HAS_FULL_AT:
    at["grupo_canal"] = np.where(at["canal"] == "Voz", "Voz (URA)", "Digital (Bot Caju)")
    at["contido"] = (at["atendido_por"] != "Operador").astype(int)
    mass_tbl = (
        at.groupby(["em_massiva", "grupo_canal"], as_index=False)
        .agg(
            contatos=("contido", "count"),
            contencao_pct=("contido", lambda s: round(100.0 * s.mean(), 1)),
            transbordo_humano=("contido", lambda s: int((s == 0).sum())),
            tme_medio_seg=("tme_seg", lambda s: round(s.mean(), 0)),
            csat_medio=("csat_num", lambda s: round(s.mean(), 2)),
        )
    )
    print("=== COMPARAÇÃO MASSIVA ('S') × NORMAL ('N') — VOZ (URA) × DIGITAL (BOT CAJU) ===")
    print(mass_tbl.to_string(index=False))

    m_voz = at[(at["em_massiva"] == "S") & (at["grupo_canal"] == "Voz (URA)")]
    m_dig = at[(at["em_massiva"] == "S") & (at["grupo_canal"] == "Digital (Bot Caju)")]
    p_v, p_d, z_p5, chi2_p5, pv_p5 = two_prop_ztest(
        int(m_voz["contido"].sum()), len(m_voz),
        int(m_dig["contido"].sum()), len(m_dig),
    )
    print(f"\nTeste Z (Contenção na Massiva — Voz vs Digital): {100*p_v:.1f}% vs {100*p_d:.1f}% | z = {z_p5:.2f} | p-valor {fmt_pval(pv_p5)}")

    # Inline SVG: Side-by-side grouped bars (Containment % & TME)
    W, H = 900, 310
    parts = []
    # Left panel: Containment %
    cats = ["Normal · Voz", "Normal · Digital", "Massiva · Voz", "Massiva · Digital"]
    vals_c = [
        float(mass_tbl.query("em_massiva=='N' and grupo_canal=='Voz (URA)'")["contencao_pct"].iloc[0]),
        float(mass_tbl.query("em_massiva=='N' and grupo_canal=='Digital (Bot Caju)'")["contencao_pct"].iloc[0]),
        float(mass_tbl.query("em_massiva=='S' and grupo_canal=='Voz (URA)'")["contencao_pct"].iloc[0]),
        float(mass_tbl.query("em_massiva=='S' and grupo_canal=='Digital (Bot Caju)'")["contencao_pct"].iloc[0]),
    ]
    vals_t = [
        float(mass_tbl.query("em_massiva=='N' and grupo_canal=='Voz (URA)'")["tme_medio_seg"].iloc[0]),
        float(mass_tbl.query("em_massiva=='N' and grupo_canal=='Digital (Bot Caju)'")["tme_medio_seg"].iloc[0]),
        float(mass_tbl.query("em_massiva=='S' and grupo_canal=='Voz (URA)'")["tme_medio_seg"].iloc[0]),
        float(mass_tbl.query("em_massiva=='S' and grupo_canal=='Digital (Bot Caju)'")["tme_medio_seg"].iloc[0]),
    ]
    max_t = max(vals_t) * 1.18
    parts.append(f'<text x="230" y="76" text-anchor="middle" font-size="12" font-weight="700" fill="{C_DARK}">Taxa de Contenção (%)</text>')
    parts.append(f'<text x="670" y="76" text-anchor="middle" font-size="12" font-weight="700" fill="{C_DARK}">TME Médio (segundos)</text>')
    for i, cat in enumerate(cats):
        # left chart x: 45..415
        lx = 62 + i * 88
        lh = (vals_c[i] / 100.0) * 165
        col = C_RED if i == 3 else (C_ACCENT if i == 1 else C_PRIMARY)
        parts.append(f'<rect x="{lx}" y="{255-lh:.1f}" width="54" height="{lh:.1f}" fill="{col}" rx="4"/>')
        parts.append(f'<text x="{lx+27}" y="{249-lh:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C_DARK}">{vals_c[i]:.1f}%</text>')
        parts.append(f'<text x="{lx+27}" y="273" text-anchor="middle" font-size="9" fill="{C_SLATE}">{cat.replace(" · ", " ")}</text>')
        # right chart x: 495..865
        rx = 502 + i * 88
        rh = (vals_t[i] / max_t) * 165
        col_r = C_RED if i == 3 else (C_WARM if i == 2 else C_PRIMARY)
        parts.append(f'<rect x="{rx}" y="{255-rh:.1f}" width="54" height="{rh:.1f}" fill="{col_r}" rx="4"/>')
        parts.append(f'<text x="{rx+27}" y="{249-rh:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C_DARK}">{vals_t[i]:.0f}s</text>')
        parts.append(f'<text x="{rx+27}" y="273" text-anchor="middle" font-size="9" fill="{C_SLATE}">{cat.replace(" · ", " ")}</text>')
    parts.append(f'<line x1="45" y1="255" x2="415" y2="255" stroke="{C_DARK}"/>')
    parts.append(f'<line x1="485" y1="255" x2="855" y2="255" stroke="{C_DARK}"/>')
    show_svg(
        svg_wrap(W, H, "Falha do Assistente Virtual Caju na Queda Massiva (P5)", f"Contenção digital despenca para {100*p_d:.1f}% vs {100*p_v:.1f}% na URA (p {fmt_pval(pv_p5)})", "".join(parts)),
        "Figura 4 — Comparação de contenção e TME entre URA e Bot Caju em eventos massivos.",
    )

    plan_5w2h = pd.DataFrame([
        {"What": "Conectar Bot Caju (Blip) à API de eventos Zabbix/NOC", "Why": "Eliminar transbordo cego em massivas (contenção 4,2% → ≥ 50%)", "Who": "TI/Automação + NOC", "Where": "WhatsApp & App", "When": "Sprint 1 (15 dias)", "How": "Webhook em tempo real + mensagem de previsão de retorno", "How_Much": "Baixo (uso API interna)"},
        {"What": "Implantar ficha SC-AI-QA (Contenção × Resolução)", "Why": "Auditar falsas resoluções do bot antes do fechamento", "Who": "Qualidade / CX (Jesica)", "Where": "Portal Cajuí QA", "When": "Imediato", "How": "Monitoria IA 100% + revisão amostral humana", "How_Much": "Incluso no stack atual"},
        {"What": "Criar roteamento prioritário pós-massiva", "Why": "Reduzir TME crítico em picos de queda regional", "Who": "WFM + Coord. Operações", "Where": "Genesys Cloud / Blip", "When": "Sprint 2 (30 dias)", "How": "Skill dedicado + callback automático ao normalizar", "How_Much": "Médio (reconfiguração fila)"},
    ])
    print("\n=== PLANO DE AÇÃO 5W2H · PROBLEMA P5 ===")
    print(plan_5w2h.to_string(index=False))
'''),

        md_cell("""## 6. Correlações de Experiência (Pearson), Impacto em `pp` & Backlog Scrum/LSS

Conecta o histórico dos **240 operadores** (`fKPIs_Mensal_12M.csv`), o impacto de **CSAT por tempo de espera / transferência**, a decomposição de causas raiz (`impacto_pilares_pp.csv`) e o backlog priorizado (`backlog_scrum_lss.csv`)."""),

        code_cell(r'''
cols_corr = ["nota_qa", "csat", "fcr_pct", "recontato_24h_pct", "tma_seg", "tph", "escalonamento_l2_pct"]
m_agg = f_mensal.groupby("ano_mes", as_index=False)[cols_corr].mean()
corr_m = m_agg[cols_corr].corr(method="pearson").round(3)
print("=== MATRIZ DE CORRELAÇÃO DE PEARSON (12 MESES · 240 OPERADORES) ===")
print(corr_m.to_string())

print("\nCorrelações-chave:")
print(f"  Recontato 24h × CSAT       : r = {corr_m.loc['recontato_24h_pct', 'csat']:+.3f}")
print(f"  FCR × CSAT                 : r = {corr_m.loc['fcr_pct', 'csat']:+.3f}")
print(f"  Escalonamento L2 × Rec24h  : r = {corr_m.loc['escalonamento_l2_pct', 'recontato_24h_pct']:+.3f}")
print(f"  TMA × TPH                  : r = {corr_m.loc['tma_seg', 'tph']:+.3f}")

if HAS_FULL_AT:
    hum = at[at["atendido_por"] == "Operador"].copy()
    hum["faixa_tme"] = np.where(hum["tme_seg"] > 300, "TME > 5 min", "TME ≤ 5 min")
    print("\n=== PENALIDADE DE CSAT POR ESPERA (TME) E TRANSFERÊNCIA ===")
    print(hum.groupby("faixa_tme", as_index=False).agg(casos=("csat_num", "count"), csat_medio=("csat_num", lambda s: round(s.mean(), 2))).to_string(index=False))
    print(hum.groupby("transferido", as_index=False).agg(casos=("csat_num", "count"), csat_medio=("csat_num", lambda s: round(s.mean(), 2))).to_string(index=False))

print("\n=== DECOMPOSIÇÃO DE PILARES DE CAUSA RAIZ (impacto_pilares_pp.csv) ===")
print(pilares_pp.to_string(index=False))

print("\n=== BACKLOG SCRUM / LEAN SIX SIGMA (TOP 10 GAPS DA KB) ===")
print(backlog[["id_backlog", "titulo_gap", "sprint_scrum", "fase_dmaic", "ocorrencias_novembro", "horas_excedentes_mes", "score_prioridade_lss", "prioridade"]].to_string(index=False))
'''),

        md_cell("""## 7. Conclusões Executivas (Notebook 01)

1. **Foco Pareto:** Os 4 principais motivos (**Sem conexão**, **Fatura e 2ª via**, **Lentidão** e **Wi-Fi e equipamentos**) concentram a maior parcela dos contatos e guiam as sprints de conteúdo na **KB Salesforce**.
2. **PDCA Comprovado (P3):** A redundância de envio de fatura via WhatsApp (`13/04/2026`) derrubou drasticamente o pico pós-migração de março (**p < 0,0001**), devolvendo a operação ao patamar basal e poupando centenas de horas/mês de atendimento.
3. **Oportunidade Crítica de IA (P5):** O Assistente Virtual Caju perde quase toda a contenção em quedas massivas porque não consulta o Zabbix/NOC — enquanto a URA retém mais da metade da demanda. A integração via webhook + **ficha `SC-AI-QA`** ataca diretamente TME extremo e detratores.
4. **Causa Raiz Conectada:** `Recontato 24h × CSAT` e `Escalonamento L2 × Recontato 24h` comprovam que **qualidade na 1ª ponta (FCR)** é o maior alavancador de satisfação e produtividade — sustentando o backlog Scrum/LSS priorizado."""),
    ]


# ==================== NOTEBOOK 02: DMAIC BLACK BELT ====================
def build_notebook_02_cells() -> list[dict[str, Any]]:
    return [
        md_cell(r"""# Notebook 02 · DMAIC / Lean Six Sigma Black Belt — Reincidência Técnica, Mossoró, Churn & Controle

> **Projeto Cajuí Fibra & Cajuí Móvel** — *CX & Quality Analytics · QA de IA*  
> **Problemas Conectados:** **P1** (ONT Velox VX-200 & terceirizada) · **P2** (Visita improdutiva + confirmação WhatsApp `04/08`) · **P4** (Saturação OLT Mossoró) · **P6** (Diagnóstico remoto falho / OS sem defeito) · **P8** (Churn & MRR)  
> **Autora:** Jesica Sousa | **Dados:** 100% sintéticos (LGPD) — **100% reproduzível direto do GitHub** (`ordens_servico.csv`, `clientes.csv`, `tecnicos.csv`, `eventos_rede.csv`, `marcos_operacao.csv`)

## Roteiro DMAIC (Black Belt)

- **D — Define:** Carta do projeto, escopo, marcos de 2026 e metas **CTQ** (*Critical to Quality*).
- **M — Measure:** Baseline operacional, **DPMO** e **Nível Sigma** (com deslocamento padrão `1,5σ`).
- **A — Analyze:** Testes de hipótese (Teste Z, `χ²`, Risco Relativo e Odds Ratio IC 95%) isolando **ONT VX-200 × Terceirizada (P1)**, **Ishikawa + 5 Porquês de Mossoró/OLT (P4 & P6)** e **Churn/MRR em risco (P8)**.
- **I — Improve & C — Control:** Eficácia da confirmação por WhatsApp (`04/08`, **P2**), **Carta de Controle `p-Chart`** (`p̄`, `UCL`, `LCL`) e **Plano de Controle Black Belt**."""),

        code_cell(COMMON_HELPERS_CODE + r'''
os_df = pd.read_csv(DATA_DIR / "ordens_servico.csv")
cli_df = pd.read_csv(DATA_DIR / "clientes.csv")
tec_df = pd.read_csv(DATA_DIR / "tecnicos.csv")
ev_df = pd.read_csv(DATA_DIR / "eventos_rede.csv")
marcos = pd.read_csv(DATA_DIR / "marcos_operacao.csv")

os_df["dt_ab"] = pd.to_datetime(os_df["data_abertura"])
os_df["ano_mes"] = os_df["dt_ab"].dt.strftime("%Y-%m")
os_df["reinc_bin"] = (os_df["reincidencia_30d"] == "S").astype(int)
os_df["improd_bin"] = (os_df["status"] == "Improdutiva").astype(int)
os_df["sem_def_bin"] = (os_df["resultado"] == "Sem defeito encontrado").astype(int)

cli_df["canc_bin"] = (cli_df["status"] == "Cancelado").astype(int)

print("=== DEFINE · ESCOPO DO PROJETO DMAIC BLACK BELT ===")
print(f"  ordens_servico.csv : {len(os_df):>7,} OS ({(os_df['tipo']=='Reparo').sum():,} reparos)")
print(f"  clientes.csv       : {len(cli_df):>7,} clientes ({(cli_df['status']=='Ativo').sum():,} ativos | {(cli_df['status']=='Cancelado').sum():,} cancelados)")
print(f"  tecnicos.csv       : {len(tec_df):>7,} técnicos ({(tec_df['empresa']=='Equipe própria').sum()} próprios)")
print(f"  eventos_rede.csv   : {len(ev_df):>7,} eventos massivos de rede")

ctqs = pd.DataFrame([
    {"CTQ": "Reincidência Técnica 30d (Reparos)", "Problema": "P1", "Meta": "≤ 12,0%", "Impacto": "Retrabalho de campo + churn"},
    {"CTQ": "Visita Improdutiva (Cliente Ausente)", "Problema": "P2", "Meta": "≤ 6,0%", "Impacto": "Custo de deslocamento e SLA"},
    {"CTQ": "OS 'Sem Defeito Encontrado' (Reparos)", "Problema": "P4 / P6", "Meta": "≤ 15,0%", "Impacto": "Despacho evitável + insatisfação"},
    {"CTQ": "Churn Acumulado (Jan–Nov/26)", "Problema": "P8", "Meta": "≤ 11,5%", "Impacto": "Perda direta de MRR"},
])
print("\n=== CTQs (CRITICAL TO QUALITY) ===")
print(ctqs.to_string(index=False))
'''),

        md_cell("""## 2. MEASURE — Baseline Operacional, DPMO & Nível Sigma

Converte cada defeito crítico em **DPMO** (*Defects Per Million Opportunities*) e **Nível Sigma** (`Z_bench + 1,5σ`), permitindo comparar frentes heterogêneas (campo, diagnóstico remoto e retenção) na mesma régua Lean Six Sigma."""),

        code_cell(r'''
rep = os_df[os_df["tipo"] == "Reparo"].copy()
rep_exec = rep[rep["status"] == "Executada"].copy()

ctq_items = [
    ("Reincidência 30d (Reparos)", int(rep["reinc_bin"].sum()), len(rep), 12.0),
    ("Visita Improdutiva (Todas OS)", int(os_df["improd_bin"].sum()), len(os_df), 6.0),
    ("Sem Defeito Encontrado (Rep. Exec.)", int(rep_exec["sem_def_bin"].sum()), len(rep_exec), 15.0),
    ("Churn Anual Base (Clientes)", int(cli_df["canc_bin"].sum()), len(cli_df), 11.5),
]
rows_m = []
for name, d, n, target_pct in ctq_items:
    rate = d / n
    dpmo = rate * 1_000_000.0
    sigma = norm_inv_cdf(1.0 - rate) + 1.5
    rows_m.append({
        "CTQ": name,
        "Oportunidades": n,
        "Defeitos": d,
        "Taxa_Atual_%": round(rate * 100.0, 2),
        "Meta_%": target_pct,
        "Gap_pp": round(rate * 100.0 - target_pct, 2),
        "DPMO": round(dpmo, 0),
        "Nivel_Sigma": round(sigma, 2),
    })
df_meas = pd.DataFrame(rows_m)
print("=== MEASURE · BASELINE, DPMO & NÍVEL SIGMA (SHIFT 1,5σ) ===")
print(df_meas.to_string(index=False))

# Inline SVG: Atual vs Meta CTQ Gap Chart
W, H = 900, 285
ml, mr, mt, mb = 250, 48, 70, 38
pw = W - ml - mr
max_x = 34.0
parts = [f'<text x="{ml}" y="64" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_RED}">■</tspan> Taxa Atual (%)   <tspan fill="{C_PRIMARY}">|</tspan> Meta CTQ (%)</text>']
for g in range(5):
    gx = ml + (g / 4.0) * pw
    parts.append(f'<line x1="{gx:.1f}" y1="{mt}" x2="{gx:.1f}" y2="{mt+168}" stroke="{C_GRID}"/>')
    parts.append(f'<text x="{gx:.1f}" y="{mt+185}" text-anchor="middle" font-size="10" fill="{C_SLATE}">{max_x*g/4:.0f}%</text>')
for i, r in df_meas.iterrows():
    y = mt + i * 42 + 8
    bw = (r["Taxa_Atual_%"] / max_x) * pw
    tx = ml + (r["Meta_%"] / max_x) * pw
    col = C_RED if r["Gap_pp"] > 3 else C_WARM
    parts.append(f'<text x="{ml-12}" y="{y+16}" text-anchor="end" font-size="10.8" font-weight="600" fill="{C_DARK}">{_html.escape(r["CTQ"])}</text>')
    parts.append(f'<rect x="{ml}" y="{y}" width="{bw:.1f}" height="24" fill="{col}" rx="4"/>')
    parts.append(f'<line x1="{tx:.1f}" y1="{y-4}" x2="{tx:.1f}" y2="{y+28}" stroke="{C_PRIMARY}" stroke-width="2.6"/>')
    parts.append(f'<text x="{ml+bw+8:.1f}" y="{y+16}" font-size="10" font-weight="700" fill="{C_DARK}">{r["Taxa_Atual_%"]:.1f}% · {r["Nivel_Sigma"]:.2f}σ</text>')
show_svg(
    svg_wrap(W, H, "Baseline CTQ vs Metas Operacionais (Measure — DMAIC)", "Todos os 4 indicadores críticos apresentam gap relevante frente às metas definidas", "".join(parts)),
    "Figura 1 — Baseline atual vs metas CTQ e Nível Sigma (1,5σ).",
)
'''),

        md_cell("""## 3. ANALYZE — Problema P1: ONT Velox VX-200 × Terceirizada (*Fibra Rápida Serviços*)

Isola estatisticamente dois fatores raiz suspeitos nas OS de **Reparo**:
1. **Equipamento:** Lote **Velox VX-200** (instalado entre `15/02` e `01/07/2026`) vs **Nexon N1/N2**.
2. **Mão de Obra:** **Fibra Rápida Serviços (terceirizada)** vs **Equipe própria**."""),

        code_cell(r'''
rep_valid = os_df[(os_df["tipo"] == "Reparo") & (os_df["status"] == "Executada")].copy()

by_ont = rep_valid.groupby("modelo_ont", as_index=False).agg(
    os_reparo=("reinc_bin", "count"),
    reincidentes=("reinc_bin", "sum"),
    taxa_pct=("reinc_bin", lambda s: round(100.0 * s.mean(), 2)),
)
by_emp = rep_valid.groupby("empresa_tecnico", as_index=False).agg(
    os_reparo=("reinc_bin", "count"),
    reincidentes=("reinc_bin", "sum"),
    taxa_pct=("reinc_bin", lambda s: round(100.0 * s.mean(), 2)),
)
cross = rep_valid.groupby(["modelo_ont", "empresa_tecnico"], as_index=False).agg(
    os_reparo=("reinc_bin", "count"),
    taxa_pct=("reinc_bin", lambda s: round(100.0 * s.mean(), 2)),
)

print("=== P1 · REINCIDÊNCIA 30D POR MODELO DE ONT ===")
print(by_ont.to_string(index=False))
print("\n=== P1 · REINCIDÊNCIA 30D POR EMPRESA TÉCNICA ===")
print(by_emp.to_string(index=False))
print("\n=== P1 · INTERAÇÃO ONT × EMPRESA TÉCNICA ===")
print(cross.to_string(index=False))

# Statistical hypothesis tests + RR & OR (95% CI)
def risk_metrics(df_a, df_b, col="reinc_bin"):
    a, n1 = int(df_a[col].sum()), len(df_a)
    c, n2 = int(df_b[col].sum()), len(df_b)
    b, d = n1 - a, n2 - c
    p1, p2, z, chi2, pv = two_prop_ztest(a, n1, c, n2)
    rr = p1 / p2 if p2 else 0.0
    or_val = (a * d) / (b * c) if (b * c) else 0.0
    se_ln = math.sqrt(1/max(a,1) + 1/max(b,1) + 1/max(c,1) + 1/max(d,1))
    lo, hi = math.exp(math.log(or_val) - 1.96 * se_ln), math.exp(math.log(or_val) + 1.96 * se_ln)
    return p1, p2, z, chi2, pv, rr, or_val, lo, hi

vx = rep_valid[rep_valid["modelo_ont"] == "Velox VX-200"]
nx = rep_valid[rep_valid["modelo_ont"] != "Velox VX-200"]
p1, p2, z1, x1, pv1, rr1, or1, lo1, hi1 = risk_metrics(vx, nx)
print(f"\n[Teste ONT] VX-200 ({100*p1:.2f}%) vs Nexon ({100*p2:.2f}%): RR = {rr1:.2f}x | OR = {or1:.2f} (IC 95%: [{lo1:.2f}, {hi1:.2f}]) | χ² = {x1:.1f} | p {fmt_pval(pv1)}")

terc = rep_valid[rep_valid["empresa_tecnico"].str.contains("terceirizada", case=False)]
prop = rep_valid[~rep_valid["empresa_tecnico"].str.contains("terceirizada", case=False)]
p3, p4, z2, x2, pv2, rr2, or2, lo2, hi2 = risk_metrics(terc, prop)
print(f"[Teste Empresa] Terceirizada ({100*p3:.2f}%) vs Própria ({100*p4:.2f}%): RR = {rr2:.2f}x | OR = {or2:.2f} (IC 95%: [{lo2:.2f}, {hi2:.2f}]) | χ² = {x2:.1f} | p {fmt_pval(pv2)}")

# Inline SVG: Grouped bar chart (ONT x Company)
W, H = 900, 315
ml, mr, mt, mb = 60, 30, 74, 52
pw, ph = W - ml - mr, H - mt - mb
onts = ["Nexon N1", "Nexon N2", "Velox VX-200"]
emps = ["Equipe própria", "Fibra Rápida Serviços (terceirizada)"]
max_y = max(cross["taxa_pct"].max() * 1.18, 10)
parts = [
    f'<text x="{ml}" y="66" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_PRIMARY}">■</tspan> Equipe própria   <tspan fill="{C_RED}">■</tspan> Fibra Rápida Serviços (terceirizada)   <tspan fill="{C_WARM}">--</tspan> Meta 12%</text>',
    f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="{C_DARK}"/>',
]
for g in range(5):
    gy = mt + ph - (g / 4.0) * ph
    parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
    parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{max_y*g/4:.0f}%</text>')
ym = mt + ph - (12.0 / max_y) * ph
parts.append(f'<line x1="{ml}" y1="{ym:.1f}" x2="{ml+pw}" y2="{ym:.1f}" stroke="{C_WARM}" stroke-width="1.4" stroke-dasharray="5,4"/>')
gstep = pw / len(onts)
for i, ont in enumerate(onts):
    gx = ml + i * gstep + gstep / 2
    for j, emp in enumerate(emps):
        val = float(cross[(cross["modelo_ont"] == ont) & (cross["empresa_tecnico"] == emp)]["taxa_pct"].iloc[0])
        bh = (val / max_y) * ph
        bx = gx - 58 + j * 64
        col = C_PRIMARY if j == 0 else C_RED
        parts.append(f'<rect x="{bx:.1f}" y="{mt+ph-bh:.1f}" width="52" height="{bh:.1f}" fill="{col}" rx="4"/>')
        parts.append(f'<text x="{bx+26:.1f}" y="{mt+ph-bh-6:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{C_DARK}">{val:.1f}%</text>')
    parts.append(f'<text x="{gx:.1f}" y="{mt+ph+20}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{C_DARK}">{ont}</text>')
show_svg(
    svg_wrap(W, H, "Interação ONT × Empresa Técnica na Reincidência 30d (P1)", f"VX-200 apresenta RR = {rr1:.2f}x e terceirizada apresenta RR = {rr2:.2f}x (ambos p < 0,0001)", "".join(parts)),
    "Figura 2 — Efeito aditivo entre hardware (Velox VX-200) e execução de campo (terceirizada).",
)
'''),

        md_cell("""## 4. ANALYZE — Problemas P4 & P6: Saturação OLT Mossoró & OS *"Sem Defeito Encontrado"* (Ishikawa + 5 Porquês)

- **P4 (Rede / Mossoró):** Crescimento comercial sem ampliação da OLT a partir de `01/05/2026`.
- **P6 (Diagnóstico / L1):** Falha no diagnóstico remoto levando à abertura de OS desnecessárias.

> **5 Porquês (Mossoró):** 1) Por que tantas OS *"sem defeito"*? Porque o técnico chega e a fibra local está íntegra. → 2) Por que o cliente reclama de lentidão? Por saturação de porta na OLT em horário de pico. → 3) Por que o N1 abriu OS física? Porque não diferenciou lentidão regional de defeito local. → 4) Por que não diferenciou? Falta de guia integrado ao Zabbix/NOC. → 5) **Causa raiz:** ausência de expansão preventiva de OLT + falta de trava de diagnóstico na KB Salesforce."""),

        code_cell(r'''
rep_exec["regiao"] = np.where(rep_exec["cidade"] == "Mossoró", "Mossoró (RN)", "Demais Cidades")
m_def = (
    rep_exec.groupby(["ano_mes", "regiao"], as_index=False)
    .agg(total=("sem_def_bin", "count"), sem_def=("sem_def_bin", "sum"))
)
m_def["taxa_pct"] = (100.0 * m_def["sem_def"] / m_def["total"]).round(2)

mos_pre = rep_exec[(rep_exec["cidade"] == "Mossoró") & (rep_exec["dt_ab"] < "2026-05-01")]
mos_pos = rep_exec[(rep_exec["cidade"] == "Mossoró") & (rep_exec["dt_ab"] >= "2026-07-01")]
pm1, pm2, zm, x2m, pvm = two_prop_ztest(int(mos_pos["sem_def_bin"].sum()), len(mos_pos), int(mos_pre["sem_def_bin"].sum()), len(mos_pre))
print("=== P4 · OS 'SEM DEFEITO ENCONTRADO' — MOSSORÓ ANTES × DEPOIS DA SATURAÇÃO OLT ===")
print(f"  Mossoró Jan–Abr/26 : {100*pm2:.1f}% ({int(mos_pre['sem_def_bin'].sum()):,} / {len(mos_pre):,})")
print(f"  Mossoró Jul–Nov/26 : {100*pm1:.1f}% ({int(mos_pos['sem_def_bin'].sum()):,} / {len(mos_pos):,})")
print(f"  Teste Z (2 prop.)  : z = {zm:.2f} | χ² = {x2m:.1f} | p-valor {fmt_pval(pvm)}")

print("\n=== P6 · TOP 7 CAUSAS ENCONTRADAS NAS OS DE REPARO EXECUTADAS ===")
print(rep_exec["causa_encontrada"].value_counts().head(7).to_string())

# Inline SVG: Dual line chart Mossoró vs Demais Cidades
piv = m_def.pivot(index="ano_mes", columns="regiao", values="taxa_pct").reset_index().sort_values("ano_mes")
W, H = 900, 315
ml, mr, mt, mb = 60, 30, 74, 52
pw, ph = W - ml - mr, H - mt - mb
max_y = max(piv["Mossoró (RN)"].max(), piv["Demais Cidades"].max()) * 1.15
n = len(piv)
step = pw / (n - 1) if n > 1 else pw
parts = [
    f'<text x="{ml}" y="66" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_RED}">●—</tspan> Mossoró (RN)   <tspan fill="{C_PRIMARY}">●—</tspan> Demais Cidades   <tspan fill="{C_WARM}">--</tspan> Marco 01/05 (Saturação OLT)</text>',
    f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="{C_DARK}"/>',
]
for g in range(5):
    gy = mt + ph - (g / 4.0) * ph
    parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
    parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{max_y*g/4:.0f}%</text>')
x_may = ml + 4 * step
parts.append(f'<line x1="{x_may:.1f}" y1="{mt}" x2="{x_may:.1f}" y2="{mt+ph}" stroke="{C_WARM}" stroke-dasharray="4,3" stroke-width="1.5"/>')
for series, col in (("Mossoró (RN)", C_RED), ("Demais Cidades", C_PRIMARY)):
    pts = [(ml + i * step, mt + ph - (val / max_y) * ph, val, am[5:] + "/26") for i, (am, val) in enumerate(zip(piv["ano_mes"], piv[series]))]
    dp = " ".join(f"{'M' if i==0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _, _) in enumerate(pts))
    parts.append(f'<path d="{dp}" fill="none" stroke="{col}" stroke-width="2.8"/>')
    for x, y, val, lbl in pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{col}" stroke="#FFF" stroke-width="1.4"/>')
        if series == "Mossoró (RN)":
            parts.append(f'<text x="{x:.1f}" y="{y-9:.1f}" text-anchor="middle" font-size="9.2" font-weight="700" fill="{C_RED}">{val:.0f}%</text>')
            parts.append(f'<text x="{x:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="10" fill="{C_DARK}">{lbl}</text>')
show_svg(
    svg_wrap(W, H, "OS 'Sem Defeito Encontrado' · Mossoró vs Demais Cidades (P4 & P6)", f"Após saturação da OLT em 01/05, Mossoró salta de {100*pm2:.1f}% para {100*pm1:.1f}% (p {fmt_pval(pvm)})", "".join(parts)),
    "Figura 3 — Divergência estrutural de OS sem defeito encontrado em Mossoró após maio/2026.",
)
'''),

        md_cell("""## 5. ANALYZE — Problema P8: Churn & Impacto Financeiro em MRR

Quantifica o efeito dos fatores técnicos (**ONT Velox VX-200**, **terceirizada** e **Mossoró**) sobre o cancelamento de clientes e a perda de **Receita Mensal Recorrente (MRR)**."""),

        code_cell(r'''
c_ont = cli_df.groupby("modelo_ont", as_index=False).agg(
    clientes=("canc_bin", "count"),
    cancelados=("canc_bin", "sum"),
    churn_pct=("canc_bin", lambda s: round(100.0 * s.mean(), 2)),
    mrr_perdido=("valor_mensal", lambda s: round(float(s[cli_df.loc[s.index, "canc_bin"] == 1].sum()), 2)),
)
c_cid = cli_df.assign(regiao=np.where(cli_df["cidade"] == "Mossoró", "Mossoró (RN)", "Demais Cidades")).groupby("regiao", as_index=False).agg(
    clientes=("canc_bin", "count"),
    cancelados=("canc_bin", "sum"),
    churn_pct=("canc_bin", lambda s: round(100.0 * s.mean(), 2)),
    mrr_perdido=("valor_mensal", lambda s: round(float(s[cli_df.loc[s.index, "canc_bin"] == 1].sum()), 2)),
)
mrr_total_lost = float(cli_df[cli_df["canc_bin"] == 1]["valor_mensal"].sum())

print("=== P8 · CHURN & MRR PERDIDO POR MODELO DE ONT ===")
print(c_ont.to_string(index=False))
print("\n=== P8 · CHURN & MRR PERDIDO POR REGIÃO ===")
print(c_cid.to_string(index=False))
print("\n=== MOTIVOS DE CANCELAMENTO ===")
print(cli_df[cli_df["canc_bin"] == 1]["motivo_cancelamento"].value_counts().to_string())

cvx = cli_df[cli_df["modelo_ont"] == "Velox VX-200"]
cn2 = cli_df[cli_df["modelo_ont"] == "Nexon N2"]
pc1, pc2, zc, _, pvc = two_prop_ztest(int(cvx["canc_bin"].sum()), len(cvx), int(cn2["canc_bin"].sum()), len(cn2))
print(f"\n[Teste Churn ONT] VX-200 ({100*pc1:.1f}%) vs Nexon N2 ({100*pc2:.1f}%) | RR = {pc1/pc2:.2f}x | p {fmt_pval(pvc)}")
print(f"MRR perdido acumulado (cancelamentos Jan–Nov/26): {fmt_brl(mrr_total_lost)}/mês  |  Receita anualizada em risco: {fmt_brl(mrr_total_lost * 12)}")

# Inline SVG: Churn Rate Comparison
items_ch = [
    ("Nexon N2", float(c_ont[c_ont["modelo_ont"]=="Nexon N2"]["churn_pct"].iloc[0]), C_PRIMARY),
    ("Nexon N1", float(c_ont[c_ont["modelo_ont"]=="Nexon N1"]["churn_pct"].iloc[0]), C_ACCENT),
    ("Velox VX-200", float(c_ont[c_ont["modelo_ont"]=="Velox VX-200"]["churn_pct"].iloc[0]), C_RED),
    ("Demais Cidades", float(c_cid[c_cid["regiao"]=="Demais Cidades"]["churn_pct"].iloc[0]), C_PRIMARY),
    ("Mossoró (RN)", float(c_cid[c_cid["regiao"]=="Mossoró (RN)"]["churn_pct"].iloc[0]), C_WARM),
]
W, H = 900, 290
ml, mr, mt, mb = 60, 30, 70, 52
pw, ph = W - ml - mr, H - mt - mb
max_y = max(v for _, v, _ in items_ch) * 1.2
step = pw / len(items_ch)
parts = [f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="{C_DARK}"/>']
for g in range(5):
    gy = mt + ph - (g / 4.0) * ph
    parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
    parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{max_y*g/4:.0f}%</text>')
for i, (lbl, val, col) in enumerate(items_ch):
    cx = ml + i * step + step / 2
    bh = (val / max_y) * ph
    parts.append(f'<rect x="{cx-42:.1f}" y="{mt+ph-bh:.1f}" width="84" height="{bh:.1f}" fill="{col}" rx="5"/>')
    parts.append(f'<text x="{cx:.1f}" y="{mt+ph-bh-7:.1f}" text-anchor="middle" font-size="11.5" font-weight="800" fill="{C_DARK}">{val:.1f}%</text>')
    parts.append(f'<text x="{cx:.1f}" y="{mt+ph+20}" text-anchor="middle" font-size="10.8" font-weight="600" fill="{C_DARK}">{lbl}</text>')
show_svg(
    svg_wrap(W, H, "Taxa de Churn Acumulada por Equipamento e Região (P8)", f"MRR perdido total: {fmt_brl(mrr_total_lost)}/mês · Velox VX-200 tem RR = {pc1/pc2:.2f}x vs Nexon N2 (p {fmt_pval(pvc)})", "".join(parts)),
    "Figura 4 — Impacto dos desvios técnicos (VX-200 e Mossoró) sobre o cancelamento de clientes.",
)
'''),

        md_cell("""## 6. IMPROVE & CONTROL — Problema P2: Confirmação WhatsApp (`04/08`) & Carta de Controle `p-Chart`

Avalia o impacto real da confirmação de visita técnica via WhatsApp na véspera (implantada em **`04/08/2026`**) sobre as visitas improdutivas (*Cliente ausente*), utilizando uma **Carta de Controle Estatístico de Atributos (`p-Chart`)** com limites históricos pré-melhoria (`p̄`, `UCL`, `LCL`)."""),

        code_cell(r'''
pre = os_df[os_df["dt_ab"] < "2026-08-04"]
pos = os_df[os_df["dt_ab"] >= "2026-08-04"]

pi_pos, pi_pre, z_p2, chi2_p2, pv_p2 = two_prop_ztest(
    int(pos["improd_bin"].sum()), len(pos),
    int(pre["improd_bin"].sum()), len(pre),
)
avoided_visits = len(pos) * (pi_pre - pi_pos)
cost_per_truck_roll = 85.0  # Premissa conservadora operacional (R$ / deslocamento)
est_savings = avoided_visits * cost_per_truck_roll

print("=== IMPROVE · P2 VISITA IMPRODUTIVA (ANTES × DEPOIS DE 04/08/2026) ===")
print(f"  Pré-WhatsApp (01/01–03/08): {100*pi_pre:.2f}% ({int(pre['improd_bin'].sum()):,} / {len(pre):,})")
print(f"  Pós-WhatsApp (04/08–30/11): {100*pi_pos:.2f}% ({int(pos['improd_bin'].sum()):,} / {len(pos):,})")
print(f"  Redução relativa          : -{100*(pi_pre-pi_pos)/pi_pre:.1f}%  |  z = {z_p2:.2f} | p-valor {fmt_pval(pv_p2)}")
print(f"  Visitas improd. evitadas  : ~{avoided_visits:,.0f} deslocamentos | Economia est. (R$ 85/OS): {fmt_brl(est_savings)}")

# Monthly p-Chart using historical (Jan–Jul) baseline control limits
pchart = (
    os_df.groupby("ano_mes", as_index=False)
    .agg(n=("improd_bin", "count"), d=("improd_bin", "sum"))
    .sort_values("ano_mes")
)
pchart["p"] = pchart["d"] / pchart["n"]
hist = pchart[pchart["ano_mes"] <= "2026-07"]
p_bar = hist["d"].sum() / hist["n"].sum()
pchart["ucl"] = (p_bar + 3.0 * np.sqrt(p_bar * (1.0 - p_bar) / pchart["n"])).clip(upper=1.0)
pchart["lcl"] = (p_bar - 3.0 * np.sqrt(p_bar * (1.0 - p_bar) / pchart["n"])).clip(lower=0.0)
pchart["sinal"] = np.where(pchart["p"] < pchart["lcl"], "MELHORIA (< LCL)", np.where(pchart["p"] > pchart["ucl"], "FORA (> UCL)", "Sob controle"))
print("\n=== CONTROL · CARTA p-CHART MENSAL (LIMITES HISTÓRICOS JAN–JUL) ===")
disp_pc = pchart.copy()
for c in ("p", "ucl", "lcl"):
    disp_pc[c] = (100.0 * disp_pc[c]).round(2)
print(disp_pc[["ano_mes", "n", "d", "p", "lcl", "ucl", "sinal"]].to_string(index=False))

# Inline SVG: Statistical p-Chart
W, H = 900, 325
ml, mr, mt, mb = 60, 36, 74, 52
pw, ph = W - ml - mr, H - mt - mb
max_y = max(pchart["ucl"].max(), pchart["p"].max()) * 1.18
n_m = len(pchart)
step = pw / (n_m - 1) if n_m > 1 else pw
parts = [
    f'<text x="{ml}" y="66" font-size="10.5" fill="{C_SLATE}"><tspan fill="{C_PRIMARY}">●—</tspan> Taxa improdutiva (p)   <tspan fill="{C_RED}">--</tspan> UCL / LCL (baseline Jan–Jul)   <tspan fill="{C_DARK}">—</tspan> p̄ histórico ({100*p_bar:.1f}%)</text>',
    f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="{C_DARK}"/>',
]
for g in range(5):
    gy = mt + ph - (g / 4.0) * ph
    parts.append(f'<line x1="{ml}" y1="{gy:.1f}" x2="{ml+pw}" y2="{gy:.1f}" stroke="{C_GRID}"/>')
    parts.append(f'<text x="{ml-8}" y="{gy+4:.1f}" text-anchor="end" font-size="10" fill="{C_SLATE}">{100*max_y*g/4:.0f}%</text>')
ypb = mt + ph - (p_bar / max_y) * ph
parts.append(f'<line x1="{ml}" y1="{ypb:.1f}" x2="{ml+pw}" y2="{ypb:.1f}" stroke="{C_DARK}" stroke-width="1.2" opacity="0.65"/>')
ucl_pts = " ".join(f"{'M' if i==0 else 'L'}{ml+i*step:.1f},{mt+ph-(r['ucl']/max_y)*ph:.1f}" for i, r in pchart.iterrows())
lcl_pts = " ".join(f"{'M' if i==0 else 'L'}{ml+i*step:.1f},{mt+ph-(r['lcl']/max_y)*ph:.1f}" for i, r in pchart.iterrows())
parts.append(f'<path d="{ucl_pts}" fill="none" stroke="{C_RED}" stroke-width="1.4" stroke-dasharray="5,4"/>')
parts.append(f'<path d="{lcl_pts}" fill="none" stroke="{C_RED}" stroke-width="1.4" stroke-dasharray="5,4"/>')
x_aug = ml + 7 * step
parts.append(f'<line x1="{x_aug-12:.1f}" y1="{mt}" x2="{x_aug-12:.1f}" y2="{mt+ph}" stroke="{C_ACCENT}" stroke-dasharray="3,3" stroke-width="1.6"/>')
parts.append(f'<text x="{x_aug-12:.1f}" y="{mt-8}" text-anchor="middle" font-size="9" font-weight="700" fill="{C_PRIMARY}">04/08 WhatsApp</text>')
pts = [(ml + i * step, mt + ph - (r["p"] / max_y) * ph, 100*r["p"], r["ano_mes"][5:] + "/26", r["sinal"]) for i, r in pchart.iterrows()]
dp = " ".join(f"{'M' if i==0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _, _, _) in enumerate(pts))
parts.append(f'<path d="{dp}" fill="none" stroke="{C_PRIMARY}" stroke-width="2.8"/>')
for x, y, val, lbl, sig in pts:
    col = C_ACCENT if "MELHORIA" in sig else C_PRIMARY
    parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.8" fill="{col}" stroke="#FFF" stroke-width="1.5"/>')
    parts.append(f'<text x="{x:.1f}" y="{y-9:.1f}" text-anchor="middle" font-size="9.3" font-weight="700" fill="{C_DARK}">{val:.1f}%</text>')
    parts.append(f'<text x="{x:.1f}" y="{mt+ph+18}" text-anchor="middle" font-size="10" fill="{C_DARK}">{lbl}</text>')
show_svg(
    svg_wrap(W, H, "Carta de Controle Estatístico p-Chart · Visitas Improdutivas (P2)", f"Queda sustentada abaixo do LCL histórico após confirmação via WhatsApp (p {fmt_pval(pv_p2)})", "".join(parts)),
    "Figura 5 — Carta de Controle p-Chart comprovando deslocamento estatístico real após 04/08/2026.",
)
'''),

        md_cell("""## 7. Plano de Controle Black Belt (Matriz DMAIC — Fase *Control*)

| Problema / CTQ | Ação Estruturante | Métrica & Limite de Controle | Frequência | Dono | Plano de Reação |
|---|---|---|---|---|---|
| **P1 · ONT Velox VX-200** | Bloqueio de novas instalações (`01/07`) + troca proativa em clientes com ≥ 2 quedas/30d | Reincidência 30d **≤ 12,0%** | Semanal (Power BI) | Eng. Campo / Compras | Escalonar lote ao fabricante e priorizar OS de substituição |
| **P1 · Terceirizada** | Recertificação técnica em conectorização/emenda + auditoria de 10% das OS concluídas | Reincidência terceirizada **≤ 13,5%** | Quinzenal | Gestor de Campo | Gate de SLA contratual + retenção de pagamento por retrabalho |
| **P2 · Visita Improdutiva** | Manter confirmação ativa por WhatsApp na véspera (`04/08`) | `p-Chart` **≤ 6,5%** (meta 6,0%) | Semanal | WFM / Agendamento | Se 2 semanas > UCL, auditar falha de disparo Blip |
| **P4 & P6 · Mossoró / L1** | Expansão emergencial de OLT + alerta de saturação na **KB Salesforce** antes de abrir OS | OS sem defeito **≤ 15,0%** | Mensal | NOC / Qualidade | Travar abertura de OS física durante alarme de saturação |
| **P8 · Churn Técnico** | Régua preventiva de retenção para base VX-200 e Mossoró + ficha `SC-COMMERCIAL` | Churn mensal **≤ 1,4%** | Mensal | Retenção / CX | Oferta proativa de troca ONT sem fidelidade adicional |"""),
    ]


# ==================== HTML EXPORTER (VERDE CAJUÍ) ====================
def _inline_md(text: str) -> str:
    # Escape HTML first
    t = html.escape(text)
    # Inline code
    code_tokens: list[str] = []

    def _stash_code(m: re.Match[str]) -> str:
        code_tokens.append(f"<code>{m.group(1)}</code>")
        return f"\x00CODE{len(code_tokens)-1}\x00"

    t = re.sub(r"`([^`]+)`", _stash_code, t)
    # Bold & italic
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    # Simple math inline clean display
    t = re.sub(r"\$([^$]+)\$", r'<span class="math">\1</span>', t)
    # Restore code tokens
    for i, tok in enumerate(code_tokens):
        t = t.replace(f"\x00CODE{i}\x00", tok)
    return t


def _render_markdown(md: str, toc: list[tuple[str, str]]) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        # Block math $$...$$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                out.append(f'<div class="math-block">{html.escape(stripped[2:-2].strip())}</div>')
                i += 1
                continue
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().endswith("$$"):
                buf.append(lines[i])
                i += 1
            out.append(f'<div class="math-block">{html.escape(" ".join(buf))}</div>')
            i += 1
            continue
        # Headings
        hm = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            raw_title = hm.group(2).strip()
            slug = re.sub(r"[^a-z0-9]+", "-", raw_title.lower()).strip("-")[:48] or f"sec-{len(toc)}"
            if lvl == 2:
                toc.append((slug, re.sub(r"[`*]", "", raw_title)))
            if lvl == 1:
                # Skip duplicate H1 inside body (hero shows it)
                i += 1
                continue
            out.append(f'<h{lvl} id="{slug}">{_inline_md(raw_title)}</h{lvl}>')
            i += 1
            continue
        # Blockquote
        if stripped.startswith(">"):
            bq = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                bq.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + "<br>".join(_inline_md(x) for x in bq if x) + "</blockquote>")
            continue
        # Table
        if "|" in stripped and i + 1 < len(lines) and re.match(r"^\|?[\s:\-\|]+\|?$", lines[i + 1].strip()):
            hdrs = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows_html = []
            while i < len(lines) and "|" in lines[i].strip():
                cols = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows_html.append("<tr>" + "".join(f"<td>{_inline_md(c)}</td>" for c in cols) + "</tr>")
                i += 1
            out.append(
                '<div class="tbl-wrap"><table><thead><tr>'
                + "".join(f"<th>{_inline_md(h)}</th>" for h in hdrs)
                + "</tr></thead><tbody>"
                + "".join(rows_html)
                + "</tbody></table></div>"
            )
            continue
        # Unordered list
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(f"<li>{_inline_md(re.sub(r'^[-*]\s+', '', lines[i].strip()))}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(f"<li>{_inline_md(re.sub(r'^\d+\.\s+', '', lines[i].strip()))}</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        # Paragraph
        para = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|>|\||\$\$|[-*]\s|\d+\.\s)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{_inline_md(' '.join(para))}</p>")
    return "\n".join(out)


def export_notebook_to_html(nb_path: Path, html_path: Path, badge: str, title: str, subtitle: str) -> None:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    toc: list[tuple[str, str]] = []
    sections_html: list[str] = []

    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            rendered = _render_markdown(src, toc)
            if rendered.strip():
                sections_html.append(f'<section class="md-block">{rendered}</section>')
        elif cell["cell_type"] == "code":
            ec = cell.get("execution_count") or ""
            outs_html: list[str] = []
            for out in cell.get("outputs", []):
                ot = out.get("output_type")
                if ot == "stream":
                    txt = "".join(out.get("text", []))
                    outs_html.append(f'<pre class="stdout">{html.escape(txt)}</pre>')
                elif ot == "display_data":
                    data = out.get("data", {})
                    if "text/html" in data:
                        outs_html.append("".join(data["text/html"]))
            code_block = (
                f'<details class="code-toggle"><summary>Ver código Python [In {ec}]</summary>'
                f'<pre class="code-src">{html.escape(src)}</pre></details>'
            )
            sections_html.append(f'<div class="cell-code">{code_block}{"".join(outs_html)}</div>')

    toc_html = "".join(f'<a href="#{slug}">{html.escape(lbl)}</a>' for slug, lbl in toc)
    gh_nb_url = f"{GITHUB_REPO_URL}/blob/main/cajui_fibra_fase1/cx-quality-analytics/notebooks/{nb_path.name}"

    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · Cajuí Fibra &amp; Móvel</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Montserrat:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-dark: #11302A;
      --bg-dark-2: #163E36;
      --primary: #1F7A6E;
      --accent: #32A89C;
      --warm: #E8924C;
      --surface: #F4F7F6;
      --card: #FFFFFF;
      --ink: #11302A;
      --muted: #4B635E;
      --border: #D5E2DF;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Montserrat', Segoe UI, Arial, sans-serif;
      background: var(--surface);
      color: var(--ink);
      line-height: 1.62;
    }}
    .hero {{
      background: linear-gradient(135deg, var(--bg-dark) 0%, var(--bg-dark-2) 100%);
      color: #F4F7F6;
      padding: 36px 24px 44px;
      border-bottom: 4px solid var(--accent);
    }}
    .wrap {{ max-width: 1080px; margin: 0 auto; }}
    .nav-row {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 22px; }}
    .nav-links {{ display: flex; gap: 10px; flex-wrap: wrap; }}
    .pill {{
      display: inline-flex; align-items: center; gap: 6px;
      font-size: 12px; font-weight: 700; padding: 7px 14px; border-radius: 999px;
      text-decoration: none; color: #9EE3DB; border: 1.5px solid rgba(50,168,156,0.55);
      background: rgba(50,168,156,0.12);
    }}
    .pill:hover {{ background: rgba(50,168,156,0.28); }}
    .badge {{
      display: inline-block; font-size: 11px; font-weight: 700; letter-spacing: 0.08em;
      text-transform: uppercase; color: #FFD1A8; background: rgba(232,146,76,0.16);
      border: 1px solid rgba(232,146,76,0.65); padding: 4px 12px; border-radius: 999px; margin-bottom: 12px;
    }}
    h1 {{ font-family: 'Archivo Black', Arial Black, sans-serif; font-size: clamp(24px, 3.6vw, 36px); line-height: 1.15; letter-spacing: 0.01em; }}
    .hero p {{ margin-top: 10px; color: #CBE0DB; font-size: 15px; max-width: 820px; }}
    .toc {{
      background: #FFFFFF; border: 1px solid var(--border); border-radius: 14px;
      padding: 14px 18px; margin: 26px auto 0; display: flex; gap: 10px 18px; flex-wrap: wrap; align-items: center;
    }}
    .toc strong {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--primary); }}
    .toc a {{ font-size: 12.5px; font-weight: 600; color: var(--bg-dark); text-decoration: none; }}
    .toc a:hover {{ color: var(--primary); text-decoration: underline; }}
    main {{ padding: 20px 24px 60px; }}
    .md-block {{
      background: var(--card); border: 1px solid var(--border); border-radius: 16px;
      padding: 22px 26px; margin-top: 20px;
    }}
    .md-block h2 {{ font-family: 'Archivo Black', sans-serif; font-size: 19px; color: var(--bg-dark); margin-bottom: 12px; padding-bottom: 8px; border-bottom: 2px solid #E3ECE9; }}
    .md-block h3 {{ font-size: 15.5px; font-weight: 800; color: var(--primary); margin: 14px 0 8px; }}
    .md-block p {{ font-size: 14px; color: #243E39; margin: 8px 0; }}
    .md-block ul, .md-block ol {{ margin: 8px 0 8px 22px; font-size: 14px; color: #243E39; }}
    .md-block li {{ margin: 4px 0; }}
    .md-block blockquote {{
      background: #EEF6F4; border-left: 4px solid var(--primary); border-radius: 8px;
      padding: 12px 16px; margin: 10px 0; font-size: 13.5px; color: #193A34;
    }}
    .md-block code {{
      font-family: Consolas, monospace; font-size: 12.5px; background: #E7F0EE;
      color: var(--bg-dark); padding: 1px 6px; border-radius: 5px;
    }}
    .math {{ font-family: Consolas, monospace; font-size: 13px; color: var(--primary); font-weight: 600; }}
    .math-block {{
      background: #F4F8F7; border: 1px dashed var(--accent); border-radius: 10px;
      padding: 10px 14px; margin: 10px 0; font-family: Consolas, monospace; font-size: 13.5px; text-align: center;
    }}
    .tbl-wrap {{ overflow-x: auto; margin: 12px 0; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th {{ background: var(--bg-dark); color: #F4F7F6; text-align: left; padding: 9px 11px; font-weight: 700; }}
    td {{ padding: 8px 11px; border-bottom: 1px solid #E3ECE9; color: #243E39; }}
    tr:nth-child(even) td {{ background: #F9FCFB; }}
    .cell-code {{ margin-top: 14px; }}
    details.code-toggle {{
      background: #FFFFFF; border: 1px solid var(--border); border-radius: 12px; margin-bottom: 8px;
    }}
    details.code-toggle summary {{
      cursor: pointer; padding: 9px 14px; font-size: 12px; font-weight: 700; color: var(--primary);
      user-select: none; list-style: none;
    }}
    details.code-toggle summary::-webkit-details-marker {{ display: none; }}
    details.code-toggle summary::before {{ content: "▸ "; color: var(--warm); }}
    details.code-toggle[open] summary::before {{ content: "▾ "; }}
    pre.code-src {{
      background: #0F2622; color: #D8ECE7; padding: 14px 16px; border-radius: 0 0 12px 12px;
      overflow-x: auto; font-family: Consolas, monospace; font-size: 12px; line-height: 1.5;
    }}
    pre.stdout {{
      background: #FFFFFF; border: 1px solid #CBDCD8; border-left: 4px solid var(--accent);
      border-radius: 10px; padding: 14px 16px; overflow-x: auto;
      font-family: Consolas, monospace; font-size: 12px; line-height: 1.48; color: #16302B;
    }}
    footer {{
      background: var(--bg-dark); color: #BFE0DA; padding: 24px; text-align: center; font-size: 12.5px;
    }}
    footer a {{ color: #9EE3DB; text-decoration: none; font-weight: 600; }}
    @media (max-width: 640px) {{
      .hero {{ padding: 28px 16px 34px; }}
      main {{ padding: 14px 16px 46px; }}
      .md-block {{ padding: 18px 16px; }}
    }}
  </style>
</head>
<body>
  <header class="hero">
    <div class="wrap">
      <div class="nav-row">
        <a href="../../../../index.html" style="text-decoration:none">
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 330 84" width="160" height="40" role="img" aria-label="Cajuí Fibra">
            <g transform="translate(0 4)">
              <ellipse cx="30" cy="27" rx="21" ry="19" fill="#32A89C"/>
              <path d="M41 12c5-4 11-3 13 1" fill="none" stroke="#32A89C" stroke-width="3" stroke-linecap="round"/>
              <path d="M17 52c2-6 9-7 13-3 4-4 11-3 13 3 2 8-6 14-13 14s-15-6-13-14z" fill="#E8924C"/>
            </g>
            <text x="66" y="56" font-family="Archivo Black, Arial Black, sans-serif" font-size="36" fill="#F4F7F6">cajuí</text>
            <text x="194" y="56" font-family="Montserrat, Arial, sans-serif" font-weight="700" font-size="15" letter-spacing="4" fill="#32A89C">FIBRA</text>
          </svg>
        </a>
        <div class="nav-links">
          <a class="pill" href="../../../../index.html">← Hub Cajuí</a>
          <a class="pill" href="{gh_nb_url}" target="_blank" rel="noopener">Abrir .ipynb no GitHub</a>
        </div>
      </div>
      <span class="badge">{html.escape(badge)}</span>
      <h1>{html.escape(title)}</h1>
      <p>{html.escape(subtitle)}</p>
    </div>
  </header>
  <main>
    <div class="wrap">
      <nav class="toc"><strong>Navegação:</strong>{toc_html}</nav>
      {"".join(sections_html)}
    </div>
  </main>
  <footer>
    <div class="wrap">
      Jesica Sousa · Projeto Cajuí Fibra &amp; Cajuí Móvel (100% fictício, dados sintéticos LGPD) ·
      <a href="../../../../index.html">Voltar ao Hub</a> ·
      <a href="{GITHUB_REPO_URL}" target="_blank" rel="noopener">GitHub</a>
    </div>
  </footer>
</body>
</html>
"""
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(doc, encoding="utf-8")


def main() -> None:
    NOTEBOOKS_DIR.mkdir(parents=True, exist_ok=True)
    HTML_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build & Execute Notebook 01
    nb1_path = NOTEBOOKS_DIR / "01_Panorama_CX_Pareto_PDCA.ipynb"
    nb1 = execute_notebook(build_notebook_01_cells(), "nb01")
    nb1_path.write_text(json.dumps(nb1, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Executed & saved: {nb1_path} ({len(nb1['cells'])} cells)")

    # 2. Build & Execute Notebook 02
    nb2_path = NOTEBOOKS_DIR / "02_DMAIC_BlackBelt_Reincidencia_Tecnica.ipynb"
    nb2 = execute_notebook(build_notebook_02_cells(), "nb02")
    nb2_path.write_text(json.dumps(nb2, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Executed & saved: {nb2_path} ({len(nb2['cells'])} cells)")

    # 3. Export all 3 notebooks to standalone HTML (Verde Cajuí)
    exports = [
        (
            nb1_path,
            HTML_OUT_DIR / "01_Panorama_CX_Pareto_PDCA.html",
            "Notebook 01 · CX & PDCA",
            "Panorama de CX, Pareto 80/20, PDCA (P3) & Bot Caju (P5)",
            "Diagnóstico de 403.281 atendimentos (Jan–Nov/2026) + trajetória Out→Nov→Dez/2026 dos 240 operadores com testes estatísticos e gráficos SVG.",
        ),
        (
            nb2_path,
            HTML_OUT_DIR / "02_DMAIC_BlackBelt_Reincidencia_Tecnica.html",
            "Notebook 02 · DMAIC Black Belt",
            "Reincidência Técnica, Mossoró (OLT), Churn & Controle p-Chart",
            "Estudo Lean Six Sigma completo sobre 76.016 OS e 85.564 clientes: DPMO, Nível Sigma, RR/OR, Teste Z, χ², MRR perdido e Plano de Controle.",
        ),
        (
            NOTEBOOKS_DIR / "03_MSA_Kappa_Eval_Harness_IA.ipynb",
            HTML_OUT_DIR / "03_MSA_Kappa_Eval_Harness_IA.html",
            "Notebook 03 · MSA Kappa & QA de IA",
            "MSA / Calibração COPC (Cohen's Kappa) & Eval Harness de IA",
            "Confiabilidade entre Humano × IA × Gabarito (P7), evolução v1→v2 de Gemini/Offline em 6 baselines e avaliação RAG Recall@1/MRR = 1,000.",
        ),
    ]
    for src_nb, dst_html, badge, title, sub in exports:
        export_notebook_to_html(src_nb, dst_html, badge, title, sub)
        print(f"Exported HTML: {dst_html} ({dst_html.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
