"""
Generates the complete Power BI Desktop Project (`.pbip`) in Star Schema for Cajuí Fibra & Cajuí Móvel:
  Output folder: `<workspace>/powerbi/`
    - `Cajui_CX_Quality_BI.pbip`
    - `Cajui_CX_Quality_BI.SemanticModel/` (`definition.pbism` v1.0 + `model.bim` TMSL 1567)
    - `Cajui_CX_Quality_BI.Report/`        (`definition.pbir` v1.0 + `report.json` with 5 full visual pages + custom theme)
    - `star_schema_csv/`                   (8 clean BI-ready dimensional CSVs: dCalendario, dSemanas, dColaboradores, dOperadores, fKPIs_Mensal_12M, fKPIs_Semanal_NovDez, fAtendimentos_Dez2026, fMonitoria_IA_Dez2026)
    - `GUIA_POWERBI.md`                    (Star Schema docs, DAX catalog & open/refresh guide)

Uses en-US culture inside Power Query M (`Table.TransformColumnTypes(..., "en-US")`) so decimal points `.`
in CSVs ALWAYS import cleanly on Brazilian Portuguese (PT-BR) Windows Power BI Desktop!
"""

from __future__ import annotations

import csv
import json
import uuid
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = ROOT_DIR.parent.parent
RAW_DIR = WORKSPACE_ROOT / "dados_brutos"
PBI_DIR = WORKSPACE_ROOT / "powerbi"
STAR_DIR = PBI_DIR / "star_schema_csv"
SM_DIR = PBI_DIR / "Cajui_CX_Quality_BI.SemanticModel"
REP_DIR = PBI_DIR / "Cajui_CX_Quality_BI.Report"
THEME_DIR = REP_DIR / "StaticResources" / "RegisteredResources"


def save_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _count_csv_rows(path: Path) -> int:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


def build_star_schema_csvs(rebuild_base_csvs: bool = False) -> dict[str, int]:
    """Prepares/validates the BI Star Schema (4 Dimensions + 4 Facts) without overwriting live write-back CSVs."""
    STAR_DIR.mkdir(parents=True, exist_ok=True)

    base_files = [
        "dCalendario.csv",
        "dSemanas.csv",
        "dColaboradores.csv",
        "dOperadores.csv",
        "fKPIs_Mensal_12M.csv",
        "fKPIs_Semanal_NovDez.csv",
    ]
    all_base_exist = all((STAR_DIR / fn).exists() for fn in base_files)

    if rebuild_base_csvs or not all_base_exist:
        # 1. dCalendario (12 months of 2026 with official Cajuí operational events)
        cal_rows = [
            {"ano_mes": "2026-01", "data_inicio_mes": "2026-01-01", "ano": 2026, "mes_num": 1, "mes_nome": "Janeiro", "mes_abrev": "Jan/26", "trimestre": "T1 2026", "evento_operacional": "Base inicial (89k ativos)"},
            {"ano_mes": "2026-02", "data_inicio_mes": "2026-02-01", "ano": 2026, "mes_num": 2, "mes_nome": "Fevereiro", "mes_abrev": "Fev/26", "trimestre": "T1 2026", "evento_operacional": "Início lote ONT Velox VX-200 (15/02)"},
            {"ano_mes": "2026-03", "data_inicio_mes": "2026-03-01", "ano": 2026, "mes_num": 3, "mes_nome": "Março", "mes_abrev": "Mar/26", "trimestre": "T1 2026", "evento_operacional": "Migração cobrança (02/03) + Lançamento Cajuí Móvel (16/03)"},
            {"ano_mes": "2026-04", "data_inicio_mes": "2026-04-01", "ano": 2026, "mes_num": 4, "mes_nome": "Abril", "mes_abrev": "Abr/26", "trimestre": "T2 2026", "evento_operacional": "Pico fatura não chegou + envio WhatsApp (13/04)"},
            {"ano_mes": "2026-05", "data_inicio_mes": "2026-05-01", "ano": 2026, "mes_num": 5, "mes_nome": "Maio", "mes_abrev": "Mai/26", "trimestre": "T2 2026", "evento_operacional": "Saturação OLT Mossoró (01/05)"},
            {"ano_mes": "2026-06", "data_inicio_mes": "2026-06-01", "ano": 2026, "mes_num": 6, "mes_nome": "Junho", "mes_abrev": "Jun/26", "trimestre": "T2 2026", "evento_operacional": "Pico reincidência VX-200 + expansão"},
            {"ano_mes": "2026-07", "data_inicio_mes": "2026-07-01", "ano": 2026, "mes_num": 7, "mes_nome": "Julho", "mes_abrev": "Jul/26", "trimestre": "T3 2026", "evento_operacional": "Fim novas instalações VX-200 (01/07)"},
            {"ano_mes": "2026-08", "data_inicio_mes": "2026-08-01", "ano": 2026, "mes_num": 8, "mes_nome": "Agosto", "mes_abrev": "Ago/26", "trimestre": "T3 2026", "evento_operacional": "Confirmação de visita via WhatsApp (04/08)"},
            {"ano_mes": "2026-09", "data_inicio_mes": "2026-09-01", "ano": 2026, "mes_num": 9, "mes_nome": "Setembro", "mes_abrev": "Set/26", "trimestre": "T3 2026", "evento_operacional": "Estabilização FCR e expansão NE"},
            {"ano_mes": "2026-10", "data_inicio_mes": "2026-10-01", "ano": 2026, "mes_num": 10, "mes_nome": "Outubro", "mes_abrev": "Out/26", "trimestre": "T4 2026", "evento_operacional": "Pico de volume (116,9k contatos)"},
            {"ano_mes": "2026-11", "data_inicio_mes": "2026-11-01", "ano": 2026, "mes_num": 11, "mes_nome": "Novembro", "mes_abrev": "Nov/26", "trimestre": "T4 2026", "evento_operacional": "Implantação KB Salesforce (73 artigos) + Portal QA"},
            {"ano_mes": "2026-12", "data_inicio_mes": "2026-12-01", "ano": 2026, "mes_num": 12, "mes_nome": "Dezembro", "mes_abrev": "Dez/26", "trimestre": "T4 2026", "evento_operacional": "Calibração COPC + BI Diagnóstico (até 30/12)"},
        ]
        save_csv(STAR_DIR / "dCalendario.csv", list(cal_rows[0].keys()), cal_rows)

        # 2. dSemanas (4 weeks of Nov + 5 weeks of Dec up to 30/12)
        sem_rows = [
            {"semana_codigo": "2026-11-S1", "ano_mes": "2026-11", "mes_label": "Nov/26", "ordem_semana": 1, "semana_curta": "Nov S1", "periodo_semana": "Sem 1 (01/11 a 07/11)", "dias_uteis": 6, "eh_parcial": "Não"},
            {"semana_codigo": "2026-11-S2", "ano_mes": "2026-11", "mes_label": "Nov/26", "ordem_semana": 2, "semana_curta": "Nov S2", "periodo_semana": "Sem 2 (08/11 a 14/11)", "dias_uteis": 5, "eh_parcial": "Não"},
            {"semana_codigo": "2026-11-S3", "ano_mes": "2026-11", "mes_label": "Nov/26", "ordem_semana": 3, "semana_curta": "Nov S3", "periodo_semana": "Sem 3 (15/11 a 21/11)", "dias_uteis": 5, "eh_parcial": "Não"},
            {"semana_codigo": "2026-11-S4", "ano_mes": "2026-11", "mes_label": "Nov/26", "ordem_semana": 4, "semana_curta": "Nov S4", "periodo_semana": "Sem 4 (22/11 a 30/11)", "dias_uteis": 5, "eh_parcial": "Não"},
            {"semana_codigo": "2026-12-S1", "ano_mes": "2026-12", "mes_label": "Dez/26", "ordem_semana": 5, "semana_curta": "Dez S1", "periodo_semana": "Sem 1 (01/12 a 07/12)", "dias_uteis": 6, "eh_parcial": "Não"},
            {"semana_codigo": "2026-12-S2", "ano_mes": "2026-12", "mes_label": "Dez/26", "ordem_semana": 6, "semana_curta": "Dez S2", "periodo_semana": "Sem 2 (08/12 a 14/12)", "dias_uteis": 5, "eh_parcial": "Não"},
            {"semana_codigo": "2026-12-S3", "ano_mes": "2026-12", "mes_label": "Dez/26", "ordem_semana": 7, "semana_curta": "Dez S3", "periodo_semana": "Sem 3 (15/12 a 21/12)", "dias_uteis": 5, "eh_parcial": "Não"},
            {"semana_codigo": "2026-12-S4", "ano_mes": "2026-12", "mes_label": "Dez/26", "ordem_semana": 8, "semana_curta": "Dez S4", "periodo_semana": "Sem 4 (22/12 a 28/12)", "dias_uteis": 4, "eh_parcial": "Não"},
            {"semana_codigo": "2026-12-S5", "ano_mes": "2026-12", "mes_label": "Dez/26", "ordem_semana": 9, "semana_curta": "Dez S5*", "periodo_semana": "Sem 5 (29/12 a 30/12 · Parcial)", "dias_uteis": 2, "eh_parcial": "Sim"},
        ]
        save_csv(STAR_DIR / "dSemanas.csv", list(sem_rows[0].keys()), sem_rows)

        # 3. dColaboradores (650 rows)
        mat_rows = list(csv.DictReader((RAW_DIR / "matriz_colaboradores_cajui.csv").open(encoding="utf-8-sig")))
        save_csv(STAR_DIR / "dColaboradores.csv", list(mat_rows[0].keys()), mat_rows)

        # 4. dOperadores (240 rows)
        op_rows = list(csv.DictReader((RAW_DIR / "operadores_telemarketing_cajui.csv").open(encoding="utf-8-sig")))
        save_csv(STAR_DIR / "dOperadores.csv", list(op_rows[0].keys()), op_rows)

        # 5. fKPIs_Mensal_12M (slim Star Schema Fact: keys + numeric measures + quartile!)
        m_raw = list(csv.DictReader((RAW_DIR / "kpis_12_meses_operadores_cajui.csv").open(encoding="utf-8-sig")))
        m_cols = [
            "matricula", "id_funcionario", "ano_mes",
            "volume_atendimentos", "aderencia_escala_pct", "absenteismo_pct",
            "nota_qa", "qtd_monitorias", "ncg_zeramentos", "csat", "nps",
            "fcr_pct", "fcr_7d_pct", "recontato_24h_pct", "rechamada_7d_pct",
            "tma_seg", "tme_seg", "tph", "sla_20s_pct",
            "escalonamento_l2_pct", "taxa_retencao_pct", "conversao_vendas_pct",
            "quartil_bpo_mes",
        ]
        save_csv(STAR_DIR / "fKPIs_Mensal_12M.csv", m_cols, m_raw)

        # 6. fKPIs_Semanal_NovDez (slim Star Schema Fact: keys + numeric measures + quartile!)
        w_raw = list(csv.DictReader((RAW_DIR / "kpis_semanais_nov_dez_cajui.csv").open(encoding="utf-8-sig")))
        w_cols = [
            "matricula", "id_funcionario", "ano_mes", "semana_codigo",
            "volume_atendimentos", "aderencia_escala_pct",
            "nota_qa", "qtd_monitorias", "ncg_zeramentos", "csat", "nps",
            "fcr_pct", "fcr_7d_pct", "recontato_24h_pct", "rechamada_7d_pct",
            "tma_seg", "tph", "sla_20s_pct",
            "escalonamento_l2_pct", "taxa_retencao_pct", "conversao_vendas_pct",
            "quartil_bpo_semana",
        ]
        save_csv(STAR_DIR / "fKPIs_Semanal_NovDez.csv", w_cols, w_raw)

    # Validate referential integrity across December 2026 facts without overwriting them
    op_rows_cur = list(csv.DictReader((STAR_DIR / "dOperadores.csv").open(encoding="utf-8-sig")))
    op_mats = {r["matricula"] for r in op_rows_cur}
    op_ids = {r["id_funcionario"] for r in op_rows_cur}

    at_path = STAR_DIR / "fAtendimentos_Dez2026.csv"
    ai_path = STAR_DIR / "fMonitoria_IA_Dez2026.csv"
    at_rows = list(csv.DictReader(at_path.open(encoding="utf-8-sig")))
    ai_rows = list(csv.DictReader(ai_path.open(encoding="utf-8-sig")))

    orphan_at = sum(1 for r in at_rows if r["matricula"] not in op_mats)
    orphan_ai = sum(1 for r in ai_rows if r["agent_employee_id"] not in op_ids)
    at_ids = {r["id_contato"] for r in at_rows}
    matched_ai = sum(1 for r in ai_rows if r["contact_id"] in at_ids)
    assert orphan_at == 0, f"Found {orphan_at} orphan matricula rows in fAtendimentos_Dez2026.csv"
    assert orphan_ai == 0, f"Found {orphan_ai} orphan agent_employee_id rows in fMonitoria_IA_Dez2026.csv"
    assert matched_ai == len(ai_rows) == len(at_rows), f"Expected 1:1 contact_id match, got {matched_ai}/{len(ai_rows)} vs {len(at_rows)}"

    return {
        "dCalendario": _count_csv_rows(STAR_DIR / "dCalendario.csv"),
        "dSemanas": _count_csv_rows(STAR_DIR / "dSemanas.csv"),
        "dColaboradores": _count_csv_rows(STAR_DIR / "dColaboradores.csv"),
        "dOperadores": len(op_rows_cur),
        "fKPIs_Mensal_12M": _count_csv_rows(STAR_DIR / "fKPIs_Mensal_12M.csv"),
        "fKPIs_Semanal_NovDez": _count_csv_rows(STAR_DIR / "fKPIs_Semanal_NovDez.csv"),
        "fAtendimentos_Dez2026": len(at_rows),
        "fMonitoria_IA_Dez2026": len(ai_rows),
    }


