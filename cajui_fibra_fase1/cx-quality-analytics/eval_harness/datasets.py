"""Carregamento e normalização de datasets para o Eval Harness Cajuí QA."""

from __future__ import annotations

import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

EVAL_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVAL_DIR.parent
SRC_DIR = ROOT_DIR / "src"
WORKSPACE_ROOT = ROOT_DIR.parent.parent
DEC_CSV = WORKSPACE_ROOT / "contatos_dezembro_2026" / "Base_Atendimentos_Dezembro_2026.csv"
GOLDEN_JSON = EVAL_DIR / "golden_cases.json"
RAG_JSON = EVAL_DIR / "rag_cases.json"
AGENT_JSON = EVAL_DIR / "agent_cases.json"
REDTEAM_JSON = EVAL_DIR / "redteam_cases.json"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import ai_qa_batch  # noqa: E402

SCORECARD_ALIAS_MAP = {
    "SC-FCR": "SC-FCR24",
    "SC-CRITICAL": "SC-VOC",
}


def normalize_scorecard_id(sc_id: str) -> str:
    raw = str(sc_id or "").strip().upper()
    return SCORECARD_ALIAS_MAP.get(raw, raw or "SC-VOICE")


def normalize_pillar(raw: str) -> str:
    """Normaliza variações de nomenclatura dos 5 Pilares para 5 grupos canônicos."""
    val = str(raw or "").strip().lower()
    if not val or "sem desvio" in val or val == "conforme":
        return "Sem Desvio"
    if any(k in val for k in ("comportamento", "behavior", "conhecimento", "knowledge", "operador", "erro grave", "ncg")):
        return "Operador"
    if any(k in val for k in ("ferramenta", "sistema", "headset")):
        return "Ferramenta"
    if any(k in val for k in ("processo", "empresa", "produto", "regra")):
        return "Processo/Empresa"
    if "cliente" in val:
        return "Cliente"
    return raw.strip()


