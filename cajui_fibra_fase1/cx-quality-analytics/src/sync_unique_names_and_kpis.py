"""
sync_unique_names_and_kpis.py
-----------------------------
1. Ensures 100% unique Brazilian full names across all 650 employees in:
     - `cajui_qa_portal.db` (users table — preserves all leadership, QA, supervisors, and core agents)
     - `funcionarios_cajui.csv` & `funcionarios_cajui.xlsx`
     - `cajui_fibra_fase1/cx-quality-analytics/data/agentes.csv`
2. Creates and seeds `agent_kpis` table in `cajui_qa_portal.db` (and `data/kpi_operadores_cajui.csv`)
   with realistic correlated monthly KPIs for all 240 agents aligned to `cajui_fibra_empresa.html`:
     - QA Score (target >= 90), CSAT (target >= 4.0), Recontato 24h (target <= 4.0%),
       Rechamada 7d (target <= 15.0%), TMA (target <= 540s), TPH (target >= 4.0),
       L2 Escalation (target <= 7.0%), FCR Quartile (Q1..Q4), and Monthly Audits count.
"""

from __future__ import annotations

import csv
import random
import re
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "cajui_qa_portal.db"
KPI_CSV = DATA_DIR / "kpi_operadores_cajui.csv"

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_employees_roster as roster_gen

PRESERVE_AGENT_IDS = {"AG001", "AG002", "AG003", "AG004", "AG012", "AG105", "AG175"}


def strip_accents(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def make_unique_username(full_name: str, used: set[str]) -> str:
    parts = [re.sub(r"[^a-z0-9]", "", p) for p in strip_accents(full_name).lower().split() if p]
    base = f"{parts[0]}.{parts[-1]}" if len(parts) >= 2 else (parts[0] if parts else "colaborador")
    cand = base
    n = 2
    while cand in used:
        cand = f"{base}{n}"
        n += 1
    used.add(cand)
    return cand


def deduplicate_portal_users() -> None:
    rng = random.Random(20261231)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT employee_id, username, corporate_email, full_name, role FROM users ORDER BY CASE WHEN role='agent' THEN 1 ELSE 0 END, employee_id"
        ).fetchall()

        used_names: set[str] = set()
        used_usernames: set[str] = set()

        # First reserve all non-agents and preserved agents
        for r in rows:
            if r["role"] != "agent" or r["employee_id"] in PRESERVE_AGENT_IDS:
                used_names.add(r["full_name"])
                used_usernames.add(r["username"])

        renamed = 0
        for r in rows:
            if r["role"] != "agent" or r["employee_id"] in PRESERVE_AGENT_IDS:
                continue
            name = r["full_name"]
            if name in used_names:
                new_name = roster_gen.random_brazilian_name(rng, used_names)
                new_user = make_unique_username(new_name, used_usernames)
                new_email = f"{new_user}@cajuifibra.com.br"
                conn.execute(
                    "UPDATE users SET full_name = ?, username = ?, corporate_email = ? WHERE employee_id = ?",
                    (new_name, new_user, new_email, r["employee_id"]),
                )
                renamed += 1
            else:
                used_names.add(name)
                used_usernames.add(r["username"])
        conn.commit()
    print(f"[OK] Deduplicated {renamed} repeated agent names in SQLite.")