def make_m_csv_query(filename: str, typed_cols: list[tuple[str, str]]) -> list[str]:
    """Generates Power Query M reading UTF-8 CSV with explicit en-US culture for safe PT-BR decimals."""
    m_type_map = {
        "string": "type text",
        "int64": "Int64.Type",
        "double": "type number",
        "dateTime": "type date",
    }
    pairs = ", ".join(f'{{"{c}", {m_type_map[t]}}}' for c, t in typed_cols)
    return [
        "let",
        f'    Fonte = Csv.Document(File.Contents(PastaDados & "\\{filename}"), [Delimiter=",", Columns={len(typed_cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),",
        f'    Tipos = Table.TransformColumnTypes(Cabecalhos, {{{pairs}}}, "en-US")',
        "in",
        "    Tipos",
    ]


def make_m_csv_query_enriched(
    filename: str,
    raw_typed_cols: list[tuple[str, str]],
    derived_steps: list[tuple[str, str, str]],
) -> list[str]:
    """Resilient M query without hardcoded column count, selecting modeled columns + derived PT-BR/week keys."""
    m_type_map = {
        "string": "type text",
        "int64": "Int64.Type",
        "double": "type number",
        "dateTime": "type date",
    }
    select_list = ", ".join(f'"{c}"' for c, _ in raw_typed_cols)
    pairs = ", ".join(f'{{"{c}", {m_type_map[t]}}}' for c, t in raw_typed_cols)
    lines = [
        "let",
        f'    Fonte = Csv.Document(File.Contents(PastaDados & "\\{filename}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),",
        f"    Selecionadas = Table.SelectColumns(Cabecalhos, {{{select_list}}}),",
        f'    Tipos = Table.TransformColumnTypes(Selecionadas, {{{pairs}}}, "en-US")',
    ]
    prev = "Tipos"
    for idx, (col_name, expr_m, dtype) in enumerate(derived_steps, start=1):
        step = f"Derivado{idx}"
        lines[-1] = lines[-1] + ","
        lines.append(f'    {step} = Table.AddColumn({prev}, "{col_name}", each {expr_m}, {m_type_map[dtype]})')
        prev = step
    lines.extend(["in", f"    {prev}"])
    return lines


def col_def(name: str, dtype: str, fmt: str = "", summarize: str = "none", sort_by: str = "") -> dict:
    d: dict = {
        "name": name,
        "dataType": dtype,
        "sourceColumn": name,
        "summarizeBy": summarize,
    }
    if fmt:
        d["formatString"] = fmt
    if sort_by:
        d["sortByColumn"] = sort_by
    return d


