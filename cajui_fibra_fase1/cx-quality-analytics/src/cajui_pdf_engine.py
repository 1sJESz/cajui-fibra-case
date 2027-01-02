#!/usr/bin/env python3
"""
cajui_pdf_engine.py
-------------------
Universal Single-Monitoring Executive Visual Report (HTML + PDF)
for Cajuí Fibra & Móvel (supports BOTH AI audits and Human Portal evaluations).

3-layer PDF rendering pipeline (never crashes on Render Linux or Windows):
  1. Headless Chrome / Chromium (pixel-perfect A4 layout when binary exists locally)
  2. fpdf2 (clean native Python PDF generator installed on Render Linux)
  3. Pure-Python stdlib PDF 1.4 fallback with WinAnsi PT-BR accents & automatic pagination
"""
from __future__ import annotations

import html as _html_mod
import json
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    import ai_voice_tone_engine
except Exception:
    ai_voice_tone_engine = None  # type: ignore


def _find_chrome_bin() -> str | None:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def _fmt_mmss(sec: float) -> str:
    n = max(0, int(round(sec)))
    m, s = divmod(n, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"


def _mask_lgpd(text: str) -> str:
    if ai_voice_tone_engine is not None:
        return ai_voice_tone_engine.mask_transcript_lgpd(text)
    t = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "*****@*****.***", text or "")
    t = re.sub(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b", "***.***.***-**", t)
    t = re.sub(r"\b(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b", "(**) *****-****", t)
    t = re.sub(r"R\$\s*\d{1,5}(?:[.,]\d{2})?", "R$ *****", t)
    return t


def _normalize_record(record: dict[str, Any], kind: str) -> dict[str, Any]:
    """Unifies AI audit (`ai_qa_audits`) and Human evaluation (`evaluations`) into one clean display contract."""
    is_human = kind == "human"
    rec_id = str(record.get("evaluation_id") if is_human else record.get("audit_id") or record.get("evaluation_id") or "—")
    score_raw = record.get("final_score") if is_human else record.get("ai_score")
    score = float(score_raw if score_raw is not None else 0.0)
    ncg_code = str((record.get("ncg_code") if is_human else record.get("ai_ncg_code")) or "").strip()
    is_zeroed = bool(record.get("is_zeroed_ncg") or record.get("ai_is_zeroed_ncg") or (score == 0.0 and ncg_code))
    pillar = str((record.get("root_cause_pillar") if is_human else record.get("ai_pillar")) or "Sem Desvio (Conforme)")

    # Semaphore / status badge
    if is_human:
        if is_zeroed or score == 0:
            sem_lbl, sem_fg, sem_bg, sem_bd = (f"Crítico · NCG ({ncg_code})" if ncg_code else "Crítico · Nota 0"), "#C2412D", "#FEE2E2", "#FCA5A5"
        elif score < 80:
            sem_lbl, sem_fg, sem_bg, sem_bd = "Atenção · Abaixo da Meta", "#B45309", "#FEF3C7", "#FCD34D"
        else:
            sem_lbl, sem_fg, sem_bg, sem_bd = "Conforme · Padrão Cajuí", "#15803D", "#DCFCE7", "#86EFAC"
    else:
        sem = str(record.get("semaphore_bucket") or "green_auto")
        if sem == "red_critical":
            sem_lbl, sem_fg, sem_bg, sem_bd = (f"Vermelho · NCG ({ncg_code})" if ncg_code else "Vermelho · Crítico"), "#C2412D", "#FEE2E2", "#FCA5A5"
        elif sem == "yellow_review":
            sem_lbl, sem_fg, sem_bg, sem_bd = "Amarelo · Revisão Rápida (20%)", "#B45309", "#FEF3C7", "#FCD34D"
        else:
            sem_lbl, sem_fg, sem_bg, sem_bd = "Verde · Auto-Aprovada (80% IA)", "#15803D", "#DCFCE7", "#86EFAC"

    # Acoustics
    ac = record.get("acoustics") or {}
    if isinstance(ac, str):
        try:
            ac = json.loads(ac)
        except Exception:
            ac = {}
    dur_sec = float(record.get("duration_sec") or ac.get("duration_sec") or record.get("audit_duration_sec") or 0)
    sil_sec = float(record.get("silence_sec") or ac.get("silence_sec") or 0)
    sil_pct = float(record.get("silence_pct") or ac.get("silence_pct") or 0)
    open_sec = float(record.get("opening_sec") or ac.get("opening_silence_sec") or 0)
    dur_txt = str(ac.get("duration_mmss") or _fmt_mmss(dur_sec))
    sil_txt = str(ac.get("silence_mmss") or _fmt_mmss(sil_sec))
    health = str(ac.get("audio_health") or "Limpo")
    src_lbl = "DSP Real (.wav)" if ac.get("acoustic_source") == "wav_dsp_real" else ("Monitoria Humana Oficial" if is_human else "Telemetria de Transcrição")

    # Sections (7 narrative cards)
    secs = record.get("report_sections") or {}
    if isinstance(secs, str):
        try:
            secs = json.loads(secs)
        except Exception:
            secs = {}
    if not secs:
        strengths = str(record.get("strengths") or record.get("ai_strengths") or "Atendimento avaliado conforme critérios oficiais Cajuí.")
        improv = str(record.get("improvements") or record.get("ai_improvements") or "Sem desvios críticos registrados.")
        msg = str(record.get("agent_message") or record.get("ai_agent_message") or "")
        cause_c = str(record.get("cause_comment") or record.get("ai_cause_comment") or improv)
        secs = {
            "resumo": f"Monitoria {('humana' if is_human else 'IA')} do contato {record.get('protocol') or '—'} ({record.get('product') or 'Cajuí Fibra'}) conduzido por {record.get('agent_name') or 'Operador'}. Nota atribuída: {score:.0f}/100 ({'zerada por ' + ncg_code if ncg_code else 'sem NCG'}).",
            "voc": f"Voz do Cliente (VOC): sentimento acompanhado durante o atendimento ({record.get('motif') or 'Atendimento Geral'}). {cause_c}",
            "tom_de_voz": f"Postura vocal e comunicação avaliadas segundo o padrão Jeito Cajuí. Pontos fortes: {strengths}",
            "conducao": f"Ritmo de atendimento e abertura conduzidos conforme rito de qualidade ({record.get('channel') or 'Voz'}). {cause_c}",
            "processos": f"Ficha aplicada: {record.get('scorecard_name') or record.get('routed_scorecard_name') or 'Cajuí Oficial'}. Pilar predominante: {pillar}. {'NCG aplicada: ' + ncg_code if ncg_code else 'Sem quebra eliminatória.'}",
            "experiencia": msg or f"Percepção do cliente acompanhada em linha com empatia, clareza e ausência de jargões técnicos.",
            "inteligencia_negocio": f"Oportunidades de upgrade, cross-sell e adoção de funcionalidades (App Cajuí, fatura digital, Wi-Fi 5 GHz/Mesh, Pix/débito automático) avaliadas para o motivo '{record.get('cause_reason') or record.get('motif') or 'Atendimento Geral'}'. {improv}",
            "resolutividade": f"Desfecho avaliado com foco em FCR 24h e prevenção de recontato. {cause_c}",
        }

    # Human evaluation criteria items
    items = record.get("items") or []
    if isinstance(items, str):
        try:
            items = json.loads(items)
        except Exception:
            items = []

    raw_tr = str(record.get("masked_transcript") or record.get("transcript") or "")
    masked_tr = _mask_lgpd(raw_tr)

    return {
        "kind": kind,
        "is_human": is_human,
        "id": rec_id,
        "protocol": str(record.get("protocol") or "—"),
        "contact_date": str(record.get("contact_date") or ""),
        "contact_time": str(record.get("contact_time") or ""),
        "sector": str(record.get("sector") or record.get("scorecard_name") or record.get("routed_scorecard_name") or "Operação Cajuí"),
        "scorecard_name": str(record.get("scorecard_name") or record.get("routed_scorecard_name") or "Monitoria Cajuí"),
        "channel": str(record.get("channel") or "Voz"),
        "product": str(record.get("product") or "Cajuí Fibra"),
        "motif": str(record.get("motif") or record.get("cause_reason") or "Atendimento Geral"),
        "agent_name": str(record.get("agent_name") or "Operador"),
        "agent_id": str(record.get("agent_employee_id") or ""),
        "supervisor_name": str(record.get("supervisor_name") or "—"),
        "evaluator_name": str(record.get("evaluator_name") or ("Cajuí Voice IA" if not is_human else "Qualidade")),
        "customer_name": str(record.get("customer_name") or "Cliente Cajuí"),
        "score": score,
        "ncg_code": ncg_code,
        "is_zeroed": is_zeroed,
        "pillar": pillar,
        "sem_lbl": sem_lbl,
        "sem_fg": sem_fg,
        "sem_bg": sem_bg,
        "sem_bd": sem_bd,
        "dur_txt": dur_txt,
        "sil_txt": sil_txt,
        "sil_pct": sil_pct,
        "open_sec": open_sec,
        "health": health,
        "src_lbl": src_lbl,
        "tone_label": str(record.get("tone_label") or ("Padrão Jeito Cajuí" if is_human else "Calmo & Empático")),
        "tone_score": float(record.get("tone_score") if record.get("tone_score") is not None else score),
        "smile_pct": float(record.get("smile_in_voice_pct") if record.get("smile_in_voice_pct") is not None else (80.0 if score >= 85 else 50.0)),
        "calm_score": float(record.get("calmness_score") if record.get("calmness_score") is not None else (85.0 if score >= 80 else 55.0)),
        "sarc_pct": float(record.get("sarcasm_risk_pct") or 0.0),
        "rude_pct": float(record.get("rudeness_risk_pct") or 0.0),
        "res_label": str(record.get("resolution_status") or ("Resolvido no 1º Contato" if score >= 80 else "Parcialmente Resolvido")),
        "res_score": float(record.get("resolution_score") if record.get("resolution_score") is not None else score),
        "sections": secs,
        "items": items if isinstance(items, list) else [],
        "strengths": str(record.get("strengths") or record.get("ai_strengths") or ""),
        "improvements": str(record.get("improvements") or record.get("ai_improvements") or ""),
        "agent_message": str(record.get("agent_message") or record.get("ai_agent_message") or ""),
        "masked_transcript": masked_tr,
        "generated_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }


def render_single_monitoring_html(record: dict[str, Any], kind: str = "ai") -> str:
    """Executive Cajuí Fibra single-monitoring visual report (HTML, printable to A4 PDF)."""
    e = _html_mod.escape
    n = _normalize_record(record, kind)
    note_bg = "#C2412D" if (n["is_zeroed"] or n["score"] == 0) else ("#B45309" if n["score"] < 80 else "#113933")
    note_title = "Nota Final" if n["is_human"] else "Nota IA"
    score_display = "N/A" if n["ncg_code"] == "FORA-CTX" else f"{n['score']:.0f}"
    sub_display = "Fora de Contexto" if n["ncg_code"] == "FORA-CTX" else ("NCG: " + n["ncg_code"] if n["ncg_code"] else "Conforme")

    icons = {
        "resumo": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="13" y2="17"/></svg>',
        "voc": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
        "tom_de_voz": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>',
        "conducao": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
        "processos": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="3" width="16" height="18" rx="2"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="9" y1="12" x2="15" y2="12"/><line x1="9" y1="16" x2="13" y2="16"/></svg>',
        "experiencia": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
        "inteligencia_negocio": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M9 15v-3"/><path d="M12 15V9"/><path d="M15 15v-5"/></svg>',
        "resolutividade": '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    }
    block_defs = [
        ("resumo", "Resumo"),
        ("voc", "VOC · Voz do Cliente"),
        ("tom_de_voz", "Tom de Voz & Prosódia Vocal"),
        ("conducao", "Condução"),
        ("processos", "Processos & Conformidade"),
        ("experiencia", "Experiência do Cliente"),
        ("inteligencia_negocio", "Inteligência de Negócio"),
        ("resolutividade", "Resolutividade"),
    ]
    cards_html = "".join(
        f"<div class='analysis-card{' tone-highlight' if k == 'tom_de_voz' else ''}'>"
        f"<div class='ac-ico'>{icons[k]}</div>"
        f"<div class='ac-txt'><div class='ac-title'>{e(lbl)}</div><div class='ac-body'>{e(n['sections'].get(k) or '—')}</div></div>"
        f"</div>"
        for k, lbl in block_defs
    )

    items_html = ""
    if n["items"]:
        crit_labels = {
            "reg_lgpd": "LGPD · Validação Ativa de Titularidade",
            "reg_anatel": "RGC Anatel · Transparência & Prazos",
            "reg_conduct": "Conduta & Ética Profissional",
            "open_greeting": "Abertura Cordial (Jeito Cajuí)",
            "open_listening": "Escuta Ativa & Acolhimento",
            "diag_systems": "Consulta Sistêmica (IXC / Zabbix / Histórico)",
            "diag_process": "Seguimento do Fluxo Oficial (KB)",
            "diag_info": "Precisão & Clareza das Informações",
            "close_validation": "Validação da Solução junto ao Cliente",
            "close_logging": "Protocolo, Tabulação & Convite CSAT",
            "jc_opening_5s": "Abertura em até 5 segundos",
            "jc_solicitude": "Solicitude antes de pedir dados",
            "jc_pacing": "Ritmo Humano & Controle de Silêncio",
            "jc_plain_lang": "Linguagem Simples (Sem Jargão Técnico)",
        }
        rows = []
        for it in n["items"]:
            st = str(it.get("status") or it.get("answer") or "Conforme")
            cls = "st-bad" if re.search(r"não|nao|ncg|zer", st, re.I) else ("st-mid" if re.search(r"parcial", st, re.I) else "st-ok")
            it_id = str(it.get("id") or "").strip()
            raw_title = str(it.get("title") or it.get("question") or it.get("text") or it_id or "Critério").strip()
            title = crit_labels.get(raw_title, raw_title)
            prefix = f"<strong>{e(it_id)}</strong> " if (it_id and it_id != raw_title and it_id not in crit_labels) else ""
            note = str(it.get("comment") or it.get("note") or it.get("observation") or "")
            rows.append(
                f"<tr><td>{prefix}<strong>{e(title)}</strong>"
                + (f"<div class='crit-note'>{e(note)}</div>" if note else "")
                + f"</td><td style='width:105px;text-align:center'><span class='st-pill {cls}'>{e(st)}</span></td></tr>"
            )
        items_html = f"<h2 class='sec-h' style='margin-top:14px'>Critérios Avaliados na Ficha</h2><table class='crit-tbl'><tbody>{''.join(rows)}</tbody></table>"

    tr_blocks = []
    for raw_ln in n["masked_transcript"].splitlines():
        ln = raw_ln.strip()
        if not ln:
            continue
        m = re.match(r"^(\[\d{2}:\d{2}\])\s*([^:]+):\s*(.*)$", ln)
        if m:
            ts_tag, speaker, body = m.group(1), m.group(2).strip(), m.group(3).strip()
        else:
            m2 = re.match(r"^([^:]{2,26}):\s*(.*)$", ln)
            if m2:
                ts_tag, speaker, body = "", m2.group(1).strip(), m2.group(2).strip()
            else:
                ts_tag, speaker, body = "", "Registro", ln
        is_ag = bool(re.search(r"operador|atendente|caju|bot|assistente", speaker, re.I))
        role_lbl = "Atendente" if is_ag else ("Cliente" if re.search(r"cliente|terceiro", speaker, re.I) else speaker)
        tr_blocks.append(
            f"<div class='tr-item {'tr-agent' if is_ag else 'tr-client'}'>"
            f"<div class='tr-head'><span>{e(role_lbl)}</span>"
            + (f"<span class='tr-ts'>{e(ts_tag)}</span>" if ts_tag else "")
            + f"</div><div class='tr-msg'>{e(body)}</div></div>"
        )
    transcript_html = "".join(tr_blocks) or "<div style='color:#64748B;font-size:8pt'>Sem transcrição anexada para este contato.</div>"

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Relatório de Monitoria — {e(n['id'])}</title>
<style>
  @page {{ size: A4 portrait; margin: 11mm 12mm 13mm 12mm; @bottom-left {{ content: "Cajuí Fibra & Móvel · Relatório Oficial de Monitoria · LGPD Protegido"; font-family: 'Segoe UI', Arial, sans-serif; font-size: 7pt; color: #64748B; }} @bottom-right {{ content: "Página " counter(page) " de " counter(pages); font-family: 'Segoe UI', Arial, sans-serif; font-size: 7pt; color: #113933; font-weight: 700; }} }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: 'Segoe UI', -apple-system, Arial, sans-serif; margin: 0; padding: 0; color: #1E293B; background: #FFFFFF; font-size: 8.6pt; line-height: 1.44; }}
  .wrap {{ max-width: 190mm; margin: 0 auto; }}
  .topbar {{ display: flex; justify-content: space-between; align-items: center; padding-bottom: 9px; border-bottom: 2px solid #113933; margin-bottom: 11px; }}
  .title {{ font-size: 18.5pt; font-weight: 800; color: #113933; letter-spacing: -.02em; margin: 0; }}
  .brand-mark {{ text-align: right; }}
  .bm-main {{ font-size: 13.5pt; font-weight: 800; color: #1F7A6E; }}
  .bm-sub {{ font-size: 6.8pt; text-transform: uppercase; letter-spacing: .12em; color: #64748B; font-weight: 700; }}
  .meta-strip {{ background: #F5F7F6; border: 1px solid #DCE5E3; border-radius: 10px; padding: 10px 13px; display: grid; grid-template-columns: 1fr 1fr; gap: 5px 18px; font-size: 7.9pt; margin-bottom: 11px; }}
  .meta-strip strong {{ color: #113933; }}
  .meta-top {{ grid-column: 1 / -1; display: flex; justify-content: space-between; align-items: center; padding-bottom: 7px; border-bottom: 1px solid #DCE5E3; margin-bottom: 2px; flex-wrap: wrap; gap: 6px; }}
  .sem-badge {{ display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 7.4pt; font-weight: 800; color: {n['sem_fg']}; background: {n['sem_bg']}; border: 1px solid {n['sem_bd']}; }}
  .score-box {{ background: {note_bg}; color: #FFFFFF; padding: 4px 12px; border-radius: 999px; font-size: 9pt; font-weight: 800; }}
  .tone-grid {{ display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; margin-bottom: 12px; }}
  .t-kpi {{ border: 1px solid #DCE5E3; border-top: 3px solid #1F7A6E; border-radius: 8px; padding: 7px 5px; text-align: center; background: #FFFFFF; break-inside: avoid; }}
  .t-kpi.risk {{ border-top-color: #C2412D; }}
  .t-kpi.good {{ border-top-color: #15803D; }}
  .tl {{ font-size: 6.2pt; text-transform: uppercase; letter-spacing: .05em; color: #64748B; font-weight: 700; }}
  .tv {{ font-size: 11pt; font-weight: 800; color: #113933; margin-top: 2px; }}
  .ts {{ font-size: 6.1pt; color: #475569; margin-top: 1px; line-height: 1.15; }}
  h2.sec-h {{ font-size: 11pt; font-weight: 800; color: #113933; margin: 10px 0 7px; }}
  .analysis-card {{ display: flex; gap: 10px; align-items: flex-start; border: 1px solid #DCE5E3; background: #F5F7F6; border-radius: 9px; padding: 8px 11px; margin-bottom: 6px; break-inside: avoid; }}
  .analysis-card.tone-highlight {{ background: #ECF7F5; border-color: #8FCAC2; border-left: 4px solid #1F7A6E; }}
  .ac-ico {{ color: #1F7A6E; flex: 0 0 26px; width: 26px; height: 26px; border-radius: 7px; background: #FFFFFF; border: 1px solid #CFE3DF; display: flex; align-items: center; justify-content: center; margin-top: 1px; }}
  .ac-title {{ font-size: 8.4pt; font-weight: 800; color: #113933; margin-bottom: 1.5px; }}
  .ac-body {{ font-size: 7.9pt; color: #334155; line-height: 1.42; }}
  .crit-tbl {{ width: 100%; border-collapse: collapse; font-size: 7.6pt; }}
  .crit-tbl td {{ border: 1px solid #DCE5E3; padding: 5px 8px; vertical-align: top; }}
  .crit-note {{ font-size: 6.9pt; color: #64748B; margin-top: 2px; }}
  .st-pill {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 6.7pt; font-weight: 700; }}
  .st-ok {{ background: #DCFCE7; color: #14532D; }}
  .st-mid {{ background: #FEF3C7; color: #92400E; }}
  .st-bad {{ background: #FEE2E2; color: #991B1B; }}
  .tr-item {{ padding: 5px 9px; margin-bottom: 4px; border-radius: 6px; break-inside: avoid; }}
  .tr-agent {{ background: #F0F7F5; border-left: 3px solid #1F7A6E; }}
  .tr-client {{ background: #F8FAFC; border-left: 3px solid #94A3B8; }}
  .tr-head {{ font-size: 7pt; font-weight: 800; color: #113933; display: flex; justify-content: space-between; margin-bottom: 1px; }}
  .tr-ts {{ font-family: Consolas, monospace; color: #64748B; font-weight: 600; }}
  .tr-msg {{ font-size: 7.8pt; color: #1E293B; }}
  .lgpd-note {{ font-size: 6.9pt; color: #64748B; margin-top: 6px; font-style: italic; }}
  .print-btn {{ display: inline-flex; align-items: center; gap: 6px; padding: 7px 14px; border-radius: 8px; background: #113933; color: #fff; border: 0; font-size: 8.5pt; font-weight: 700; cursor: pointer; margin-bottom: 10px; }}
  @media print {{ .no-print {{ display: none !important; }} }}
</style>
</head>
<body>
<div class="wrap">
  <div class="no-print" style="display:flex;justify-content:flex-end;gap:8px;padding:10px 0 0">
    <button class="print-btn" onclick="window.print()">Imprimir / Salvar como PDF</button>
  </div>
  <div class="topbar">
    <h1 class="title">Relatório de Monitoria</h1>
    <div class="brand-mark">
      <div class="bm-main">cajuí {'qa' if n['is_human'] else 'voice IA'}</div>
      <div class="bm-sub">{'Avaliação Humana Oficial' if n['is_human'] else 'Monitoria Híbrida · 80% IA · 20% Humana'}</div>
    </div>
  </div>

  <div class="meta-strip">
    <div class="meta-top">
      <div><strong>ID:</strong> {e(n['id'])} &nbsp;·&nbsp; <strong>Protocolo:</strong> {e(n['protocol'])}</div>
      <div style="display:flex;gap:6px;align-items:center">
        <span class="sem-badge">{e(n['sem_lbl'])}</span>
        <span class="score-box">{note_title}: {e(score_display)} {'· Fora de Contexto' if n['ncg_code'] == 'FORA-CTX' else '/ 100'}</span>
      </div>
    </div>
    <div><strong>Data e Horário:</strong> {e(n['contact_date'])} {e(n['contact_time'])}</div>
    <div><strong>Duração da Chamada:</strong> {e(n['dur_txt'])}</div>
    <div><strong>Negócio / Setor:</strong> B2C · {e(n['sector'])}</div>
    <div><strong>Tempo de Silêncio:</strong> {e(n['sil_txt'])} ({n['sil_pct']:.1f}%)</div>
    <div><strong>Produto:</strong> {e(n['product'])}</div>
    <div><strong>Abertura (Meta ≤ 5s):</strong> {n['open_sec']:.1f}s &nbsp;·&nbsp; <strong>Áudio:</strong> {e(n['health'])}</div>
    <div><strong>Motivo:</strong> {e(n['motif'])}</div>
    <div><strong>Gerado em:</strong> {e(n['generated_at'])} · {e(n['src_lbl'])}</div>
    <div><strong>Operador:</strong> {e(n['agent_name'])} {('(' + e(n['agent_id']) + ')') if n['agent_id'] else ''}</div>
    <div><strong>Avaliador:</strong> {e(n['evaluator_name'])} &nbsp;·&nbsp; <strong>Superv.:</strong> {e(n['supervisor_name'])}</div>
  </div>

  <div class="tone-grid">
    <div class="t-kpi {'risk' if n['tone_score'] < 55 else ('good' if n['tone_score'] >= 80 else '')}">
      <div class="tl">Tom de Voz</div>
      <div class="tv" style="font-size:8pt;line-height:1.15">{e(n['tone_label'])}</div>
      <div class="ts">Score {n['tone_score']:.0f}/100</div>
    </div>
    <div class="t-kpi {'good' if n['smile_pct'] >= 65 else ''}">
      <div class="tl">Sorriso na Voz</div>
      <div class="tv">{n['smile_pct']:.0f}%</div>
      <div class="ts">Acolhimento vocal</div>
    </div>
    <div class="t-kpi {'good' if n['calm_score'] >= 75 else ''}">
      <div class="tl">Calma Vocal</div>
      <div class="tv">{n['calm_score']:.0f}</div>
      <div class="ts">Escala 0–100</div>
    </div>
    <div class="t-kpi {'risk' if n['sarc_pct'] >= 40 else 'good'}">
      <div class="tl">Risco Sarcasmo</div>
      <div class="tv">{n['sarc_pct']:.0f}%</div>
      <div class="ts">Ironia / desdém</div>
    </div>
    <div class="t-kpi {'risk' if n['rude_pct'] >= 40 else 'good'}">
      <div class="tl">Risco Rispidez</div>
      <div class="tv">{n['rude_pct']:.0f}%</div>
      <div class="ts">Grosseria verbal</div>
    </div>
    <div class="t-kpi {'good' if n['res_score'] >= 75 else 'risk'}">
      <div class="tl">Resolutividade</div>
      <div class="tv">{n['res_score']:.0f}</div>
      <div class="ts">{e(n['res_label'])}</div>
    </div>
  </div>

  <h2 class="sec-h">Análise da Chamada</h2>
  {cards_html}

  <div style="page-break-before:always;padding-top:2px">
    {items_html}
    <h2 class="sec-h" style="margin-top:12px">Transcrição (Proteção LGPD · Dados Sensíveis Mascarados)</h2>
    {transcript_html}
    <div class="lgpd-note">Dados pessoais sensíveis (CPF, telefones, e-mails e valores) foram automaticamente mascarados com ***** em conformidade com a LGPD.</div>
  </div>
</div>
</body>
</html>"""


def _pdf_winansi(text: str) -> str:
    return (text or "").replace("—", "-").replace("–", "-").replace("·", "|").replace("•", "*").replace("≤", "<=").replace("≥", ">=").replace("“", '"').replace("”", '"').replace("’", "'").encode("cp1252", "replace").decode("cp1252")


def _pdf_escape_literal(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _generate_pdf_fpdf2(n: dict[str, Any]) -> bytes:
    """Clean native A4 Cajuí Fibra PDF via fpdf2 (works on Render Linux without Chrome)."""
    from fpdf import FPDF

    def c(s: Any) -> str:
        return _pdf_winansi(str(s or ""))

    pdf = FPDF(format="A4", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()

    # Header bar
    pdf.set_fill_color(17, 57, 51)
    pdf.rect(0, 0, 210, 24, "F")
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(12, 6)
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(120, 8, c("Relatório de Monitoria"), new_x="RIGHT")
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_xy(135, 6)
    pdf.cell(63, 7, c("cajuí " + ("qa" if n["is_human"] else "voice IA")), align="R")
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_xy(12, 14.5)
    pdf.cell(120, 5, c(f"ID: {n['id']}  |  Protocolo: {n['protocol']}  |  {n['sem_lbl']}"))
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_xy(145, 13.5)
    pdf.cell(53, 6, c(f"NOTA: {n['score']:.0f} / 100"), align="R")

    pdf.set_y(29)
    pdf.set_text_color(30, 41, 59)
    pdf.set_fill_color(245, 247, 246)
    pdf.set_draw_color(220, 229, 227)
    pdf.set_font("Helvetica", "", 8.2)
    meta_lines = [
        (f"Data/Horário: {n['contact_date']} {n['contact_time']}", f"Duração: {n['dur_txt']}"),
        (f"Operador: {n['agent_name']} ({n['agent_id']})", f"Silêncio: {n['sil_txt']} ({n['sil_pct']:.1f}%)"),
        (f"Produto: {n['product']}", f"Abertura: {n['open_sec']:.1f}s  |  Áudio: {n['health']}"),
        (f"Motivo: {n['motif']}", f"Tom de Voz: {n['tone_label']} ({n['tone_score']:.0f}/100)"),
        (f"Supervisão: {n['supervisor_name']}", f"Resolutividade: {n['res_label']} ({n['res_score']:.0f}/100)"),
    ]
    for left, right in meta_lines:
        pdf.cell(96, 6, c(left), border=1, fill=True)
        pdf.cell(90, 6, c(right), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.ln(3)
    # 6 KPI Vocal strip
    kpis = [
        ("Tom de Voz", f"{n['tone_score']:.0f}/100"),
        ("Sorriso Voz", f"{n['smile_pct']:.0f}%"),
        ("Calma Vocal", f"{n['calm_score']:.0f}"),
        ("Sarcasmo", f"{n['sarc_pct']:.0f}%"),
        ("Rispidez", f"{n['rude_pct']:.0f}%"),
        ("Resol.", f"{n['res_score']:.0f}/100"),
    ]
    for lbl, val in kpis:
        pdf.set_fill_color(236, 247, 245)
        pdf.set_font("Helvetica", "B", 6.8)
        pdf.cell(31, 5, c(lbl), border=1, align="C", fill=True)
    pdf.ln()
    for _, val in kpis:
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(31, 7, c(val), border=1, align="C")
    pdf.ln(9)

    # 7 Analysis blocks
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(17, 57, 51)
    pdf.cell(0, 7, c("Análise da Chamada"), new_x="LMARGIN", new_y="NEXT")
    block_defs = [
        ("resumo", "Resumo"),
        ("voc", "VOC · Voz do Cliente"),
        ("tom_de_voz", "Tom de Voz & Prosódia Vocal"),
        ("conducao", "Condução"),
        ("processos", "Processos & Conformidade"),
        ("experiencia", "Experiência do Cliente"),
        ("inteligencia_negocio", "Inteligência de Negócio"),
        ("resolutividade", "Resolutividade"),
    ]
    for k, lbl in block_defs:
        pdf.set_fill_color(236, 247, 245) if k == "tom_de_voz" else pdf.set_fill_color(245, 247, 246)
        pdf.set_text_color(17, 57, 51)
        pdf.set_font("Helvetica", "B", 8.8)
        pdf.cell(0, 6, c(lbl), border="LTR", fill=True, new_x="LMARGIN", new_y="NEXT")
        pdf.set_text_color(51, 65, 85)
        pdf.set_font("Helvetica", "", 8.1)
        pdf.multi_cell(0, 4.6, c(n["sections"].get(k) or "—"), border="LBR", fill=True)
        pdf.ln(1.8)

    # Transcript page
    pdf.add_page()
    pdf.set_text_color(17, 57, 51)
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, c("Transcrição (Proteção LGPD - Dados Mascarados)"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 8)
    pdf.set_text_color(30, 41, 59)
    for ln in n["masked_transcript"].splitlines():
        s = ln.strip()
        if not s:
            continue
        pdf.multi_cell(0, 4.5, c(s))
        pdf.ln(0.8)
    pdf.ln(2)
    pdf.set_font("Helvetica", "I", 7.2)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(0, 4, c("Dados pessoais sensíveis (CPF, telefones, e-mails e valores) foram automaticamente mascarados com ***** em conformidade com a LGPD."))

    out = pdf.output()
    return bytes(out) if not isinstance(out, bytes) else out


def _generate_pdf_pure_python(n: dict[str, Any]) -> bytes:
    """Zero-dependency pure-Python PDF 1.4 generator with WinAnsi PT-BR accents and pagination."""
    lines: list[tuple[str, int, str]] = [
        ("CAJUI FIBRA & MOVEL - RELATORIO DE MONITORIA", 14, "B"),
        (f"ID: {n['id']} | Protocolo: {n['protocol']} | NOTA: {n['score']:.0f} / 100", 10, "B"),
        (f"Status: {n['sem_lbl']}", 9, "B"),
        (f"Operador: {n['agent_name']} ({n['agent_id']}) | Supervisao: {n['supervisor_name']}", 9, ""),
        (f"Data/Hora: {n['contact_date']} {n['contact_time']} | Duracao: {n['dur_txt']} | Silencio: {n['sil_txt']} ({n['sil_pct']:.1f}%)", 9, ""),
        (f"Produto: {n['product']} | Motivo: {n['motif']}", 9, ""),
        (f"Tom de Voz: {n['tone_label']} ({n['tone_score']:.0f}/100) | Sorriso na Voz: {n['smile_pct']:.0f}% | Calma: {n['calm_score']:.0f}", 9, "B"),
        (f"Risco Sarcasmo: {n['sarc_pct']:.0f}% | Risco Rispidez: {n['rude_pct']:.0f}% | Resolutividade: {n['res_label']} ({n['res_score']:.0f}/100)", 9, ""),
        (" ", 8, ""),
        ("ANALISE DA CHAMADA", 11, "B"),
    ]
    for k, lbl in (
        ("resumo", "Resumo"),
        ("voc", "VOC - Voz do Cliente"),
        ("tom_de_voz", "Tom de Voz & Prosodia Vocal"),
        ("conducao", "Conducao"),
        ("processos", "Processos & Conformidade"),
        ("experiencia", "Experiencia do Cliente"),
        ("inteligencia_negocio", "Inteligencia de Negocio"),
        ("resolutividade", "Resolutividade"),
    ):
        lines.append((lbl, 9, "B"))
        for wl in textwrap.wrap(_pdf_winansi(str(n["sections"].get(k) or "-")), width=96):
            lines.append((wl, 8, ""))
        lines.append((" ", 6, ""))

    lines.append(("TRANSCRICAO (PROTECAO LGPD - DADOS MASCARADOS)", 10, "B"))
    for raw_ln in n["masked_transcript"].splitlines():
        if not raw_ln.strip():
            continue
        for wl in textwrap.wrap(_pdf_winansi(raw_ln.strip()), width=96):
            lines.append((wl, 8, ""))

    # Paginate (~62 lines per page)
    pages_lines: list[list[tuple[str, int, str]]] = []
    cur: list[tuple[str, int, str]] = []
    y = 800
    for item in lines:
        step = item[1] + 5
        if y - step < 48:
            pages_lines.append(cur)
            cur = []
            y = 800
        cur.append(item)
        y -= step
    if cur:
        pages_lines.append(cur)

    # Assemble PDF 1.4 objects
    objects: list[bytes] = []
    objects.append(b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n")
    # Placeholder for Pages obj (2)
    objects.append(b"")
    objects.append(b"3 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >> endobj\n")
    objects.append(b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >> endobj\n")

    page_ids = []
    next_id = 5
    for pl in pages_lines:
        pid = next_id
        cid = next_id + 1
        next_id += 2
        page_ids.append(pid)
        stream_cmds = ["0.067 0.224 0.200 rg 0 822 595 20 re f 0 0 0 rg"]
        y = 800
        for txt, sz, style in pl:
            font = "/F2" if style == "B" else "/F1"
            safe_t = _pdf_escape_literal(_pdf_winansi(txt))
            if style == "B" and sz >= 11:
                stream_cmds.append(f"BT {font} {sz} Tf 0.067 0.224 0.200 rg 42 {y} Td ({safe_t}) Tj ET 0 0 0 rg")
            else:
                stream_cmds.append(f"BT {font} {sz} Tf 42 {y} Td ({safe_t}) Tj ET")
            y -= (sz + 5)
        s_bytes = "\n".join(stream_cmds).encode("cp1252", "replace")
        objects.append(f"{pid} 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {cid} 0 R >> endobj\n".encode("ascii"))
        objects.append(f"{cid} 0 obj << /Length {len(s_bytes)} >> stream\n".encode("ascii") + s_bytes + b"\nendstream endobj\n")

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[1] = f"2 0 obj << /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >> endobj\n".encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
    return bytes(out)


def generate_single_monitoring_pdf(record: dict[str, Any], kind: str = "ai", force_engine: str = "") -> bytes:
    """
    Renders single-monitoring executive PDF with 3-tier resilience:
      1. Chrome/Chromium Headless (when available)
      2. fpdf2 (Render Linux)
      3. Pure-Python PDF 1.4 fallback (guaranteed 100% HTTP 200)
    """
    # Tier 1: Headless Chrome/Chromium
    if force_engine not in ("fpdf2", "pure"):
        chrome = _find_chrome_bin()
        if chrome:
            html_str = render_single_monitoring_html(record, kind=kind)
            tmp_dir = Path(tempfile.mkdtemp(prefix="cajui_pdf_"))
            try:
                hp = tmp_dir / "report.html"
                pp = tmp_dir / "report.pdf"
                hp.write_text(html_str, encoding="utf-8")
                subprocess.run(
                    [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage", "--no-pdf-header-footer", f"--print-to-pdf={pp}", hp.resolve().as_uri()],
                    capture_output=True, text=True, timeout=45,
                )
                if pp.exists() and pp.stat().st_size > 5000:
                    return pp.read_bytes()
            except Exception:
                pass
            finally:
                shutil.rmtree(tmp_dir, ignore_errors=True)

    norm = _normalize_record(record, kind)

    # Tier 2: fpdf2
    if force_engine != "pure":
        try:
            return _generate_pdf_fpdf2(norm)
        except Exception:
            pass

    # Tier 3: Pure-Python stdlib PDF 1.4
    return _generate_pdf_pure_python(norm)
