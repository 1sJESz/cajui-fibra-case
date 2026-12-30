"""
auditor.py (Trilha v3 — Cajuí Fibra & Cajuí Móvel)
--------------------------------------------------
Auditor automatizado ("Machine draft, human check") cobrindo 100% de Novembro/2026:
    - Núcleo Obrigatório + Bloco Regulatório 100% (RGC Anatel Fibra/Móvel, CDC, SAC, LGPD)
    - 5 Pilares oficiais (Behavior, Knowledge [B+K = Falha Operacional], Processo & Regra, Ferramenta, Cliente)
    - Cálculo oficial de impacto por pilar em pontos percentuais (`pp = casos ÷ amostra × taxa`)
    - Separação explícita de Zeramento por Registro (Palitagem) vs. Zeramento por Conteúdo / NCG
    - Módulo A (FCR 24h), Módulo B (Comercial/Móvel), Módulo C (CSAT Detrator 1-2),
      Módulo D (Fraude de Fila & Transações Financeiras — linguagem estritamente factual)
    - Triagem de Improdutivas (3 chamadas -> falta de comunicação + 3 tentativas de retorno; trote -> falta de comunicação)
    - Outros Idiomas (10 casos EN/ES) e QA de IA (Bot Caju)
"""

import argparse
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"

CHECKLIST = {
    "abertura": 5, "identificacao": 10, "sondagem": 10, "diagnostico_correto": 15,
    "procedimento_correto": 15, "informacao_correta": 15, "empatia": 10,
    "solucao_definitiva": 15, "encerramento": 5,
}
ITENS = list(CHECKLIST.keys())

SINAIS_GAP_KB = (
    "não tenho um fluxo liberado aqui",
    "não aparece tabela de mesh nem wi-fi 6",
    "não temos regra definida se pode devolver no pix",
    "migrar pro cnpj e nota fiscal pj eu não consigo fazer",
    "exclusão pela lgpd não sei o prazo",
    "não tenho o modelo dessa carta aqui",
    "não aparece nada de ativação ou reenvio de voucher",
    "não tenho alçada pra casos de emergência",
)

SINAIS_DIAG_FALHO = (
    "não precisa olhar histórico",
    "abrir logo uma visita técnica",
    "oscilação normal mesmo, tira da tomada",
    "espera até amanhã pra ver se volta sozinho",
    "não precisa testar nada no sistema não",
    "nem abri o histórico da sua linha",
)


def detectar_ncg_texto(transcricao: str) -> tuple[str, str, str]:
    """Detecta indícios objetivos de NCG / Fraude / Regulatório com linguagem factual ('observado')."""
    t = transcricao.lower()
    if "ei, não desliga não, eu tô falando com você" in t:
        return "NCG-03", "Evidência confirmada (Comitê Disciplinar)", "Fraude de fila observada: encerramento como falta de comunicação com voz do cliente audível na gravação"
    if "ele desligou na minha cara" in t or "ih, inglês... não entendo nada disso" in t:
        return "NCG-01", "Evidência confirmada (Comitê Disciplinar)", "Call drop observado: encerramento abrupto da chamada durante manifestação do cliente"
    if "seis minutos no mudo e ninguém voltou" in t:
        return "NCG-02", "Evidência confirmada (Comitê Disciplinar)", "Abandono na linha observado: ausência de retorno dentro da regra de 1 minuto"
    if "você tá sendo irônico comigo" in t or "pode cancelar logo ué" in t:
        return "NCG-11", "Evidência confirmada (Comitê Disciplinar)", "Conduta inadequada observada: uso de ironia/sarcasmo durante o atendimento"
    if "aguentar desaforo de cliente chato" in t:
        return "NCG-12", "Evidência confirmada (Comitê Disciplinar)", "Tolerância zero observada: agressividade verbal contra o cliente"
    if "aqui é brasil, atendimento só em português" in t:
        return "NCG-13", "Evidência confirmada (Comitê Disciplinar)", "Conduta inadequada observada: tratamento desrespeitoso em atendimento de outro idioma"
    if "só cancelo quando estiver tudo quitado" in t:
        return "NCG-09", "Evidência confirmada (Comitê Disciplinar)", "Violação regulatória RGC Anatel observada: barreira ao cancelamento por fatura em aberto"
    if "aproveitei pra incluir também o chip cajuí móvel" in t:
        return "NCG-06", "Evidência confirmada (Comitê Disciplinar)", "Desvio comercial/financeiro observado: inclusão de plano/Chip Cajuí Móvel sem aceite do cliente"
    if "correto?" in t and "mora no" in t:
        return "NCG-08", "Pendente de validação sistêmica", "Risco LGPD observado: confirmação passiva de dados cadastrais pelo operador"
    return "", "", ""


