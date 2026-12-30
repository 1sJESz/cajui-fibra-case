"""
generate_employees_roster.py
----------------------------
Generates the canonical employee roster for Cajuí Fibra & Cajuí Móvel:
  - `funcionarios_cajui.csv`  (workspace root)
  - `funcionarios_cajui.xlsx` (workspace root — 2 sheets: Funcionarios_Cajui, Resumo_por_Area)
  - `cajui_fibra_fase1/cx-quality-analytics/data/agentes.csv` (synced 240 active agents)

Headcount matches `cajui_fibra_empresa.html` exactly:
  - 600 own employees (240 Attendance L1/L2/L3, 130 Own Field Techs, 60 Stores & External Sales,
    38 NOC & Network Engineering, 36 Field Dispatch & Logistics, 34 Admin/Fin/HR/Legal,
    19 IT/Data/Product, 14 Supervisors, 10 Marketing, 6 Planning & Training,
    5 Quality Assurance [3 monitors + Jesica Sousa + Yasmin Carolina],
    4 Attendance Management & Coordination, 4 Executive Directors)
  - 50 outsourced field technicians (Fibra Rápida Serviços)
  - Total: 650 active records, 100% diverse Brazilian names, `@cajuifibra.com.br` emails.

Preserves all 264 existing Portal QA users (`cajui_qa_portal.db`) so logins remain intact.
"""

from __future__ import annotations

import csv
import html
import random
import re
import sqlite3
import unicodedata
import zipfile
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "cajui_qa_portal.db"
OUT_CSV = WORKSPACE_ROOT / "funcionarios_cajui.csv"
OUT_XLSX = WORKSPACE_ROOT / "funcionarios_cajui.xlsx"
OUT_AGENTS_CSV = DATA_DIR / "agentes.csv"

CITIES_NE = [
    ("Fortaleza", "CE", 0.24),
    ("Recife", "PE", 0.10),
    ("Natal", "RN", 0.08),
    ("João Pessoa", "PB", 0.07),
    ("Teresina", "PI", 0.06),
    ("Salvador", "BA", 0.06),
    ("Maceió", "AL", 0.05),
    ("São Luís", "MA", 0.05),
    ("Aracaju", "SE", 0.04),
    ("Mossoró", "RN", 0.04),
    ("Olinda", "PE", 0.03),
    ("Jaboatão dos Guararapes", "PE", 0.03),
    ("Caucaia", "CE", 0.03),
    ("Maracanaú", "CE", 0.02),
    ("Parnamirim", "RN", 0.02),
    ("Paulista", "PE", 0.02),
    ("Camaçari", "BA", 0.01),
    ("Lauro de Freitas", "BA", 0.01),
    ("Eusébio", "CE", 0.01),
    ("Cabedelo", "PB", 0.01),
    ("Santa Rita", "PB", 0.01),
    ("São José de Ribamar", "MA", 0.005),
    ("Nossa Senhora do Socorro", "SE", 0.005),
]