def build_semantic_model() -> dict:
    """Builds complete TMSL 1567 `model.bim` with Star Schema tables, 10 relationships & 61 DAX measures."""
    d_cal_cols = [
        ("ano_mes", "string", "", "none", ""),
        ("data_inicio_mes", "dateTime", "dd/mm/yyyy", "none", ""),
        ("ano", "int64", "0", "none", ""),
        ("mes_num", "int64", "0", "none", ""),
        ("mes_nome", "string", "", "none", "mes_num"),
        ("mes_abrev", "string", "", "none", "mes_num"),
        ("trimestre", "string", "", "none", ""),
        ("evento_operacional", "string", "", "none", ""),
    ]
    d_sem_cols = [
        ("semana_codigo", "string", "", "none", ""),
        ("ano_mes", "string", "", "none", ""),
        ("mes_label", "string", "", "none", ""),
        ("ordem_semana", "int64", "0", "none", ""),
        ("semana_curta", "string", "", "none", "ordem_semana"),
        ("periodo_semana", "string", "", "none", "ordem_semana"),
        ("dias_uteis", "int64", "0", "none", ""),
        ("eh_parcial", "string", "", "none", ""),
    ]
    d_col_cols = [
        ("id_funcionario", "string", "", "none", ""),
        ("matricula", "string", "", "none", ""),
        ("cpf", "string", "", "none", ""),
        ("nome_completo", "string", "", "none", ""),
        ("login", "string", "", "none", ""),
        ("email_institucional", "string", "", "none", ""),
        ("cargo", "string", "", "none", ""),
        ("area", "string", "", "none", ""),
        ("setor", "string", "", "none", ""),
        ("nivel", "string", "", "none", ""),
        ("supervisor", "string", "", "none", ""),
        ("coordenador", "string", "", "none", ""),
        ("gerente", "string", "", "none", ""),
        ("diretor", "string", "", "none", ""),
        ("data_admissao", "dateTime", "dd/mm/yyyy", "none", ""),
        ("tempo_empresa_meses", "int64", "0", "average", ""),
        ("tempo_empresa_texto", "string", "", "none", ""),
        ("turno", "string", "", "none", ""),
        ("escala", "string", "", "none", ""),
        ("horario_entrada", "string", "", "none", ""),
        ("horario_saida", "string", "", "none", ""),
        ("jornada_diaria", "string", "", "none", ""),
        ("site_operacao", "string", "", "none", ""),
        ("local_unidade", "string", "", "none", ""),
        ("cidade_base", "string", "", "none", ""),
        ("estado_uf", "string", "", "none", ""),
        ("regime_trabalho", "string", "", "none", ""),
        ("canal_principal", "string", "", "none", ""),
        ("vinculo", "string", "", "none", ""),
        ("status", "string", "", "none", ""),
    ]
    d_op_cols = [
        ("id_funcionario", "string", "", "none", ""),
        ("matricula", "string", "", "none", ""),
        ("cpf", "string", "", "none", ""),
        ("nome_completo", "string", "", "none", ""),
        ("email_institucional", "string", "", "none", ""),
        ("cargo", "string", "", "none", ""),
        ("setor", "string", "", "none", ""),
        ("nivel_atendimento", "string", "", "none", ""),
        ("supervisor", "string", "", "none", ""),
        ("coordenador", "string", "", "none", ""),
        ("gerente", "string", "", "none", ""),
        ("data_admissao", "dateTime", "dd/mm/yyyy", "none", ""),
        ("tempo_empresa_meses", "int64", "0", "average", ""),
        ("faixa_senioridade", "string", "", "none", ""),
        ("site_operacao", "string", "", "none", ""),
        ("local_unidade", "string", "", "none", ""),
        ("cidade_base", "string", "", "none", ""),
        ("estado_uf", "string", "", "none", ""),
        ("regime_trabalho", "string", "", "none", ""),
        ("turno", "string", "", "none", ""),
        ("escala", "string", "", "none", ""),
        ("horario_entrada", "string", "", "none", ""),
        ("horario_saida", "string", "", "none", ""),
        ("hora_log_media", "string", "", "none", ""),
        ("desvio_log_min", "int64", "0", "average", ""),
        ("pausa_1_10min", "string", "", "none", ""),
        ("pausa_lanche_20min", "string", "", "none", ""),
        ("pausa_2_10min", "string", "", "none", ""),
        ("total_pausas_min", "int64", "0", "average", ""),
        ("modalidade_atendimento", "string", "", "none", ""),
        ("canal_exclusivo", "string", "", "none", ""),
        ("tipo_fluxo", "string", "", "none", ""),
        ("quartil_atual_bpo", "string", "", "none", ""),
        ("perfil_correlacao_kpi", "string", "", "none", ""),
    ]
    f_mensal_cols = [
        ("matricula", "string", "", "none", ""),
        ("id_funcionario", "string", "", "none", ""),
        ("ano_mes", "string", "", "none", ""),
        ("volume_atendimentos", "int64", "#,0", "sum", ""),
        ("aderencia_escala_pct", "double", "0.0", "average", ""),
        ("absenteismo_pct", "double", "0.0", "average", ""),
        ("nota_qa", "double", "0.0", "average", ""),
        ("qtd_monitorias", "int64", "#,0", "sum", ""),
        ("ncg_zeramentos", "int64", "#,0", "sum", ""),
        ("csat", "double", "0.00", "average", ""),
        ("nps", "double", "0.0", "average", ""),
        ("fcr_pct", "double", "0.0", "average", ""),
        ("fcr_7d_pct", "double", "0.0", "average", ""),
        ("recontato_24h_pct", "double", "0.0", "average", ""),
        ("rechamada_7d_pct", "double", "0.0", "average", ""),
        ("tma_seg", "int64", "#,0", "average", ""),
        ("tme_seg", "double", "0", "average", ""),
        ("tph", "double", "0.00", "average", ""),
        ("sla_20s_pct", "double", "0.0", "average", ""),
        ("escalonamento_l2_pct", "double", "0.0", "average", ""),
        ("taxa_retencao_pct", "double", "0.0", "average", ""),
        ("conversao_vendas_pct", "double", "0.0", "average", ""),
        ("quartil_bpo_mes", "string", "", "none", ""),
    ]
    f_semanal_cols = [
        ("matricula", "string", "", "none", ""),
        ("id_funcionario", "string", "", "none", ""),
        ("ano_mes", "string", "", "none", ""),
        ("semana_codigo", "string", "", "none", ""),
        ("volume_atendimentos", "int64", "#,0", "sum", ""),
        ("aderencia_escala_pct", "double", "0.0", "average", ""),
        ("nota_qa", "double", "0.0", "average", ""),
        ("qtd_monitorias", "int64", "#,0", "sum", ""),
        ("ncg_zeramentos", "int64", "#,0", "sum", ""),
        ("csat", "double", "0.00", "average", ""),
        ("nps", "double", "0.0", "average", ""),
        ("fcr_pct", "double", "0.0", "average", ""),
        ("fcr_7d_pct", "double", "0.0", "average", ""),
        ("recontato_24h_pct", "double", "0.0", "average", ""),
        ("rechamada_7d_pct", "double", "0.0", "average", ""),
        ("tma_seg", "int64", "#,0", "average", ""),
        ("tph", "double", "0.00", "average", ""),
        ("sla_20s_pct", "double", "0.0", "average", ""),
        ("escalonamento_l2_pct", "double", "0.0", "average", ""),
        ("taxa_retencao_pct", "double", "0.0", "average", ""),
        ("conversao_vendas_pct", "double", "0.0", "average", ""),
        ("quartil_bpo_semana", "string", "", "none", ""),
    ]

    f_atend_raw_cols = [
        ("id_contato", "string", "", "none", ""),
        ("protocolo", "string", "", "none", ""),
        ("data_contato", "dateTime", "dd/mm/yyyy", "none", ""),
        ("hora_inicio", "string", "", "none", ""),
        ("duracao_seg", "int64", "#,0", "average", ""),
        ("operador_id", "string", "", "none", ""),
        ("matricula", "string", "", "none", ""),
        ("canal_salesforce", "string", "", "none", ""),
        ("canal_portal", "string", "", "none", ""),
        ("cliente_id", "string", "", "none", ""),
        ("cliente_nome", "string", "", "none", ""),
        ("cliente_cidade", "string", "", "none", ""),
        ("produto_plano", "string", "", "none", ""),
        ("modelo_ont", "string", "", "none", ""),
        ("processo_kb", "string", "", "none", ""),
        ("motivo", "string", "", "none", ""),
        ("submotivo", "string", "", "none", ""),
        ("tabulacao_sf", "string", "", "none", ""),
        ("desfecho_sf", "string", "", "none", ""),
        ("passos_kb", "int64", "0", "average", ""),
        ("contingencias_sistema", "int64", "0", "sum", ""),
        ("classificacao_contato_status", "string", "", "none", ""),
        ("id_cadeia_fcr", "string", "", "none", ""),
        ("ordem_cadeia", "int64", "0", "none", ""),
        ("total_contatos_cadeia", "int64", "0", "none", ""),
        ("voltas_sf", "int64", "0", "sum", ""),
        ("gera_recontato_24h", "string", "", "none", ""),
        ("horas_desde_anterior", "double", "0.0", "average", ""),
        ("csat_convidado", "string", "", "none", ""),
        ("csat_respondido", "string", "", "none", ""),
        ("csat_nota", "int64", "0.00", "average", ""),
        ("nps_respondido", "string", "", "none", ""),
        ("nps_nota", "int64", "0.0", "average", ""),
        ("nps_categoria", "string", "", "none", ""),
        ("motivo_desconexao", "string", "", "none", ""),
        ("cenario_qualidade", "string", "", "none", ""),
        ("ficha_monitoria_indicada", "string", "", "none", ""),
        ("nota_qa_esperada", "int64", "0.0", "average", ""),
        ("ncg_codigo", "string", "", "none", ""),
        ("pilar_causa_raiz", "string", "", "none", ""),
        ("abertura_seg", "int64", "0.0", "average", ""),
        ("silencio_max_seg", "int64", "0.0", "average", ""),
        ("possui_audio_wav", "string", "", "none", ""),
        ("arquivo_audio_wav", "string", "", "none", ""),
        ("registrado_salesforce", "string", "", "none", ""),
    ]
    f_atend_derived_cols = [
        ("semana_pbi", "string", "", "none", ""),
    ]
    f_atend_derived_m = [
        (
            "semana_pbi",
            'if Date.Day([data_contato]) <= 7 then "2026-12-S1" else if Date.Day([data_contato]) <= 14 then "2026-12-S2" else if Date.Day([data_contato]) <= 21 then "2026-12-S3" else if Date.Day([data_contato]) <= 28 then "2026-12-S4" else "2026-12-S5"',
            "string",
        ),
    ]

    f_ai_raw_cols = [
        ("audit_id", "string", "", "none", ""),
        ("contact_id", "string", "", "none", ""),
        ("protocol", "string", "", "none", ""),
        ("contact_date", "dateTime", "dd/mm/yyyy", "none", ""),
        ("contact_time", "string", "", "none", ""),
        ("agent_employee_id", "string", "", "none", ""),
        ("channel", "string", "", "none", ""),
        ("customer_id", "string", "", "none", ""),
        ("customer_name", "string", "", "none", ""),
        ("product", "string", "", "none", ""),
        ("kb_process", "string", "", "none", ""),
        ("motif", "string", "", "none", ""),
        ("submotif", "string", "", "none", ""),
        ("sf_classification_status", "string", "", "none", ""),
        ("disconnect_reason", "string", "", "none", ""),
        ("csat_score", "int64", "0.00", "average", ""),
        ("nps_score", "int64", "0.0", "average", ""),
        ("fcr_chain_id", "string", "", "none", ""),
        ("fcr_order", "int64", "0", "none", ""),
        ("fcr_total", "int64", "0", "none", ""),
        ("has_wav", "int64", "0", "sum", ""),
        ("routed_scorecard_id", "string", "", "none", ""),
        ("ai_engine_mode", "string", "", "none", ""),
        ("ai_score", "double", "0.0", "average", ""),
        ("ai_is_zeroed_ncg", "int64", "0", "sum", ""),
        ("ai_ncg_code", "string", "", "none", ""),
        ("ai_pillar", "string", "", "none", ""),
        ("ai_confidence_pct", "double", "0.0", "average", ""),
        ("semaphore_bucket", "string", "", "none", ""),
        ("nr17_shift_ok", "int64", "0", "sum", ""),
        ("review_status", "string", "", "none", ""),
        ("human_final_score", "double", "0.0", "average", ""),
        ("human_ncg_code", "string", "", "none", ""),
        ("human_delta_score", "double", "0.0", "average", ""),
    ]
    f_ai_derived_cols = [
        ("semana_pbi", "string", "", "none", ""),
        ("semaforo_label", "string", "", "none", ""),
        ("status_revisao_label", "string", "", "none", ""),
        ("ncg_label", "string", "", "none", ""),
    ]
    f_ai_derived_m = [
        (
            "semana_pbi",
            'if Date.Day([contact_date]) <= 7 then "2026-12-S1" else if Date.Day([contact_date]) <= 14 then "2026-12-S2" else if Date.Day([contact_date]) <= 21 then "2026-12-S3" else if Date.Day([contact_date]) <= 28 then "2026-12-S4" else "2026-12-S5"',
            "string",
        ),
        (
            "semaforo_label",
            'if [semaphore_bucket] = "red_critical" then "🔴 Crítico (NCG)" else if [semaphore_bucket] = "yellow_review" then "🟡 Revisão Humana" else "🟢 Auto-Aprovado"',
            "string",
        ),
        (
            "status_revisao_label",
            'if [review_status] = "pending_review" then "Pendente Revisão" else if [review_status] = "auto_approved" then "Auto-Aprovado IA" else if [review_status] = "approved" then "Aprovado Analista" else "Ajustado Analista"',
            "string",
        ),
        (
            "ncg_label",
            'if [ai_ncg_code] = null or [ai_ncg_code] = "" then "Sem NCG" else [ai_ncg_code]',
            "string",
        ),
    ]

    def make_table(name: str, csv_name: str, cols_spec: list[tuple[str, str, str, str, str]], extra_meta: dict | None = None) -> dict:
        t = {
            "name": name,
            "columns": [col_def(*c) for c in cols_spec],
            "partitions": [{
                "name": name,
                "mode": "import",
                "source": {
                    "type": "m",
                    "expression": make_m_csv_query(csv_name, [(c[0], c[1]) for c in cols_spec]),
                },
            }],
        }
        if extra_meta:
            t.update(extra_meta)
        return t

    def make_enriched_table(
        name: str,
        csv_name: str,
        raw_cols_spec: list[tuple[str, str, str, str, str]],
        derived_cols_spec: list[tuple[str, str, str, str, str]],
        derived_m: list[tuple[str, str, str]],
    ) -> dict:
        return {
            "name": name,
            "columns": [col_def(*c) for c in raw_cols_spec + derived_cols_spec],
            "partitions": [{
                "name": name,
                "mode": "import",
                "source": {
                    "type": "m",
                    "expression": make_m_csv_query_enriched(
                        csv_name,
                        [(c[0], c[1]) for c in raw_cols_spec],
                        derived_m,
                    ),
                },
            }],
        }

    measures_spec = [
        # 01. Headcount & Escala
        ("Total Colaboradores", "COUNTROWS(dColaboradores)", "#,0", "01. Headcount & Escala"),
        ("Total Operadores", "COUNTROWS(dOperadores)", "#,0", "01. Headcount & Escala"),
        ("Operadores Voz", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[modalidade_atendimento] = "Voz (Exclusivo)")', "#,0", "01. Headcount & Escala"),
        ("Operadores Digital", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[modalidade_atendimento] = "Digital (Exclusivo Chat/WhatsApp)")', "#,0", "01. Headcount & Escala"),
        ("Operadores L2 Backoffice", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[modalidade_atendimento] = "Backoffice L2")', "#,0", "01. Headcount & Escala"),
        ("Operadores L3 Criticos", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[modalidade_atendimento] = "Canais Críticos L3")', "#,0", "01. Headcount & Escala"),
        ("Conformidade NR17 %", "DIVIDE(CALCULATE(COUNTROWS(dOperadores), dOperadores[total_pausas_min] = 40), COUNTROWS(dOperadores), 0)", "0.0%", "01. Headcount & Escala"),
        ("Tempo Medio Empresa (Meses)", "AVERAGE(dColaboradores[tempo_empresa_meses])", "0.0", "01. Headcount & Escala"),
        # 02. KPIs 12 Meses
        ("Volume 12M", "SUM(fKPIs_Mensal_12M[volume_atendimentos])", "#,0", "02. KPIs 12 Meses"),
        ("Nota QA 12M", "AVERAGE(fKPIs_Mensal_12M[nota_qa])", "0.0", "02. KPIs 12 Meses"),
        ("CSAT 12M", "AVERAGE(fKPIs_Mensal_12M[csat])", "0.00", "02. KPIs 12 Meses"),
        ("NPS 12M", "AVERAGE(fKPIs_Mensal_12M[nps])", "0.0", "02. KPIs 12 Meses"),
        ("FCR % 12M", "AVERAGE(fKPIs_Mensal_12M[fcr_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("FCR 7d % 12M", "AVERAGE(fKPIs_Mensal_12M[fcr_7d_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Recontato 24h % 12M", "AVERAGE(fKPIs_Mensal_12M[recontato_24h_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Rechamada 7d % 12M", "AVERAGE(fKPIs_Mensal_12M[rechamada_7d_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("TMA (s) 12M", "AVERAGE(fKPIs_Mensal_12M[tma_seg])", "#,0", "02. KPIs 12 Meses"),
        ("TPH 12M", "AVERAGE(fKPIs_Mensal_12M[tph])", "0.00", "02. KPIs 12 Meses"),
        ("SLA 20s % 12M", "AVERAGE(fKPIs_Mensal_12M[sla_20s_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Escalonamento L2 % 12M", "AVERAGE(fKPIs_Mensal_12M[escalonamento_l2_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Taxa Retencao % 12M", "AVERAGE(fKPIs_Mensal_12M[taxa_retencao_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Conversao Vendas % 12M", "AVERAGE(fKPIs_Mensal_12M[conversao_vendas_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Aderencia Escala % 12M", "AVERAGE(fKPIs_Mensal_12M[aderencia_escala_pct]) / 100", "0.0%", "02. KPIs 12 Meses"),
        ("Total NCG 12M", "SUM(fKPIs_Mensal_12M[ncg_zeramentos])", "#,0", "02. KPIs 12 Meses"),
        # 03. KPIs Semanais Nov-Dez
        ("Volume Semanal", "SUM(fKPIs_Semanal_NovDez[volume_atendimentos])", "#,0", "03. KPIs Semanais Nov-Dez"),
        ("Nota QA Semanal", "AVERAGE(fKPIs_Semanal_NovDez[nota_qa])", "0.0", "03. KPIs Semanais Nov-Dez"),
        ("CSAT Semanal", "AVERAGE(fKPIs_Semanal_NovDez[csat])", "0.00", "03. KPIs Semanais Nov-Dez"),
        ("Recontato 24h Semanal %", "AVERAGE(fKPIs_Semanal_NovDez[recontato_24h_pct]) / 100", "0.0%", "03. KPIs Semanais Nov-Dez"),
        ("FCR Semanal %", "AVERAGE(fKPIs_Semanal_NovDez[fcr_pct]) / 100", "0.0%", "03. KPIs Semanais Nov-Dez"),
        ("TMA Semanal (s)", "AVERAGE(fKPIs_Semanal_NovDez[tma_seg])", "#,0", "03. KPIs Semanais Nov-Dez"),
        # 04. Metas, Deltas & Quartis BPO
        ("Delta QA vs Meta 90", "[Nota QA 12M] - 90", "+0.0;-0.0;0.0", "04. Metas & Quartis BPO"),
        ("Delta CSAT vs Meta 4", "[CSAT 12M] - 4", "+0.00;-0.00;0.00", "04. Metas & Quartis BPO"),
        ("Operadores Q1 (Top)", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[quartil_atual_bpo] = "Q1")', "#,0", "04. Metas & Quartis BPO"),
        ("Operadores Q4 (Critico)", 'CALCULATE(COUNTROWS(dOperadores), dOperadores[quartil_atual_bpo] = "Q4")', "#,0", "04. Metas & Quartis BPO"),
        # 05. Monitoria IA (Auto-QA)
        ("Total Auditorias IA", "COUNTROWS(fMonitoria_IA_Dez2026)", "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Cobertura IA %", "DIVIDE(COUNTROWS(fMonitoria_IA_Dez2026), COUNTROWS(fAtendimentos_Dez2026), 0)", "0.0%", "05. Monitoria IA (Auto-QA)"),
        ("Nota Media IA", "AVERAGE(fMonitoria_IA_Dez2026[ai_score])", "0.0", "05. Monitoria IA (Auto-QA)"),
        ("Confianca Media IA %", "AVERAGE(fMonitoria_IA_Dez2026[ai_confidence_pct]) / 100", "0.0%", "05. Monitoria IA (Auto-QA)"),
        ("Total NCGs IA", "SUM(fMonitoria_IA_Dez2026[ai_is_zeroed_ncg])", "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Taxa NCG IA %", "DIVIDE(SUM(fMonitoria_IA_Dez2026[ai_is_zeroed_ncg]), COUNTROWS(fMonitoria_IA_Dez2026), 0)", "0.0%", "05. Monitoria IA (Auto-QA)"),
        ("Semaforo Vermelho (Critico)", 'CALCULATE(COUNTROWS(fMonitoria_IA_Dez2026), fMonitoria_IA_Dez2026[semaphore_bucket] = "red_critical")', "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Semaforo Amarelo (Revisao)", 'CALCULATE(COUNTROWS(fMonitoria_IA_Dez2026), fMonitoria_IA_Dez2026[semaphore_bucket] = "yellow_review")', "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Semaforo Verde (Auto)", 'CALCULATE(COUNTROWS(fMonitoria_IA_Dez2026), fMonitoria_IA_Dez2026[semaphore_bucket] = "green_auto")', "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Abandonos Pesquisa CSAT (NCG-02)", 'CALCULATE(COUNTROWS(fMonitoria_IA_Dez2026), fMonitoria_IA_Dez2026[ai_ncg_code] = "NCG-02")', "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Taxa Abandono CSAT %", "DIVIDE([Abandonos Pesquisa CSAT (NCG-02)], COUNTROWS(fMonitoria_IA_Dez2026), 0)", "0.0%", "05. Monitoria IA (Auto-QA)"),
        ("Audios WAV Reais", "SUM(fMonitoria_IA_Dez2026[has_wav])", "#,0", "05. Monitoria IA (Auto-QA)"),
        ("Horas Economizadas Mes (IA)", "DIVIDE([Semaforo Verde (Auto)] * 6.5 + [Semaforo Amarelo (Revisao)] * 4.0, 60, 0)", "0.0", "05. Monitoria IA (Auto-QA)"),
        ("Impacto Pilar (pp)", "VAR TotalGeral = CALCULATE(COUNTROWS(fMonitoria_IA_Dez2026), ALLSELECTED(fMonitoria_IA_Dez2026[ai_pillar])) VAR PerdaPilar = SUMX(fMonitoria_IA_Dez2026, 100 - fMonitoria_IA_Dez2026[ai_score]) RETURN -DIVIDE(PerdaPilar, TotalGeral, 0)", "+0.0;-0.0;0.0", "05. Monitoria IA (Auto-QA)"),
        ("Kappa MSA (IA x Humano)", 'VAR Revisados = FILTER(fMonitoria_IA_Dez2026, NOT(ISBLANK(fMonitoria_IA_Dez2026[human_final_score]))) VAR N = COUNTROWS(Revisados) VAR TP = COUNTROWS(FILTER(Revisados, fMonitoria_IA_Dez2026[ai_is_zeroed_ncg] = 1 && COALESCE(fMonitoria_IA_Dez2026[human_ncg_code], "") <> "")) VAR TN = COUNTROWS(FILTER(Revisados, fMonitoria_IA_Dez2026[ai_is_zeroed_ncg] = 0 && COALESCE(fMonitoria_IA_Dez2026[human_ncg_code], "") = "")) VAR FP = COUNTROWS(FILTER(Revisados, fMonitoria_IA_Dez2026[ai_is_zeroed_ncg] = 1 && COALESCE(fMonitoria_IA_Dez2026[human_ncg_code], "") = "")) VAR FN = COUNTROWS(FILTER(Revisados, fMonitoria_IA_Dez2026[ai_is_zeroed_ncg] = 0 && COALESCE(fMonitoria_IA_Dez2026[human_ncg_code], "") <> "")) VAR Po = DIVIDE(TP + TN, N, 0) VAR Pe = DIVIDE((TP + FP) * (TP + FN) + (FN + TN) * (FP + TN), N * N, 0) RETURN IF(N = 0, BLANK(), IF(Pe >= 1, 1, DIVIDE(Po - Pe, 1 - Pe, 0)))', "0.000", "05. Monitoria IA (Auto-QA)"),
        ("Kappa MSA (IA x Gabarito)", 'VAR Base = ADDCOLUMNS(fMonitoria_IA_Dez2026, "__gt_ncg", IF(COALESCE(LOOKUPVALUE(fAtendimentos_Dez2026[ncg_codigo], fAtendimentos_Dez2026[id_contato], fMonitoria_IA_Dez2026[contact_id]), "") <> "", 1, 0)) VAR N = COUNTROWS(Base) VAR TP = COUNTROWS(FILTER(Base, [ai_is_zeroed_ncg] = 1 && [__gt_ncg] = 1)) VAR TN = COUNTROWS(FILTER(Base, [ai_is_zeroed_ncg] = 0 && [__gt_ncg] = 0)) VAR FP = COUNTROWS(FILTER(Base, [ai_is_zeroed_ncg] = 1 && [__gt_ncg] = 0)) VAR FN = COUNTROWS(FILTER(Base, [ai_is_zeroed_ncg] = 0 && [__gt_ncg] = 1)) VAR Po = DIVIDE(TP + TN, N, 0) VAR Pe = DIVIDE((TP + FP) * (TP + FN) + (FN + TN) * (FP + TN), N * N, 0) RETURN IF(N = 0, BLANK(), IF(Pe >= 1, 1, DIVIDE(Po - Pe, 1 - Pe, 0)))', "0.000", "05. Monitoria IA (Auto-QA)"),
        ("Aderencia NR17 Contatos %", "DIVIDE(SUM(fMonitoria_IA_Dez2026[nr17_shift_ok]), COUNTROWS(fMonitoria_IA_Dez2026), 0)", "0.0%", "05. Monitoria IA (Auto-QA)"),
        # 06. Atendimentos Dez/26 & FCR
        ("Total Contatos Dez26", "COUNTROWS(fAtendimentos_Dez2026)", "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("Contatos no Salesforce", 'CALCULATE(COUNTROWS(fAtendimentos_Dez2026), fAtendimentos_Dez2026[registrado_salesforce] = "Sim")', "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("Classificacao SF Correta %", 'DIVIDE(CALCULATE(COUNTROWS(fAtendimentos_Dez2026), fAtendimentos_Dez2026[classificacao_contato_status] = "Classificado Corretamente"), COUNTROWS(fAtendimentos_Dez2026), 0)', "0.0%", "06. Atendimentos Dez/26 & FCR"),
        ("Classificacao SF Incorreta", 'CALCULATE(COUNTROWS(fAtendimentos_Dez2026), fAtendimentos_Dez2026[classificacao_contato_status] = "Classificação Incorreta / Divergente")', "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("Classificacao SF Em Branco", 'CALCULATE(COUNTROWS(fAtendimentos_Dez2026), fAtendimentos_Dez2026[classificacao_contato_status] = "Sem Classificação (Em Branco)")', "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("Cadeias FCR Unicas", 'CALCULATE(DISTINCTCOUNT(fAtendimentos_Dez2026[id_cadeia_fcr]), fAtendimentos_Dez2026[id_cadeia_fcr] <> "")', "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("Contatos em Cadeia FCR", 'CALCULATE(COUNTROWS(fAtendimentos_Dez2026), fAtendimentos_Dez2026[id_cadeia_fcr] <> "")', "#,0", "06. Atendimentos Dez/26 & FCR"),
        ("CSAT Medio Dez26", "AVERAGE(fAtendimentos_Dez2026[csat_nota])", "0.00", "06. Atendimentos Dez/26 & FCR"),
        ("Abertura Media (s)", "AVERAGE(fAtendimentos_Dez2026[abertura_seg])", "0.0", "06. Atendimentos Dez/26 & FCR"),
        ("Silencio Max Medio (s)", "AVERAGE(fAtendimentos_Dez2026[silencio_max_seg])", "0.0", "06. Atendimentos Dez/26 & FCR"),
    ]

    measures_table = {
        "name": "_Medidas_DAX",
        "columns": [{
            "name": "Coluna",
            "dataType": "string",
            "isHidden": True,
            "sourceColumn": "Coluna",
            "summarizeBy": "none",
        }],
        "measures": [
            {"name": nm, "expression": expr, "formatString": fmt, "displayFolder": folder}
            for nm, expr, fmt, folder in measures_spec
        ],
        "partitions": [{
            "name": "_Medidas_DAX",
            "mode": "import",
            "source": {
                "type": "m",
                "expression": [
                    "let",
                    '    Fonte = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [Coluna = _t])',
                    "in",
                    "    Fonte",
                ],
            },
        }],
    }

    star_path_m = str(STAR_DIR).replace("\\", "\\\\")

    return {
        "name": "Cajui_CX_Quality_BI",
        "compatibilityLevel": 1567,
        "model": {
            "culture": "pt-BR",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "expressions": [{
                "name": "PastaDados",
                "kind": "m",
                "expression": f'"{star_path_m}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]',
            }],
            "tables": [
                make_table("dCalendario", "dCalendario.csv", d_cal_cols, {"dataCategory": "Time"}),
                make_table("dSemanas", "dSemanas.csv", d_sem_cols),
                make_table("dColaboradores", "dColaboradores.csv", d_col_cols),
                make_table("dOperadores", "dOperadores.csv", d_op_cols),
                make_table("fKPIs_Mensal_12M", "fKPIs_Mensal_12M.csv", f_mensal_cols),
                make_table("fKPIs_Semanal_NovDez", "fKPIs_Semanal_NovDez.csv", f_semanal_cols),
                make_enriched_table("fAtendimentos_Dez2026", "fAtendimentos_Dez2026.csv", f_atend_raw_cols, f_atend_derived_cols, f_atend_derived_m),
                make_enriched_table("fMonitoria_IA_Dez2026", "fMonitoria_IA_Dez2026.csv", f_ai_raw_cols, f_ai_derived_cols, f_ai_derived_m),
                measures_table,
            ],
            "relationships": [
                {
                    "name": "rel_op_to_colab",
                    "fromTable": "dOperadores", "fromColumn": "matricula",
                    "toTable": "dColaboradores", "toColumn": "matricula",
                    "crossFilteringBehavior": "bothDirections",
                },
                {
                    "name": "rel_mensal_to_op",
                    "fromTable": "fKPIs_Mensal_12M", "fromColumn": "matricula",
                    "toTable": "dOperadores", "toColumn": "matricula",
                },
                {
                    "name": "rel_semanal_to_op",
                    "fromTable": "fKPIs_Semanal_NovDez", "fromColumn": "matricula",
                    "toTable": "dOperadores", "toColumn": "matricula",
                },
                {
                    "name": "rel_mensal_to_cal",
                    "fromTable": "fKPIs_Mensal_12M", "fromColumn": "ano_mes",
                    "toTable": "dCalendario", "toColumn": "ano_mes",
                },
                {
                    "name": "rel_semanal_to_sem",
                    "fromTable": "fKPIs_Semanal_NovDez", "fromColumn": "semana_codigo",
                    "toTable": "dSemanas", "toColumn": "semana_codigo",
                },
                {
                    "name": "rel_atend_to_op",
                    "fromTable": "fAtendimentos_Dez2026", "fromColumn": "matricula",
                    "toTable": "dOperadores", "toColumn": "matricula",
                },
                {
                    "name": "rel_atend_to_sem",
                    "fromTable": "fAtendimentos_Dez2026", "fromColumn": "semana_pbi",
                    "toTable": "dSemanas", "toColumn": "semana_codigo",
                },
                {
                    "name": "rel_ai_to_op",
                    "fromTable": "fMonitoria_IA_Dez2026", "fromColumn": "agent_employee_id",
                    "toTable": "dOperadores", "toColumn": "id_funcionario",
                },
                {
                    "name": "rel_ai_to_sem",
                    "fromTable": "fMonitoria_IA_Dez2026", "fromColumn": "semana_pbi",
                    "toTable": "dSemanas", "toColumn": "semana_codigo",
                },
                {
                    "name": "rel_ai_to_atend",
                    "fromTable": "fMonitoria_IA_Dez2026", "fromColumn": "contact_id",
                    "toTable": "fAtendimentos_Dez2026", "toColumn": "id_contato",
                    "isActive": False,
                },
            ],
            "annotations": [
                {"name": "PBI_QueryOrder", "value": '["PastaDados","dCalendario","dSemanas","dColaboradores","dOperadores","fKPIs_Mensal_12M","fKPIs_Semanal_NovDez","fAtendimentos_Dez2026","fMonitoria_IA_Dez2026","_Medidas_DAX"]'}
            ],
        },
    }


# ==================== POWER BI REPORT.JSON BUILDER (5 FULL EXECUTIVE PAGES) ====================
def _col_expr(table: str, col: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}}


def _meas_expr(table: str, meas: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": meas}}


def _visual_container(name: str, x: float, y: float, w: float, h: float, visual_type: str, projections: dict, select_items: list[dict], title: str = "", objects_extra: dict | None = None, z: int = 1000) -> dict:
    from_entities = {}
    alias_counter = 0

    def get_alias(ent: str) -> str:
        nonlocal alias_counter
        if ent not in from_entities:
            alias_counter += 1
            from_entities[ent] = f"t{alias_counter}"
        return from_entities[ent]

    # Build prototypeQuery with proper aliases
    sel_clean = []
    for item in select_items:
        if "Column" in item:
            ent = item["Column"]["Expression"]["SourceRef"]["Entity"]
            prop = item["Column"]["Property"]
            al = get_alias(ent)
            sel_clean.append({
                "Column": {"Expression": {"SourceRef": {"Source": al}}, "Property": prop},
                "Name": f"{ent}.{prop}",
            })
        elif "Measure" in item:
            ent = item["Measure"]["Expression"]["SourceRef"]["Entity"]
            prop = item["Measure"]["Property"]
            al = get_alias(ent)
            sel_clean.append({
                "Measure": {"Expression": {"SourceRef": {"Source": al}}, "Property": prop},
                "Name": f"{ent}.{prop}",
            })

    from_list = [{"Name": al, "Entity": ent, "Type": 0} for ent, al in from_entities.items()]

    vc_objects: dict = {}
    if title:
        vc_objects["title"] = [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}}}]

    single_vis: dict = {
        "visualType": visual_type,
        "projections": projections,
        "prototypeQuery": {
            "Version": 2,
            "From": from_list,
            "Select": sel_clean,
        },
        "drillFilterOtherVisuals": True,
    }
    if objects_extra:
        single_vis["objects"] = objects_extra
    if vc_objects:
        single_vis["vcObjects"] = vc_objects

    cfg = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z}}],
        "singleVisual": single_vis,
    }
    return {
        "x": x, "y": y, "z": z, "width": w, "height": h,
        "config": json.dumps(cfg, ensure_ascii=False),
        "filters": "[]",
    }


def make_card(vid: str, x: float, y: float, w: float, h: float, meas: str, title: str = "") -> dict:
    return _visual_container(
        vid, x, y, w, h, "card",
        {"Values": [{"queryRef": f"_Medidas_DAX.{meas}"}]},
        [_meas_expr("_Medidas_DAX", meas)],
        title=title,
    )


def make_slicer(vid: str, x: float, y: float, w: float, h: float, table: str, col: str, title: str) -> dict:
    return _visual_container(
        vid, x, y, w, h, "slicer",
        {"Values": [{"queryRef": f"{table}.{col}", "active": True}]},
        [_col_expr(table, col)],
        title=title,
        objects_extra={"data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}]},
    )


def make_table_vis(vid: str, x: float, y: float, w: float, h: float, title: str, fields: list[tuple[str, str, str]]) -> dict:
    """fields: list of (kind 'C'|'M', table, prop)"""
    proj_vals = [{"queryRef": f"{t}.{p}"} for _, t, p in fields]
    sels = [_col_expr(t, p) if k == "C" else _meas_expr(t, p) for k, t, p in fields]
    return _visual_container(vid, x, y, w, h, "tableEx", {"Values": proj_vals}, sels, title=title)


def build_report_json() -> dict:
    """Builds 7 executive Power BI pages (1280×720) with rich visuals bound to our Star Schema."""

    # PAGE 1: Visão Executiva · KPIs 12 Meses (Jan–Dez/2026)
    p1_visuals = [
        make_slicer("p1_s1", 16, 14, 290, 62, "dOperadores", "site_operacao", "Site de Operação"),
        make_slicer("p1_s2", 318, 14, 295, 62, "dOperadores", "modalidade_atendimento", "Modalidade (Voz × Digital × L2/L3)"),
        make_slicer("p1_s3", 625, 14, 310, 62, "dOperadores", "coordenador", "Coordenação"),
        make_slicer("p1_s4", 947, 14, 317, 62, "dOperadores", "supervisor", "Supervisão"),

        make_card("p1_c1", 16, 88, 198, 92, "Total Operadores", "Operadores Ativos"),
        make_card("p1_c2", 226, 88, 198, 92, "Nota QA 12M", "Nota QA (Meta ≥ 90)"),
        make_card("p1_c3", 436, 88, 198, 92, "CSAT 12M", "CSAT (Meta ≥ 4,0)"),
        make_card("p1_c4", 646, 88, 198, 92, "Recontato 24h % 12M", "Recontato 24h (≤ 4%)"),
        make_card("p1_c5", 856, 88, 198, 92, "FCR % 12M", "FCR (Meta ≥ 85%)"),
        make_card("p1_c6", 1066, 88, 198, 92, "TMA (s) 12M", "TMA Médio (≤ 540s)"),

        _visual_container(
            "p1_v1", 16, 192, 620, 250, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "dCalendario.mes_abrev", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Volume 12M"}],
                "Y2": [{"queryRef": "_Medidas_DAX.Nota QA 12M"}],
            },
            [_col_expr("dCalendario", "mes_abrev"), _meas_expr("_Medidas_DAX", "Volume 12M"), _meas_expr("_Medidas_DAX", "Nota QA 12M")],
            title="Evolução 12 Meses (Jan–Dez/26): Volume de Contatos × Nota QA",
        ),
        _visual_container(
            "p1_v2", 648, 192, 616, 250, "lineChart",
            {
                "Category": [{"queryRef": "dCalendario.mes_abrev", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.CSAT 12M"}, {"queryRef": "_Medidas_DAX.FCR % 12M"}],
            },
            [_col_expr("dCalendario", "mes_abrev"), _meas_expr("_Medidas_DAX", "CSAT 12M"), _meas_expr("_Medidas_DAX", "FCR % 12M")],
            title="Curva 12 Meses: CSAT × FCR (Impacto Eventos 2026)",
        ),
        _visual_container(
            "p1_v3", 16, 454, 620, 250, "clusteredBarChart",
            {
                "Category": [{"queryRef": "dOperadores.supervisor", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Nota QA 12M"}],
            },
            [_col_expr("dOperadores", "supervisor"), _meas_expr("_Medidas_DAX", "Nota QA 12M")],
            title="Ranking Nota QA Média por Supervisão (12 Meses)",
        ),
        _visual_container(
            "p1_v4", 648, 454, 616, 250, "clusteredColumnChart",
            {
                "Category": [{"queryRef": "dOperadores.canal_exclusivo", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Recontato 24h % 12M"}],
            },
            [_col_expr("dOperadores", "canal_exclusivo"), _meas_expr("_Medidas_DAX", "Recontato 24h % 12M")],
            title="Recontato 24h (%) por Canal Exclusivo",
        ),
    ]

    # PAGE 2: Matriz Completa de Colaboradores (650 Pessoas)
    p2_visuals = [
        make_slicer("p2_s1", 16, 14, 300, 62, "dColaboradores", "area", "Área da Empresa"),
        make_slicer("p2_s2", 328, 14, 290, 62, "dColaboradores", "site_operacao", "Site / Unidade"),
        make_slicer("p2_s3", 630, 14, 290, 62, "dColaboradores", "regime_trabalho", "Regime de Trabalho"),
        make_slicer("p2_s4", 932, 14, 332, 62, "dColaboradores", "gerente", "Gerência"),

        make_card("p2_c1", 16, 88, 298, 92, "Total Colaboradores", "Total Colaboradores Cajuí"),
        make_card("p2_c2", 326, 88, 298, 92, "Total Operadores", "Operadores Telemarketing"),
        make_card("p2_c3", 636, 88, 298, 92, "Tempo Medio Empresa (Meses)", "Tempo Médio de Casa (Meses)"),
        make_card("p2_c4", 946, 88, 318, 92, "Conformidade NR17 %", "Conformidade Pausas NR-17"),

        _visual_container(
            "p2_v1", 16, 192, 620, 210, "clusteredBarChart",
            {
                "Category": [{"queryRef": "dColaboradores.area", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Colaboradores"}],
            },
            [_col_expr("dColaboradores", "area"), _meas_expr("_Medidas_DAX", "Total Colaboradores")],
            title="Headcount Oficial por Área (600 Próprios + 50 Terceirizados)",
        ),
        _visual_container(
            "p2_v2", 648, 192, 616, 210, "donutChart",
            {
                "Category": [{"queryRef": "dColaboradores.regime_trabalho", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Colaboradores"}],
            },
            [_col_expr("dColaboradores", "regime_trabalho"), _meas_expr("_Medidas_DAX", "Total Colaboradores")],
            title="Distribuição por Regime de Trabalho",
        ),
        make_table_vis(
            "p2_t1", 16, 414, 1248, 290,
            "Matriz Completa de Colaboradores (CPF · Matrícula · Hierarquia · Tempo de Empresa · Horários)",
            [
                ("C", "dColaboradores", "matricula"),
                ("C", "dColaboradores", "cpf"),
                ("C", "dColaboradores", "nome_completo"),
                ("C", "dColaboradores", "email_institucional"),
                ("C", "dColaboradores", "cargo"),
                ("C", "dColaboradores", "supervisor"),
                ("C", "dColaboradores", "coordenador"),
                ("C", "dColaboradores", "gerente"),
                ("C", "dColaboradores", "tempo_empresa_texto"),
                ("C", "dColaboradores", "horario_entrada"),
                ("C", "dColaboradores", "horario_saida"),
                ("C", "dColaboradores", "site_operacao"),
            ],
        ),
    ]

    # PAGE 3: Operadores de Telemarketing · Sites, Canais Exclusivos & Pausas NR-17 (40 min = 10+20+10)
    p3_visuals = [
        make_slicer("p3_s1", 16, 14, 300, 62, "dOperadores", "modalidade_atendimento", "Modalidade (Exclusiva)"),
        make_slicer("p3_s2", 328, 14, 295, 62, "dOperadores", "canal_exclusivo", "Canal Exclusivo"),
        make_slicer("p3_s3", 635, 14, 295, 62, "dOperadores", "turno", "Turno (6h20)"),
        make_slicer("p3_s4", 942, 14, 322, 62, "dOperadores", "supervisor", "Supervisor"),

        make_card("p3_c1", 16, 88, 240, 90, "Operadores Voz", "Voz 0800 (Exclusivo)"),
        make_card("p3_c2", 268, 88, 240, 90, "Operadores Digital", "Digital Chat/WhatsApp"),
        make_card("p3_c3", 520, 88, 240, 90, "Operadores L2 Backoffice", "Backoffice L2"),
        make_card("p3_c4", 772, 88, 240, 90, "Operadores L3 Criticos", "Canais Críticos L3"),
        make_card("p3_c5", 1024, 88, 240, 90, "Conformidade NR17 %", "Pausas NR-17 (40 min)"),

        _visual_container(
            "p3_v1", 16, 190, 420, 210, "donutChart",
            {
                "Category": [{"queryRef": "dOperadores.site_operacao", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Operadores"}],
            },
            [_col_expr("dOperadores", "site_operacao"), _meas_expr("_Medidas_DAX", "Total Operadores")],
            title="Operadores por Site de Operação (NE)",
        ),
        _visual_container(
            "p3_v2", 448, 190, 816, 210, "clusteredBarChart",
            {
                "Category": [{"queryRef": "dOperadores.canal_exclusivo", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Operadores"}],
            },
            [_col_expr("dOperadores", "canal_exclusivo"), _meas_expr("_Medidas_DAX", "Total Operadores")],
            title="Exclusividade de Canal (0 Sobreposição Voz × Chat/WhatsApp)",
        ),
        make_table_vis(
            "p3_t1", 16, 412, 1248, 292,
            "Escala, Hora de Log & Pausas NR-17 (10 + 20 + 10 = 40 min) por Operador",
            [
                ("C", "dOperadores", "matricula"),
                ("C", "dOperadores", "nome_completo"),
                ("C", "dOperadores", "supervisor"),
                ("C", "dOperadores", "coordenador"),
                ("C", "dOperadores", "email_institucional"),
                ("C", "dOperadores", "site_operacao"),
                ("C", "dOperadores", "regime_trabalho"),
                ("C", "dOperadores", "modalidade_atendimento"),
                ("C", "dOperadores", "canal_exclusivo"),
                ("C", "dOperadores", "hora_log_media"),
                ("C", "dOperadores", "pausa_1_10min"),
                ("C", "dOperadores", "pausa_lanche_20min"),
                ("C", "dOperadores", "pausa_2_10min"),
                ("C", "dOperadores", "total_pausas_min"),
            ],
        ),
    ]

    # PAGE 4: Evolução Semanal · Novembro (4 Semanas) & Dezembro (5 Semanas até 30/12)
    p4_visuals = [
        make_slicer("p4_s1", 16, 14, 240, 62, "dSemanas", "mes_label", "Mês (Nov / Dez)"),
        make_slicer("p4_s2", 268, 14, 315, 62, "dOperadores", "coordenador", "Coordenação"),
        make_slicer("p4_s3", 595, 14, 325, 62, "dOperadores", "supervisor", "Supervisão"),
        make_slicer("p4_s4", 932, 14, 332, 62, "dOperadores", "modalidade_atendimento", "Modalidade"),

        make_card("p4_c1", 16, 88, 240, 90, "Volume Semanal", "Volume Semanal"),
        make_card("p4_c2", 268, 88, 240, 90, "Nota QA Semanal", "Nota QA Semanal"),
        make_card("p4_c3", 520, 88, 240, 90, "CSAT Semanal", "CSAT Semanal"),
        make_card("p4_c4", 772, 88, 240, 90, "Recontato 24h Semanal %", "Recontato 24h Semanal"),
        make_card("p4_c5", 1024, 88, 240, 90, "TMA Semanal (s)", "TMA Semanal (s)"),

        _visual_container(
            "p4_v1", 16, 190, 620, 245, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "dSemanas.semana_curta", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Nota QA Semanal"}],
                "Y2": [{"queryRef": "_Medidas_DAX.CSAT Semanal"}],
            },
            [_col_expr("dSemanas", "semana_curta"), _meas_expr("_Medidas_DAX", "Nota QA Semanal"), _meas_expr("_Medidas_DAX", "CSAT Semanal")],
            title="Semana contra Semana (4 Sem Nov + 5 Sem Dez): Nota QA × CSAT",
        ),
        _visual_container(
            "p4_v2", 648, 190, 616, 245, "lineChart",
            {
                "Category": [{"queryRef": "dSemanas.semana_curta", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Recontato 24h Semanal %"}, {"queryRef": "_Medidas_DAX.FCR Semanal %"}],
            },
            [_col_expr("dSemanas", "semana_curta"), _meas_expr("_Medidas_DAX", "Recontato 24h Semanal %"), _meas_expr("_Medidas_DAX", "FCR Semanal %")],
            title="Semana contra Semana: Recontato 24h (%) × FCR (%)",
        ),
        make_table_vis(
            "p4_t1", 16, 447, 1248, 258,
            "Acompanhamento Semanal Detalhado por Operador (Nov/26 & Dez/26)",
            [
                ("C", "dSemanas", "periodo_semana"),
                ("C", "dOperadores", "matricula"),
                ("C", "dOperadores", "nome_completo"),
                ("C", "dOperadores", "supervisor"),
                ("C", "dOperadores", "canal_exclusivo"),
                ("M", "_Medidas_DAX", "Volume Semanal"),
                ("M", "_Medidas_DAX", "Nota QA Semanal"),
                ("M", "_Medidas_DAX", "CSAT Semanal"),
                ("M", "_Medidas_DAX", "Recontato 24h Semanal %"),
                ("M", "_Medidas_DAX", "FCR Semanal %"),
                ("M", "_Medidas_DAX", "TMA Semanal (s)"),
            ],
        ),
    ]

    # PAGE 5: Correlação KPIs × Qualidade & Quartis BPO (Q1–Q4)
    p5_visuals = [
        make_slicer("p5_s1", 16, 14, 300, 62, "dOperadores", "coordenador", "Coordenação"),
        make_slicer("p5_s2", 328, 14, 300, 62, "dOperadores", "supervisor", "Supervisão"),
        make_slicer("p5_s3", 640, 14, 300, 62, "dOperadores", "quartil_atual_bpo", "Quartil BPO (Q1–Q4)"),
        make_slicer("p5_s4", 952, 14, 312, 62, "dCalendario", "mes_abrev", "Mês de Referência"),

        make_card("p5_c1", 16, 88, 298, 90, "Operadores Q1 (Top)", "Top Performers (Q1)"),
        make_card("p5_c2", 326, 88, 298, 90, "Operadores Q4 (Critico)", "Prioridade Monitoria (Q4)"),
        make_card("p5_c3", 636, 88, 298, 90, "Delta QA vs Meta 90", "Delta QA vs Meta 90"),
        make_card("p5_c4", 946, 88, 318, 90, "Delta CSAT vs Meta 4", "Delta CSAT vs Meta 4,0"),

        _visual_container(
            "p5_v1", 16, 190, 620, 260, "scatterChart",
            {
                "Category": [{"queryRef": "dOperadores.nome_completo", "active": True}],
                "Series": [{"queryRef": "dOperadores.quartil_atual_bpo"}],
                "X": [{"queryRef": "_Medidas_DAX.Nota QA 12M"}],
                "Y": [{"queryRef": "_Medidas_DAX.CSAT 12M"}],
                "Size": [{"queryRef": "_Medidas_DAX.Volume 12M"}],
            },
            [
                _col_expr("dOperadores", "nome_completo"),
                _col_expr("dOperadores", "quartil_atual_bpo"),
                _meas_expr("_Medidas_DAX", "Nota QA 12M"),
                _meas_expr("_Medidas_DAX", "CSAT 12M"),
                _meas_expr("_Medidas_DAX", "Volume 12M"),
            ],
            title="Matriz de Dispersão: Nota QA × CSAT por Operador (Cor = Quartil BPO)",
        ),
        _visual_container(
            "p5_v2", 648, 190, 616, 260, "scatterChart",
            {
                "Category": [{"queryRef": "dOperadores.nome_completo", "active": True}],
                "Series": [{"queryRef": "dOperadores.modalidade_atendimento"}],
                "X": [{"queryRef": "_Medidas_DAX.Recontato 24h % 12M"}],
                "Y": [{"queryRef": "_Medidas_DAX.CSAT 12M"}],
            },
            [
                _col_expr("dOperadores", "nome_completo"),
                _col_expr("dOperadores", "modalidade_atendimento"),
                _meas_expr("_Medidas_DAX", "Recontato 24h % 12M"),
                _meas_expr("_Medidas_DAX", "CSAT 12M"),
            ],
            title="Correlação Crítica (r = -0,88): Recontato 24h (%) × CSAT",
        ),
        make_table_vis(
            "p5_t1", 16, 462, 1248, 242,
            "Diagnóstico por Operador · Cruzamento Completo QA × KPIs × Senioridade",
            [
                ("C", "dOperadores", "quartil_atual_bpo"),
                ("C", "dOperadores", "matricula"),
                ("C", "dOperadores", "nome_completo"),
                ("C", "dOperadores", "supervisor"),
                ("C", "dOperadores", "faixa_senioridade"),
                ("C", "dOperadores", "canal_exclusivo"),
                ("M", "_Medidas_DAX", "Nota QA 12M"),
                ("M", "_Medidas_DAX", "CSAT 12M"),
                ("M", "_Medidas_DAX", "Recontato 24h % 12M"),
                ("M", "_Medidas_DAX", "FCR % 12M"),
                ("M", "_Medidas_DAX", "TMA (s) 12M"),
                ("M", "_Medidas_DAX", "TPH 12M"),
                ("M", "_Medidas_DAX", "Escalonamento L2 % 12M"),
            ],
        ),
    ]

    # PAGE 6: Monitoria por IA (Auto-QA) · Semáforo, Pareto NCG, Impacto pp & MSA Kappa
    p6_visuals = [
        make_slicer("p6_s1", 16, 14, 290, 62, "dOperadores", "site_operacao", "Site de Operação"),
        make_slicer("p6_s2", 318, 14, 305, 62, "dOperadores", "supervisor", "Supervisão"),
        make_slicer("p6_s3", 635, 14, 290, 62, "dSemanas", "semana_curta", "Semana (Dez/26)"),
        make_slicer("p6_s4", 937, 14, 327, 62, "fMonitoria_IA_Dez2026", "semaforo_label", "Semáforo IA"),

        make_card("p6_c1", 16, 88, 198, 92, "Total Auditorias IA", "Auditorias IA (Dez/26)"),
        make_card("p6_c2", 226, 88, 198, 92, "Cobertura IA %", "Cobertura IA (%)"),
        make_card("p6_c3", 436, 88, 198, 92, "Nota Media IA", "Nota Média IA"),
        make_card("p6_c4", 646, 88, 198, 92, "Kappa MSA (IA x Humano)", "Kappa (IA × Humano)"),
        make_card("p6_c5", 856, 88, 198, 92, "Abandonos Pesquisa CSAT (NCG-02)", "Abandonos CSAT (NCG-02)"),
        make_card("p6_c6", 1066, 88, 198, 92, "Horas Economizadas Mes (IA)", "Horas Salvas / Mês (IA)"),

        _visual_container(
            "p6_v1", 16, 192, 390, 224, "donutChart",
            {
                "Category": [{"queryRef": "fMonitoria_IA_Dez2026.semaforo_label", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Auditorias IA"}],
            },
            [_col_expr("fMonitoria_IA_Dez2026", "semaforo_label"), _meas_expr("_Medidas_DAX", "Total Auditorias IA")],
            title="Semáforo Operacional IA (Crítico / Revisão / Auto)",
        ),
        _visual_container(
            "p6_v2", 418, 192, 418, 224, "clusteredBarChart",
            {
                "Category": [{"queryRef": "fMonitoria_IA_Dez2026.ncg_label", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total NCGs IA"}],
            },
            [_col_expr("fMonitoria_IA_Dez2026", "ncg_label"), _meas_expr("_Medidas_DAX", "Total NCGs IA")],
            title="Pareto de Zeramentos NCG Detectados pela IA",
        ),
        _visual_container(
            "p6_v3", 848, 192, 416, 224, "clusteredBarChart",
            {
                "Category": [{"queryRef": "fMonitoria_IA_Dez2026.ai_pillar", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Impacto Pilar (pp)"}],
            },
            [_col_expr("fMonitoria_IA_Dez2026", "ai_pillar"), _meas_expr("_Medidas_DAX", "Impacto Pilar (pp)")],
            title="Impacto na Nota por Pilar de Causa Raiz (pp)",
        ),
        make_table_vis(
            "p6_t1", 16, 428, 1248, 276,
            "Fila & Histórico de Auditorias por IA (1.200 Contatos Dez/26 · 60 Áudios .wav Reais)",
            [
                ("C", "fMonitoria_IA_Dez2026", "protocol"),
                ("C", "fMonitoria_IA_Dez2026", "contact_date"),
                ("C", "dOperadores", "nome_completo"),
                ("C", "dOperadores", "supervisor"),
                ("C", "fMonitoria_IA_Dez2026", "channel"),
                ("C", "fMonitoria_IA_Dez2026", "routed_scorecard_id"),
                ("C", "fMonitoria_IA_Dez2026", "ai_score"),
                ("C", "fMonitoria_IA_Dez2026", "ncg_label"),
                ("C", "fMonitoria_IA_Dez2026", "ai_pillar"),
                ("C", "fMonitoria_IA_Dez2026", "semaforo_label"),
                ("C", "fMonitoria_IA_Dez2026", "status_revisao_label"),
                ("C", "fMonitoria_IA_Dez2026", "has_wav"),
            ],
        ),
    ]

    # PAGE 7: Contatos Dez/2026, Cadeias FCR & Classificação Salesforce
    p7_visuals = [
        make_slicer("p7_s1", 16, 14, 290, 62, "dOperadores", "coordenador", "Coordenação"),
        make_slicer("p7_s2", 318, 14, 305, 62, "dOperadores", "modalidade_atendimento", "Modalidade Exclusiva"),
        make_slicer("p7_s3", 635, 14, 305, 62, "fAtendimentos_Dez2026", "cenario_qualidade", "Cenário de Qualidade"),
        make_slicer("p7_s4", 952, 14, 312, 62, "fAtendimentos_Dez2026", "classificacao_contato_status", "Classificação Salesforce"),

        make_card("p7_c1", 16, 88, 198, 92, "Total Contatos Dez26", "Contatos Dez/26"),
        make_card("p7_c2", 226, 88, 198, 92, "Contatos no Salesforce", "Carga Salesforce"),
        make_card("p7_c3", 436, 88, 198, 92, "Classificacao SF Correta %", "Classif. SF Correta"),
        make_card("p7_c4", 646, 88, 198, 92, "Cadeias FCR Unicas", "Cadeias FCR Únicas"),
        make_card("p7_c5", 856, 88, 198, 92, "CSAT Medio Dez26", "CSAT Médio Dez/26"),
        make_card("p7_c6", 1066, 88, 198, 92, "Audios WAV Reais", "Áudios .wav Reais"),

        _visual_container(
            "p7_v1", 16, 192, 390, 224, "donutChart",
            {
                "Category": [{"queryRef": "fAtendimentos_Dez2026.classificacao_contato_status", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Contatos Dez26"}],
            },
            [_col_expr("fAtendimentos_Dez2026", "classificacao_contato_status"), _meas_expr("_Medidas_DAX", "Total Contatos Dez26")],
            title="Aderência da Classificação no Salesforce",
        ),
        _visual_container(
            "p7_v2", 418, 192, 418, 224, "clusteredBarChart",
            {
                "Category": [{"queryRef": "fAtendimentos_Dez2026.cenario_qualidade", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Contatos Dez26"}],
            },
            [_col_expr("fAtendimentos_Dez2026", "cenario_qualidade"), _meas_expr("_Medidas_DAX", "Total Contatos Dez26")],
            title="Mix de Cenários de Qualidade (Dez/26)",
        ),
        _visual_container(
            "p7_v3", 848, 192, 416, 224, "lineClusteredColumnComboChart",
            {
                "Category": [{"queryRef": "dSemanas.semana_curta", "active": True}],
                "Y": [{"queryRef": "_Medidas_DAX.Total Contatos Dez26"}],
                "Y2": [{"queryRef": "_Medidas_DAX.Nota Media IA"}],
            },
            [_col_expr("dSemanas", "semana_curta"), _meas_expr("_Medidas_DAX", "Total Contatos Dez26"), _meas_expr("_Medidas_DAX", "Nota Media IA")],
            title="Volume de Contatos × Nota Média IA por Semana",
        ),
        make_table_vis(
            "p7_t1", 16, 428, 1248, 276,
            "Base de Atendimentos Dezembro/2026 (Protocolos, Cadeias FCR, Telemetria de Silêncio & Salesforce)",
            [
                ("C", "fAtendimentos_Dez2026", "protocolo"),
                ("C", "fAtendimentos_Dez2026", "data_contato"),
                ("C", "dOperadores", "nome_completo"),
                ("C", "fAtendimentos_Dez2026", "canal_portal"),
                ("C", "fAtendimentos_Dez2026", "cliente_nome"),
                ("C", "fAtendimentos_Dez2026", "processo_kb"),
                ("C", "fAtendimentos_Dez2026", "id_cadeia_fcr"),
                ("C", "fAtendimentos_Dez2026", "ordem_cadeia"),
                ("C", "fAtendimentos_Dez2026", "csat_nota"),
                ("C", "fAtendimentos_Dez2026", "abertura_seg"),
                ("C", "fAtendimentos_Dez2026", "silencio_max_seg"),
                ("C", "fAtendimentos_Dez2026", "registrado_salesforce"),
            ],
        ),
    ]

    def make_section(sec_id: str, display_name: str, ordinal: int, visuals: list[dict]) -> dict:
        return {
            "name": sec_id,
            "displayName": display_name,
            "displayOption": 1,
            "width": 1280,
            "height": 720,
            "ordinal": ordinal,
            "visualContainers": visuals,
            "config": "{}",
            "filters": "[]",
        }

    report_config = {
        "version": "5.53",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU06", "version": "5.55", "type": 2},
            "customTheme": {"name": "tema_cajui_bi.json", "version": "5.55", "type": 1},
        },
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": 1},
    }

    return {
        "config": json.dumps(report_config, ensure_ascii=False),
        "layoutOptimization": 0,
        "resourcePackages": [
            {
                "resourcePackage": {
                    "disabled": False,
                    "items": [{"name": "tema_cajui_bi.json", "path": "tema_cajui_bi.json", "type": 202}],
                    "name": "RegisteredResources",
                    "type": 1,
                }
            }
        ],
        "sections": [
            make_section("ReportSectionExec12M", "1. Visão Executiva (12 Meses)", 0, p1_visuals),
            make_section("ReportSectionMatriz650", "2. Matriz Colaboradores (650)", 1, p2_visuals),
            make_section("ReportSectionOpsNR17", "3. Operadores, Sites & Pausas", 2, p3_visuals),
            make_section("ReportSectionSemanalNovDez", "4. Semanal Nov & Dez", 3, p4_visuals),
            make_section("ReportSectionCorrelacaoQ", "5. Correlação KPIs & Quartis", 4, p5_visuals),
            make_section("ReportSectionMonitoriaIA", "6. Monitoria IA (Auto-QA)", 5, p6_visuals),
            make_section("ReportSectionContatosDez26", "7. Contatos Dez/26, FCR & SF", 6, p7_visuals),
        ],
    }


def build_cajui_pbi_theme() -> dict:
    return {
        "name": "Cajuí Fibra · Executive BI (Verde Cajuí)",
        "dataColors": ["#2E8C83", "#6D5BD0", "#C83A3A", "#C9A27A", "#3D85C6", "#1B8755", "#D4A017", "#133532"],
        "background": "#F4F7F6",
        "foreground": "#162221",
        "tableAccent": "#2E8C83",
        "good": "#1B8755",
        "neutral": "#D4A017",
        "bad": "#C83A3A",
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
                    "border": [{"show": True, "color": {"solid": {"color": "#DCE5E3"}}, "radius": 12}],
                    "title": [{"fontColor": {"solid": {"color": "#133532"}}, "fontFamily": "Segoe UI Semibold", "fontSize": 11}],
                }
            },
            "page": {"*": {"background": [{"color": {"solid": {"color": "#F4F7F6"}}, "transparency": 0}]}},
        },
    }


def write_guide_md(counts: dict[str, int]) -> None:
    md = f"""# Projeto Power BI Desktop · Cajuí Fibra & Cajuí Móvel (`Cajui_CX_Quality_BI.pbip`)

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
    dOperadores ||--o{{ fKPIs_Mensal_12M : "matricula"
    dOperadores ||--o{{ fKPIs_Semanal_NovDez : "matricula"
    dOperadores ||--o{{ fAtendimentos_Dez2026 : "matricula"
    dOperadores ||--o{{ fMonitoria_IA_Dez2026 : "id_funcionario"
    dCalendario ||--o{{ fKPIs_Mensal_12M : "ano_mes"
    dSemanas ||--o{{ fKPIs_Semanal_NovDez : "semana_codigo"
    dSemanas ||--o{{ fAtendimentos_Dez2026 : "semana_pbi"
    dSemanas ||--o{{ fMonitoria_IA_Dez2026 : "semana_pbi"
    fAtendimentos_Dez2026 ||..o| fMonitoria_IA_Dez2026 : "id_contato (inativo)"
```

| Tabela | Tipo | Linhas | Chave / Vínculo | Descrição |
|---|---|---:|---|---|
| **`dColaboradores`** | Dimensão | {counts['dColaboradores']} | `matricula` | Matriz completa da Cajuí (CPF Módulo 11, nome, e-mail, supervisor, coordenador, gerente, diretor, tempo de empresa, escala, horários, site) |
| **`dOperadores`** | Dimensão | {counts['dOperadores']} | `matricula` / `id_funcionario` | Operadores L1/L2/L3 com hora média de log, pausas NR-17 (`10+20+10 = 40 min`), site, regime e **exclusividade total de canal** (0 sobreposição Voz × Chat) |
| **`dCalendario`** | Dimensão | {counts['dCalendario']} | `ano_mes` | 12 meses de 2026 (`Jan/26` a `Dez/26`) com marcos reais da operação Cajuí |
| **`dSemanas`** | Dimensão | {counts['dSemanas']} | `semana_codigo` | 4 semanas de Novembro/26 + 5 semanas de Dezembro/26 (até 30/12) |
| **`fKPIs_Mensal_12M`** | Fato | {counts['fKPIs_Mensal_12M']} | `matricula` + `ano_mes` | Histórico mensal de 12 meses de todos os KPIs (respeitando `data_admissao`) |
| **`fKPIs_Semanal_NovDez`** | Fato | {counts['fKPIs_Semanal_NovDez']} | `matricula` + `semana_codigo` | Histórico semanal reconciliado de Nov/26 e Dez/26 |
| **`fAtendimentos_Dez2026`** | Fato | {counts['fAtendimentos_Dez2026']} | `matricula` + `semana_pbi` | 1.200 contatos correlacionados de Dez/26 (`100` cadeias FCR, telemetria de silêncio, carga Salesforce `600/600` e classificação controlada) |
| **`fMonitoria_IA_Dez2026`** | Fato | {counts['fMonitoria_IA_Dez2026']} | `agent_employee_id` + `semana_pbi` | Auditoria em lote por IA (semáforo 🔴/🟡/🟢, `NCG-02` abandono CSAT, impacto em `pp`, revisão humana, Kappa MSA e `60` áudios `.wav`) |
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
"""
    (PBI_DIR / "GUIA_POWERBI.md").write_text(md, encoding="utf-8")


def main() -> None:
    counts = build_star_schema_csvs()
    SM_DIR.mkdir(parents=True, exist_ok=True)
    REP_DIR.mkdir(parents=True, exist_ok=True)
    THEME_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Root .pbip entry file
    pbip = {
        "version": "1.0",
        "artifacts": [{"report": {"path": "Cajui_CX_Quality_BI.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / "Cajui_CX_Quality_BI.pbip").write_text(json.dumps(pbip, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. SemanticModel definition.pbism (v1.0 for model.bim TMSL) + model.bim
    pbism = {"version": "1.0", "settings": {}}
    (SM_DIR / "definition.pbism").write_text(json.dumps(pbism, ensure_ascii=False, indent=2), encoding="utf-8")
    (SM_DIR / "model.bim").write_text(json.dumps(build_semantic_model(), ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. Report definition.pbir (v1.0 for report.json) + report.json + theme
    pbir = {
        "version": "1.0",
        "datasetReference": {"byPath": {"path": "../Cajui_CX_Quality_BI.SemanticModel"}, "byConnection": None},
    }
    (REP_DIR / "definition.pbir").write_text(json.dumps(pbir, ensure_ascii=False, indent=2), encoding="utf-8")
    (REP_DIR / "report.json").write_text(json.dumps(build_report_json(), ensure_ascii=False, indent=2), encoding="utf-8")
    (THEME_DIR / "tema_cajui_bi.json").write_text(json.dumps(build_cajui_pbi_theme(), ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Documentation guide
    write_guide_md(counts)

    print(f"SUCCESS! Power BI Desktop Project (.pbip) generated at: {PBI_DIR}")
    for k, v in counts.items():
        print(f"  Star Schema CSV {k:22s}: {v} rows")


if __name__ == "__main__":
    main()