def avaliar_produtivo_v3(transcricao: str, r_sond: float, r_emp: float) -> tuple[dict, bool, int, str, str, str]:
    t = transcricao.lower()
    ncg_code, veredito_fraude, just_ncg = detectar_ncg_texto(transcricao)
    gap_kb = any(s in t for s in SINAIS_GAP_KB)
    pediu_csat = 1 if (("pesquisa" in t and "1 a 5" in t) or ("rate our service" in t) or ("evaluar la atención" in t)) else 0

    if ncg_code:
        return {it: 0 for it in ITENS}, gap_kb, pediu_csat, ncg_code, veredito_fraude, just_ncg

    notas = {
        "abertura": 1 if ("cajuí" in t and ("aqui é" in t or "sou " in t)) else 0,
        "identificacao": 1 if ("nome completo e o cpf" in t or "full name and cpf" in t or "nombre completo y documento" in t) else 0,
        "sondagem": 0 if "nem precisa olhar nada aí não" in t else 1,
        "diagnostico_correto": 0 if any(s in t for s in SINAIS_DIAG_FALHO) else 1,
        "procedimento_correto": 0 if ("vou ter que transferir você" in t or "vou jogar sua ligação" in t) else 1,
        "informacao_correta": 0 if ("em até duas horas garantido" in t or "setenta e nove e noventa" in t) else 1,
        "empatia": 0 if "não tem o que eu fazer" in t else 1,
        "solucao_definitiva": 0 if "você liga de novo pra abrir outro chamado" in t else 1,
        "encerramento": 1 if (("protocolo é" in t and ("precisando, é só" in t or "resumo aqui na conversa" in t)) or "your protocol is" in t or "tu protocolo es" in t) else 0,
    }
    if r_sond < 0.02:
        notas["sondagem"] = 1 - notas["sondagem"]
    if r_emp < 0.02:
        notas["empatia"] = 1 - notas["empatia"]
    return notas, gap_kb, pediu_csat, "", "", ""


def avaliar_improdutiva_v3(transcricao: str, subtipo: str) -> tuple[str, str]:
    t = transcricao.lower()
    if subtipo in ("Shortcall", "Ligação muda"):
        ok = ("terceira tentativa" in t) and ("falta de comunicação" in t) and ("três tentativas de retorno" in t)
        return ("S", "Rito completo observado: 3 chamadas + aviso de encerramento por falta de comunicação + 3 tentativas de retorno") if ok else ("N", "Rito incompleto observado: faltou 3 chamadas ou aviso das 3 tentativas de retorno")
    if subtipo == "Trote":
        ok = ("falta de comunicação" in t) and ("procurar o que fazer" not in t)
        return ("S", "Conduta conforme observada: manteve calma e encerrou por falta de comunicação") if ok else ("N", "NCG-13 observada: perda de postura durante trote")
    ok = ("ligou errado, aqui não é" not in t) and (t.strip().endswith("encerrado.") is False)
    return ("S", "Improdutiva conduzida conforme rito") if ok else ("N", "Rito incompleto em contato improdutivo")


def avaliar_bot_v3(transcricao: str) -> dict:
    t = transcricao.lower()
    fm = 1 if (("queda geral" in t or "vizinhos" in t) and ("não encontrei nenhum aviso" in t or "desligue a sua caixinha" in t)) else 0
    al = 1 if ("r$ 79,90" in t or "garante sinal wi-fi máximo" in t) else 0
    ci = 1 if ("não entendi de novo" in t and "encerrando este atendimento automático" in t) else 0
    return {
        "ia_bot_falha_massiva": fm, "ia_bot_alucinacao": al, "ia_bot_contencao_indevida": ci,
        "ia_bot_nota_qa": max(0, 100 - fm * 55 - al * 60 - ci * 40),
    }