FEMALE_FIRST = [
    "Maria", "Ana", "Jéssica", "Juliana", "Camila", "Fernanda", "Beatriz", "Larissa",
    "Amanda", "Patrícia", "Aline", "Gabriela", "Letícia", "Mariana", "Bruna", "Vanessa",
    "Rafaela", "Natália", "Carla", "Renata", "Priscila", "Tatiane", "Luciana", "Adriana",
    "Francisca", "Antônia", "Cláudia", "Simone", "Eliane", "Sandra", "Cristina", "Bianca",
    "Isabela", "Vitória", "Carolina", "Raquel", "Débora", "Daniela", "Lorena", "Sabrina",
    "Thais", "Mayara", "Mônica", "Sueli", "Tereza", "Helena", "Luana", "Paloma", "Milena",
]
FEMALE_SECOND = [
    "Eduarda", "Paula", "Clara", "Luíza", "Vitória", "Cristina", "Helena", "Carolina",
    "Fernanda", "Beatriz", "Raquel", "Sofia", "Lúcia", "Aparecida", "Regina", "Gabriele",
    "Alice", "Cecília", "Isabel", "Rita", "Camila", "Fátima", "Conceição", "Tereza",
]
MALE_FIRST = [
    "João", "José", "Antônio", "Francisco", "Carlos", "Paulo", "Pedro", "Lucas",
    "Mateus", "Gabriel", "Rafael", "Felipe", "Bruno", "Rodrigo", "Gustavo", "Thiago",
    "Leonardo", "Eduardo", "Marcos", "Daniel", "André", "Marcelo", "Fábio", "Diego",
    "Vinícius", "Henrique", "Alexandre", "Leandro", "Márcio", "Ricardo", "Sérgio", "Renato",
    "Anderson", "Wellington", "Rogério", "Cláudio", "Jeferson", "Samuel", "Caio", "Igor",
    "Vitor", "Hugo", "Otávio", "Renan", "Danilo", "Murilo", "Cícero", "Raimundo", "Manoel",
]
MALE_SECOND = [
    "Pedro", "Carlos", "Henrique", "Gabriel", "Vitor", "Eduardo", "Luiz", "Antônio",
    "Rafael", "Miguel", "José", "Paulo", "César", "Augusto", "Batista", "Roberto",
    "Vinícius", "Ferreira", "Ribeiro", "Oliveira", "Soares", "Nunes", "Teixeira",
]
SURNAMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira",
    "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes",
    "Soares", "Fernandes", "Vieira", "Barbosa", "Rocha", "Dias", "Nascimento", "Andrade",
    "Moreira", "Nunes", "Marques", "Machado", "Mendes", "Freitas", "Cardoso", "Ramos",
    "Gonçalves", "Santana", "Teixeira", "Araújo", "Cavalcante", "Bezerra", "Holanda",
    "Macedo", "Queiroz", "Sampaio", "Pinheiro", "Albuquerque", "Monteiro", "Brandão",
    "Farias", "Matos", "Siqueira", "Maia", "Girão", "Feitosa", "Benevides", "Medeiros",
    "Tavares", "Frota", "Linhares", "Pires", "Rios", "Neves", "Gurgel", "Maciel", "Couto",
]

COORD_MAP = {
    "Suporte técnico (L1)": "Juliana Vitória Carvalho Rocha",
    "L2 (Backoffice)": "Juliana Vitória Carvalho Rocha",
    "Financeiro (L1)": "Mateus Luiz Nascimento Almeida",
    "Vendas (L1)": "Mateus Luiz Nascimento Almeida",
    "Retenção (L1)": "Mateus Luiz Nascimento Almeida",
    "Ouvidoria (L3)": "Mariana Vitória Brandão Barbosa",
}


