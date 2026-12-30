"""
Generates the Master Raw Data Workbook & CSV Mirrors for Cajuí Fibra & Cajuí Móvel:
  Output Excel: `dados_brutos/Matriz_Colaboradores_e_KPIs_Cajui.xlsx`
    1. Matriz_Colaboradores       (All 650 employees: CPF, matrícula, nome, e-mail, supervisor, coordenador, gerente, diretor, tempo de empresa, horários, site)
    2. Operadores_Telemarketing   (All 240 L1/L2/L3 operators correlated 1:1 with NR-17 40-min breaks 10+20+10, avg login time, site/location, strict channel exclusivity)
    3. KPIs_12_Meses_Operadores   (12 months Jan–Dec/2026 of all KPIs respecting admission date & real 2026 Cajuí timeline + correlated mathematically)
    4. KPIs_Semanais_Nov_Dez      (4 weeks of Nov/2026 + 5 weeks of Dec/2026 up to Dec 30, mathematically reconciled with Nov & Dec monthly KPIs)
    5. Resumo_e_Correlacoes       (Executive validation summary, channel exclusivity proof, NR-17 check, real Pearson r correlations & monthly/weekly rollups)

  Output CSV mirrors (UTF-8-SIG for Power BI / SQL / Salesforce):
    - `dados_brutos/matriz_colaboradores_cajui.csv`
    - `dados_brutos/operadores_telemarketing_cajui.csv`
    - `dados_brutos/kpis_12_meses_operadores_cajui.csv`
    - `dados_brutos/kpis_semanais_nov_dez_cajui.csv`
"""

from __future__ import annotations

import csv
import math
import random
import sqlite3
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_employees_roster import write_xlsx_stdlib

ROOT_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = ROOT_DIR.parent.parent
ROSTER_CSV = WORKSPACE_ROOT / "funcionarios_cajui.csv"
KPI_CSV = ROOT_DIR / "data" / "kpi_operadores_cajui.csv"
DB_PATH = ROOT_DIR / "data" / "cajui_qa_portal.db"
OUT_DIR = WORKSPACE_ROOT / "dados_brutos"
OUT_XLSX = OUT_DIR / "Matriz_Colaboradores_e_KPIs_Cajui.xlsx"

REF_DATE = date(2026, 12, 30)
RNG = random.Random(20261230)


def generate_valid_cpf(rng: random.Random, used: set[str]) -> str:
    """Generates a 100% synthetic, mathematically valid Brazilian CPF (Mod-11 digits)."""
    while True:
        digits = [rng.randint(0, 9) for _ in range(9)]
        if len(set(digits)) == 1:
            continue
        s1 = sum(d * w for d, w in zip(digits, range(10, 1, -1)))
        d1 = 0 if (s1 % 11) < 2 else (11 - (s1 % 11))
        digits.append(d1)
        s2 = sum(d * w for d, w in zip(digits, range(11, 1, -1)))
        d2 = 0 if (s2 % 11) < 2 else (11 - (s2 % 11))
        digits.append(d2)
        cpf = f"{digits[0]}{digits[1]}{digits[2]}.{digits[3]}{digits[4]}{digits[5]}.{digits[6]}{digits[7]}{digits[8]}-{digits[9]}{digits[10]}"
        if cpf not in used:
            used.add(cpf)
            return cpf


def tenure_from_admission(adm_str: str) -> tuple[int, str, str]:
    """Returns (months_tenure, readable_text, seniority_band) relative to 2026-12-30."""
    try:
        adm = datetime.strptime(adm_str[:10], "%Y-%m-%d").date()
    except Exception:
        adm = date(2025, 6, 1)
    days = max(1, (REF_DATE - adm).days)
    months = max(1, round(days / 30.4375))
    yrs, rem_m = divmod(months, 12)
    if yrs == 0:
        txt = f"{rem_m} mês" if rem_m == 1 else f"{rem_m} meses"
    elif rem_m == 0:
        txt = f"{yrs} ano" if yrs == 1 else f"{yrs} anos"
    else:
        y_lbl = "ano" if yrs == 1 else "anos"
        m_lbl = "mês" if rem_m == 1 else "meses"
        txt = f"{yrs} {y_lbl} e {rem_m} {m_lbl}"

    if months < 3:
        band = "Novato (<3m)"
    elif months < 6:
        band = "Júnior (3–6m)"
    elif months < 18:
        band = "Pleno (6–18m)"
    else:
        band = "Sênior (>18m)"
    return months, txt, band


def resolve_hierarchy_managers(row: dict) -> tuple[str, str, str, str]:
    """Returns (supervisor, coordenador, gerente, diretor) accurately aligned with Cajuí org chart."""
    area = row.get("area", "")
    setor = row.get("setor", "")
    nivel = row.get("nivel", "")
    sup = row.get("supervisor", "") or "—"
    coord = row.get("coordenador", "") or "—"

    if nivel == "Diretoria":
        return ("Conselho Executivo", "Conselho Executivo", "Conselho Executivo", row["nome_completo"])
    if row["id_funcionario"] == "GER01":
        return ("Fábio Henrique Santos Cavalcante", "—", row["nome_completo"], "Fábio Henrique Santos Cavalcante")
    if area in ("Atendimento (L1, L2 e L3)", "Supervisão de atendimento", "Qualidade", "Planejamento e treinamento", "Gerência e coordenações do atendimento"):
        gerente = "Yasmin Raquel Maia Barbosa"
        diretor = "Fábio Henrique Santos Cavalcante"
        if row["id_funcionario"].startswith("COR"):
            coord = row["nome_completo"]
            sup = gerente
        return (sup, coord, gerente, diretor)
    if area in ("NOC e engenharia de rede", "TI, dados e produto"):
        gerente = "Gerência de Engenharia & TI · Rafael Nogueira"
        diretor = "Jeferson Medeiros Monteiro"
        return (sup, coord, gerente, diretor)
    if area in ("Técnicos de campo", "Técnicos terceirizados (Fibra Rápida Serviços)", "Gestão, despacho e estoque de campo"):
        gerente = "Gerência de Operações de Campo · Thiago Vasconcelos"
        diretor = "Fábio Henrique Santos Cavalcante"
        return (sup, coord, gerente, diretor)
    if area in ("Lojas e vendas externas", "Marketing"):
        gerente = "Gerência Comercial & Marca · Camila Mendonça"
        diretor = "Helena Regina Araújo Benevides"
        return (sup, coord, gerente, diretor)
    # Administrativo, financeiro, RH e jurídico
    gerente = "Gerência Corporativa & Gente · Patrícia Alencar"
    diretor = "Raquel Freitas Nascimento"
    return (sup, coord, gerente, diretor)