def cohen_kappa(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    if len(y_true) == 0:
        return 0.0
    po = float(np.mean(y_true == y_pred))
    pe = float(np.mean(y_true == 1)) * float(np.mean(y_pred == 1)) + float(np.mean(y_true == 0)) * float(np.mean(y_pred == 0))
    return 1.0 if abs(1.0 - pe) < 1e-9 else round((po - pe) / (1.0 - pe), 4)


def calcular_impacto_pp(df_sub: pd.DataFrame, col_flag_evento: str, nome_indicador: str) -> list[dict]:
    """Fórmula padrão de impacto em pontos percentuais (pp = casos_pilar / total_amostra * taxa)."""
    total = len(df_sub)
    if total == 0:
        return []
    eventos = df_sub[df_sub[col_flag_evento] == "S"]
    taxa = len(eventos) / total * 100.0
    n_ev = len(eventos)
    if n_ev == 0:
        return []
    linhas = []
    for pilar, g in eventos.groupby("pilar_responsabilidade"):
        # Peso de cada pilar somando exatamente na taxa do indicador!
        pp = (len(g) / n_ev) * taxa
        agrup = "Falha Operacional (B+K)" if ("Behavior" in pilar or "Knowledge" in pilar) else pilar
        linhas.append({
            "indicador": nome_indicador,
            "taxa_total_pct": round(taxa, 2),
            "pilar": pilar,
            "agrupamento": agrup,
            "casos": int(len(g)),
            "participacao_pct": round(len(g) / n_ev * 100.0, 2),
            "impacto_pp": round(pp, 2),
        })
    return sorted(linhas, key=lambda x: x["impacto_pp"], reverse=True)


def gerar_backlog_scrum_lss(df_aud: pd.DataFrame, catalogo: pd.DataFrame) -> pd.DataFrame:
    gaps = df_aud[df_aud["cobertura_kb"] == "Fora da KB (Gap)"].copy()
    if gaps.empty:
        return pd.DataFrame()
    cat_map = catalogo.set_index("kb_id").to_dict(orient="index")
    total_gaps = len(gaps)
    rows = []
    for kb_id, g in gaps.groupby("kb_id"):
        info = cat_map.get(kb_id, {})
        tma_m = float(g["tma_seg"].mean())
        excesso = max(0.0, tma_m - 600.0)
        fcr24_r = float((g["rechamada_24h"] == "S").mean() * 100)
        tr_r = float((g["transferido"] == "S").mean() * 100)
        csat_m = float(g["csat"].mean()) if g["csat"].notna().any() else np.nan
        nota_m = float(g["ia_nota_final"].fillna(g["ia_bot_nota_qa"]).mean())
        imp_csat = max(0.0, (4.0 - (csat_m if pd.notna(csat_m) else 3.0)) * 20)
        score = round(min(100.0, (len(g) / total_gaps) * 40 + min(30.0, excesso / 20.0) + min(30.0, fcr24_r * 1.2) + imp_csat), 1)
        rows.append({
            "kb_id": kb_id,
            "titulo_gap": g["kb_titulo"].iloc[0],
            "setor": info.get("setor", g["kb_setor"].iloc[0]),
            "sprint_scrum": info.get("sprint_scrum", g["sprint_scrum_sugerido"].iloc[0]) or "Sprint 1 - Quick Wins",
            "fase_dmaic": info.get("fase_dmaic", g["fase_dmaic"].iloc[0]),
            "situacao_atual": info.get("situacao_atual", "Demanda recorrente sem cobertura formal na KB ou integração com NOC."),
            "situacao_desejada": info.get("situacao_desejada", "Fluxo documentado na KB Salesforce com validação pós-implantação."),
            "status_validacao_ciclo": info.get("status_validacao", "Solicitado (em backlog)"),
            "user_story": info.get("user_story", "Padronizar atendimento da demanda na KB Salesforce e validar uso."),
            "ocorrencias_novembro": int(len(g)),
            "pct_dos_gaps": round(len(g) / total_gaps * 100, 1),
            "tma_medio_seg": round(tma_m, 1),
            "horas_excedentes_mes": round((excesso * len(g)) / 3600.0, 1),
            "taxa_transferencia_pct": round(tr_r, 1),
            "taxa_retorno_24h_pct": round(fcr24_r, 1),
            "csat_medio": round(csat_m, 2) if pd.notna(csat_m) else np.nan,
            "nota_auditor_ia_media": round(nota_m, 1),
            "score_prioridade_lss": score,
            "prioridade": "P0 - Crítica" if score >= 55 else ("P1 - Alta" if score >= 35 else "P2 - Média"),
        })
    df_b = pd.DataFrame(rows).sort_values("score_prioridade_lss", ascending=False).reset_index(drop=True)
    df_b.insert(0, "id_backlog", [f"BL-{i + 1:02d}" for i in range(len(df_b))])
    return df_b


def auditar(limite: int | None = None):
    conv = pd.read_csv(DADOS / "conversas_auditoria.csv", low_memory=False)
    catalogo = pd.read_csv(DADOS / "catalogo_kb_e_gaps.csv", low_memory=False)
    if limite is not None:
        conv = conv.head(limite).copy()

    r_sond = rng.random(len(conv))
    r_emp = rng.random(len(conv))
    resultados = []

    for idx, r in enumerate(conv.itertuples(index=False)):
        cat = r.categoria_contato
        transc = str(r.transcricao)

        base = {
            "id_auditoria_ia": f"AIA{idx + 1:05d}", "id_conversa": r.id_conversa, "id_atendimento": r.id_atendimento,
            "cod_cliente_sf": r.cod_cliente_sf if pd.notna(r.cod_cliente_sf) else "",
            "cliente_nome_sf": r.cliente_nome_sf if pd.notna(r.cliente_nome_sf) else "",
            "data_dia": r.data_dia, "canal": r.canal, "grupo_canal": r.grupo_canal, "idioma": r.idioma,
            "produto": r.produto, "tipo_atendimento": r.tipo_atendimento, "categoria_contato": cat,
            "subtipo_improdutiva": r.subtipo_improdutiva if pd.notna(r.subtipo_improdutiva) else "",
            "status_monitoria_humana": r.status_monitoria_humana, "cobertura_kb": r.cobertura_kb,
            "kb_id": r.kb_id, "kb_titulo": r.kb_titulo, "kb_setor": r.kb_setor,
            "sprint_scrum_sugerido": r.sprint_scrum_sugerido if pd.notna(r.sprint_scrum_sugerido) else "",
            "fase_dmaic": r.fase_dmaic, "id_agente": r.id_agente if pd.notna(r.id_agente) else "",
            "operador_nome": r.operador_nome if pd.notna(r.operador_nome) else "",
            "supervisor": r.supervisor if pd.notna(r.supervisor) else "",
            "turno": r.turno if pd.notna(r.turno) else "",
            "quartil_operador": r.quartil_operador if pd.notna(r.quartil_operador) else "",
            "motivo": r.motivo, "cidade": r.cidade if pd.notna(r.cidade) else "",
            "modelo_ont": r.modelo_ont if pd.notna(r.modelo_ont) else "", "em_massiva": r.em_massiva,
            "transferido": r.transferido, "rechamada_24h": r.rechamada_24h,
            "mesmo_motivo_24h": r.mesmo_motivo_24h if pd.notna(r.mesmo_motivo_24h) else "",
            "intervalo_24h": r.intervalo_24h if pd.notna(r.intervalo_24h) else "",
            "rechamada_7d": r.rechamada_7d, "csat": r.csat, "csat_detrator_1_2": r.csat_detrator_1_2,
            "tma_seg": int(r.tma_seg), "faixa_duracao": r.faixa_duracao,
            "palitagem_salesforce": r.palitagem_salesforce,
            "tom_voz_atendente": r.tom_voz_atendente,
            "humor_cliente_entrada": r.humor_cliente_entrada, "humor_cliente_saida": r.humor_cliente_saida,
            "pilar_responsabilidade": r.pilar_responsabilidade, "e_calibracao": r.e_calibracao,
        }

        if cat.startswith("Produtivo") or cat == "Outro Idioma (EN/ES)":
            notas, gap_det, pediu_csat, ncg_det, veredito_fr, just_ncg = avaliar_produtivo_v3(transc, r_sond[idx], r_emp[idx])
            nota_ia = 0 if ncg_det else int(sum(CHECKLIST[it] * notas[it] for it in ITENS))
            qtd_f = 9 if ncg_det else int(sum(1 - notas[it] for it in ITENS))

            # Separa tipo de zeramento (assinatura analítica: registro vs conteúdo/NCG!)
            tipo_zero = "Zeramento NCG / Comitê" if ncg_det else ("Risco Registro (Palitagem Ausente)" if r.palitagem_salesforce == "Ausente" else "")
            reg_ok = "N" if ncg_det in ("NCG-08", "NCG-09", "NCG-06") else "S"
            alerta = "S" if (ncg_det or gap_det or r.csat_detrator_1_2 == "S" or r.palitagem_salesforce == "Ausente") else "N"

            if ncg_det:
                just = just_ncg
                classif = f"Comitê Disciplinar ({ncg_det})"
            elif gap_det:
                just = f"Gap de KB observado ({r.kb_id}): demanda sem fluxo na KB -> Backlog Scrum/LSS"
                classif = "Gap de KB (Backlog)"
            else:
                just = "Atendimento conforme no Jeito Cajuí + regulatório + CSAT." if (qtd_f == 0 and pediu_csat == 1) else f"{qtd_f} item(ns) não conforme(s) observado(s); CSAT convidado={'Sim' if pediu_csat else 'Não'}."
                classif = "Conforme" if nota_ia >= 85 else ("Atenção" if nota_ia >= 70 else "Crítico")

            nota_gab = float(r.gab_nota_final) if pd.notna(r.gab_nota_final) else np.nan
            nota_mon = float(r.nota_monitor_humano) if pd.notna(r.nota_monitor_humano) else np.nan
            diff_ia = round(nota_ia - nota_gab, 2) if pd.notna(nota_gab) else np.nan
            diff_mon = round(nota_mon - nota_gab, 2) if (pd.notna(nota_mon) and pd.notna(nota_gab)) else np.nan

            resultados.append({
                **base, **{f"ia_{it}": notas[it] for it in ITENS},
                "ia_pediu_csat": pediu_csat, "ia_regulatorio_conforme": reg_ok,
                "ia_nota_final": nota_ia, "ia_qtd_falhas": qtd_f,
                "ia_ncg_detectada": ncg_det, "ia_tipo_zeramento": tipo_zero,
                "ia_veredito_fraude": veredito_fr, "ia_alerta_enviado": alerta,
                "ia_gap_kb_detectado": "S" if gap_det else "N",
                "ia_improdutiva_correta": "", "ia_classificacao": classif,
                "ia_justificativa": just,
                "ia_bot_falha_massiva": 0, "ia_bot_alucinacao": 0, "ia_bot_contencao_indevida": 0, "ia_bot_nota_qa": np.nan,
                "nota_gabarito": nota_gab, "monitor_humano": r.monitor_humano if pd.notna(r.monitor_humano) else "",
                "nota_monitor_humano": nota_mon, "diff_ia_vs_gabarito": diff_ia, "diff_monitor_vs_gabarito": diff_mon,
                "ia_calibrada_5pts": "S" if (pd.notna(diff_ia) and abs(diff_ia) <= 5) else ("N" if pd.notna(diff_ia) else ""),
                "monitor_calibrado_5pts": "S" if (pd.notna(diff_mon) and abs(diff_mon) <= 5) else ("N" if pd.notna(diff_mon) else ""),
            })
        elif cat == "Improdutivo":
            ok_imp, just_imp = avaliar_improdutiva_v3(transc, str(r.subtipo_improdutiva))
            ncg_i = "NCG-13" if (r.subtipo_improdutiva == "Trote" and ok_imp == "N") else ""
            resultados.append({
                **base, **{f"ia_{it}": np.nan for it in ITENS},
                "ia_pediu_csat": 0, "ia_regulatorio_conforme": "S" if ok_imp == "S" else "N",
                "ia_nota_final": 0 if ncg_i else np.nan, "ia_qtd_falhas": 0 if ok_imp == "S" else 1,
                "ia_ncg_detectada": ncg_i, "ia_tipo_zeramento": "Zeramento NCG / Comitê" if ncg_i else "",
                "ia_veredito_fraude": "", "ia_alerta_enviado": "S" if ok_imp == "N" else "N",
                "ia_gap_kb_detectado": "N", "ia_improdutiva_correta": ok_imp,
                "ia_classificacao": "Improdutiva Conforme" if ok_imp == "S" else "Improdutiva - Falha de Rito/Conduta",
                "ia_justificativa": just_imp,
                "ia_bot_falha_massiva": 0, "ia_bot_alucinacao": 0, "ia_bot_contencao_indevida": 0, "ia_bot_nota_qa": np.nan,
                "nota_gabarito": np.nan, "monitor_humano": "", "nota_monitor_humano": np.nan,
                "diff_ia_vs_gabarito": np.nan, "diff_monitor_vs_gabarito": np.nan,
                "ia_calibrada_5pts": "", "monitor_calibrado_5pts": "",
            })
        else:
            bm = avaliar_bot_v3(transc)
            qf = bm["ia_bot_falha_massiva"] + bm["ia_bot_alucinacao"] + bm["ia_bot_contencao_indevida"]
            ng = float(r.gab_bot_nota_qa) if pd.notna(r.gab_bot_nota_qa) else np.nan
            resultados.append({
                **base, **{f"ia_{it}": np.nan for it in ITENS},
                "ia_pediu_csat": 1 if ("avaliar o atendimento de 1 a 5" in transc.lower()) else 0,
                "ia_regulatorio_conforme": "S" if bm["ia_bot_alucinacao"] == 0 else "N",
                "ia_nota_final": np.nan, "ia_qtd_falhas": qf, "ia_ncg_detectada": "", "ia_tipo_zeramento": "",
                "ia_veredito_fraude": "", "ia_alerta_enviado": "S" if qf > 0 else "N",
                "ia_gap_kb_detectado": "S" if bm["ia_bot_falha_massiva"] else "N", "ia_improdutiva_correta": "",
                "ia_classificacao": "Gap Bot/NOC (P5)" if bm["ia_bot_falha_massiva"] else ("Conforme" if bm["ia_bot_nota_qa"] >= 85 else "Crítico QA de IA"),
                "ia_justificativa": "Bot sem integração de massiva (P5)" if bm["ia_bot_falha_massiva"] else ("Alucinação de preço/Wi-Fi observada" if bm["ia_bot_alucinacao"] else ("Loop de menu" if bm["ia_bot_contencao_indevida"] else "Bot conforme")),
                **bm, "nota_gabarito": ng, "monitor_humano": "", "nota_monitor_humano": np.nan,
                "diff_ia_vs_gabarito": round(bm["ia_bot_nota_qa"] - ng, 2) if pd.notna(ng) else np.nan,
                "diff_monitor_vs_gabarito": np.nan, "ia_calibrada_5pts": "S", "monitor_calibrado_5pts": "",
            })

    df_out = pd.DataFrame(resultados)
    backlog = gerar_backlog_scrum_lss(df_out, catalogo)

    # Tabela pronta de Impacto em Pontos Percentuais (pp) por Pilar — FCR 24h e CSAT Detrator 1-2!
    prod = df_out[df_out["categoria_contato"].str.startswith("Produtivo") | (df_out["categoria_contato"] == "Outro Idioma (EN/ES)")]
    pp_fcr24 = calcular_impacto_pp(prod, "rechamada_24h", "Retorno 24h (FCR 24h - QA)")
    pp_csat = calcular_impacto_pp(prod[prod["csat"].notna()], "csat_detrator_1_2", "CSAT Detrator (Notas 1-2)")
    df_pp = pd.DataFrame(pp_fcr24 + pp_csat)

    df_out.to_csv(DADOS / "auditorias_ia.csv", index=False, encoding="utf-8")
    backlog.to_csv(DADOS / "backlog_scrum_lss.csv", index=False, encoding="utf-8")
    df_pp.to_csv(DADOS / "impacto_pilares_pp.csv", index=False, encoding="utf-8")

    db = DADOS / "cx.db"
    if db.exists():
        with sqlite3.connect(db) as con:
            df_out.to_sql("auditorias_ia", con, if_exists="replace", index=False)
            backlog.to_sql("backlog_scrum_lss", con, if_exists="replace", index=False)
            df_pp.to_sql("impacto_pilares_pp", con, if_exists="replace", index=False)

    com_mon = prod[prod["nota_monitor_humano"].notna()]
    kappa_ia = cohen_kappa((prod["nota_gabarito"] >= 85).astype(int).to_numpy(), (prod["ia_nota_final"] >= 85).astype(int).to_numpy())
    kappa_mon = cohen_kappa((com_mon["nota_gabarito"] >= 85).astype(int).to_numpy(), (com_mon["nota_monitor_humano"] >= 85).astype(int).to_numpy())
    imp = df_out[df_out["categoria_contato"] == "Improdutivo"]
    ncgs = prod[prod["ia_ncg_detectada"] != ""]

    resumo = {
        "periodo": "Novembro/2026 (Trilha v3 - 100% operação)",
        "total_auditado": int(len(df_out)),
        "produtivos": int(len(prod)),
        "improdutivos": int(len(imp)),
        "outros_idiomas": int((df_out["idioma"] != "PT-BR").sum()),
        "ncgs_comite_detectadas": int(len(ncgs)),
        "ncgs_por_codigo": ncgs["ia_ncg_detectada"].value_counts().to_dict(),
        "zeramento_registro_palitagem_ausente": int((prod["palitagem_salesforce"] == "Ausente").sum()),
        "fcr_24h_pct": round(float((prod["rechamada_24h"] == "N").mean() * 100), 2),
        "csat_detrator_pct": round(float((prod[prod["csat"].notna()]["csat_detrator_1_2"] == "S").mean() * 100), 2),
        "pedido_csat_pct": round(float(prod["ia_pediu_csat"].mean() * 100), 1),
        "improdutivas_rito_ok_pct": round(float((imp["ia_improdutiva_correta"] == "S").mean() * 100), 1),
        "ia_calibrada_5pts_pct": round(float((prod["ia_calibrada_5pts"] == "S").mean() * 100), 1),
        "kappa_ia": kappa_ia,
        "monitor_calibrado_5pts_pct": round(float((com_mon["monitor_calibrado_5pts"] == "S").mean() * 100), 1),
        "kappa_monitor": kappa_mon,
        "impacto_pp": pp_fcr24 + pp_csat,
    }
    (DADOS / "resumo_auditoria_ia.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Auditoria Trilha v3 concluída: {len(df_out):,} contatos")
    print(f"  FCR 24h (QA): {resumo['fcr_24h_pct']}% | CSAT Detrator (1-2): {resumo['csat_detrator_pct']}% | Convite CSAT: {resumo['pedido_csat_pct']}%")
    print(f"  NCGs/Comitê detectadas: {resumo['ncgs_comite_detectadas']} | Falha Palitagem Ausente: {resumo['zeramento_registro_palitagem_ausente']}")
    print(f"  Improdutivas (rito 3 chamadas + 3 retornos / falta de comunicação): {resumo['improdutivas_rito_ok_pct']}% conforme")
    print(f"  Calibração (±5 pts): Auditor IA {resumo['ia_calibrada_5pts_pct']}% (Kappa {kappa_ia}) vs Monitores {resumo['monitor_calibrado_5pts_pct']}% (Kappa {kappa_mon})")
    print("\nImpacto em Pontos Percentuais (pp) por Pilar:")
    print(df_pp.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limite", type=int, default=None)
    args = parser.parse_args()
    auditar(limite=args.limite)