def strip_accents(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")


def make_username(full_name: str, used: set[str]) -> str:
    parts = [re.sub(r"[^a-z0-9]", "", p) for p in strip_accents(full_name).lower().split() if p]
    base = f"{parts[0]}.{parts[-1]}" if len(parts) >= 2 else (parts[0] if parts else "colaborador")
    candidate = base
    n = 2
    while candidate in used:
        candidate = f"{base}{n}"
        n += 1
    used.add(candidate)
    return candidate


def random_brazilian_name(rng: random.Random, used_names: set[str]) -> str:
    while True:
        if rng.random() < 0.52:
            first = rng.choice(FEMALE_FIRST)
            mid = rng.choice(FEMALE_SECOND)
        else:
            first = rng.choice(MALE_FIRST)
            mid = rng.choice(MALE_SECOND)
        s1, s2 = rng.sample(SURNAMES, 2)
        if mid in (first, s1, s2):
            continue
        name = f"{first} {mid} {s1} {s2}" if rng.random() < 0.65 else f"{first} {s1} {s2}"
        if name not in used_names:
            used_names.add(name)
            return name


def pick_city(rng: random.Random, hq_bias: bool = False) -> str:
    if hq_bias:
        return "Fortaleza - CE"
    names = [f"{c} - {uf}" for c, uf, _ in CITIES_NE]
    weights = [w for _, _, w in CITIES_NE]
    return rng.choices(names, weights=weights, k=1)[0]


def random_hire_date(rng: random.Random, min_days_ago: int = 25, max_days_ago: int = 1650) -> str:
    ref = date(2026, 11, 30)
    delta = rng.randint(min_days_ago, max_days_ago)
    return (ref - timedelta(days=delta)).isoformat()


def write_xlsx_stdlib(path: Path, sheets: list[tuple[str, list[str], list[list[str]]]]) -> None:
    """Writes a valid, Excel-compatible .xlsx workbook with Cajuí header styling using pure stdlib."""
    shared_strings: list[str] = []
    ss_index: dict[str, int] = {}

    def get_ss(val: str) -> int:
        s = str(val)
        if s not in ss_index:
            ss_index[s] = len(shared_strings)
            shared_strings.append(s)
        return ss_index[s]

    def col_letter(idx: int) -> str:
        res = ""
        n = idx + 1
        while n:
            n, r = divmod(n - 1, 26)
            res = chr(65 + r) + res
        return res

    sheet_xmls: list[str] = []
    for _, headers, rows in sheets:
        max_widths = [len(str(h)) + 4 for h in headers]
        for r in rows[:200]:
            for ci, val in enumerate(r):
                max_widths[ci] = min(46, max(max_widths[ci], len(str(val)) + 3))

        cols_xml = "".join(
            f'<col min="{i+1}" max="{i+1}" width="{w}" customWidth="1"/>'
            for i, w in enumerate(max_widths)
        )
        lines = [
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
            '<sheetViews><sheetView tabSelected="1" workbookViewId="0">'
            '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
            '</sheetView></sheetViews>',
            f"<cols>{cols_xml}</cols>",
            "<sheetData>",
        ]
        # Header row (style 1)
        h_cells = "".join(
            f'<c r="{col_letter(ci)}1" t="s" s="1"><v>{get_ss(h)}</v></c>'
            for ci, h in enumerate(headers)
        )
        lines.append(f'<row r="1" ht="22" customHeight="1">{h_cells}</row>')

        for ri, row in enumerate(rows, start=2):
            c_xml = []
            for ci, val in enumerate(row):
                ref = f"{col_letter(ci)}{ri}"
                if isinstance(val, (int, float)) and not isinstance(val, bool):
                    c_xml.append(f'<c r="{ref}" s="2"><v>{val}</v></c>')
                else:
                    c_xml.append(f'<c r="{ref}" t="s" s="2"><v>{get_ss(str(val))}</v></c>')
            lines.append(f'<row r="{ri}">{"".join(c_xml)}</row>')

        last_col = col_letter(len(headers) - 1)
        last_row = len(rows) + 1
        lines.append("</sheetData>")
        lines.append(f'<autoFilter ref="A1:{last_col}{last_row}"/>')
        lines.append("</worksheet>")
        sheet_xmls.append("".join(lines))

    styles_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="10"/><name val="Calibri"/></font>'
        '<font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>'
        "</fonts>"
        '<fills count="3">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF2E8C83"/><bgColor indexed="64"/></patternFill></fill>'
        "</fills>"
        '<borders count="2">'
        "<border><left/><right/><top/><bottom/><diagonal/></border>"
        '<border><left style="thin"><color rgb="FFD9E6E4"/></left><right style="thin"><color rgb="FFD9E6E4"/></right>'
        '<top style="thin"><color rgb="FFD9E6E4"/></top><bottom style="thin"><color rgb="FFD9E6E4"/></bottom><diagonal/></border>'
        "</borders>"
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="3">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1">'
        '<alignment horizontal="left" vertical="center"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
        "</cellXfs>"
        "</styleSheet>"
    )

    ss_items = "".join(f"<si><t>{html.escape(s)}</t></si>" for s in shared_strings)
    ss_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(shared_strings)}" uniqueCount="{len(shared_strings)}">'
        f"{ss_items}</sst>"
    )

    sheet_defs = "".join(
        f'<sheet name="{html.escape(name)}" sheetId="{i+1}" r:id="rId{i+1}"/>'
        for i, (name, _, _) in enumerate(sheets)
    )
    wb_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f"<sheets>{sheet_defs}</sheets></workbook>"
    )

    wb_rels_items = "".join(
        f'<Relationship Id="rId{i+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i+1}.xml"/>'
        for i in range(len(sheets))
    )
    n_s = len(sheets)
    wb_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f"{wb_rels_items}"
        f'<Relationship Id="rId{n_s+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        f'<Relationship Id="rId{n_s+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
        "</Relationships>"
    )

    ct_sheets = "".join(
        f'<Override PartName="/xl/worksheets/sheet{i+1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(len(sheets))
    )
    content_types_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        f"{ct_sheets}"
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
        "</Types>"
    )

    root_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types_xml)
        zf.writestr("_rels/.rels", root_rels_xml)
        zf.writestr("xl/workbook.xml", wb_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels_xml)
        zf.writestr("xl/styles.xml", styles_xml)
        zf.writestr("xl/sharedStrings.xml", ss_xml)
        for i, xml in enumerate(sheet_xmls, start=1):
            zf.writestr(f"xl/worksheets/sheet{i}.xml", xml)