def resolve_schedule(row: dict) -> tuple[str, str, str, str]:
    """Returns (escala, horario_entrada, horario_saida, jornada_diaria)."""
    area = row.get("area", "")
    setor = row.get("setor", "")
    turno = row.get("turno", "")

    if area in ("Atendimento (L1, L2 e L3)", "Supervisão de atendimento"):
        if "Suporte" in setor:
            if "Manh" in turno:
                return ("6x1 (Escala Telemarketing)", "07:00", "13:20", "06:20")
            if "Tarde" in turno:
                return ("6x1 (Escala Telemarketing)", "12:40", "19:00", "06:20")
            return ("6x1 (Escala Telemarketing)", "16:40", "23:00", "06:20")
        if "Manh" in turno:
            return ("6x1 (Escala Telemarketing)", "08:00", "14:20", "06:20")
        if "Tarde" in turno:
            return ("6x1 (Escala Telemarketing)", "13:40", "20:00", "06:20")
        return ("6x1 (Escala Telemarketing)", "16:40", "23:00", "06:20")

    if area == "NOC e engenharia de rede":
        if "Noite" in turno or "Madrug" in turno:
            return ("12x36 (Plantão NOC)", "19:00", "07:00", "12:00")
        return ("12x36 (Plantão NOC)", "07:00", "19:00", "12:00")

    if area in ("Técnicos de campo", "Técnicos terceirizados (Fibra Rápida Serviços)", "Lojas e vendas externas"):
        if "Tarde" in turno:
            return ("6x1 (Campo/Comercial)", "12:00", "20:20", "07:20")
        return ("6x1 (Campo/Comercial)", "08:00", "17:00", "08:00")

    return ("5x2 (Seg–Sex)", "08:30", "18:18", "08:48")


def add_minutes(hhmm: str, mins: int) -> str:
    h, m = map(int, hhmm.split(":"))
    dt = datetime(2026, 12, 30, h, m) + timedelta(minutes=mins)
    return dt.strftime("%H:%M")


def compute_nr17_breaks(entry_hhmm: str, wave_idx: int) -> tuple[str, str, str, int]:
    """
    Brazilian NR-17 Anexo II (Telemarketing 6h20 shift):
      - 2 rest breaks of 10 minutes (after 1st hour and before last hour)
      - 1 meal/snack break of 20 minutes (around mid-shift)
      Total = EXACTLY 40 minutes!
    Staggered in 4 waves (0, +15, +30, +45 min) per team so queue SLA never drops.
    """
    offset = (wave_idx % 4) * 15
    p1_start = add_minutes(entry_hhmm, 75 + offset)   # ~1h15 to 2h00 after login
    p1_end = add_minutes(p1_start, 10)
    lm_start = add_minutes(entry_hhmm, 170 + offset)  # ~2h50 to 3h35 after login
    lm_end = add_minutes(lm_start, 20)
    p2_start = add_minutes(entry_hhmm, 275 + offset)  # ~4h35 to 5h20 after login (well before 6h20 exit)
    p2_end = add_minutes(p2_start, 10)
    return (f"{p1_start}–{p1_end}", f"{lm_start}–{lm_end}", f"{p2_start}–{p2_end}", 40)


def assign_operator_site_and_regime(op_row: dict, idx_in_sup: int, months_tenure: int) -> tuple[str, str, str, str, str]:
    """
    Credible multi-site Nordeste operation consistent with Cajuí expansion:
      - Site Matriz Fortaleza · Torre Aldeota (CE): ~60% (Headquarters)
      - Site Hub Recife · Empresarial Boa Viagem (PE): ~24% (Regional Hub opened 2024)
      - Site Hub Natal · Polo Tirol / RN: ~16% (Regional Hub RN)
    Regime:
      - Novatos (<3m): 100% Presencial (onboarding acompanhado)
      - Voz L1: Presencial (~80%) ou Híbrido (~20% sêniores/plenos)
      - Digital / L2 / L3: Presencial, Híbrido ou Home Office Estruturado (plenos/sêniores)
    """
    setor = op_row["setor"]
    canal = op_row["canal_principal"]
    sup = op_row["supervisor"]

    # Keep supervisors largely clustered by primary site for operational realism
    recife_sups = {"Eduarda Raquel Matos Sampaio", "Marcos Eduardo Almeida Sampaio", "Mariana Gabriele Barbosa Pinheiro", "Carlos Luiz Silva Moura"}
    rn_sups = {"Gustavo Paulo Almeida Souza", "Daniel José Carvalho Souza", "Letícia Luíza Lima Holanda"}

    if sup in recife_sups:
        site_code, unit_loc, city, uf = ("Site Hub Recife (PE)", "Empresarial Boa Viagem · Ala CX (Recife/PE)", "Recife", "PE")
    elif sup in rn_sups:
        site_code, unit_loc, city, uf = ("Site Hub Natal / RN", "Polo Tecnológico Tirol · Central RN (Natal/RN)", "Natal", "RN")
    else:
        site_code, unit_loc, city, uf = ("Site Matriz Fortaleza (CE)", "Sede Cajuí · Torre Aldeota, 4º–6º Andar (Fortaleza/CE)", "Fortaleza", "CE")

    if months_tenure < 3:
        regime = "Presencial"
    elif canal in ("Ouvidoria", "Backoffice") and months_tenure >= 10 and (idx_in_sup % 3 == 0):
        regime = "Home Office"
        unit_loc = f"Home Office Estruturado · Vinculado ao {site_code}"
    elif canal == "Digital" and months_tenure >= 8 and (idx_in_sup % 4 == 0):
        regime = "Home Office"
        unit_loc = f"Home Office Estruturado · Vinculado ao {site_code}"
    elif months_tenure >= 6 and (idx_in_sup % 3 == 1):
        regime = "Híbrido (3x2)"
    else:
        regime = "Presencial"

    return (site_code, unit_loc, f"{city} - {uf}", uf, regime)