def seed_agent_kpis() -> None:
    rng = random.Random(20261230)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("""
            CREATE TABLE IF NOT EXISTS agent_kpis (
                employee_id TEXT PRIMARY KEY,
                period_label TEXT NOT NULL,
                qa_score REAL NOT NULL,
                csat REAL NOT NULL,
                recontact_24h_pct REAL NOT NULL,
                repeat_7d_pct REAL NOT NULL,
                tma_sec INTEGER NOT NULL,
                tph REAL NOT NULL,
                l2_escalation_pct REAL NOT NULL,
                fcr_quartile TEXT NOT NULL,
                monthly_audits INTEGER NOT NULL,
                correlation_note TEXT DEFAULT '',
                updated_at TEXT NOT NULL,
                updated_by TEXT DEFAULT 'Sistema (KPIs Nov/2026)'
            )
        """)

        agents = conn.execute(
            "SELECT employee_id, full_name, channel_focus, supervisor_name, shift FROM users WHERE role = 'agent' ORDER BY employee_id"
        ).fetchall()

        # Assign realistic correlated profiles so QA monitors can spot real KPI correlations
        profiles = [
            # (weight, qa_range, csat_range, rec24_range, rep7d_range, tma_range, tph_range, l2_range, note)
            (0.28, (92.0, 98.5), (4.20, 4.85), (1.8, 3.4), (9.0, 14.5), (420, 515), (4.0, 4.9), (3.5, 6.2), "Consistente na meta em qualidade, resolução e CSAT"),
            (0.24, (86.0, 91.5), (3.65, 4.10), (3.6, 4.8), (15.0, 20.5), (470, 545), (3.5, 4.1), (5.5, 7.5), "Desempenho intermediário — atenção a FCR 24h e CSAT"),
            (0.20, (78.0, 86.5), (2.95, 3.55), (5.2, 7.8), (22.0, 31.0), (320, 430), (4.4, 5.4), (8.0, 12.0), "TMA/TPH acelerados com alta rechamada e CSAT baixo (possível pressa/diagnóstico raso)"),
            (0.14, (88.0, 94.0), (4.05, 4.65), (2.2, 3.8), (12.0, 17.5), (575, 690), (2.6, 3.3), (4.0, 6.5), "Excelente qualidade e CSAT, porém TMA alto / TPH baixo (precisa ganho de agilidade)"),
            (0.14, (64.0, 79.5), (2.35, 3.20), (6.5, 10.5), (26.0, 38.0), (540, 660), (2.5, 3.4), (9.0, 14.5), "Ofensor sistêmico (Q4) — abaixo da meta em QA, CSAT e FCR; prioridade de reciclagem"),
        ]
        weights = [p[0] for p in profiles]

        # Deterministic highlight profiles for our main test agents so demos look super meaningful
        pinned_profile = {
            "AG001": 0,  # Maria Eduarda -> Top performer
            "AG003": 0,  # Jéssica Ferreira -> Top performer
            "AG012": 4,  # José Carlos (NCG-11 sarcasmo) -> Systemic offender Q4
            "AG105": 2,  # Bianca Moura (NCG-03 fraude fila) -> Fast TMA + high recontact Q4
            "AG140": 2,  # Upgrade indevido -> Fast TMA + low CSAT
            "AG175": 4,  # Downgrade escondido -> Offender Q4
        }

        kpi_rows = []
        for ag in agents:
            eid = ag["employee_id"]
            p_idx = pinned_profile.get(eid, rng.choices(range(len(profiles)), weights=weights, k=1)[0])
            _, r_qa, r_csat, r_rec24, r_rep7, r_tma, r_tph, r_l2, note = profiles[p_idx]

            qa = round(rng.uniform(*r_qa), 1)
            csat = round(rng.uniform(*r_csat), 2)
            rec24 = round(rng.uniform(*r_rec24), 1)
            rep7 = round(rng.uniform(*r_rep7), 1)
            tma = int(rng.uniform(*r_tma))
            tph = round(rng.uniform(*r_tph), 2)
            l2 = round(rng.uniform(*r_l2), 1)
            audits = rng.randint(2, 8)
            quartile = "Q1" if rec24 <= 3.2 else ("Q2" if rec24 <= 4.5 else ("Q3" if rec24 <= 6.2 else "Q4"))

            conn.execute(
                """
                INSERT OR REPLACE INTO agent_kpis
                (employee_id, period_label, qa_score, csat, recontact_24h_pct, repeat_7d_pct,
                 tma_sec, tph, l2_escalation_pct, fcr_quartile, monthly_audits, correlation_note, updated_at, updated_by)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (eid, "Nov/2026", qa, csat, rec24, rep7, tma, tph, l2, quartile, audits, note, now_str, "Base Operacional Nov/2026"),
            )
            kpi_rows.append({
                "id_funcionario": eid,
                "nome_completo": ag["full_name"],
                "setor_canal": ag["channel_focus"],
                "supervisor": ag["supervisor_name"],
                "periodo": "Nov/2026",
                "nota_qa": qa,
                "csat": csat,
                "recontato_24h_pct": rec24,
                "rechamada_7d_pct": rep7,
                "tma_seg": tma,
                "tph": tph,
                "escalonamento_l2_pct": l2,
                "quartil_fcr": quartile,
                "monitorias_mes": audits,
                "perfil_correlacao": note,
            })
        conn.commit()

    with KPI_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(kpi_rows[0].keys()))
        w.writeheader()
        w.writerows(kpi_rows)
    print(f"[OK] Seeded agent_kpis for {len(kpi_rows)} agents in SQLite + {KPI_CSV.name}.")


if __name__ == "__main__":
    deduplicate_portal_users()
    roster_gen.main()
    seed_agent_kpis()
    # Final uniqueness check
    rows = list(csv.DictReader((WORKSPACE_ROOT / "funcionarios_cajui.csv").open("r", encoding="utf-8-sig")))
    uniq = len({r["nome_completo"] for r in rows})
    assert uniq == len(rows) == 650, f"Expected 650 unique names, got {uniq}/{len(rows)}"
    print(f"[VERIFIED] 100% unique names: {uniq}/{len(rows)} employees!")