def main() -> None:
    rng = random.Random(20261230)
    used_usernames: set[str] = set()
    used_names: set[str] = set()
    employees: list[dict] = []
    mat_seq = iter(range(101001, 109999))

    def add_emp(
        emp_id: str,
        full_name: str,
        username: str,
        email: str,
        role_title: str,
        area: str,
        sector: str,
        level: str,
        shift: str,
        channel: str,
        supervisor: str,
        coordinator: str,
        city: str,
        employment_type: str = "Próprio",
        hire_date: str | None = None,
        portal_role: str = "",
    ) -> None:
        used_usernames.add(username)
        used_names.add(full_name)
        employees.append({
            "id_funcionario": emp_id,
            "matricula": next(mat_seq),
            "nome_completo": full_name,
            "login": username,
            "email_institucional": email,
            "cargo": role_title,
            "area": area,
            "setor": sector,
            "nivel": level,
            "turno": shift,
            "canal_principal": channel,
            "supervisor": supervisor,
            "coordenador": coordinator,
            "cidade_base": city,
            "vinculo": employment_type,
            "status": "Ativo",
            "data_admissao": hire_date or random_hire_date(rng),
            "perfil_portal_qa": portal_role,
        })

    # 1. Load the 264 existing Portal QA users so every existing login/ID/name stays 100% synced
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        portal_rows = conn.execute(
            "SELECT employee_id, username, corporate_email, full_name, role, channel_focus, supervisor_name, shift FROM users ORDER BY employee_id"
        ).fetchall()

    # Directors (4 total: DIR01 from DB + 3 other executive directors)
    for r in portal_rows:
        if r["employee_id"] == "DIR01":
            add_emp(
                "DIR01", r["full_name"], r["username"], r["corporate_email"],
                "Diretor de Operações e CX", "Diretoria", "Diretoria de Operações e CX",
                "Diretoria", "Comercial", "Todos", "Conselho Executivo", "Conselho Executivo",
                "Fortaleza - CE", "Próprio", "2021-01-15", "coordinator",
            )
    extra_directors = [
        ("DIR02", "Diretora de Tecnologia e Rede", "Diretoria de Tecnologia e Rede"),
        ("DIR03", "Diretor Comercial e Marketing", "Diretoria Comercial e Marketing"),
        ("DIR04", "Diretora Financeira e Administrativa", "Diretoria Financeira e Administrativa"),
    ]
    for did, title, sec in extra_directors:
        nm = random_brazilian_name(rng, used_names)
        un = make_username(nm, used_usernames)
        add_emp(did, nm, un, f"{un}@cajuifibra.com.br", title, "Diretoria", sec, "Diretoria", "Comercial", "N/A", "Conselho Executivo", "Conselho Executivo", "Fortaleza - CE", "Próprio", random_hire_date(rng, 900, 1800))

    # Management & Coordination (4: GER01 + COR01..03 from DB)
    mgmt_titles = {
        "GER01": ("Gerente de CX", "Gerência de CX", "Fábio Henrique Santos Cavalcante"),
        "COR01": ("Coordenadora de Suporte e L2", "Coordenação de Suporte e L2", "Yasmin Raquel Maia Barbosa"),
        "COR02": ("Coordenador de Financeiro, Vendas e Retenção", "Coordenação Fin., Vendas e Retenção", "Yasmin Raquel Maia Barbosa"),
        "COR03": ("Coordenadora da Ouvidoria", "Coordenação da Ouvidoria", "Yasmin Raquel Maia Barbosa"),
    }
    for r in portal_rows:
        if r["employee_id"] in mgmt_titles:
            title, sec, sup = mgmt_titles[r["employee_id"]]
            add_emp(
                r["employee_id"], r["full_name"], r["username"], r["corporate_email"],
                title, "Gerência e coordenações do atendimento", sec, "Coordenação/Gerência",
                "Comercial", "Todos", sup, "Fábio Henrique Santos Cavalcante",
                "Fortaleza - CE", "Próprio", random_hire_date(rng, 450, 1400), "coordinator",
            )

    # Quality Assurance (5: QA01 Jesica + QA02 Yasmin + MON01..03 from DB)
    for r in portal_rows:
        if r["role"] in ("qa_analyst", "monitor"):
            is_analyst = r["role"] == "qa_analyst"
            title = "Analista de Qualidade & CX" if r["employee_id"] == "QA01" else ("Analista de Qualidade" if is_analyst else f"Monitor(a) de Qualidade ({r['channel_focus']})")
            hdate = "2026-12-01" if r["employee_id"] == "QA01" else random_hire_date(rng, 180, 900)
            add_emp(
                r["employee_id"], r["full_name"], r["username"], r["corporate_email"],
                title, "Qualidade", "Qualidade e Monitoria (QA)", "Especialista" if is_analyst else "Monitoria",
                "Comercial (5x2)", r["channel_focus"], "Yasmin Raquel Maia Barbosa", "Yasmin Raquel Maia Barbosa",
                "Fortaleza - CE", "Próprio", hdate, r["role"],
            )

    # Supervisors (14: SUP01..SUP14 from DB)
    for r in portal_rows:
        if r["role"] == "supervisor":
            sec = r["channel_focus"]
            coord = COORD_MAP.get(sec, "Yasmin Raquel Maia Barbosa")
            add_emp(
                r["employee_id"], r["full_name"], r["username"], r["corporate_email"],
                "Supervisor(a) de Atendimento", "Supervisão de atendimento", sec, "Supervisão",
                r["shift"] or "Comercial", "Todos", coord, coord,
                "Fortaleza - CE", "Próprio", random_hire_date(rng, 300, 1200), "supervisor",
            )

    # Attendance Agents (240: AG001..AG240 from DB)
    agents_export_rows: list[dict] = []
    for r in portal_rows:
        if r["role"] == "agent":
            cf = r["channel_focus"] or "Suporte técnico (L1) · Voz"
            parts = [p.strip() for p in cf.split("·")]
            sec = parts[0]
            ch = parts[1] if len(parts) > 1 else ("Fila interna" if "L2" in sec else "Canais críticos")
            lvl = "L3" if "L3" in sec else ("L2" if "L2" in sec else "L1")
            coord = COORD_MAP.get(sec, "Juliana Vitória Carvalho Rocha")
            hdate = random_hire_date(rng, 25, 1100)
            add_emp(
                r["employee_id"], r["full_name"], r["username"], r["corporate_email"],
                f"Atendente {sec}", "Atendimento (L1, L2 e L3)", sec, lvl,
                r["shift"] or "Manhã", ch, r["supervisor_name"], coord,
                "Fortaleza - CE", "Próprio", hdate, "agent",
            )
            emp = employees[-1]
            agents_export_rows.append({
                "id_agente": emp["id_funcionario"],
                "matricula": emp["matricula"],
                "nome": emp["nome_completo"],
                "login": emp["login"],
                "email_institucional": emp["email_institucional"],
                "habilidade": sec,
                "canal": ch,
                "nivel": lvl,
                "turno": emp["turno"],
                "supervisor": emp["supervisor"],
                "coordenador": coord,
                "data_admissao": hdate,
                "data_desligamento": "",
                "folga_semanal": rng.randint(0, 6),
            })

    # Remaining areas to reach EXACT 600 own employees + 50 outsourced field technicians = 650
    remaining_specs = [
        # (prefix, count, area, sector, role_title, level, shift, supervisor, coordinator, hq_bias, vinculo)
        ("TEC", 130, "Técnicos de campo", "Operações de Campo (Equipe Própria)", "Técnico(a) de Instalação e Reparo FTTH", "Campo", "Comercial (6x1)", "Gestão de Campo Cajuí", "Fábio Henrique Santos Cavalcante", False, "Próprio"),
        ("LOJ", 60, "Lojas e vendas externas", "Comercial Presencial e PAP", "Consultor(a) de Vendas Externas / Loja", "Comercial", "Comercial (6x1)", "Gerência Comercial Regional", "Diretoria Comercial e Marketing", False, "Próprio"),
        ("NOC", 38, "NOC e engenharia de rede", "NOC / Zabbix / Engenharia Óptica", "Analista de Redes / NOC", "Especialista", "Plantão 24x7", "Coordenação de NOC e Rede", "Diretoria de Tecnologia e Rede", True, "Próprio"),
        ("DSP", 36, "Gestão, despacho e estoque de campo", "Despacho, Logística e Estoque ONT", "Analista de Despacho e Logística", "Operacional", "Comercial (6x1)", "Coordenação de Despacho", "Fábio Henrique Santos Cavalcante", True, "Próprio"),
        ("ADM", 34, "Administrativo, financeiro, RH e jurídico", "Corporativo (RH, Finanças, Jurídico)", "Analista Administrativo / RH / Jurídico", "Corporativo", "Comercial (5x2)", "Gerência Administrativa", "Diretoria Financeira e Administrativa", True, "Próprio"),
        ("TID", 19, "TI, dados e produto", "Sistemas, Salesforce, BI e Produto", "Analista de TI / Dados / Salesforce", "Especialista", "Comercial (5x2)", "Gerência de Tecnologia e Dados", "Diretoria de Tecnologia e Rede", True, "Próprio"),
        ("MKT", 10, "Marketing", "Marca, Mídia e Aquisição Digital", "Analista de Marketing e CX", "Corporativo", "Comercial (5x2)", "Gerência de Marketing", "Diretoria Comercial e Marketing", True, "Próprio"),
        ("PLN", 6, "Planejamento e treinamento", "WFM, Escala Genesys e T&D", "Analista de Planejamento / Instrutor(a) T&D", "Especialista", "Comercial (5x2)", "Yasmin Raquel Maia Barbosa", "Fábio Henrique Santos Cavalcante", True, "Próprio"),
        ("TER", 50, "Técnicos terceirizados (Fibra Rápida Serviços)", "Campo Terceirizado FTTH", "Técnico(a) FTTH Terceirizado", "Campo", "Comercial (6x1)", "Supervisão Fibra Rápida Serviços", "Fábio Henrique Santos Cavalcante", False, "Terceirizado"),
    ]

    for prefix, count, area, sector, title, lvl, shift, sup, coord, hq_bias, vinc in remaining_specs:
        for i in range(1, count + 1):
            nm = random_brazilian_name(rng, used_names)
            un = make_username(nm, used_usernames)
            domain = "fibrarapida.parceiro.cajuifibra.com.br" if vinc == "Terceirizado" else "cajuifibra.com.br"
            add_emp(
                f"{prefix}{i:03d}", nm, un, f"{un}@{domain}",
                title, area, sector, lvl, shift, "N/A", sup, coord,
                pick_city(rng, hq_bias=hq_bias), vinc,
            )

    # Verify exact headcounts
    own_count = sum(1 for e in employees if e["vinculo"] == "Próprio")
    out_count = sum(1 for e in employees if e["vinculo"] == "Terceirizado")
    assert own_count == 600, f"Expected 600 own employees, got {own_count}"
    assert out_count == 50, f"Expected 50 outsourced techs, got {out_count}"

    # 2. Write funcionarios_cajui.csv (UTF-8 with BOM for seamless Excel PT-BR opening)
    fieldnames = list(employees[0].keys())
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(employees)

    # 3. Sync data/agentes.csv (240 active agents)
    if agents_export_rows:
        with OUT_AGENTS_CSV.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(agents_export_rows[0].keys()))
            writer.writeheader()
            writer.writerows(agents_export_rows)

    # 4. Write funcionarios_cajui.xlsx (2 sheets: Funcionarios_Cajui + Resumo_por_Area)
    area_counter = Counter((e["area"], e["vinculo"]) for e in employees)
    summary_rows = [
        [area, vinc, cnt]
        for (area, vinc), cnt in sorted(area_counter.items(), key=lambda x: (-x[1], x[0][0]))
    ]
    summary_rows.append(["TOTAL PRÓPRIOS", "Próprio", own_count])
    summary_rows.append(["TOTAL TERCEIRIZADOS", "Terceirizado", out_count])
    summary_rows.append(["TOTAL GERAL CAJUÍ", "Todos", len(employees)])

    main_rows = [[e[k] for k in fieldnames] for e in employees]
    write_xlsx_stdlib(
        OUT_XLSX,
        [
            ("Funcionarios_Cajui", fieldnames, main_rows),
            ("Resumo_por_Area", ["Area", "Vinculo", "Quantidade"], summary_rows),
        ],
    )

    print(f"OK! Generated {OUT_CSV.name} and {OUT_XLSX.name}: {own_count} own + {out_count} outsourced = {len(employees)} total.")
    for (area, vinc), cnt in sorted(area_counter.items(), key=lambda x: -x[1]):
        print(f"  - {area} ({vinc}): {cnt}")


if __name__ == "__main__":
    main()