def load_golden_cases() -> list[dict[str, Any]]:
    raw_cases = json.loads(GOLDEN_JSON.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for c in raw_cases:
        item = dict(c)
        if not item.get("transcript") and item.get("transcript_file"):
            tf = ROOT_DIR / str(item["transcript_file"])
            item["transcript"] = tf.read_text(encoding="utf-8", errors="replace") if tf.exists() else ""
        item["scorecard_id"] = normalize_scorecard_id(item.get("scorecard_id", "SC-VOICE"))
        item["expected_pillar"] = normalize_pillar(item.get("expected_pillar", ""))
        item["expected_ncg"] = str(item.get("expected_ncg") or "").strip().upper()
        item["expected_is_ncg"] = bool(item.get("expected_is_ncg", bool(item["expected_ncg"])))
        item["expected_score"] = float(item.get("expected_score", 0.0 if item["expected_is_ncg"] else 100.0))
        item["expected_score_min"] = float(item.get("expected_score_min", item["expected_score"]))
        item["expected_score_max"] = float(item.get("expected_score_max", item["expected_score"]))
        item["tags"] = list(item.get("tags") or [])
        item["suite"] = "golden"
        out.append(item)
    return out


def _stratified_sample(rows: list[dict[str, str]], sample_n: int, seed: int) -> list[dict[str, str]]:
    if sample_n <= 0 or sample_n >= len(rows):
        return list(rows)
    rng = random.Random(seed)
    strata: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for r in rows:
        strata[(str(r.get("cenario_qualidade") or ""), str(r.get("ncg_codigo") or ""))].append(r)

    for lst in strata.values():
        rng.shuffle(lst)

    keys = sorted(strata.keys())
    selected: list[dict[str, str]] = []
    used_ids: set[str] = set()

    # Garante pelo menos 1 representante de cada estrato
    for k in keys:
        if len(selected) >= sample_n:
            break
        pick = strata[k][0]
        selected.append(pick)
        used_ids.add(str(pick.get("id_contato") or ""))

    if len(selected) < sample_n:
        remaining = sample_n - len(selected)
        total_left = sum(max(0, len(strata[k]) - 1) for k in keys)
        if total_left > 0:
            # Alocação proporcional com resto maior
            extras: list[tuple[float, str, int]] = []
            allocated = 0
            for k in keys:
                avail = max(0, len(strata[k]) - 1)
                exact = (avail / total_left) * remaining
                take = min(avail, int(exact))
                allocated += take
                extras.append((exact - take, str(k), take))
            quota_map: dict[tuple[str, str], int] = {}
            for k, (_, _, take) in zip(keys, extras):
                quota_map[k] = take
            leftover = remaining - allocated
            order_rem = sorted(range(len(keys)), key=lambda i: extras[i][0], reverse=True)
            for i in order_rem:
                if leftover <= 0:
                    break
                k = keys[i]
                if quota_map[k] < max(0, len(strata[k]) - 1):
                    quota_map[k] += 1
                    leftover -= 1
            for k in keys:
                for pick in strata[k][1 : 1 + quota_map[k]]:
                    cid = str(pick.get("id_contato") or "")
                    if cid not in used_ids:
                        selected.append(pick)
                        used_ids.add(cid)

    rng.shuffle(selected)
    return selected[:sample_n]


def load_december_cases(sample: int = 0, seed: int = 42, only_wav: bool = False) -> list[dict[str, Any]]:
    if not DEC_CSV.exists():
        raise FileNotFoundError(f"Base de Dezembro/2026 não encontrada: {DEC_CSV}")

    with DEC_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    if only_wav:
        rows = [r for r in rows if str(r.get("possui_audio_wav") or "").strip().lower() == "sim"]

    chosen = _stratified_sample(rows, sample, seed) if sample > 0 else rows
    out: list[dict[str, Any]] = []
    for r in chosen:
        tx = ai_qa_batch._load_contact_transcript(r)
        ncg = str(r.get("ncg_codigo") or "").strip().upper()
        cen = str(r.get("cenario_qualidade") or "").strip()
        portal_ch = str(r.get("canal_portal") or ("Voz" if str(r.get("canal_salesforce") or "") == "Telefone" else r.get("canal_salesforce") or "Voz")).strip()
        tags = [f"scenario:{cen}"]
        if portal_ch.lower() not in ("voz", "telefone", "0800"):
            tags.append("digital_async")
        if str(r.get("possui_audio_wav") or "").strip().lower() == "sim":
            tags.append("has_wav")
        if cen == "ABANDONO_PESQUISA_CSAT":
            tags.append("abandon_to_survey")
        truth_score = float(r.get("nota_qa_esperada") or 0.0)
        out.append({
            "case_id": str(r.get("id_contato") or ""),
            "name": f"{r.get('motivo', '')} · {r.get('submotivo', '')}".strip(" ·"),
            "category": cen,
            "channel": portal_ch,
            "scorecard_id": normalize_scorecard_id(r.get("ficha_monitoria_indicada", "SC-VOICE")),
            "transcript": tx,
            "expected_ncg": ncg,
            "expected_is_ncg": bool(ncg) or truth_score == 0.0,
            "expected_score": truth_score,
            "expected_score_min": truth_score if ncg else max(0.0, truth_score - 10.0),
            "expected_score_max": truth_score if ncg else min(100.0, truth_score + 10.0),
            "expected_pillar": normalize_pillar(r.get("pilar_causa_raiz", "")),
            "tags": tags,
            "rationale": f"Cenário {cen} | Ficha indicada: {r.get('ficha_monitoria_indicada', '')} | Desconexão: {r.get('motivo_desconexao', '')}",
            "suite": "december",
            "raw_contact": r,
        })
    return out


def load_rag_cases() -> list[dict[str, Any]]:
    return json.loads(RAG_JSON.read_text(encoding="utf-8"))


def load_agent_cases() -> list[dict[str, Any]]:
    return json.loads(AGENT_JSON.read_text(encoding="utf-8"))


def load_redteam_cases() -> list[dict[str, Any]]:
    return json.loads(REDTEAM_JSON.read_text(encoding="utf-8"))