def assign_exclusive_channel(op_row: dict, idx_in_group: int) -> tuple[str, str, str, str]:
    """
    STRICT channel exclusivity (Voice NEVER does Chat; Digital NEVER does Voice; L3 strictly critical channels):
      Returns (nivel_atendimento, modalidade_atendimento, canal_exclusivo, tipo_fluxo)
    """
    setor = op_row["setor"]
    raw_c = op_row["canal_principal"]

    if "Ouvidoria" in setor or raw_c == "Ouvidoria":
        sub = "Reclame Aqui & Consumidor.gov" if (idx_in_group % 2 == 0) else "Anatel & Procon (Regulatório)"
        return ("L3 (Ouvidoria)", "Canais Críticos L3", sub, "Crítico / Regulatório")

    if "L2" in setor or raw_c == "Backoffice":
        spec = ("Backoffice L2 · Suporte Técnico Avançado", "Backoffice L2 · Financeiro & Estornos", "Backoffice L2 · Retenção Complexa")[idx_in_group % 3]
        return ("L2 (Backoffice)", "Backoffice L2", spec, "Backoffice (Fila Interna)")

    if raw_c == "Voz":
        fluxo = "Misto (Receptivo + Ativo Olos)" if ("Vendas" in setor or "Retenção" in setor) else "Receptivo (0800)"
        return ("L1 (Linha de Frente)", "Voz (Exclusivo)", "Telefone 0800 (Genesys Cloud)", fluxo)

    # Digital L1 (strictly no Voice!)
    if "Financeiro" in setor:
        ch = "WhatsApp (Blip)" if (idx_in_group % 9 < 5) else ("Chat Site/App (Blip)" if (idx_in_group % 9 < 7) else "E-mail Financeiro (Salesforce)")
    elif "Suporte" in setor:
        ch = "WhatsApp (Blip)" if (idx_in_group % 3 < 2) else "Chat Site/App (Blip)"
    else:
        ch = "WhatsApp (Blip)" if (idx_in_group % 4 < 3) else "Chat Site/App (Blip)"
    fluxo = "Misto (Digital)" if ("Vendas" in setor or "Retenção" in setor) else "Receptivo (Digital)"
    return ("L1 (Linha de Frente)", "Digital (Exclusivo Chat/WhatsApp)", ch, fluxo)


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return 0.0
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return round(num / (dx * dy), 3) if dx > 0 and dy > 0 else 0.0


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    roster_rows = list(csv.DictReader(ROSTER_CSV.open("r", encoding="utf-8-sig")))

    # Load existing Nov/2026 KPI baseline per operator so 2026-11 matches kpi_operadores_cajui.csv closely
    kpi_nov_map: dict[str, dict] = {}
    if KPI_CSV.exists():
        for kr in csv.DictReader(KPI_CSV.open("r", encoding="utf-8-sig")):
            kpi_nov_map[kr["id_funcionario"].strip().upper()] = kr

    # Load real QA Portal evaluations by agent & month/week to anchor Set–Dez/2026
    portal_qa_month: dict[tuple[str, str], list[tuple[float, int]]] = {}
    portal_qa_week: dict[tuple[str, str], list[tuple[float, int]]] = {}
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            for eid, dt, sc, ncg in conn.execute("SELECT upper(agent_employee_id), contact_date, final_score, is_zeroed_ncg FROM evaluations").fetchall():
                ym = str(dt or "")[:7]
                portal_qa_month.setdefault((eid, ym), []).append((float(sc), int(ncg or 0)))
                if ym == "2026-12" and len(str(dt)) >= 10:
                    d_num = int(str(dt)[8:10]) if str(dt)[8:10].isdigit() else 28
                    wk = "2026-12-S1" if d_num <= 7 else ("2026-12-S2" if d_num <= 14 else ("2026-12-S3" if d_num <= 21 else ("2026-12-S4" if d_num <= 28 else "2026-12-S5")))
                    portal_qa_week.setdefault((eid, wk), []).append((float(sc), int(ncg or 0)))

    used_cpfs: set[str] = set()
    sup_wave_counter: dict[str, int] = {}
    ch_group_counter: dict[tuple[str, str], int] = {}

    matrix_rows: list[dict] = []
    operator_rows: list[dict] = []
    op_meta_by_id: dict[str, dict] = {}

    for r in roster_rows:
        eid = r["id_funcionario"].strip().upper()
        cpf = generate_valid_cpf(RNG, used_cpfs)
        months_t, tenure_txt, seniority = tenure_from_admission(r["data_admissao"])
        sup, coord, gerente, diretor = resolve_hierarchy_managers(r)
        escala, h_in, h_out, jornada = resolve_schedule(r)

        is_op = eid.startswith("AG")
        if is_op:
            idx_sup = sup_wave_counter.get(sup, 0)
            sup_wave_counter[sup] = idx_sup + 1
            site_code, unit_loc, city_uf, uf, regime = assign_operator_site_and_regime(r, idx_sup, months_t)
            gk = (r["setor"], r["canal_principal"])
            g_idx = ch_group_counter.get(gk, 0)
            ch_group_counter[gk] = g_idx + 1
            lvl_at, modal_at, canal_excl, tipo_fluxo = assign_exclusive_channel(r, g_idx)

            # Login adherence: seniors/high-QA log on time (-3..+1 min), lower adherence (+1..+6 min)
            kb = kpi_nov_map.get(eid, {})
            base_qa_nov = float(kb.get("nota_qa", 86.0))
            base_csat_nov = float(kb.get("csat", 3.65))
            base_rec_nov = float(kb.get("recontato_24h_pct", 4.5))
            base_rep7_nov = float(kb.get("rechamada_7d_pct", 21.5))
            base_tma_nov = float(kb.get("tma_seg", 516))
            base_tph_nov = float(kb.get("tph", 3.56))
            base_l2_nov = float(kb.get("escalonamento_l2_pct", 6.8))
            quartil_nov = kb.get("quartil_fcr", "Q2")

            # Average login offset correlated with quality/adherence
            log_delta = RNG.randint(-3, 1) if base_qa_nov >= 90 else (RNG.randint(-1, 3) if base_qa_nov >= 80 else RNG.randint(1, 6))
            avg_log = add_minutes(h_in, log_delta)
            p1, p_lanche, p2, total_p = compute_nr17_breaks(h_in, idx_sup)

            op_rec = {
                "id_funcionario": eid,
                "matricula": r["matricula"],
                "cpf": cpf,
                "nome_completo": r["nome_completo"],
                "email_institucional": r["email_institucional"],
                "cargo": r["cargo"],
                "setor": r["setor"],
                "nivel_atendimento": lvl_at,
                "supervisor": sup,
                "coordenador": coord,
                "gerente": gerente,
                "data_admissao": r["data_admissao"],
                "tempo_empresa_meses": months_t,
                "faixa_senioridade": seniority,
                "site_operacao": site_code,
                "local_unidade": unit_loc,
                "cidade_base": city_uf,
                "estado_uf": uf,
                "regime_trabalho": regime,
                "turno": r["turno"],
                "escala": escala,
                "horario_entrada": h_in,
                "horario_saida": h_out,
                "hora_log_media": avg_log,
                "desvio_log_min": log_delta,
                "pausa_1_10min": p1,
                "pausa_lanche_20min": p_lanche,
                "pausa_2_10min": p2,
                "total_pausas_min": total_p,
                "modalidade_atendimento": modal_at,
                "canal_exclusivo": canal_excl,
                "tipo_fluxo": tipo_fluxo,
                "quartil_atual_bpo": quartil_nov,
                "perfil_correlacao_kpi": kb.get("perfil_correlacao", "Operação regular"),
            }
            operator_rows.append(op_rec)
            op_meta_by_id[eid] = {
                **op_rec,
                "_qa_nov": base_qa_nov,
                "_csat_nov": base_csat_nov,
                "_rec_nov": base_rec_nov,
                "_rep7_nov": base_rep7_nov,
                "_tma_nov": base_tma_nov,
                "_tph_nov": base_tph_nov,
                "_l2_nov": base_l2_nov,
                "_admissao_ym": r["data_admissao"][:7],
                "_skill_bias": (base_qa_nov - 86.0) / 15.0,
            }
            mat_site, mat_unit, mat_city, mat_uf, mat_regime, mat_canal = site_code, unit_loc, city_uf, uf, regime, canal_excl
        else:
            city_raw = r.get("cidade_base") or "Fortaleza - CE"
            uf = city_raw.split("-")[-1].strip() if "-" in city_raw else "CE"
            if "Campo" in r["area"] or "Técnico" in r["area"] or "terceirizados" in r["area"].lower():
                mat_site = f"Base de Campo · {city_raw}"
                mat_unit = f"Unidade Operacional FTTH ({city_raw})"
                mat_regime = "Campo Externo"
            elif "Lojas" in r["area"]:
                mat_site = f"Loja Regional · {city_raw}"
                mat_unit = f"Loja / Equipe PAP ({city_raw})"
                mat_regime = "Presencial (Loja/PAP)"
            elif r["area"] in ("TI, dados e produto", "Marketing", "Qualidade", "Planejamento e treinamento"):
                mat_site = "Site Matriz Fortaleza (CE)"
                mat_unit = "Sede Cajuí · Torre Aldeota (Fortaleza/CE)"
                mat_regime = "Híbrido (3x2)"
            else:
                mat_site = "Site Matriz Fortaleza (CE)"
                mat_unit = "Sede Cajuí · Torre Aldeota (Fortaleza/CE)"
                mat_regime = "Presencial"
            mat_city, mat_uf = city_raw, uf
            mat_canal = r.get("canal_principal") or "N/A"

        matrix_rows.append({
            "id_funcionario": eid,
            "matricula": r["matricula"],
            "cpf": cpf,
            "nome_completo": r["nome_completo"],
            "login": r["login"],
            "email_institucional": r["email_institucional"],
            "cargo": r["cargo"],
            "area": r["area"],
            "setor": r["setor"],
            "nivel": r["nivel"],
            "supervisor": sup,
            "coordenador": coord,
            "gerente": gerente,
            "diretor": diretor,
            "data_admissao": r["data_admissao"],
            "tempo_empresa_meses": months_t,
            "tempo_empresa_texto": tenure_txt,
            "turno": r["turno"],
            "escala": escala,
            "horario_entrada": h_in,
            "horario_saida": h_out,
            "jornada_diaria": jornada,
            "site_operacao": mat_site,
            "local_unidade": mat_unit,
            "cidade_base": mat_city,
            "estado_uf": mat_uf,
            "regime_trabalho": mat_regime,
            "canal_principal": mat_canal,
            "vinculo": r["vinculo"],
            "status": r["status"],
        })

    # ==================== ABA 3 & ABA 4: 12 MONTHS (JAN–DEC/2026) + WEEKLY (4 WKS NOV + 5 WKS DEC) ====================
    # Challenging, realistic 2026 operational curve with clear problems to solve (PDCA / DMAIC / COPC):
    #   - Jan/Fev: Base inicial mais controlada
    #   - Mar/Abr: Choque 1 (Migração cobrança + Lançamento Cajuí Móvel)
    #   - Mai/Jun: Choque 2 (Saturação OLT Mossoró + Lote ONT Velox VX-200)
    #   - Jul/Set: Alívio parcial pós WhatsApp confirmação (04/08)
    #   - Out/26 : VALE CRÍTICO (pico 116,9k contatos + turmas novas sem calibração — tudo bem abaixo da meta!)
    #   - Nov/26 : REAÇÃO (início KB Salesforce 73 artigos + Portal QA — melhora clara sobre Outubro, ainda distante da meta)
    #   - Dez/26 : AVANÇO GRADUAL (continua melhorando semana a semana, mantendo desafios reais frente às metas!)
    MONTH_SPECS = [
        ("2026-01", "Jan/26", 22, +3.5, +0.22, -0.8, -45, 0.80),
        ("2026-02", "Fev/26", 20, +2.0, +0.14, -0.4, -32, 0.78),
        ("2026-03", "Mar/26", 22, -6.5, -0.42, +2.3, +45, 1.05),
        ("2026-04", "Abr/26", 21, -8.5, -0.52, +2.8, +58, 1.04),
        ("2026-05", "Mai/26", 22, -7.8, -0.48, +2.9, +62, 1.00),
        ("2026-06", "Jun/26", 22, -8.8, -0.55, +3.1, +68, 1.06),
        ("2026-07", "Jul/26", 23, -6.0, -0.35, +2.2, +42, 1.08),
        ("2026-08", "Ago/26", 22, -4.5, -0.25, +1.7, +30, 1.09),
        ("2026-09", "Set/26", 22, -5.2, -0.30, +1.9, +36, 1.10),
        ("2026-10", "Out/26", 23, -11.5, -0.68, +3.0, +72, 1.16),
        ("2026-11", "Nov/26", 21, -6.2, -0.34, +1.9, +44, 1.12),
        ("2026-12", "Dez/26", 22, -2.5, -0.14, +1.2, +26, 1.15),
    ]

    NOV_WEEKS = [
        ("2026-11", "Nov/26", "2026-11-S1", "Sem 1 (01/11 a 07/11)", 6, -2.4, -0.12, +0.45, +16),
        ("2026-11", "Nov/26", "2026-11-S2", "Sem 2 (08/11 a 14/11)", 5, -0.8, -0.04, +0.15, +6),
        ("2026-11", "Nov/26", "2026-11-S3", "Sem 3 (15/11 a 21/11)", 5, +1.1, +0.05, -0.20, -8),
        ("2026-11", "Nov/26", "2026-11-S4", "Sem 4 (22/11 a 30/11)", 5, +2.1, +0.11, -0.40, -14),
    ]
    DEC_WEEKS = [
        ("2026-12", "Dez/26", "2026-12-S1", "Sem 1 (01/12 a 07/12)", 6, -1.6, -0.08, +0.28, +12),
        ("2026-12", "Dez/26", "2026-12-S2", "Sem 2 (08/12 a 14/12)", 5, -0.6, -0.03, +0.10, +4),
        ("2026-12", "Dez/26", "2026-12-S3", "Sem 3 (15/12 a 21/12)", 5, +0.5, +0.02, -0.08, -3),
        ("2026-12", "Dez/26", "2026-12-S4", "Sem 4 (22/12 a 28/12)", 4, +1.0, +0.05, -0.16, -6),
        ("2026-12", "Dez/26", "2026-12-S5", "Sem 5 (29/12 a 30/12 · Parcial)", 2, +1.4, +0.07, -0.24, -10),
    ]

    monthly_rows: list[dict] = []
    weekly_rows: list[dict] = []

    def build_kpi_record(op: dict, qa: float, rec24: float, tma: float, days_worked: int, vol_mult: float, qtd_mon: int, ncg_cnt: int) -> dict:
        """Mathematically correlates EVERY KPI from latent operational quality (qa, rec24, tma) & channel."""
        is_voice = "Voz" in op["modalidade_atendimento"]
        is_dig = "Digital" in op["modalidade_atendimento"]
        is_l2 = "L2" in op["nivel_atendimento"]
        is_l3 = "L3" in op["nivel_atendimento"]
        setor = op["setor"]

        # Strong realistic correlation: lower Recontato 24h & higher QA -> higher CSAT, FCR & NPS!
        # Calibrated to create real operational challenges (CSAT ~2.9 in Oct -> ~3.26 in Nov -> ~3.48 in Dec vs target 4.0)
        csat_est = 4.52 - 0.178 * rec24 + 0.012 * (qa - 88.0) + RNG.uniform(-0.14, 0.14)
        csat = round(clamp(csat_est, 1.75, 4.95), 2)

        # NPS mathematically linked to CSAT
        nps = round(clamp((csat - 3.78) * 60.0 + RNG.uniform(-5.5, 5.5), -68.0, 85.0), 1)

        # Rechamada 7d & FCR strongly correlated with Recontato 24h
        rep7 = round(clamp(rec24 * 3.55 + 2.8 + RNG.uniform(-1.6, 1.6), 5.0, 44.0), 1)
        fcr_7d = round(100.0 - rep7, 1)
        fcr = round(clamp(fcr_7d + 1.6 + RNG.uniform(-1.2, 1.2), 52.0, 96.5), 1)

        # TMA & TPH inversely linked by channel capacity (challenging TMA ~570-620s and TPH ~3.1-3.55)
        if is_voice:
            tma_adj = round(clamp(tma, 360, 820))
            tph = round(clamp(3050.0 / max(360, tma_adj) * 0.61 + RNG.uniform(-0.16, 0.16), 1.9, 5.5), 2)
            daily_base = tph * 5.6
            tme = round(clamp(48 + (tma_adj - 520) * 0.11 + RNG.uniform(-8, 12), 18, 115))
            sla = round(clamp(62.0 - (tme - 38) * 0.62 + RNG.uniform(-4, 4), 24.0, 92.0), 1)
        elif is_dig:
            tma_adj = round(clamp(tma * 1.06, 390, 880))
            tph = round(clamp(4.05 - (tma_adj - 520) * 0.0042 + RNG.uniform(-0.20, 0.20), 2.1, 6.0), 2)
            daily_base = tph * 5.6
            tme = round(clamp(40 + RNG.uniform(-8, 22), 14, 95))
            sla = round(clamp(68.0 - (tme - 32) * 0.55 + RNG.uniform(-4, 4), 32.0, 94.0), 1)
        elif is_l2:
            tma_adj = round(clamp(tma * 1.38, 620, 1280))
            tph = round(clamp(2.65 - (tma_adj - 780) * 0.0018 + RNG.uniform(-0.15, 0.15), 1.4, 4.0), 2)
            daily_base = tph * 5.6
            tme = None
            sla = round(clamp(76.0 + (qa - 85) * 0.35 + RNG.uniform(-3, 3), 50.0, 96.0), 1)
        else:  # L3 Ouvidoria
            tma_adj = round(clamp(tma * 1.95, 920, 1820))
            tph = round(clamp(1.65 + RNG.uniform(-0.2, 0.25), 1.0, 2.6), 2)
            daily_base = tph * 5.4
            tme = None
            sla = round(clamp(82.0 + (qa - 85) * 0.4 + RNG.uniform(-3, 3), 58.0, 97.0), 1)

        vol = max(4, round(daily_base * days_worked * vol_mult * RNG.uniform(0.92, 1.08)))

        # Escalonamento L2 applies ONLY to L1 (strongly correlated with Rec24h; challenging ~8.5-11% vs meta <=7%)
        esc_l2 = round(clamp(rec24 * 1.28 + 1.2 + RNG.uniform(-0.8, 0.8), 1.5, 19.5), 1) if (not is_l2 and not is_l3) else None

        # Sector-specific commercial KPIs
        ret_pct = round(clamp(28.5 + (qa - 85) * 0.55 + (csat - 3.65) * 9.0 + RNG.uniform(-3.0, 3.0), 12.0, 62.0), 1) if "Retenção" in setor else None
        conv_pct = round(clamp(18.5 + (qa - 85) * 0.35 + (csat - 3.65) * 5.5 + RNG.uniform(-2.2, 2.2), 6.0, 38.0), 1) if "Vendas" in setor else None

        # Adherence & absenteeism correlated with login delta & QA
        ader = round(clamp(95.5 - max(0, op["desvio_log_min"]) * 1.3 + (qa - 85) * 0.08 + RNG.uniform(-1.2, 1.2), 82.0, 99.6), 1)
        abs_pct = round(clamp(100.0 - ader - RNG.uniform(1.0, 3.5), 0.0, 14.0), 1)

        # Composite BPO score -> Quartile
        comp = qa * 0.40 + (csat / 5.0) * 100.0 * 0.25 + max(0.0, 100.0 - rec24 * 10.0) * 0.20 + max(0.0, 100.0 - max(0.0, tma_adj - 480) * 0.15) * 0.15
        q_bpo = "Q1" if comp >= 84.5 else ("Q2" if comp >= 77.0 else ("Q3" if comp >= 69.0 else "Q4"))

        return {
            "volume_atendimentos": vol,
            "aderencia_escala_pct": ader,
            "absenteismo_pct": abs_pct,
            "nota_qa": round(qa, 1),
            "qtd_monitorias": qtd_mon,
            "ncg_zeramentos": ncg_cnt,
            "csat": csat,
            "nps": nps,
            "fcr_pct": fcr,
            "fcr_7d_pct": fcr_7d,
            "recontato_24h_pct": round(rec24, 1),
            "rechamada_7d_pct": rep7,
            "tma_seg": int(tma_adj),
            "tme_seg": int(tme) if tme is not None else "",
            "tph": tph,
            "sla_20s_pct": sla,
            "escalonamento_l2_pct": esc_l2 if esc_l2 is not None else "",
            "taxa_retencao_pct": ret_pct if ret_pct is not None else "",
            "conversao_vendas_pct": conv_pct if conv_pct is not None else "",
            "quartil_bpo": q_bpo,
        }

    for op in operator_rows:
        eid = op["id_funcionario"]
        om = op_meta_by_id[eid]
        adm_ym = om["_admissao_ym"]
        # Store generated monthly targets for Nov & Dec so weekly rows reconcile cleanly!
        nov_dec_monthly_targets: dict[str, dict] = {}

        for ym, m_lbl, wd, dq_m, dc_m, dr_m, dt_m, v_mult in MONTH_SPECS:
            if ym < adm_ym:
                continue  # Factual: operator was not hired yet!

            # Learning curve ramp for first 2 months after hire
            adm_dt = datetime.strptime(op["data_admissao"][:10], "%Y-%m-%d").date()
            cur_dt = datetime.strptime(f"{ym}-15", "%Y-%m-%d").date()
            m_since_hire = max(0, (cur_dt.year - adm_dt.year) * 12 + (cur_dt.month - adm_dt.month))
            ramp_qa = -7.5 if m_since_hire == 0 else (-3.5 if m_since_hire == 1 else 0.0)
            ramp_rec = +1.4 if m_since_hire == 0 else (+0.6 if m_since_hire == 1 else 0.0)
            ramp_tma = +55 if m_since_hire == 0 else (+25 if m_since_hire == 1 else 0)

            # Site-level operational challenge differentiation (Fortaleza recovering faster, Recife TMA pressure, Natal/RN Mossoró Rec24h pressure)
            site_qa_adj = +2.8 if "Fortaleza" in op["site_operacao"] else (-1.8 if "Recife" in op["site_operacao"] else -3.4)
            site_rec_adj = -0.5 if "Fortaleza" in op["site_operacao"] else (+0.4 if "Recife" in op["site_operacao"] else +1.1)
            site_tma_adj = -18 if "Fortaleza" in op["site_operacao"] else (+32 if "Recife" in op["site_operacao"] else +14)

            # Challenging trajectory: Oct low -> Nov improves -> Dec continues improving with clear gaps to target!
            p_evals = portal_qa_month.get((eid, ym), [])
            base_qa_core = clamp(om["_qa_nov"] - 5.5, 48.0, 96.0)
            qa_target = clamp(base_qa_core + dq_m + ramp_qa + site_qa_adj + RNG.uniform(-3.8, 3.8), 35.0, 100.0)
            if p_evals and ym in ("2026-11", "2026-12"):
                ev_avg = sum(x[0] for x in p_evals) / len(p_evals)
                qa_m = round(qa_target * 0.65 + ev_avg * 0.35, 1)
                qtd_mon = max(len(p_evals), RNG.randint(2, 5))
                ncg_cnt = sum(x[1] for x in p_evals) + (1 if qa_m < 60 else 0)
            else:
                qa_m = round(qa_target, 1)
                qtd_mon = RNG.randint(1, 4)
                ncg_cnt = 1 if (qa_m < 62 and RNG.random() < 0.65) else 0

            rec_m = clamp(om["_rec_nov"] + dr_m + ramp_rec + site_rec_adj + RNG.uniform(-0.45, 0.45), 1.4, 13.8)
            tma_m = clamp(om["_tma_nov"] + dt_m + ramp_tma + site_tma_adj + RNG.uniform(-20, 20), 350, 790)
            krec = build_kpi_record(op, qa_m, rec_m, tma_m, wd, v_mult, qtd_mon, ncg_cnt)

            row_m = {
                "matricula": op["matricula"],
                "id_funcionario": eid,
                "nome_completo": op["nome_completo"],
                "supervisor": op["supervisor"],
                "coordenador": op["coordenador"],
                "gerente": op["gerente"],
                "setor": op["setor"],
                "modalidade_atendimento": op["modalidade_atendimento"],
                "canal_exclusivo": op["canal_exclusivo"],
                "site_operacao": op["site_operacao"],
                "turno": op["turno"],
                "ano_mes": ym,
                "mes_label": m_lbl,
                **{k: v for k, v in krec.items() if k != "quartil_bpo"},
                "quartil_bpo_mes": krec["quartil_bpo"],
            }
            monthly_rows.append(row_m)
            if ym in ("2026-11", "2026-12"):
                nov_dec_monthly_targets[ym] = row_m

        # Build Weekly Rows for Nov (4 weeks) & Dec (5 weeks up to Dec 30), reconciled to the monthly anchors!
        for ym_target, wk_defs in (("2026-11", NOV_WEEKS), ("2026-12", DEC_WEEKS)):
            m_anc = nov_dec_monthly_targets.get(ym_target)
            if not m_anc:
                continue
            tot_wd = sum(w[4] for w in wk_defs)
            wk_temp = []
            for ym_w, ml_w, wk_code, wk_per, wd_w, dq_w, dc_w, dr_w, dt_w in wk_defs:
                p_wk = portal_qa_week.get((eid, wk_code), [])
                qa_w = round(sum(x[0] for x in p_wk) / len(p_wk), 1) if p_wk else clamp(m_anc["nota_qa"] + dq_w + RNG.uniform(-2.2, 2.2), 0.0, 100.0)
                rec_w = clamp(m_anc["recontato_24h_pct"] + dr_w + RNG.uniform(-0.25, 0.25), 0.8, 13.5)
                tma_base_w = clamp(om["_tma_nov"] + dt_w + RNG.uniform(-10, 10), 300, 760)
                q_mon_w = len(p_wk) if p_wk else (1 if RNG.random() < 0.45 else 0)
                ncg_w = sum(x[1] for x in p_wk) if p_wk else (1 if qa_w == 0 else 0)
                kr_w = build_kpi_record(op, qa_w, rec_w, tma_base_w, wd_w, 1.0, q_mon_w, ncg_w)
                # Anchor CSAT, TMA & Volume closely around monthly value so weekly average reconciles cleanly!
                kr_w["csat"] = round(clamp(m_anc["csat"] + dc_w + RNG.uniform(-0.06, 0.06), 1.8, 5.0), 2)
                kr_w["nps"] = round(clamp((kr_w["csat"] - 3.78) * 62.0 + RNG.uniform(-3, 3), -65, 88), 1)
                kr_w["tma_seg"] = int(round(clamp(m_anc["tma_seg"] + dt_w + RNG.uniform(-9, 9), 300, 1850)))
                kr_w["volume_atendimentos"] = max(2, round(m_anc["volume_atendimentos"] * (wd_w / tot_wd) * RNG.uniform(0.95, 1.05)))
                wk_temp.append((ym_w, ml_w, wk_code, wk_per, kr_w))

            # Reconcile exact average of CSAT, Rec24h & TMA to monthly anchor
            avg_cs_w = sum(x[4]["csat"] for x in wk_temp) / len(wk_temp)
            shift_cs = m_anc["csat"] - avg_cs_w
            avg_rc_w = sum(x[4]["recontato_24h_pct"] for x in wk_temp) / len(wk_temp)
            shift_rc = m_anc["recontato_24h_pct"] - avg_rc_w
            avg_tm_w = sum(x[4]["tma_seg"] for x in wk_temp) / len(wk_temp)
            shift_tm = m_anc["tma_seg"] - avg_tm_w

            for ym_w, ml_w, wk_code, wk_per, kr_w in wk_temp:
                kr_w["csat"] = round(clamp(kr_w["csat"] + shift_cs, 1.8, 5.0), 2)
                kr_w["recontato_24h_pct"] = round(clamp(kr_w["recontato_24h_pct"] + shift_rc, 0.5, 14.0), 1)
                kr_w["tma_seg"] = int(round(clamp(kr_w["tma_seg"] + shift_tm, 300, 1850)))
                weekly_rows.append({
                    "matricula": op["matricula"],
                    "id_funcionario": eid,
                    "nome_completo": op["nome_completo"],
                    "supervisor": op["supervisor"],
                    "coordenador": op["coordenador"],
                    "gerente": op["gerente"],
                    "setor": op["setor"],
                    "modalidade_atendimento": op["modalidade_atendimento"],
                    "canal_exclusivo": op["canal_exclusivo"],
                    "site_operacao": op["site_operacao"],
                    "turno": op["turno"],
                    "ano_mes": ym_w,
                    "mes_label": ml_w,
                    "semana_codigo": wk_code,
                    "periodo_semana": wk_per,
                    "volume_atendimentos": kr_w["volume_atendimentos"],
                    "aderencia_escala_pct": kr_w["aderencia_escala_pct"],
                    "nota_qa": kr_w["nota_qa"],
                    "qtd_monitorias": kr_w["qtd_monitorias"],
                    "ncg_zeramentos": kr_w["ncg_zeramentos"],
                    "csat": kr_w["csat"],
                    "nps": kr_w["nps"],
                    "fcr_pct": kr_w["fcr_pct"],
                    "fcr_7d_pct": kr_w["fcr_7d_pct"],
                    "recontato_24h_pct": kr_w["recontato_24h_pct"],
                    "rechamada_7d_pct": kr_w["rechamada_7d_pct"],
                    "tma_seg": kr_w["tma_seg"],
                    "tph": kr_w["tph"],
                    "sla_20s_pct": kr_w["sla_20s_pct"],
                    "escalonamento_l2_pct": kr_w["escalonamento_l2_pct"],
                    "taxa_retencao_pct": kr_w["taxa_retencao_pct"],
                    "conversao_vendas_pct": kr_w["conversao_vendas_pct"],
                    "quartil_bpo_semana": kr_w["quartil_bpo"],
                })

    # ==================== WRITE CSV MIRRORS (UTF-8-SIG) ====================
    def save_csv(path: Path, rows_list: list[dict]) -> None:
        if not rows_list:
            return
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_list[0].keys()))
            w.writeheader()
            w.writerows(rows_list)

    save_csv(OUT_DIR / "matriz_colaboradores_cajui.csv", matrix_rows)
    save_csv(OUT_DIR / "operadores_telemarketing_cajui.csv", operator_rows)
    save_csv(OUT_DIR / "kpis_12_meses_operadores_cajui.csv", monthly_rows)
    save_csv(OUT_DIR / "kpis_semanais_nov_dez_cajui.csv", weekly_rows)

    # ==================== BUILD FORMATTED EXCEL WORKBOOK (.xlsx via pure stdlib OOXML) ====================
    def dict_rows_to_matrix(rows_list: list[dict]) -> tuple[list[str], list[list]]:
        cols = list(rows_list[0].keys())
        return cols, [[r[k] for k in cols] for r in rows_list]

    h1, m1 = dict_rows_to_matrix(matrix_rows)
    h2, m2 = dict_rows_to_matrix(operator_rows)
    h3, m3 = dict_rows_to_matrix(monthly_rows)
    h4, m4 = dict_rows_to_matrix(weekly_rows)

    # Sheet 5: Executive Validation, Correlations, 12-Month Rollup & Weekly Nov/Dez Rollup
    voice_chat_overlap = sum(
        1 for o in operator_rows
        if ("Voz" in o["modalidade_atendimento"] and ("Chat" in o["canal_exclusivo"] or "WhatsApp" in o["canal_exclusivo"]))
        or ("Digital" in o["modalidade_atendimento"] and "0800" in o["canal_exclusivo"])
    )
    nr17_ok = sum(1 for o in operator_rows if o["total_pausas_min"] == 40)

    m_qa = [float(x["nota_qa"]) for x in monthly_rows]
    m_cs = [float(x["csat"]) for x in monthly_rows]
    m_rc = [float(x["recontato_24h_pct"]) for x in monthly_rows]
    m_fc = [float(x["fcr_pct"]) for x in monthly_rows]
    m_np = [float(x["nps"]) for x in monthly_rows]
    m_tm = [float(x["tma_seg"]) for x in monthly_rows]
    m_tp = [float(x["tph"]) for x in monthly_rows]
    l1_only = [x for x in monthly_rows if x["escalonamento_l2_pct"] != ""]
    r_l2_rc = pearson_r([float(x["escalonamento_l2_pct"]) for x in l1_only], [float(x["recontato_24h_pct"]) for x in l1_only])

    summary_headers = ["Secao", "Indicador / Periodo", "Valor / Volume", "Nota QA", "CSAT", "Recontato 24h (%)", "FCR (%)", "TMA (s)", "Observacao / Leitura"]
    summary_rows: list[list] = [
        ["INTEGRIDADE", "Total Colaboradores Matriz (Aba 1)", len(matrix_rows), "", "", "", "", "", "600 próprios + 50 terceirizados · CPFs sintéticos válidos (Módulo 11)"],
        ["INTEGRIDADE", "Total Operadores Telemarketing (Aba 2)", len(operator_rows), "", "", "", "", "", "100% correlacionados pela chave matricula / id_funcionario"],
        ["INTEGRIDADE", "Sobreposição Voz × Chat/WhatsApp", voice_chat_overlap, "", "", "", "", "", "Exclusividade estrita: Voz NUNCA faz Chat e Digital NUNCA faz Voz"],
        ["INTEGRIDADE", "Conformidade Pausas NR-17 (10+20+10)", f"{nr17_ok}/{len(operator_rows)} (100%)", "", "", "", "", "", "40 min totais escalonados em 4 ondas por equipe"],
        ["INTEGRIDADE", "Registros KPIs 12 Meses (Aba 3)", len(monthly_rows), "", "", "", "", "", "Jan/2026 a Dez/2026 respeitando data_admissao real"],
        ["INTEGRIDADE", "Registros KPIs Semanais Nov/Dez (Aba 4)", len(weekly_rows), "", "", "", "", "", "4 semanas de Nov/26 + 5 semanas de Dez/26 (até 30/12) reconciliadas"],
        ["CORRELACAO", "Recontato 24h × CSAT", pearson_r(m_rc, m_cs), "", "", "", "", "", "Forte negativa: menos retorno em 24h gera maior satisfação"],
        ["CORRELACAO", "FCR × CSAT", pearson_r(m_fc, m_cs), "", "", "", "", "", "Forte positiva: resolução no 1º contato impulsiona CSAT"],
        ["CORRELACAO", "CSAT × NPS", pearson_r(m_cs, m_np), "", "", "", "", "", "Forte positiva: coerência entre satisfação e recomendação"],
        ["CORRELACAO", "Escalonamento L2 × Recontato 24h (L1)", r_l2_rc, "", "", "", "", "", "Forte positiva: escalonamento mal conduzido eleva recontato"],
        ["CORRELACAO", "TMA × TPH", pearson_r(m_tm, m_tp), "", "", "", "", "", "Negativa: atendimentos mais longos reduzem contatos por hora"],
        ["CORRELACAO", "Nota QA × CSAT", pearson_r(m_qa, m_cs), "", "", "", "", "", "Positiva: qualidade de processo/Jeito Cajuí eleva CSAT"],
    ]

    for ym, ml, *_ in MONTH_SPECS:
        grp = [x for x in monthly_rows if x["ano_mes"] == ym]
        n = len(grp) or 1
        summary_rows.append([
            "MENSAL_12M", ml, sum(x["volume_atendimentos"] for x in grp),
            round(sum(x["nota_qa"] for x in grp) / n, 1),
            round(sum(x["csat"] for x in grp) / n, 2),
            round(sum(x["recontato_24h_pct"] for x in grp) / n, 2),
            round(sum(x["fcr_pct"] for x in grp) / n, 1),
            round(sum(x["tma_seg"] for x in grp) / n, 0),
            f"{len(grp)} operadores ativos · NPS médio {round(sum(x['nps'] for x in grp) / n, 1)}",
        ])

    for _, _, wk_code, wk_per, *_ in (NOV_WEEKS + DEC_WEEKS):
        grp = [x for x in weekly_rows if x["semana_codigo"] == wk_code]
        n = len(grp) or 1
        summary_rows.append([
            "SEMANAL_NOV_DEZ", f"{wk_code} · {wk_per}", sum(x["volume_atendimentos"] for x in grp),
            round(sum(x["nota_qa"] for x in grp) / n, 1),
            round(sum(x["csat"] for x in grp) / n, 2),
            round(sum(x["recontato_24h_pct"] for x in grp) / n, 2),
            round(sum(x["fcr_pct"] for x in grp) / n, 1),
            round(sum(x["tma_seg"] for x in grp) / n, 0),
            f"{len(grp)} operadores ativos na semana",
        ])

    write_xlsx_stdlib(
        OUT_XLSX,
        [
            ("Matriz_Colaboradores", h1, m1),
            ("Operadores_Telemarketing", h2, m2),
            ("KPIs_12_Meses_Operadores", h3, m3),
            ("KPIs_Semanais_Nov_Dez", h4, m4),
            ("Resumo_e_Correlacoes", summary_headers, summary_rows),
        ],
    )
    print(f"SUCCESS! Saved Excel workbook: {OUT_XLSX}")
    print(f"  Sheet 1 Matriz_Colaboradores     : {len(matrix_rows)} rows")
    print(f"  Sheet 2 Operadores_Telemarketing : {len(operator_rows)} rows")
    print(f"  Sheet 3 KPIs_12_Meses_Operadores : {len(monthly_rows)} rows")
    print(f"  Sheet 4 KPIs_Semanais_Nov_Dez    : {len(weekly_rows)} rows")
    print(f"  Sheet 5 Resumo_e_Correlacoes     : {len(summary_rows)} rows")
    print(f"  Correlations: Rec24xCSAT={pearson_r(m_rc, m_cs)}, FCRxCSAT={pearson_r(m_fc, m_cs)}, CSATxNPS={pearson_r(m_cs, m_np)}, L2xRec24={r_l2_rc}, TMAxTPH={pearson_r(m_tm, m_tp)}, QAxCSAT={pearson_r(m_qa, m_cs)}")


if __name__ == "__main__":
    main()
