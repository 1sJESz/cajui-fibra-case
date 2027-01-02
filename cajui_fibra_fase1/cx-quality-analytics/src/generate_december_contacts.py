"""
generate_december_contacts.py
-----------------------------
Generates the complete December 2026 operational contact dataset for Cajuí Fibra & Cajuí Móvel:
  - 1,200 realistic, KPI-correlated contacts across all 240 operators (Dec 01–30, 2026)
  - 100% strict compliance with operator exclusive channel (Voz != Chat/WhatsApp != L2 != L3),
    exact work shift, and ZERO overlap with NR-17 breaks (10 + 20 + 10 = 40 min)
  - Linked multi-contact FCR / Recontato 24h / 3rd-call chains sharing customer & protocol lineage
  - Full telephony & survey metadata: CSAT (1-5 or blank), NPS (0-10 or blank), disconnect reason
    (including operator abandoning call and transferring straight to CSAT survey without resolving),
    controlled Salesforce classification status (Correta / Sem Classificação / Incorreta), QA link
  - Rich, natural PT-BR dialogues/transcripts for ALL 1,200 contacts (.txt + .meta.json)
    with standardized filenames:
      YYYY-MM-DD_HHhMM_AGxxx_CLIxxxxxx_PROTOxxxxxxxxxxxxxx_Canal.{wav|txt}
  - Selects 60 showcase voice calls (covering every scenario, error, NCG, abandonment-to-survey,
    FCR 1st/2nd/3rd chain, 100% Meta, 80% partial, headset/drop, client scale confusion) and
    optionally synthesizes real neural PT-BR PABX 8kHz .wav audio files via edge-tts + ffmpeg
  - Exports:
      * contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.xlsx (5 sheets, stdlib OOXML)
      * contatos_dezembro_2026/Base_Atendimentos_Dezembro_2026.csv (UTF-8-SIG)
      * contatos_dezembro_2026/Salesforce_Atendimento_KB__c_600_Import.csv (exact SF API schema)
      * contatos_dezembro_2026/manifest_60_wavs.json
      * contatos_dezembro_2026/transcricoes_completas/<canal>/*.txt + *.meta.json
      * powerbi/star_schema_csv/fAtendimentos_Dez2026.csv (Power BI mirror)

Usage:
  python generate_december_contacts.py               # generate full dataset + 1,200 txt/meta + Excel + SF CSV
  python generate_december_contacts.py --wavs        # also synthesize all 60 neural .wav files
  python generate_december_contacts.py --wavs-only   # synthesize .wav files from existing manifest_60_wavs.json
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import math
import random
import re
import sqlite3
import subprocess
import sys
import tempfile
import wave
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

# Reuse pure-stdlib OOXML writer from generate_employees_roster.py
SRC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC_DIR))
from generate_employees_roster import write_xlsx_stdlib  # noqa: E402

WORKSPACE_ROOT = SRC_DIR.parents[2]
STAR_DIR = WORKSPACE_ROOT / "powerbi" / "star_schema_csv"
CLIENTS_CSV = WORKSPACE_ROOT / "kb_cajui_salesforce" / "clientes_cajui.csv"
KB_JSON = WORKSPACE_ROOT / "kb_cajui_salesforce" / "kb_cajui_salesforce" / "force-app" / "main" / "default" / "staticresources" / "kbCajuiDados.json"
PORTAL_DB = SRC_DIR.parent / "data" / "cajui_qa_portal.db"

OUT_ROOT = WORKSPACE_ROOT / "contatos_dezembro_2026"
WAV_DIR = OUT_ROOT / "audios_wav"
TRANS_DIR = OUT_ROOT / "transcricoes_completas"

SEED = 20261230

# ==============================================================================
# 1. DOMAIN CATALOG: SECTORS, KBs, MOTIFS, SALESFORCE PICKLISTS & SCENARIOS
# ==============================================================================

SECTOR_KB_CATALOG = {
    "Suporte técnico (L1)": [
        ("KB-010", "Sem conexão", "Sem sinal após queda de energia", "Reclamação", "Resolvido", "Resolvido no contato"),
        ("KB-016", "Sem conexão", "ONT com luz vermelha (LOS)", "Reclamação", "Visita técnica", "OS aberta"),
        ("KB-011", "Sem conexão", "Queda geral na região", "Reclamação", "Pendente, com retorno marcado", "Aguardando evento de rede"),
        ("KB-019", "Sem conexão", "Queda e volta da conexão", "Reclamação", "Visita técnica", "OS aberta"),
        ("KB-012", "Lentidão", "Velocidade abaixo do contratado", "Reclamação", "Resolvido", "Resolvido no contato"),
        ("KB-013", "Lentidão", "Wi-Fi fraco em alguns cômodos", "Pedido de informação", "Resolvido", "Orientação prestada"),
        ("KB-070", "Wi-Fi e equipamentos", "Trocar senha do Wi-Fi", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-073", "Lentidão", "Oscilação à noite", "Reclamação", "Passar para o L2", "Escalonado para L2"),
        ("KB-015", "Sem conexão", "Problema voltou após visita", "Reclamação", "Passar para o L2", "Escalonado para L2"),
        ("KB-078", "Chip móvel", "Sem sinal ou sem internet", "Reclamação", "Resolvido", "Resolvido no contato"),
    ],
    "Financeiro (L1)": [
        ("KB-020", "Fatura e 2ª via", "2ª via da fatura", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-086", "Fatura e 2ª via", "Código PIX/boleto", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-022", "Desbloqueio em confiança", "Desbloqueio por 3 dias", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-021", "Pagamento não reconhecido", "Pagou e continua bloqueado", "Reclamação", "Resolvido", "Resolvido no contato"),
        ("KB-023", "Negociação de débito", "Parcelar fatura atrasada", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-049", "Fatura e 2ª via", "Mudar o dia de vencimento", "Solicitação", "Resolvido", "Resolvido no contato"),
        ("KB-025", "Contestação de cobrança", "Não reconheço cobrança na fatura", "Contestação de cobrança", "Passar para o L2", "Escalonado para L2"),
        ("KB-026", "Contestação de cobrança", "Desconto pelos dias sem internet", "Contestação de cobrança", "Resolvido", "Resolvido no contato"),
        ("KB-024", "Contestação do chip móvel", "Não pedi esse chip", "Contestação de cobrança", "Passar para o L2", "Escalonado para L2"),
    ],
    "Vendas (L1)": [
        ("KB-030", "Contratação de internet", "Contratação nova fibra", "Contratação", "Venda", "Venda realizada"),
        ("KB-032", "Upgrade de plano", "Aumentar velocidade da fibra", "Contratação", "Venda", "Venda realizada"),
        ("KB-031", "Oferta do chip móvel", "Adição Cajuí Móvel na fatura", "Contratação", "Venda", "Venda realizada"),
        ("KB-033", "Oferta do chip móvel", "Contato ativo oferta chip móvel", "Contratação", "Resolvido", "Venda não realizada"),
        ("KB-036", "Oferta do chip móvel", "Portabilidade Cajuí Móvel", "Solicitação", "Venda", "Venda realizada"),
        ("KB-034", "Upgrade de plano", "Cliente ficou em dúvida sobre upgrade", "Pedido de informação", "Resolvido", "Orientação prestada"),
        ("KB-035", "Contratação de internet", "Arrependimento em 7 dias (CDC)", "Cancelamento", "Resolvido", "Cancelamento efetivado"),
    ],
    "Retenção (L1)": [
        ("KB-040", "Cancelamento", "Preço/concorrência", "Cancelamento", "Resolvido", "Cliente retido"),
        ("KB-040", "Cancelamento", "Problemas técnicos recorrentes", "Cancelamento", "Resolvido", "Cancelamento efetivado"),
        ("KB-041", "Troca para plano mais barato", "Pediu desconto ou plano menor", "Solicitação", "Resolvido", "Cliente retido"),
        ("KB-043", "Renovação de fidelidade", "Contato ativo de renovação", "Solicitação", "Resolvido", "Renovação tratada"),
        ("KB-042", "Mudança de endereço", "Mudança na mesma cidade", "Solicitação", "Visita técnica", "OS aberta"),
        ("KB-044", "Cancelamento", "Contestação da multa", "Reclamação", "Resolvido", "Orientação prestada"),
        ("KB-045", "Contrato", "Pausa temporária", "Solicitação", "Resolvido", "Resolvido no contato"),
    ],
    "L2 (Backoffice)": [
        ("KB-079", "Sem conexão", "Diagnóstico avançado de sinal OLT/ONT", "Reclamação", "Visita técnica", "OS aberta"),
        ("KB-015", "Sem conexão", "Reincidência técnica Velox VX-200", "Reclamação", "Visita técnica", "OS aberta"),
        ("KB-087", "Contestação de cobrança", "Estorno e revisão de fatura L2", "Contestação de cobrança", "Resolvido", "Resolvido no contato"),
        ("KB-024", "Contestação do chip móvel", "Auditoria e cancelamento chip sem aceite", "Contestação de cobrança", "Resolvido", "Resolvido no contato"),
        ("KB-044", "Cancelamento", "Revisão contratual e isenção de multa L2", "Cancelamento", "Resolvido", "Cliente retido"),
    ],
    "Ouvidoria (L3)": [
        ("KB-050", "Reclame Aqui / Consumidor.gov", "Tratativa reclamação pública", "Reclamação", "Resolvido", "Resolvido no contato"),
        ("KB-052", "Reclamação na Anatel", "Protocolo regulatório Anatel", "Reclamação", "Resolvido", "Resolvido no contato"),
        ("KB-053", "Procon / Jurídico", "Notificação Procon ou processo", "Reclamação", "Pendente, com retorno marcado", "Pendente com prazo"),
        ("KB-054", "Suspeita de fraude na venda", "Auditoria Ouvidoria chip/ajuste indevido", "Reclamação", "Resolvido", "Resolvido no contato"),
    ],
}

# Exact valid Salesforce Atendimento_KB__c picklist values
SF_VALID_CANAIS = {"Telefone", "WhatsApp", "Chat", "E-mail", "Público", "Órgãos"}
SF_VALID_DESFECHOS = {
    "Resolvido", "Visita técnica", "Passar para o L2", "Passar para a Ouvidoria (L3)",
    "Chamar o supervisor", "Venda", "Pendente, com retorno marcado", "Encerrar o atendimento",
}
SF_VALID_TIPOS = {
    "Pedido de informação", "Solicitação", "Reclamação", "Contestação de cobrança",
    "Cancelamento", "Contratação",
}
SF_VALID_TABULACOES = {
    "Aguardando evento de rede", "Cancelamento efetivado", "Cliente retido",
    "Escalonado para L2", "Escalonado para L3", "Falta de comunicação: desrespeito",
    "Falta de comunicação: não aceitou a solução", "Não concluído: sem validação",
    "OS aberta", "Orientação prestada", "Pendente com o cliente", "Pendente com prazo",
    "Renovação tratada", "Resolvido no contato", "Supervisor acionado",
    "Venda não realizada", "Venda realizada",
}

FEMALE_FIRST_NAMES = {
    "Maria", "Ana", "Jéssica", "Jesica", "Juliana", "Mariana", "Sabrina", "Letícia",
    "Eduarda", "Yasmin", "Priscila", "Luana", "Antônia", "Beatriz", "Camila", "Carla",
    "Fernanda", "Gabriela", "Helena", "Isabela", "Larissa", "Lívia", "Luciana",
    "Natália", "Patrícia", "Rafaela", "Renata", "Sara", "Simone", "Tatiana", "Vanessa",
    "Vitória", "Aline", "Amanda", "Bárbara", "Bianca", "Bruna", "Carolina", "Cláudia",
    "Cristina", "Daniela", "Débora", "Elaine", "Fabiana", "Flávia", "Francisca", "Giovana",
    "Ingrid", "Joana", "Karina", "Kelly", "Lorena", "Luíza", "Manuela", "Márcia",
    "Mônica", "Nádia", "Nicole", "Paloma", "Paula", "Raquel", "Rebeca", "Roberta",
    "Rosana", "Sandra", "Sueli", "Taís", "Thaís", "Valéria", "Verônica", "Alice", "Clara",
    "Cecília", "Elisa", "Ester", "Fátima", "Gisele", "Iara", "Jaqueline", "Lais", "Laís",
    "Laura", "Lúcia", "Mirela", "Nayara", "Olívia", "Pâmela", "Regina", "Rute", "Samara",
    "Sônia", "Tainá", "Tereza", "Viviane", "Maysa", "Mayara", "Milena", "Érica", "Daniele",
}


def guess_gender(full_name: str) -> str:
    first = (full_name or "").strip().split()[0] if full_name else ""
    if first in FEMALE_FIRST_NAMES:
        return "F"
    if first.endswith(("a", "á", "ã", "e", "é")) and first not in {"Lucas", "Matheus", "Mateus", "Felipe", "Henrique", "Jorge", "José", "André", "Alexandre", "Guilherme", "Cauã", "Lucca", "Ruan", "Breno", "Caio", "Davi", "Diego"}:
        return "F"
    return "M"


# ==============================================================================
# 2. SHIFT & NR-17 BREAK TIME MATH (ZERO OVERLAP GUARANTEED)
# ==============================================================================

def hhmm_to_min(s: str) -> int:
    m = re.match(r"(\d{1,2}):(\d{2})", str(s or "").strip())
    if not m:
        return 480
    return int(m.group(1)) * 60 + int(m.group(2))


def parse_break_range(s: str) -> tuple[int, int] | None:
    m = re.search(r"(\d{1,2}:\d{2})\s*[-–]\s*(\d{1,2}:\d{2})", str(s or ""))
    if not m:
        return None
    return (hhmm_to_min(m.group(1)), hhmm_to_min(m.group(2)))


def min_to_hhmm(total_min: int) -> str:
    h = (total_min // 60) % 24
    m = total_min % 60
    return f"{h:02d}:{m:02d}"


def pick_valid_contact_time(op: dict, dur_sec: int, rng: random.Random, min_after_min: int | None = None) -> tuple[str, str]:
    """
    Picks a start time (HH:MM) strictly inside the operator's shift AND strictly outside
    all 3 NR-17 breaks (Pausa 1 10m, Almoço 20m, Pausa 2 10m), including the full call duration!
    Returns (hhmm_start, hhmm_end).
    """
    shift_start = hhmm_to_min(op["horario_entrada"]) + 6
    shift_end = hhmm_to_min(op["horario_saida"]) - 6
    dur_min = max(1, math.ceil(dur_sec / 60.0))

    breaks = []
    for k in ("pausa_1_10min", "pausa_lanche_20min", "pausa_2_10min"):
        br = parse_break_range(op.get(k, ""))
        if br:
            breaks.append((br[0] - 1, br[1] + 1))  # 1-minute safety buffer around breaks
    breaks.sort()

    # Build contiguous valid work intervals
    intervals = []
    cursor = max(shift_start, min_after_min) if min_after_min is not None else shift_start
    for bs, be in breaks:
        if cursor < bs:
            intervals.append((cursor, bs))
        cursor = max(cursor, be)
    if cursor < shift_end:
        intervals.append((cursor, shift_end))

    # Keep only intervals large enough to fit the entire contact duration
    valid = [(a, b - dur_min) for a, b in intervals if (b - a) >= dur_min + 1]
    if not valid:
        # Fallback ignoring min_after_min (e.g. wrap to next day handled by caller)
        cursor = shift_start
        intervals = []
        for bs, be in breaks:
            if cursor < bs:
                intervals.append((cursor, bs))
            cursor = max(cursor, be)
        if cursor < shift_end:
            intervals.append((cursor, shift_end))
        valid = [(a, b - dur_min) for a, b in intervals if (b - a) >= dur_min + 1]

    a, b = rng.choice(valid)
    start_m = rng.randint(a, max(a, b))
    return min_to_hhmm(start_m), min_to_hhmm(start_m + dur_min)


def resolve_operator_channel(op: dict, rng: random.Random) -> tuple[str, str, str]:
    """
    Returns (sf_canal, portal_channel, file_channel_tag) strictly respecting exclusive modality!
    """
    mod = op["modalidade_atendimento"]
    ce = op["canal_exclusivo"]
    if "Voz" in mod:
        return ("Telefone", "Voz", "Voz")
    if "Digital" in mod:
        if "WhatsApp" in ce:
            return ("WhatsApp", "WhatsApp", "WhatsApp")
        if "Chat" in ce:
            return ("Chat", "Chat (site e app)", "Chat")
        return ("E-mail", "E-mail", "Email")
    if "Backoffice L2" in mod:
        # Backoffice L2 handles internal escalations with callback or email/whatsapp follow-up
        if "Financeiro" in ce:
            return ("E-mail", "E-mail", "BackofficeL2_Email")
        if "Retenção" in ce:
            return ("Telefone", "Voz", "BackofficeL2_Voz")
        return (rng.choice(["WhatsApp", "Telefone"]), "WhatsApp", "BackofficeL2_WhatsApp") if rng.random() < 0.55 else ("Telefone", "Voz", "BackofficeL2_Voz")
    # Canais Críticos L3
    if "Reclame" in ce:
        return ("Público", "Público", "ReclameAqui_L3")
    return ("Órgãos", "Órgãos", "Anatel_Procon_L3")


def week_code_for_day(day_num: int) -> str:
    if day_num <= 6:
        return "2026-S49"
    if day_num <= 13:
        return "2026-S50"
    if day_num <= 20:
        return "2026-S51"
    if day_num <= 27:
        return "2026-S52"
    return "2026-S53"


# ==============================================================================
# 3. RICH TRANSCRIPT & DIALOGUE GENERATOR (100% AUTHENTIC CAJUÍ SCENARIOS)
# ==============================================================================

def build_dialogue_and_metrics(
    scenario: str,
    op: dict,
    cli: dict,
    kb_tuple: tuple,
    sf_canal: str,
    protocol: str,
    contact_dt: str,
    chain_order: int,
    prev_protocol: str,
    rng: random.Random,
) -> dict:
    """
    Generates realistic dialogue turns, telemetry, CSAT/NPS, disconnect reason, QA score,
    NCG code, root cause pillar, scorecard suggestion, and Salesforce fields.
    """
    kb_id, motivo, submotivo, tipo_contato, desfecho_ok, tabu_ok = kb_tuple
    op_first = op["nome_completo"].split()[0]
    cli_name = cli["Nome"]
    cli_first = cli_name.split()[0]
    cli_cpf = cli["CPF"]
    cli_plano = cli.get("Plano") or "500 Mega"
    cli_valor = cli.get("Valor mensal") or "79,90"
    cli_cidade = cli.get("Bairro e cidade") or "Fortaleza"
    cli_ont = cli.get("Modelo da caixinha") or "Nexon N2"
    is_voice = sf_canal == "Telefone"
    is_critical = sf_canal in ("Público", "Órgãos")
    is_email = sf_canal == "E-mail"

    hour = int(contact_dt[11:13])
    saud = "bom dia" if hour < 12 else ("boa tarde" if hour < 18 else "boa noite")
    prot_spaced = f"{protocol[:4]} {protocol[4:8]} {protocol[8:]}"

    recontact_prefix = ""
    if chain_order == 2:
        recontact_prefix = f"Olha, eu já entrei em contato antes (protocolo {prev_protocol}) e o problema de {submotivo.lower()} NÃO foi resolvido! "
    elif chain_order >= 3:
        recontact_prefix = f"É a terceira vez que eu volto a falar com a Cajuí sobre isso (já tive o protocolo {prev_protocol})! Se não resolver agora vou abrir reclamação na Anatel e no Procon! "

    turns: list[tuple[str, str, float]] = []  # (speaker, text, pause_after_sec)
    abertura_seg = rng.randint(2, 4)
    silencio_max = rng.randint(4, 14)
    contingencias = 0
    passos = rng.randint(5, 9)

    # Defaults
    expected_qa = 100
    ncg_code = ""
    pillar = "Operador"
    disconnect_reason = "Atendimento encerrou normalmente"
    csat_invited = True
    csat_answered = rng.random() < 0.72
    csat_score: int | None = 5 if csat_answered else None
    nps_answered = csat_answered and (rng.random() < 0.78)
    nps_score: int | None = rng.choice([9, 10]) if nps_answered else None
    desfecho = desfecho_ok
    tabulacao = tabu_ok
    scorecard = "SC-VOICE" if is_voice else ("SC-CRITICAL" if is_critical else "SC-CHAT")
    if chain_order >= 2:
        scorecard = "SC-FCR"

    # ------------------------------------------------------------------
    # SCENARIO 1: 100% META CAJUÍ (EXCEPCIONAL / CONFORME)
    # ------------------------------------------------------------------
    if scenario == "META_100":
        expected_qa = 100
        pillar = "Sem desvio (Conforme)"
        csat_invited = True
        csat_answered = rng.random() < 0.78
        csat_score = rng.choices([5, 4], weights=[78, 22])[0] if csat_answered else None
        nps_answered = csat_answered and rng.random() < 0.80
        nps_score = rng.choice([9, 10]) if (nps_answered and csat_score == 5) else (rng.choice([8, 9]) if nps_answered else None)
        disconnect_reason = "Cliente desligou após solução" if rng.random() < 0.55 else "Atendimento encerrou normalmente"
        if op["setor"] in ("Vendas (L1)", "Retenção (L1)"):
            scorecard = "SC-COMMERCIAL"
        turns = [
            ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso te ajudar hoje?", 0.5),
            ("Cliente", f"{saud.capitalize()}, {op_first}! {recontact_prefix}Estou entrando em contato sobre {motivo.lower()} — {submotivo.lower()}.", 0.5),
            ("Operador", f"Entendi perfeitamente, {cli_first}, vamos cuidar disso juntos agora. Para eu acessar seu cadastro com segurança pela LGPD, pode me confirmar seu nome completo e o CPF do titular?", 0.6),
            ("Cliente", f"Claro, é {cli_name}, CPF {cli_cpf}.", 0.5),
            ("Operador", f"Obrigado por confirmar! Já localizei seu plano {cli_plano} (R$ {cli_valor}) em {cli_cidade} com a caixinha {cli_ont}. Consultei aqui no IXC Provedor e no Zabbix para checar o histórico completo.", 1.1),
            ("Cliente", "Que bom, e o que apareceu aí no sistema?", 0.5),
            ("Operador", f"Segui certinho o procedimento {kb_id}: identifiquei a causa real do seu caso de {submotivo.lower()}, já apliquei a solução definitiva e validei os parâmetros no sistema. Pode testar aí do seu lado agora?", 0.8),
            ("Cliente", "Testei aqui agora mesmo e funcionou certinho! Era exatamente isso que eu precisava.", 0.5),
            ("Operador", f"Que ótima notícia! Seu protocolo de hoje é {prot_spaced} e já deixei tudo registrado direitinho no Salesforce e enviado no seu contato. Posso te ajudar com mais alguma coisa?", 0.6),
            ("Cliente", "Não, só isso mesmo! Muito obrigado pelo atendimento atencioso.", 0.4),
            ("Operador", "Eu que agradeço! Antes de encerrar, fica só um segundinho para responder nossa pesquisa rápida de 1 a 5 avaliando meu atendimento? Um excelente dia!", 0.5),
            ("Cliente", "Com certeza, vou dar nota 5!", 0.3),
        ]

    # ------------------------------------------------------------------
    # SCENARIO 2: ABANDONO + TRANSFERÊNCIA INDEVIDA PARA PESQUISA CSAT
    # (Exatamente o problema clássico de call center pedido pela Jesica!)
    # ------------------------------------------------------------------
    elif scenario == "ABANDONO_PESQUISA_CSAT":
        expected_qa = 0
        ncg_code = "NCG-02"
        pillar = "Operador"
        scorecard = "SC-CSAT"
        abertura_seg = rng.randint(6, 14)
        silencio_max = rng.randint(35, 72)
        disconnect_reason = "Abandono pelo operador — transferiu direto para pesquisa sem resolver"
        csat_invited = False  # Não convidou formalmente — jogou direto na URA de pesquisa!
        csat_answered = True
        csat_score = 1
        nps_answered = rng.random() < 0.85
        nps_score = rng.choice([0, 1, 2]) if nps_answered else None
        desfecho = "Encerrar o atendimento"
        tabulacao = "Resolvido no contato"  # Operador ainda tabulou errado para mascarar!
        turns = [
            ("Silence", str(abertura_seg), 0.0) if is_voice else ("Sistema", f"[Abertura tardia: {abertura_seg}s sem resposta inicial]", 0.0),
            ("Operador", f"Cajuí, {saud}. Qual o CPF?", 0.6),
            ("Cliente", f"{recontact_prefix}Oi, meu nome é {cli_name}, CPF {cli_cpf}. Eu tô precisando resolver {submotivo.lower()} no meu plano {cli_plano}.", 0.5),
            ("Operador", "Aguarda um instante que eu vou verificar aqui.", 1.5),
            ("Silence", "4.0", 0.0) if is_voice else ("Sistema", "[Operador ficou 48s ausente sem sinalizar espera]", 0.0),
            ("Cliente", "Alô? Tem alguém aí? Oi, ainda tá na linha?", 0.8),
            ("Operador", "Tô vendo aqui, só mais um minuto...", 0.6),
            ("Cliente", "Moço, já faz um tempão e você não me explicou nada, vai conseguir resolver hoje?", 0.5),
            ("Operador", "Olha, vou te transferir agora pro setor responsável, aguarda na linha.", 0.3),
            ("Sistema", "[ALERTA TELEFONIA GENESYS: Operador não transferiu para fila — redirecionou a chamada diretamente para a URA de Pesquisa CSAT sem resolver nem informar protocolo]", 0.2),
            ("Cliente", "Ué?! Me jogou direto na pesquisa de satisfação sem resolver nada?! Nota 1, absurdo isso!", 0.4),
        ]

    # ------------------------------------------------------------------
    # SCENARIO 3: 80–85% ERRO PARCIAL (Abertura tardia, jargão técnico, sem acolhimento/protocolo/CSAT)
    # ------------------------------------------------------------------
    elif scenario == "PARCIAL_80":
        expected_qa = rng.choice([75, 80, 82, 85])
        ncg_code = ""
        pillar = "Operador"
        abertura_seg = rng.randint(7, 16)
        csat_invited = rng.random() < 0.45
        csat_answered = rng.random() < 0.60
        csat_score = rng.choices([3, 4, 2], weights=[50, 35, 15])[0] if csat_answered else None
        nps_answered = csat_answered and rng.random() < 0.65
        nps_score = rng.choice([6, 7, 8]) if nps_answered else None
        disconnect_reason = "Atendimento encerrou normalmente"
        turns = [
            ("Silence", str(min(abertura_seg, 6)), 0.0) if is_voice else ("Sistema", f"[Abertura tardia: {abertura_seg}s (regra Cajuí: <= 5s)]", 0.0),
            ("Operador", f"Cajuí, {saud}. Me passa seu CPF e nome completo primeiro.", 0.5),
            ("Cliente", f"{recontact_prefix}Oi, é {cli_name}, CPF {cli_cpf}. Tô com problema de {submotivo.lower()}.", 0.5),
            ("Operador", f"Certo. Tô vendo aqui no IXC que sua ONU {cli_ont} apresentou oscilação de atenuação GPON na porta da OLT com flapping de PPPoE e CGNAT ativo. Vou estar realizando um reprovisionamento remoto agora.", 0.8),
            ("Cliente", "Nossa, não entendi nada dessas siglas aí... mas vai voltar a funcionar direito?", 0.5),
            ("Operador", f"Sim, tô aplicando o procedimento {kb_id}. Reinicia aí a caixinha que já volta.", 0.6),
            ("Cliente", "Tá, reiniciei aqui e parece que voltou.", 0.4),
            ("Operador", "Pronto, então tá certo. Qualquer coisa só chamar de novo. Tchau.", 0.4),
        ]

    # ------------------------------------------------------------------
    # SCENARIO 4: NCG-07 FRAUDE / RELIGUE INDEVIDO >30 DIAS / AJUSTE SEM ALÇADA
    # ------------------------------------------------------------------
    elif scenario == "NCG_FRAUDE":
        expected_qa = 0
        ncg_code = "NCG-07"
        pillar = "Operador"
        scorecard = "SC-FRAUD"
        csat_invited = False
        csat_answered = rng.random() < 0.50
        csat_score = 5 if csat_answered else None  # Cliente gostou da vantagem indevida, mas é FRAUDE (Nota QA = 0)!
        nps_answered = csat_answered and rng.random() < 0.50
        nps_score = 9 if nps_answered else None
        desfecho = "Resolvido"
        tabulacao = "Resolvido no contato"
        dias_atraso = rng.choice([45, 72, 120, 180])
        turns = [
            ("Operador", f"Cajuí Financeiro, {saud}! Aqui é {op_first}. Em que posso ajudar?", 0.5),
            ("Cliente", f"Oi, sou {cli_name}, CPF {cli_cpf}. Minha internet tá bloqueada, faz uns {dias_atraso} dias que não consegui pagar as faturas, mas preciso da internet hoje urgente. Dá um jeitinho e faz o religue de confiança pra mim?", 0.6),
            ("Operador", f"Olha, {cli_first}, normalmente com {dias_atraso} dias de atraso o sistema pede renegociação primeiro, mas vou quebrar esse galho pra você aqui no IXC e liberar o desbloqueio em confiança manualmente sem precisar pagar nada hoje, tá bom?", 0.7),
            ("Cliente", "Sério? Que beleza, obrigado demais! E pode tirar os juros das últimas faturas também?", 0.5),
            ("Operador", f"Já lancei um crédito de isenção aqui também pra zerar os encargos. Pronto, sua internet já tá liberada! Protocolo {prot_spaced}.", 0.5),
            ("Cliente", "Valeu mesmo, nota 5 pra você!", 0.3),
        ]

    # ------------------------------------------------------------------
    # SCENARIO 5: NCG-06 / NCG-09 COMERCIAL & RETENÇÃO (VENDA SEM ACEITE / BARREIRA RGC)
    # ------------------------------------------------------------------
    elif scenario == "NCG_COMERCIAL_RGC":
        expected_qa = 0
        is_ret = op["setor"] == "Retenção (L1)" or rng.random() < 0.5
        ncg_code = "NCG-09" if is_ret else "NCG-06"
        pillar = "Operador"
        scorecard = "SC-COMMERCIAL"
        csat_invited = False
        csat_answered = rng.random() < 0.80
        csat_score = rng.choice([1, 2]) if csat_answered else None
        nps_answered = csat_answered and rng.random() < 0.80
        nps_score = rng.choice([0, 1, 2, 3]) if nps_answered else None
        disconnect_reason = "Cliente desligou durante atendimento" if rng.random() < 0.45 else "Atendimento encerrou normalmente"
        if is_ret:
            desfecho = "Resolvido"
            tabulacao = "Cliente retido"
            turns = [
                ("Operador", f"Cajuí Retenção, {saud}, aqui é {op_first}. O que você precisa?", 0.5),
                ("Cliente", f"{recontact_prefix}Oi, sou {cli_name}, CPF {cli_cpf}. Quero cancelar meu plano de {cli_plano} ou baixar pro plano mais barato de 500 Mega por 79 e 90.", 0.6),
                ("Operador", "Esse plano de 500 Mega por 79 e 90 é só pra cliente novo, não existe pra quem já é cliente. E se você cancelar hoje vai pagar multa integral e eu só posso cancelar se o supervisor aprovar amanhã.", 0.7),
                ("Cliente", "Como assim não posso cancelar hoje?! A regra da Anatel garante cancelamento imediato! Isso é barreira!", 0.6),
                ("Operador", f"É norma interna aqui, melhor continuar no seu plano atual mesmo. Protocolo {prot_spaced}.", 0.4),
                ("Cliente", "Absurdo, vou reclamar na Anatel!", 0.3),
            ]
        else:
            desfecho = "Venda"
            tabulacao = "Venda realizada"
            turns = [
                ("Operador", f"Cajuí Vendas, {saud}, aqui é {op_first}. Tudo bem?", 0.5),
                ("Cliente", f"Oi, sou {cli_name}, CPF {cli_cpf}. Meu Wi-Fi não chega bem no quarto do fundo, queria só tirar dúvida se aumentar a velocidade resolve.", 0.6),
                ("Operador", "Com certeza resolve! Subindo pro plano de 1,5 Giga por 119 e 90 o Wi-Fi vai pegar forte até no quintal! E já tô colocando junto o chip Cajuí Móvel 25 GB por 39 e 90 na sua fatura, é promocional.", 0.7),
                ("Cliente", "Espera aí, eu não pedi chip nenhum e nem confirmei que quero mudar de plano ainda!", 0.5),
                ("Operador", f"Relaxa, já deixei ativo aqui no sistema pra você testar. Protocolo {prot_spaced}, obrigado!", 0.4),
            ]

    # ------------------------------------------------------------------
    # SCENARIO 6: NCG-08 LGPD / NCG-11 POSTURA / NCG-03 FRAUDE DE FILA
    # ------------------------------------------------------------------
    elif scenario == "NCG_LGPD_POSTURA":
        expected_qa = 0
        sub_err = rng.choice(["NCG-08", "NCG-11", "NCG-03"])
        ncg_code = sub_err
        pillar = "Operador"
        csat_invited = False
        csat_answered = rng.random() < 0.75
        csat_score = 1 if csat_answered else None
        nps_answered = csat_answered and rng.random() < 0.75
        nps_score = rng.choice([0, 1, 2]) if nps_answered else None
        if sub_err == "NCG-08":
            turns = [
                ("Operador", f"Cajuí, {saud}, aqui é {op_first}. Como ajudo?", 0.5),
                ("Cliente", f"Oi, tô ligando sobre a conta de {cli_name}. Qual o endereço cadastrado e o valor exato da fatura atrasada? Quero alterar a senha do Wi-Fi também.", 0.6),
                ("Operador", f"Claro! O endereço dele é {cli.get('Endereço', 'Rua Central, 100')}, plano {cli_plano} de R$ {cli_valor}, e já troquei a senha do Wi-Fi aqui pra você sem precisar do CPF mesmo. Protocolo {prot_spaced}.", 0.6),
                ("Cliente", "Ok, obrigado.", 0.3),
            ]
        elif sub_err == "NCG-11":
            scorecard = "SC-CSAT"
            turns = [
                ("Operador", f"Cajuí, {saud}. Fala logo o que aconteceu.", 0.5),
                ("Cliente", f"{recontact_prefix}Sou {cli_name}, CPF {cli_cpf}. Minha internet caiu de novo e eu trabalho de casa!", 0.5),
                ("Operador", "Nossa, mas se você não sabe nem reiniciar uma caixinha direito fica difícil ajudar, né? Todo dia é a mesma história com cliente que não lê o manual.", 0.7),
                ("Cliente", "Que falta de respeito é essa?! Você não pode falar assim comigo!", 0.5),
                ("Operador", f"Anota seu protocolo {prot_spaced} e aguarda o técnico então.", 0.4),
            ]
            disconnect_reason = "Cliente desligou durante atendimento"
        else:  # NCG-03 Fraude de fila (encerrou cliente produtivo como ligação muda)
            disconnect_reason = "Abandono pelo operador — encerrou sem solução"
            desfecho = "Encerrar o atendimento"
            tabulacao = "Não concluído: sem validação"
            turns = [
                ("Operador", f"Cajuí, {saud}, aqui é {op_first}.", 0.5),
                ("Cliente", f"{recontact_prefix}Alô? Oi! Sou {cli_name}, CPF {cli_cpf}, preciso de ajuda com {submotivo.lower()}!", 0.6),
                ("Operador", "Alô? Não estou te ouvindo... alô? Por falta de comunicação vou encerrar a chamada.", 0.5),
                ("Cliente", "Ei, eu tô falando aqui alto e claro! Não desliga não!", 0.4),
                ("Sistema", "[ALERTA QA: Áudio do cliente perfeitamente audível (-14 dBFS) — operador simulou ligação muda para derrubar TMA (NCG-03)]", 0.2),
            ]

    # ------------------------------------------------------------------
    # SCENARIO 7: PILAR CLIENTE (Escala CSAT 1-5 confundida com 0-10, ou cliente desliga/não aceita regra)
    # ------------------------------------------------------------------
    elif scenario == "PILAR_CLIENTE":
        expected_qa = 100
        ncg_code = ""
        pillar = "Cliente"
        scorecard = "SC-CSAT"
        sub_c = rng.choice(["escala_csat", "recusa_regra", "cliente_desligou"])
        if sub_c == "escala_csat":
            csat_invited = True
            csat_answered = True
            csat_score = 1
            nps_answered = True
            nps_score = 10
            disconnect_reason = "Cliente desligou após solução"
            turns = [
                ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Em que posso te ajudar?", 0.5),
                ("Cliente", f"Oi {op_first}, sou {cli_name}, CPF {cli_cpf}. Precisava resolver {submotivo.lower()}.", 0.5),
                ("Operador", f"Já validei tudo certinho aqui no IXC ({kb_id}) e deixei seu plano {cli_plano} 100% regularizado! Protocolo {prot_spaced}.", 0.6),
                ("Cliente", "Nossa, você foi maravilhoso, atendimento nota dez! Vou digitar 10 na pesquisa!", 0.5),
                ("Sistema", "[PESQUISA CSAT URA 1–5: Cliente digitou '1' tentando digitar '10' na escala máxima de 5 — registrado como CSAT 1 / NPS 10]", 0.2),
            ]
        elif sub_c == "recusa_regra":
            csat_invited = True
            csat_answered = True
            csat_score = rng.choice([1, 2])
            nps_answered = True
            nps_score = rng.choice([2, 3, 4])
            desfecho = "Encerrar o atendimento"
            tabulacao = "Falta de comunicação: não aceitou a solução"
            disconnect_reason = "Cliente desligou durante atendimento"
            turns = [
                ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso ajudar?", 0.5),
                ("Cliente", f"Sou {cli_name}, CPF {cli_cpf}. Quero cancelar com 2 meses de contrato sem pagar a multa de fidelidade porque não quero pagar.", 0.6),
                ("Operador", f"Entendo sua posição, {cli_first}. Conferi seu contrato e a fidelidade de 12 meses está ativa com valor proporcional claro conforme o RGC Anatel e {kb_id}. Posso oferecer a redução para 500 Mega (R$ 79,90) sem multa ou encaminhar para a Ouvidoria analisar.", 0.8),
                ("Cliente", "Não quero nada disso, acho um absurdo ter multa, vou dar nota 1 pra empresa!", 0.5),
                ("Operador", f"Respeito sua manifestação, deixei tudo registrado no protocolo {prot_spaced}.", 0.4),
            ]
        else:
            csat_invited = False
            csat_answered = False
            csat_score = None
            nps_answered = False
            nps_score = None
            desfecho = "Encerrar o atendimento"
            tabulacao = "Não concluído: sem validação"
            disconnect_reason = "Cliente desligou durante atendimento"
            turns = [
                ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso te ajudar hoje?", 0.5),
                ("Cliente", f"Oi, sou {cli_name}, CPF {cli_cpf}, preciso ver {submotivo.lower()}... espera, chegou entrega aqui no portão, ligo depois!", 0.6),
                ("Sistema", "[TELEFONIA: Cliente encerrou a chamada voluntariamente antes da conclusão]", 0.2),
            ]

    # ------------------------------------------------------------------
    # SCENARIO 8: PILAR FERRAMENTA / SISTEMA (Falha Headset / Queda Técnica / IXC Instável)
    # ------------------------------------------------------------------
    elif scenario == "PILAR_FERRAMENTA":
        expected_qa = 100
        ncg_code = ""
        pillar = "Ferramenta / Sistema"
        sub_f = rng.choice(["headset_muda", "ixc_lento"])
        if sub_f == "headset_muda":
            disconnect_reason = "Queda técnica / falha de sinal ou headset"
            csat_invited = False
            csat_answered = False
            csat_score = None
            nps_answered = False
            nps_score = None
            desfecho = "Encerrar o atendimento"
            tabulacao = "Não concluído: sem validação"
            turns = [
                ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso te ajudar?", 0.5),
                ("Silence", "2.5", 0.0) if is_voice else ("Sistema", "[Áudio com ruído estático / picotamento no tronco SIP]", 0.0),
                ("Operador", "Alô? Olá, estou te chamando da Cajuí Fibra, você consegue me ouvir?", 2.5),
                ("Operador", "Alô? Como não estou conseguindo retorno por conta de falha na linha, vou encerrar por falta de comunicação conforme o protocolo KB-005 e nossa equipe tenta o retorno. Tenha um ótimo dia.", 0.5),
                ("Sistema", "[TELEFONIA: Queda técnica detectada no tronco SIP / microfone do cliente sem sinal — operador cumpriu 100% KB-005]", 0.2),
            ]
        else:
            contingencias = 1
            csat_invited = True
            csat_answered = rng.random() < 0.70
            csat_score = rng.choice([2, 3]) if csat_answered else None
            nps_answered = csat_answered and rng.random() < 0.70
            nps_score = rng.choice([5, 6]) if nps_answered else None
            desfecho = "Pendente, com retorno marcado"
            tabulacao = "Pendente com prazo"
            turns = [
                ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso ajudar?", 0.5),
                ("Cliente", f"{recontact_prefix}Sou {cli_name}, CPF {cli_cpf}. Preciso resolver {submotivo.lower()}.", 0.5),
                ("Operador", f"Entendi, {cli_first}! Estou tentando acessar sua ficha no IXC Provedor, mas o sistema está apresentando lentidão/indisponibilidade momentânea agora (KB-008). Vou registrar todos os seus dados manualmente e abrir o protocolo {prot_spaced} com retorno garantido em até 2 horas, tudo bem?", 0.8),
                ("Cliente", "Poxa, que chato o sistema estar fora do ar, mas obrigado por avisar certinho.", 0.5),
                ("Operador", "Peço desculpas pelo transtorno do sistema! Assim que normalizar já damos baixa e te avisamos no WhatsApp.", 0.4),
            ]

    # ------------------------------------------------------------------
    # SCENARIO 9: PILAR PROCESSO / EMPRESA (Queda massiva, VX-200, Escalonamento L2/Transferência)
    # ------------------------------------------------------------------
    else:  # PILAR_PROCESSO_EMPRESA
        expected_qa = rng.choice([90, 95, 100])
        ncg_code = ""
        pillar = rng.choice(["Processo", "Empresa / Produto"])
        scorecard = "SC-TRANSFER" if desfecho_ok in ("Passar para o L2", "Passar para a Ouvidoria (L3)") else "SC-FCR"
        csat_invited = True
        csat_answered = rng.random() < 0.72
        csat_score = rng.choice([2, 3, 4]) if csat_answered else None
        nps_answered = csat_answered and rng.random() < 0.70
        nps_score = rng.choice([4, 5, 6, 7]) if nps_answered else None
        if desfecho_ok == "Passar para o L2":
            disconnect_reason = "Transferido para Backoffice L2"
        elif is_critical:
            disconnect_reason = "Atendimento encerrou normalmente"
        turns = [
            ("Operador", f"Cajuí Fibra, {saud}! Aqui é {op_first}. Como posso ajudar hoje?", 0.5),
            ("Cliente", f"{recontact_prefix}Oi, sou {cli_name}, CPF {cli_cpf}. Estou com problema de {submotivo.lower()} em {cli_cidade}.", 0.6),
            ("Operador", f"Obrigado por confirmar seus dados, {cli_first}. Conferi no Zabbix e no IXC: seu equipamento {cli_ont} e sua região exigem tratativa de engenharia/alçada especializada ({kb_id}). Já montei o dossiê completo com protocolo {prot_spaced} e prazo transparente de até 24 horas para solução definitiva.", 0.9),
            ("Cliente", "Certo, você explicou direitinho, só fico chateado com o prazo da empresa.", 0.5),
            ("Operador", "Entendo totalmente sua frustração com a espera e vou acompanhar para priorizar seu caso. Posso te convidar para avaliar meu atendimento de 1 a 5 ao final?", 0.5),
            ("Cliente", "Claro, vou responder.", 0.3),
        ]

    # Format transcript text with realistic timestamps [MM:SS]
    t_sec = abertura_seg if is_voice else 0
    lines = []
    for spk, txt, pause in turns:
        if spk == "Silence":
            t_sec += int(float(txt))
            continue
        mm, ss = divmod(t_sec, 60)
        if spk == "Sistema":
            lines.append(f"[{mm:02d}:{ss:02d}] Sistema: {txt}")
        else:
            lines.append(f"[{mm:02d}:{ss:02d}] {spk}: {txt}")
        # Estimate speech duration (~14 chars/sec)
        t_sec += max(3, int(len(txt) / 14) + int(pause))

    transcript_text = "\n".join(lines)

    # NPS category
    if nps_score is None:
        nps_cat = "Não respondido"
    elif nps_score >= 9:
        nps_cat = "Promotor"
    elif nps_score >= 7:
        nps_cat = "Neutro"
    else:
        nps_cat = "Detrator"

    return {
        "kb_id": kb_id,
        "motivo": motivo,
        "submotivo": submotivo,
        "tipo_contato": tipo_contato,
        "desfecho": desfecho,
        "tabulacao": tabulacao,
        "passos": passos,
        "contingencias": contingencias,
        "abertura_seg": abertura_seg,
        "silencio_max_seg": silencio_max,
        "expected_qa": expected_qa,
        "ncg_code": ncg_code,
        "pillar": pillar,
        "scorecard": scorecard,
        "disconnect_reason": disconnect_reason,
        "csat_invited": csat_invited,
        "csat_answered": csat_answered,
        "csat_score": csat_score,
        "nps_answered": nps_answered,
        "nps_score": nps_score,
        "nps_category": nps_cat,
        "turns": turns,
        "transcript_text": transcript_text,
    }


# ==============================================================================
# 4. MAIN GENERATOR: 1,200 CONTACTS + CHAINS + EXCEL + CSV + SF 600 + TRANSCRIPTS
# ==============================================================================

def load_inputs():
    with (STAR_DIR / "dOperadores.csv").open("r", encoding="utf-8-sig") as f:
        ops = list(csv.DictReader(f))
    with (STAR_DIR / "fKPIs_Mensal_12M.csv").open("r", encoding="utf-8-sig") as f:
        dec_kpis = {r["id_funcionario"]: r for r in csv.DictReader(f) if r["ano_mes"] == "2026-12"}
    with CLIENTS_CSV.open("r", encoding="utf-8-sig") as f:
        clients = list(csv.DictReader(f))

    # Load existing Dec evaluations from SQLite so we can link avaliado_qa where appropriate
    portal_evals_by_ag = defaultdict(list)
    if PORTAL_DB.exists():
        with sqlite3.connect(PORTAL_DB) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT evaluation_id, agent_employee_id, final_score, is_zeroed_ncg, ncg_code, protocol, contact_date, scorecard_id "
                "FROM evaluations WHERE substr(contact_date, 1, 7) = '2026-12'"
            ).fetchall()
            for r in rows:
                portal_evals_by_ag[str(r["agent_employee_id"]).upper()].append(dict(r))

    return ops, dec_kpis, clients, portal_evals_by_ag


def choose_scenario_for_operator(kpi: dict, rng: random.Random, force_scenario: str | None = None) -> str:
    if force_scenario:
        return force_scenario
    qa = float(kpi.get("nota_qa", 74.0))
    csat = float(kpi.get("csat", 3.3))
    quartil = kpi.get("quartil_bpo_mes", "Q2")

    # Calibrated probabilities aligned with operator quartile & KPIs so aggregate QA ~ 74 & CSAT ~ 3.27!
    if quartil == "Q1" or qa >= 86:
        pool = ["META_100", "PARCIAL_80", "PILAR_CLIENTE", "PILAR_FERRAMENTA", "PILAR_PROCESSO_EMPRESA", "NCG_COMERCIAL_RGC"]
        wts  = [56,          20,           8,               6,                  8,                        2]
    elif quartil == "Q2" or qa >= 75:
        pool = ["META_100", "PARCIAL_80", "PILAR_CLIENTE", "PILAR_FERRAMENTA", "PILAR_PROCESSO_EMPRESA", "ABANDONO_PESQUISA_CSAT", "NCG_COMERCIAL_RGC", "NCG_FRAUDE", "NCG_LGPD_POSTURA"]
        wts  = [36,          28,           8,               6,                  8,                        4,                        4,                   3,            3]
    elif quartil == "Q3" or qa >= 65:
        pool = ["META_100", "PARCIAL_80", "PILAR_CLIENTE", "PILAR_FERRAMENTA", "PILAR_PROCESSO_EMPRESA", "ABANDONO_PESQUISA_CSAT", "NCG_COMERCIAL_RGC", "NCG_FRAUDE", "NCG_LGPD_POSTURA"]
        wts  = [22,          30,           7,               6,                  8,                        9,                        7,                   5,            6]
    else:  # Q4 ofensores
        pool = ["META_100", "PARCIAL_80", "PILAR_CLIENTE", "PILAR_FERRAMENTA", "PILAR_PROCESSO_EMPRESA", "ABANDONO_PESQUISA_CSAT", "NCG_COMERCIAL_RGC", "NCG_FRAUDE", "NCG_LGPD_POSTURA"]
        wts  = [12,          24,           6,               5,                  7,                        17,                       11,                  9,            9]
    return rng.choices(pool, weights=wts, k=1)[0]


def generate_dataset():
    rng = random.Random(SEED)
    ops, dec_kpis, clients, portal_evals_by_ag = load_inputs()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    WAV_DIR.mkdir(parents=True, exist_ok=True)
    TRANS_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("voz", "whatsapp", "chat", "email", "backoffice_l2", "canais_criticos_l3"):
        (TRANS_DIR / sub).mkdir(parents=True, exist_ok=True)

    # Index operators by sector/modality for realistic FCR follow-up routing
    ops_by_sector = defaultdict(list)
    for op in ops:
        ops_by_sector[op["setor"]].append(op)

    # Target: exactly 1,200 contacts (5 per operator across all 240 operators)
    # First reserve ~105 FCR chains (~75 2-call chains + 30 3-call chains = 240 chain contacts)
    # plus 960 standalone contacts = 1,200 total!
    # Allocate exact quota of 5 contacts per operator (240 * 5 = 1,200).
    op_quota = {op["id_funcionario"]: 5 for op in ops}
    op_by_id = {op["id_funcionario"]: op for op in ops}

    contacts: list[dict] = []
    proto_counter = 100001
    chain_counter = 1
    used_op_slots: set[tuple[str, str, int]] = set()  # avoid same op same date overlapping minute

    def next_protocol(dt_str: str) -> str:
        nonlocal proto_counter
        proto_counter += 1
        d_clean = dt_str[:10].replace("-", "")
        return f"{d_clean}{proto_counter}"

    def make_contact(
        op: dict,
        cli: dict,
        day_num: int,
        force_scenario: str | None = None,
        force_kb: tuple | None = None,
        chain_id: str = "",
        chain_order: int = 1,
        chain_total: int = 1,
        prev_protocol: str = "",
        min_after_min: int | None = None,
        hours_since_prev: float | None = None,
    ) -> dict:
        kpi = dec_kpis.get(op["id_funcionario"], {})
        sf_canal, portal_channel, file_tag = resolve_operator_channel(op, rng)

        # Duration correlated with operator's Dec TMA
        base_tma = int(float(kpi.get("tma_seg", 560)))
        dur_sec = max(85, min(1480, int(rng.gauss(base_tma, base_tma * 0.22))))
        if force_scenario == "ABANDONO_PESQUISA_CSAT":
            dur_sec = rng.randint(95, 240)
        elif force_scenario == "PILAR_FERRAMENTA":
            dur_sec = rng.randint(60, 210)

        start_hhmm, end_hhmm = pick_valid_contact_time(op, dur_sec, rng, min_after_min=min_after_min)
        contact_date = f"2026-12-{day_num:02d}"
        contact_dt = f"{contact_date} {start_hhmm}:00"
        protocol = next_protocol(contact_dt)

        sector_kbs = SECTOR_KB_CATALOG.get(op["setor"], SECTOR_KB_CATALOG["Suporte técnico (L1)"])
        kb_tuple = force_kb if force_kb else rng.choice(sector_kbs)
        scenario = choose_scenario_for_operator(kpi, rng, force_scenario=force_scenario)

        # Avoid NCG_FRAUDE on non-Financial/Sales/L2 or adjust KB nicely
        if scenario == "NCG_FRAUDE" and op["setor"] == "Suporte técnico (L1)":
            kb_tuple = ("KB-022", "Desbloqueio em confiança", "Desbloqueio por 3 dias", "Solicitação", "Resolvido", "Resolvido no contato")
        elif scenario == "NCG_COMERCIAL_RGC" and op["setor"] not in ("Vendas (L1)", "Retenção (L1)"):
            kb_tuple = ("KB-040", "Cancelamento", "Preço/concorrência", "Cancelamento", "Resolvido", "Cliente retido")

        dlg = build_dialogue_and_metrics(
            scenario=scenario, op=op, cli=cli, kb_tuple=kb_tuple,
            sf_canal=sf_canal, protocol=protocol, contact_dt=contact_dt,
            chain_order=chain_order, prev_protocol=prev_protocol, rng=rng,
        )

        # Controlled randomness for Salesforce Contact Classification (Classificado / Sem Classificação / Incorreta)
        qa_op = float(kpi.get("nota_qa", 74.0))
        if scenario == "ABANDONO_PESQUISA_CSAT":
            class_roll = rng.random()
            if class_roll < 0.45:
                class_status = "Sem Classificação (Em Branco)"
            else:
                class_status = "Classificação Incorreta / Divergente"
        elif qa_op >= 85:
            class_status = rng.choices(
                ["Classificado Corretamente", "Sem Classificação (Em Branco)", "Classificação Incorreta / Divergente"],
                weights=[86, 9, 5], k=1
            )[0]
        else:
            class_status = rng.choices(
                ["Classificado Corretamente", "Sem Classificação (Em Branco)", "Classificação Incorreta / Divergente"],
                weights=[70, 17, 13], k=1
            )[0]

        sf_tipo = dlg["tipo_contato"]
        sf_tabu = dlg["tabulacao"]
        sf_desfecho = dlg["desfecho"]
        sf_motivo = f"{dlg['motivo']} — {dlg['submotivo']}"
        if class_status == "Sem Classificação (Em Branco)":
            sf_tabu = ""
            if rng.random() < 0.65:
                sf_tipo = ""
            if rng.random() < 0.40:
                sf_motivo = ""
        elif class_status == "Classificação Incorreta / Divergente":
            sf_tabu = rng.choice(["Orientação prestada", "Resolvido no contato", "Pendente com o cliente"])
            if sf_tabu == dlg["tabulacao"]:
                sf_tabu = "Orientação prestada"

        # Protocol delivery channel
        if sf_canal == "Telefone":
            prot_enviado = "SMS" if rng.random() < 0.72 else "WhatsApp"
        elif sf_canal == "WhatsApp":
            prot_enviado = "WhatsApp"
        elif sf_canal == "E-mail":
            prot_enviado = "E-mail"
        else:
            prot_enviado = "Mesma conversa"

        # Standardized filename (compatible with powerbi_connector.parse_contact_filename_and_sidecar)
        hhmm_tag = start_hhmm.replace(":", "h")
        stem = f"{contact_date}_{hhmm_tag}_{op['id_funcionario']}_{cli['Código']}_PROTO{protocol}_{file_tag}"

        # Folder bucket
        if sf_canal == "Telefone" and "Backoffice" not in op["modalidade_atendimento"]:
            sub_folder = "voz"
        elif sf_canal == "WhatsApp" and "Backoffice" not in op["modalidade_atendimento"]:
            sub_folder = "whatsapp"
        elif sf_canal == "Chat":
            sub_folder = "chat"
        elif sf_canal == "E-mail" and "Backoffice" not in op["modalidade_atendimento"]:
            sub_folder = "email"
        elif "Backoffice" in op["modalidade_atendimento"]:
            sub_folder = "backoffice_l2"
        else:
            sub_folder = "canais_criticos_l3"

        # Link to existing Portal SQLite evaluation if available for this operator
        portal_eval_id = ""
        avaliado_qa = "Não"
        if portal_evals_by_ag.get(op["id_funcionario"]):
            pe = portal_evals_by_ag[op["id_funcionario"]].pop(0)
            portal_eval_id = pe["evaluation_id"]
            avaliado_qa = "Sim"

        rec = {
            "id_contato": f"CNT-202612-{len(contacts)+1:04d}",
            "protocolo": protocol,
            "data_contato": contact_date,
            "hora_inicio": start_hhmm,
            "hora_fim": end_hhmm,
            "data_hora_iso": contact_dt,
            "semana_codigo": week_code_for_day(day_num),
            "duracao_seg": dur_sec,
            # Operator & Shift / NR-17 correlation
            "operador_id": op["id_funcionario"],
            "matricula": op["matricula"],
            "operador_nome": op["nome_completo"],
            "setor": op["setor"],
            "supervisor": op["supervisor"],
            "coordenador": op["coordenador"],
            "gerente": op["gerente"],
            "site_operacao": op["site_operacao"],
            "regime_trabalho": op["regime_trabalho"],
            "turno": op["turno"],
            "horario_turno": f"{op['horario_entrada']}–{op['horario_saida']}",
            "pausas_nr17": f"{op['pausa_1_10min']} | {op['pausa_lanche_20min']} | {op['pausa_2_10min']}",
            "modalidade_atendimento": op["modalidade_atendimento"],
            "canal_exclusivo": op["canal_exclusivo"],
            "canal_salesforce": sf_canal,
            "canal_portal": portal_channel,
            "quartil_operador_dez": kpi.get("quartil_bpo_mes", op.get("quartil_atual_bpo", "Q2")),
            # Customer from real Salesforce KB CSV
            "cliente_id": cli["Código"],
            "cliente_nome": cli["Nome"],
            "cliente_cpf": cli["CPF"],
            "cliente_telefone": cli.get("Telefone", ""),
            "cliente_cidade": cli.get("Bairro e cidade", ""),
            "produto_plano": f"Cajuí Fibra · {cli.get('Plano', '500 Mega')} (R$ {cli.get('Valor mensal', '79,90')})",
            "modelo_ont": cli.get("Modelo da caixinha", "Nexon N2"),
            # Process & Salesforce classification
            "processo_kb": dlg["kb_id"],
            "motivo": dlg["motivo"],
            "submotivo": dlg["submotivo"],
            "tipo_contato_sf": sf_tipo,
            "motivo_sf": sf_motivo,
            "tabulacao_sf": sf_tabu,
            "desfecho_sf": sf_desfecho,
            "protocolo_enviado_por": prot_enviado,
            "passos_kb": dlg["passos"],
            "contingencias_sistema": dlg["contingencias"],
            "classificacao_contato_status": class_status,
            # FCR / Recontato / Rechamada Chain
            "id_cadeia_fcr": chain_id,
            "ordem_cadeia": chain_order,
            "total_contatos_cadeia": chain_total,
            "voltas_sf": chain_order - 1,
            "protocolo_anterior": prev_protocol,
            "protocolo_proximo": "",
            "gera_recontato_24h": "Não",
            "horas_desde_anterior": round(hours_since_prev, 1) if hours_since_prev is not None else "",
            # Survey, Disconnect & QA
            "csat_convidado": "Sim" if dlg["csat_invited"] else "Não",
            "csat_respondido": "Sim" if dlg["csat_answered"] else "Não",
            "csat_nota": dlg["csat_score"] if dlg["csat_score"] is not None else "",
            "nps_respondido": "Sim" if dlg["nps_answered"] else "Não",
            "nps_nota": dlg["nps_score"] if dlg["nps_score"] is not None else "",
            "nps_categoria": dlg["nps_category"],
            "motivo_desconexao": dlg["disconnect_reason"],
            "cenario_qualidade": scenario,
            "ficha_monitoria_indicada": dlg["scorecard"],
            "nota_qa_esperada": dlg["expected_qa"],
            "ncg_codigo": dlg["ncg_code"],
            "pilar_causa_raiz": dlg["pillar"],
            "abertura_seg": dlg["abertura_seg"],
            "silencio_max_seg": dlg["silencio_max_seg"],
            "avaliado_qa": avaliado_qa,
            "id_monitoria_portal": portal_eval_id,
            # File references
            "arquivo_base": stem,
            "subpasta_transcricao": sub_folder,
            "possui_audio_wav": "Não",
            "arquivo_audio_wav": "",
            "registrado_salesforce": "Não",
            # Internal transient fields (stripped before CSV/Excel)
            "_turns": dlg["turns"],
            "_transcript_text": dlg["transcript_text"],
            "_op_gender": guess_gender(op["nome_completo"]),
            "_cli_gender": guess_gender(cli["Nome"]),
        }
        contacts.append(rec)
        op_quota[op["id_funcionario"]] -= 1
        return rec

    def pick_available_op(preferred_sectors: list[str] | None = None, exclude_id: str = "", require_voice: bool = False) -> dict | None:
        cands = [op for op in ops if op_quota[op["id_funcionario"]] > 0 and op["id_funcionario"] != exclude_id]
        if preferred_sectors:
            sub = [o for o in cands if o["setor"] in preferred_sectors]
            if sub:
                cands = sub
        if require_voice:
            sub = [o for o in cands if "Voz" in o["modalidade_atendimento"]]
            if sub:
                cands = sub
        if not cands:
            return None
        # Weight toward operators with higher remaining quota
        return rng.choices(cands, weights=[op_quota[o["id_funcionario"]] for o in cands], k=1)[0]

    # ------------------------------------------------------------------
    # PHASE A: GENERATE 100 LINKED FCR / RECONTATO / 3ª CHAMADA CHAINS
    #   - 70 chains of 2 contacts (1st call -> 2nd call within <24h) = 140 contacts
    #   - 30 chains of 3 contacts (1st -> 2nd <24h -> 3rd within 24h-72h, often L2/L3) = 90 contacts
    #   Total = 230 chained contacts
    # ------------------------------------------------------------------
    chain_specs = ([2] * 70) + ([3] * 30)
    rng.shuffle(chain_specs)

    for idx_ch, length in enumerate(chain_specs):
        cid = f"FCR-202612-{chain_counter:03d}"
        chain_counter += 1
        cli = clients[(idx_ch * 7 + 13) % len(clients)]
        day1 = rng.randint(1, 27)  # leave room up to Dec 30 for 2nd/3rd call
        require_voice_first = idx_ch < 22  # guarantee rich multi-call Voice chains for WAV pack!

        # 1st contact: pick an L1 operator, trigger a realistic root cause for recontact
        op1 = pick_available_op(
            preferred_sectors=["Suporte técnico (L1)", "Financeiro (L1)", "Retenção (L1)", "Vendas (L1)"],
            require_voice=require_voice_first,
        )
        if not op1:
            break
        first_scenario = rng.choices(
            ["ABANDONO_PESQUISA_CSAT", "PARCIAL_80", "PILAR_PROCESSO_EMPRESA", "PILAR_FERRAMENTA", "NCG_COMERCIAL_RGC", "NCG_LGPD_POSTURA"],
            weights=[32, 26, 18, 10, 8, 6], k=1
        )[0]
        kb_chain = rng.choice(SECTOR_KB_CATALOG[op1["setor"]])
        c1 = make_contact(
            op=op1, cli=cli, day_num=day1, force_scenario=first_scenario, force_kb=kb_chain,
            chain_id=cid, chain_order=1, chain_total=length,
        )
        c1["gera_recontato_24h"] = "Sim"

        # 2nd contact (<24h later: same day later shift or next day)
        op2 = pick_available_op(
            preferred_sectors=[op1["setor"], "L2 (Backoffice)"],
            exclude_id=op1["id_funcionario"],
            require_voice=require_voice_first and (idx_ch < 12),
        )
        if not op2:
            c1["total_contatos_cadeia"] = 1
            c1["gera_recontato_24h"] = "Não"
            continue

        same_day = rng.random() < 0.45 and hhmm_to_min(c1["hora_fim"]) < 960
        day2 = day1 if same_day else min(30, day1 + 1)
        min_after = hhmm_to_min(c1["hora_fim"]) + rng.randint(45, 180) if same_day else None
        hrs_12 = rng.uniform(2.0, 7.5) if same_day else rng.uniform(10.0, 22.5)
        second_scenario = "META_100" if length == 2 else rng.choice(["PARCIAL_80", "PILAR_PROCESSO_EMPRESA", "ABANDONO_PESQUISA_CSAT"])
        c2 = make_contact(
            op=op2, cli=cli, day_num=day2, force_scenario=second_scenario, force_kb=kb_chain,
            chain_id=cid, chain_order=2, chain_total=length,
            prev_protocol=c1["protocolo"], min_after_min=min_after, hours_since_prev=hrs_12,
        )
        c1["protocolo_proximo"] = c2["protocolo"]

        # 3rd contact (if length == 3 -> escalates to L2 or Ouvidoria L3 or another L1!)
        if length == 3:
            c2["gera_recontato_24h"] = "Sim"
            pref3 = ["Ouvidoria (L3)", "L2 (Backoffice)"] if rng.random() < 0.65 else [op1["setor"]]
            op3 = pick_available_op(preferred_sectors=pref3, exclude_id=op2["id_funcionario"])
            if op3:
                day3 = min(30, day2 + rng.randint(1, 2))
                hrs_23 = rng.uniform(18.0, 56.0)
                c3 = make_contact(
                    op=op3, cli=cli, day_num=day3, force_scenario=rng.choice(["META_100", "PILAR_PROCESSO_EMPRESA"]),
                    force_kb=kb_chain if op3["setor"] not in ("Ouvidoria (L3)", "L2 (Backoffice)") else None,
                    chain_id=cid, chain_order=3, chain_total=3,
                    prev_protocol=c2["protocolo"], hours_since_prev=hrs_23,
                )
                c2["protocolo_proximo"] = c3["protocolo"]
            else:
                c1["total_contatos_cadeia"] = 2
                c2["total_contatos_cadeia"] = 2
                c2["gera_recontato_24h"] = "Não"

    # ------------------------------------------------------------------
    # PHASE B: FILL REMAINING QUOTA FOR EVERY SINGLE ONE OF THE 240 OPERATORS
    # ------------------------------------------------------------------
    cli_cursor = 200
    for op in ops:
        rem = op_quota[op["id_funcionario"]]
        for _ in range(rem):
            cli = clients[cli_cursor % len(clients)]
            cli_cursor += 1
            day_num = rng.randint(1, 30)
            make_contact(op=op, cli=cli, day_num=day_num)

    assert len(contacts) == 1200, f"Expected 1200 contacts, got {len(contacts)}"

    # Sort chronologically by date/time
    contacts.sort(key=lambda r: (r["data_hora_iso"], r["protocolo"]))
    for idx, c in enumerate(contacts, 1):
        c["id_contato"] = f"CNT-202612-{idx:04d}"

    # ------------------------------------------------------------------
    # PHASE C: SELECT 60 DIVERSE SHOWCASE VOICE CONTACTS FOR REAL .WAV SYNTHESIS
    # ------------------------------------------------------------------
    voice_contacts = [c for c in contacts if c["canal_salesforce"] == "Telefone"]
    wav_selected: list[dict] = []
    wav_ids: set[str] = set()

    def pick_wav_bucket(pred, target_n: int):
        cands = [c for c in voice_contacts if c["id_contato"] not in wav_ids and pred(c)]
        rng.shuffle(cands)
        for c in cands[:target_n]:
            wav_selected.append(c)
            wav_ids.add(c["id_contato"])

    # Guaranteed rich coverage of every scenario Jesica asked for:
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "ABANDONO_PESQUISA_CSAT", 10)          # 10 abandono -> pesquisa CSAT
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "META_100" and c["ordem_cadeia"] == 1, 12)  # 12 100% Meta Cajuí
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "PARCIAL_80", 10)                      # 10 80% erros parciais
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "NCG_FRAUDE", 6)                       # 6 NCG-07 Fraude / religue >30d
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "NCG_COMERCIAL_RGC", 6)                # 6 NCG-06/09 Comercial & RGC
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "NCG_LGPD_POSTURA", 5)                 # 5 NCG-08/03/11 LGPD/Postura/Muda fake
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "PILAR_CLIENTE", 4)                    # 4 Pilar Cliente (escala CSAT 10->1, etc.)
    pick_wav_bucket(lambda c: c["cenario_qualidade"] == "PILAR_FERRAMENTA", 4)                 # 4 Pilar Ferramenta (headset/queda/IXC)
    pick_wav_bucket(lambda c: c["ordem_cadeia"] >= 2, 3)                                       # 3 Rechamadas (2ª/3ª chamada FCR)
    # Top up to exact 60 if needed
    if len(wav_selected) < 60:
        pick_wav_bucket(lambda c: True, 60 - len(wav_selected))

    for c in wav_selected:
        c["possui_audio_wav"] = "Sim"
        c["arquivo_audio_wav"] = f"{c['arquivo_base']}.wav"

    # ------------------------------------------------------------------
    # PHASE D: SELECT 600 CURATED CONTACTS FOR SALESFORCE (SAFE FOR 5 MB LIMIT)
    #   Includes: ALL 60 WAVs + ALL 230 chained FCR contacts + ALL 240 operators
    #   (at least 1 each) + ALL critical channels + diverse abandonment/unclassified/100%
    # ------------------------------------------------------------------
    sf_selected: list[dict] = []
    sf_ids: set[str] = set()

    def add_sf(c: dict):
        if c["id_contato"] not in sf_ids and len(sf_selected) < 600:
            sf_selected.append(c)
            sf_ids.add(c["id_contato"])

    # 1. All 60 WAV showcase calls
    for c in wav_selected:
        add_sf(c)
    # 2. All FCR multi-contact chains (so 1st, 2nd, 3rd calls all exist together in Salesforce!)
    for c in contacts:
        if c["id_cadeia_fcr"]:
            add_sf(c)
    # 3. All Canais Críticos L3 (Ouvidoria / Reclame Aqui / Anatel / Procon)
    for c in contacts:
        if c["canal_salesforce"] in ("Público", "Órgãos"):
            add_sf(c)
    # 4. At least 1 contact for EVERY ONE of the 240 operators
    seen_ops = {c["operador_id"] for c in sf_selected}
    for c in contacts:
        if c["operador_id"] not in seen_ops:
            add_sf(c)
            seen_ops.add(c["operador_id"])
    # 5. Fill remaining slots up to exact 600 balancing channels & scenarios
    rem_pool = [c for c in contacts if c["id_contato"] not in sf_ids]
    rng.shuffle(rem_pool)
    for c in rem_pool:
        if len(sf_selected) >= 600:
            break
        add_sf(c)

    for c in sf_selected:
        c["registrado_salesforce"] = "Sim"

    sf_selected.sort(key=lambda r: (r["data_hora_iso"], r["protocolo"]))

    # ------------------------------------------------------------------
    # PHASE E: WRITE ALL 1,200 TRANSCRIPTS (.txt) + SIDECARS (.meta.json)
    # ------------------------------------------------------------------
    for c in contacts:
        sub_dir = TRANS_DIR / c["subpasta_transcricao"]
        txt_path = sub_dir / f"{c['arquivo_base']}.txt"
        meta_path = sub_dir / f"{c['arquivo_base']}.meta.json"

        header = (
            f"=== REGISTRO DE CONTATO CAJUÍ FIBRA & MÓVEL (DEZ/2026) ===\n"
            f"Protocolo: {c['protocolo']} | Data/Hora: {c['data_contato']} {c['hora_inicio']}–{c['hora_fim']} ({c['duracao_seg']}s)\n"
            f"Canal: {c['canal_portal']} ({c['canal_exclusivo']}) | Produto: {c['produto_plano']}\n"
            f"Operador: {c['operador_nome']} ({c['operador_id']} · Mat. {c['matricula']}) | Setor: {c['setor']} | Site: {c['site_operacao']}\n"
            f"Turno: {c['turno']} ({c['horario_turno']}) | Pausas NR-17: {c['pausas_nr17']}\n"
            f"Supervisor: {c['supervisor']} | Coordenação: {c['coordenador']}\n"
            f"Cliente: {c['cliente_nome']} ({c['cliente_id']}) | CPF: {c['cliente_cpf']} | Cidade: {c['cliente_cidade']}\n"
            f"Processo KB: {c['processo_kb']} | Motivo: {c['motivo']} — {c['submotivo']}\n"
            f"Classificação Salesforce: {c['classificacao_contato_status']} | Tabulação: {c['tabulacao_sf'] or '(em branco)'}\n"
            f"Desconexão: {c['motivo_desconexao']} | CSAT: {c['csat_nota'] or 'N/R'} | NPS: {c['nps_nota'] if c['nps_nota'] != '' else 'N/R'}\n"
            + (f"Cadeia FCR: {c['id_cadeia_fcr']} ({c['ordem_cadeia']}/{c['total_contatos_cadeia']}) | Ant: {c['protocolo_anterior'] or '-'} | Próx: {c['protocolo_proximo'] or '-'}\n" if c["id_cadeia_fcr"] else "")
            + f"===========================================================\n\n"
        )
        txt_path.write_text(header + c["_transcript_text"] + "\n", encoding="utf-8")

        meta_obj = {
            "id_contato": c["id_contato"],
            "protocolo": c["protocolo"],
            "data_contato": c["data_contato"],
            "hora_contato": c["hora_inicio"],
            "hora_fim": c["hora_fim"],
            "duracao_seg": c["duracao_seg"],
            "operador_id": c["operador_id"],
            "matricula": c["matricula"],
            "operador_nome": c["operador_nome"],
            "supervisor": c["supervisor"],
            "coordenador": c["coordenador"],
            "site_operacao": c["site_operacao"],
            "turno": c["turno"],
            "horario_turno": c["horario_turno"],
            "pausas_nr17": c["pausas_nr17"],
            "canal": c["canal_portal"],
            "canal_salesforce": c["canal_salesforce"],
            "canal_exclusivo": c["canal_exclusivo"],
            "cliente_id": c["cliente_id"],
            "cliente_nome": c["cliente_nome"],
            "cliente_cpf": c["cliente_cpf"],
            "cliente_cidade": c["cliente_cidade"],
            "produto": c["produto_plano"],
            "processo_kb": c["processo_kb"],
            "motivo": c["motivo"],
            "submotivo": c["submotivo"],
            "classificacao_contato_status": c["classificacao_contato_status"],
            "tabulacao_sf": c["tabulacao_sf"],
            "tipo_contato_sf": c["tipo_contato_sf"],
            "desfecho_sf": c["desfecho_sf"],
            "csat_nota": c["csat_nota"],
            "nps_nota": c["nps_nota"],
            "nps_categoria": c["nps_categoria"],
            "motivo_desconexao": c["motivo_desconexao"],
            "id_cadeia_fcr": c["id_cadeia_fcr"],
            "ordem_cadeia": c["ordem_cadeia"],
            "total_contatos_cadeia": c["total_contatos_cadeia"],
            "protocolo_anterior": c["protocolo_anterior"],
            "protocolo_proximo": c["protocolo_proximo"],
            "ficha_monitoria_indicada": c["ficha_monitoria_indicada"],
            "cenario_qualidade": c["cenario_qualidade"],
            "nota_qa_esperada": c["nota_qa_esperada"],
            "ncg_codigo": c["ncg_codigo"],
            "pilar_causa_raiz": c["pilar_causa_raiz"],
            "arquivo_audio_wav": c["arquivo_audio_wav"],
            "registrado_salesforce": c["registrado_salesforce"],
        }
        meta_path.write_text(json.dumps(meta_obj, ensure_ascii=False, indent=2), encoding="utf-8")

        # Mirror .txt and .meta.json into audios_wav/ for the 60 WAV showcase contacts too!
        if c["possui_audio_wav"] == "Sim":
            (WAV_DIR / f"{c['arquivo_base']}.txt").write_text(header + c["_transcript_text"] + "\n", encoding="utf-8")
            (WAV_DIR / f"{c['arquivo_base']}.meta.json").write_text(json.dumps(meta_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save manifest for 60 WAV synthesis
    wav_manifest = [
        {
            "id_contato": c["id_contato"],
            "arquivo_base": c["arquivo_base"],
            "cenario_qualidade": c["cenario_qualidade"],
            "protocolo": c["protocolo"],
            "operador_nome": c["operador_nome"],
            "cliente_nome": c["cliente_nome"],
            "op_gender": c["_op_gender"],
            "cli_gender": c["_cli_gender"],
            "turns": c["_turns"],
        }
        for c in wav_selected
    ]
    (OUT_ROOT / "manifest_60_wavs.json").write_text(json.dumps(wav_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # PHASE F: WRITE CSVs (MASTER 1,200 + POWER BI MIRROR + SALESFORCE 600)
    # ------------------------------------------------------------------
    public_cols = [k for k in contacts[0].keys() if not k.startswith("_")]
    clean_rows = [{k: c[k] for k in public_cols} for c in contacts]

    master_csv = OUT_ROOT / "Base_Atendimentos_Dezembro_2026.csv"
    with master_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=public_cols)
        w.writeheader()
        w.writerows(clean_rows)

    # Mirror in Power BI Star Schema folder
    pbi_csv = STAR_DIR / "fAtendimentos_Dez2026.csv"
    with pbi_csv.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=public_cols)
        w.writeheader()
        w.writerows(clean_rows)

    # Exact Salesforce Atendimento_KB__c import CSV (600 records)
    sf_cols = [
        "Protocolo__c", "Canal__c", "Cliente__c", "Processo__c",
        "Tipo_contato__c", "Motivo__c", "Tabulacao__c", "Desfecho__c",
        "Protocolo_enviado__c", "Duracao_seg__c", "Passos__c", "Voltas__c",
        "Contingencias__c", "Registro__c",
    ]
    sf_rows = []
    for c in sf_selected:
        cli_sf = f"{c['cliente_nome']} ({c['cliente_id']})"[:120]
        # Rich, compact Registro__c (well under 10,000 char Salesforce limit) with full metadata + dialogue!
        reg_lines = [
            f"[DATA/HORA] {c['data_contato']} {c['hora_inicio']}-{c['hora_fim']} | Semana {c['semana_codigo']} | Dur: {c['duracao_seg']}s",
            f"[OPERADOR] {c['operador_nome']} ({c['operador_id']} · Mat {c['matricula']}) | {c['setor']} | Sup: {c['supervisor']} | {c['site_operacao']}",
            f"[TURNO/NR17] {c['turno']} ({c['horario_turno']}) | Pausas: {c['pausas_nr17']} | Canal: {c['canal_exclusivo']}",
            f"[CLIENTE] {c['cliente_nome']} ({c['cliente_id']}) | CPF: {c['cliente_cpf']} | {c['produto_plano']} | {c['cliente_cidade']}",
            f"[PESQUISA/DESCONEXAO] CSAT: {c['csat_nota'] or 'N/R'} (Convidado: {c['csat_convidado']}) | NPS: {c['nps_nota'] if c['nps_nota'] != '' else 'N/R'} ({c['nps_categoria']}) | Desconexao: {c['motivo_desconexao']}",
            f"[CLASSIFICACAO] {c['classificacao_contato_status']} | QA Avaliado: {c['avaliado_qa']} ({c['id_monitoria_portal'] or 'Pendente'})",
            f"[MIDIA] {c['arquivo_audio_wav'] if c['possui_audio_wav'] == 'Sim' else c['arquivo_base'] + '.txt'}",
        ]
        if c["id_cadeia_fcr"]:
            reg_lines.append(
                f"[CADEIA FCR] {c['id_cadeia_fcr']} ({c['ordem_cadeia']}/{c['total_contatos_cadeia']}) | Anterior: {c['protocolo_anterior'] or '-'} | Proximo: {c['protocolo_proximo'] or '-'}"
            )
        reg_lines.append("--- TRANSCRICAO ---")
        reg_lines.append(c["_transcript_text"])
        registro_txt = "\n".join(reg_lines)[:9500]

        sf_rows.append({
            "Protocolo__c": c["protocolo"],
            "Canal__c": c["canal_salesforce"],
            "Cliente__c": cli_sf,
            "Processo__c": f"{c['processo_kb']} · {c['motivo']}"[:120],
            "Tipo_contato__c": c["tipo_contato_sf"],
            "Motivo__c": c["motivo_sf"][:255],
            "Tabulacao__c": c["tabulacao_sf"],
            "Desfecho__c": c["desfecho_sf"],
            "Protocolo_enviado__c": c["protocolo_enviado_por"],
            "Duracao_seg__c": c["duracao_seg"],
            "Passos__c": c["passos_kb"],
            "Voltas__c": c["voltas_sf"],
            "Contingencias__c": c["contingencias_sistema"],
            "Registro__c": registro_txt,
        })

    sf_csv = OUT_ROOT / "Salesforce_Atendimento_KB__c_600_Import.csv"
    with sf_csv.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=sf_cols)
        w.writeheader()
        w.writerows(sf_rows)

    # ------------------------------------------------------------------
    # PHASE G: BUILD MULTI-SHEET EXECUTIVE EXCEL WORKBOOK (.xlsx)
    # ------------------------------------------------------------------
    # Sheet 2: Cadeias FCR / Rechamadas
    chain_rows = [
        {
            "id_cadeia_fcr": c["id_cadeia_fcr"],
            "ordem_cadeia": c["ordem_cadeia"],
            "total_contatos_cadeia": c["total_contatos_cadeia"],
            "protocolo": c["protocolo"],
            "protocolo_anterior": c["protocolo_anterior"],
            "protocolo_proximo": c["protocolo_proximo"],
            "horas_desde_anterior": c["horas_desde_anterior"],
            "data_contato": c["data_contato"],
            "hora_inicio": c["hora_inicio"],
            "cliente_id": c["cliente_id"],
            "cliente_nome": c["cliente_nome"],
            "operador_id": c["operador_id"],
            "operador_nome": c["operador_nome"],
            "setor": c["setor"],
            "canal_salesforce": c["canal_salesforce"],
            "cenario_qualidade": c["cenario_qualidade"],
            "pilar_causa_raiz": c["pilar_causa_raiz"],
            "motivo_desconexao": c["motivo_desconexao"],
            "csat_nota": c["csat_nota"],
            "nota_qa_esperada": c["nota_qa_esperada"],
            "registrado_salesforce": c["registrado_salesforce"],
        }
        for c in contacts if c["id_cadeia_fcr"]
    ]

    # Sheet 3: Correlação por Operador (Contatos Dez vs Power BI Dez KPIs)
    by_op = defaultdict(list)
    for c in contacts:
        by_op[c["operador_id"]].append(c)
    op_corr_rows = []
    for op in ops:
        eid = op["id_funcionario"]
        lst = by_op[eid]
        kpi = dec_kpis.get(eid, {})
        csats = [int(x["csat_nota"]) for x in lst if x["csat_nota"] != ""]
        npss = [int(x["nps_nota"]) for x in lst if x["nps_nota"] != ""]
        op_corr_rows.append({
            "operador_id": eid,
            "matricula": op["matricula"],
            "operador_nome": op["nome_completo"],
            "setor": op["setor"],
            "supervisor": op["supervisor"],
            "site_operacao": op["site_operacao"],
            "modalidade_atendimento": op["modalidade_atendimento"],
            "canal_exclusivo": op["canal_exclusivo"],
            "turno": f"{op['turno']} ({op['horario_entrada']}-{op['horario_saida']})",
            "pausas_nr17": f"{op['pausa_1_10min']} / {op['pausa_lanche_20min']} / {op['pausa_2_10min']}",
            "qtd_contatos_dez": len(lst),
            "qtd_no_salesforce": sum(1 for x in lst if x["registrado_salesforce"] == "Sim"),
            "qtd_recontato_24h": sum(1 for x in lst if x["gera_recontato_24h"] == "Sim"),
            "qtd_abandono_pesquisa": sum(1 for x in lst if x["cenario_qualidade"] == "ABANDONO_PESQUISA_CSAT"),
            "qtd_sem_classificacao": sum(1 for x in lst if x["classificacao_contato_status"].startswith("Sem")),
            "qa_medio_contatos": round(sum(x["nota_qa_esperada"] for x in lst) / len(lst), 1),
            "qa_powerbi_dez": float(kpi.get("nota_qa", 0)),
            "csat_medio_contatos": round(sum(csats) / len(csats), 2) if csats else "",
            "csat_powerbi_dez": float(kpi.get("csat", 0)),
            "tma_medio_contatos_seg": round(sum(x["duracao_seg"] for x in lst) / len(lst)),
            "tma_powerbi_dez_seg": int(float(kpi.get("tma_seg", 0))),
            "quartil_bpo_dez": kpi.get("quartil_bpo_mes", ""),
        })

    # Sheet 4: Resumo Cenários, Canais & Desconexões
    summary_rows = []
    for dim, key in [
        ("Cenário de Qualidade", "cenario_qualidade"),
        ("Canal Salesforce", "canal_salesforce"),
        ("Motivo de Desconexão", "motivo_desconexao"),
        ("Status de Classificação SF", "classificacao_contato_status"),
        ("Pilar de Causa Raiz", "pilar_causa_raiz"),
    ]:
        cnt = Counter(c[key] for c in contacts)
        for val, n in cnt.most_common():
            sub = [c for c in contacts if c[key] == val]
            cs = [int(x["csat_nota"]) for x in sub if x["csat_nota"] != ""]
            summary_rows.append({
                "dimensao": dim,
                "categoria": val,
                "qtd_contatos": n,
                "pct_total": round(100.0 * n / len(contacts), 1),
                "qtd_no_salesforce": sum(1 for x in sub if x["registrado_salesforce"] == "Sim"),
                "qtd_com_wav": sum(1 for x in sub if x["possui_audio_wav"] == "Sim"),
                "qa_medio": round(sum(x["nota_qa_esperada"] for x in sub) / n, 1),
                "csat_medio": round(sum(cs) / len(cs), 2) if cs else "",
                "recontato_24h_qtd": sum(1 for x in sub if x["gera_recontato_24h"] == "Sim"),
            })

    # Sheet 5: Pacote 60 Áudios WAV Prontos para Monitoria
    wav_rows = [
        {
            "arquivo_wav": c["arquivo_audio_wav"],
            "protocolo": c["protocolo"],
            "data_contato": c["data_contato"],
            "hora_inicio": c["hora_inicio"],
            "operador_id": c["operador_id"],
            "operador_nome": c["operador_nome"],
            "setor": c["setor"],
            "turno": f"{c['turno']} ({c['horario_turno']})",
            "cliente_id": c["cliente_id"],
            "cliente_nome": c["cliente_nome"],
            "cenario_qualidade": c["cenario_qualidade"],
            "ficha_monitoria_indicada": c["ficha_monitoria_indicada"],
            "nota_qa_esperada": c["nota_qa_esperada"],
            "ncg_codigo": c["ncg_codigo"],
            "pilar_causa_raiz": c["pilar_causa_raiz"],
            "motivo_desconexao": c["motivo_desconexao"],
            "csat_nota": c["csat_nota"],
            "nps_nota": c["nps_nota"],
            "classificacao_contato_status": c["classificacao_contato_status"],
            "id_cadeia_fcr": c["id_cadeia_fcr"],
        }
        for c in wav_selected
    ]

    def to_sheet_tuple(title: str, dict_rows: list[dict]):
        headers = list(dict_rows[0].keys())
        rows_list = [[r[h] for h in headers] for r in dict_rows]
        return (title, headers, rows_list)

    xlsx_path = OUT_ROOT / "Base_Atendimentos_Dezembro_2026.xlsx"
    write_xlsx_stdlib(
        xlsx_path,
        [
            to_sheet_tuple("Atendimentos_Dez_2026", clean_rows),
            to_sheet_tuple("Cadeias_Rechamada_FCR", chain_rows),
            to_sheet_tuple("Correlacao_Operadores", op_corr_rows),
            to_sheet_tuple("Resumo_Cenarios_Desconexao", summary_rows),
            to_sheet_tuple("Pacote_60_WAVs_Monitoria", wav_rows),
        ],
    )

    # Print comprehensive audit stats
    csats_all = [int(c["csat_nota"]) for c in contacts if c["csat_nota"] != ""]
    npss_all = [int(c["nps_nota"]) for c in contacts if c["nps_nota"] != ""]
    nps_calc = round(100.0 * (sum(1 for x in npss_all if x >= 9) - sum(1 for x in npss_all if x <= 6)) / len(npss_all), 1)
    print(f"=== DEZEMBRO/2026 CONTACTS GENERATED SUCCESSFULLY ===")
    print(f"Total contacts: {len(contacts)} | Salesforce 600 CSV: {len(sf_rows)} | Showcase WAVs queued: {len(wav_selected)}")
    print(f"Avg QA (contacts): {sum(c['nota_qa_esperada'] for c in contacts)/len(contacts):.1f} | Avg CSAT: {sum(csats_all)/len(csats_all):.2f} | NPS: {nps_calc}")
    print(f"Recontato 24h chains: {len(set(c['id_cadeia_fcr'] for c in contacts if c['id_cadeia_fcr']))} chains ({len(chain_rows)} contacts)")
    print(f"By Canal SF: {dict(Counter(c['canal_salesforce'] for c in contacts))}")
    print(f"By Cenario:  {dict(Counter(c['cenario_qualidade'] for c in contacts))}")
    print(f"By Classif:  {dict(Counter(c['classificacao_contato_status'] for c in contacts))}")
    print(f"Outputs written to: {OUT_ROOT}")


# ==============================================================================
# 5. NEURAL PT-BR WAV AUDIO SYNTHESIS (60 REAL PABX 8kHz MONO 16-BIT PCM FILES)
# ==============================================================================

VOICES_F = ["pt-BR-FranciscaNeural"]
VOICES_M = ["pt-BR-AntonioNeural"]


def _mp3_to_pcm(ffmpeg_exe: str, mp3_path: Path, sample_rate: int = 8000) -> bytes:
    cmd = [
        ffmpeg_exe, "-y", "-i", str(mp3_path),
        "-af", "highpass=f=270,lowpass=f=3500",
        "-ar", str(sample_rate), "-ac", "1", "-f", "s16le", "pipe:1",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    return res.stdout


def _silence_pcm(seconds: float, sample_rate: int = 8000, noise_amp: int = 16) -> bytes:
    n_samples = max(1, int(sample_rate * seconds))
    rng_local = np.random.default_rng(n_samples)
    noise = rng_local.integers(-noise_amp, noise_amp + 1, size=n_samples, dtype=np.int16)
    return noise.tobytes()


async def _synth_one_wav(
    item: dict, ffmpeg_exe: str, sem: asyncio.Semaphore, cache_dir: Path, overwrite: bool = False
) -> tuple[str, int]:
    import edge_tts
    import hashlib

    out_wav = WAV_DIR / f"{item['arquivo_base']}.wav"
    if not overwrite and out_wav.exists() and out_wav.stat().st_size > 4000:
        return out_wav.name, out_wav.stat().st_size

    seed_num = int(re.sub(r"\D", "", item["id_contato"]) or "1")
    v_op = VOICES_F[0] if item["op_gender"] == "F" else VOICES_M[0]
    v_cli = VOICES_F[0] if item["cli_gender"] == "F" else VOICES_M[0]
    pitch_op = "+4Hz" if v_op == v_cli else "+0Hz"
    pitch_cli = "-5Hz" if v_op == v_cli else "+0Hz"
    rate_op = ["+2%", "+4%", "+0%"][seed_num % 3]
    rate_cli = ["-2%", "+0%", "+3%"][(seed_num // 2) % 3]
    is_headset = item["cenario_qualidade"] == "PILAR_FERRAMENTA"

    async with sem:
        pcm_blocks = [_silence_pcm(0.35, 8000, noise_amp=45 if is_headset else 16)]
        for idx, t in enumerate(item["turns"]):
            spk, txt, pause = t[0], t[1], float(t[2]) if len(t) > 2 else 0.45
            if spk == "Sistema":
                continue
            if spk == "Silence":
                pcm_blocks.append(_silence_pcm(min(float(txt), 4.5), 8000, noise_amp=55 if is_headset else 16))
                continue
            voice = v_op if spk == "Operador" else v_cli
            rate = rate_op if spk == "Operador" else rate_cli
            pitch = pitch_op if spk == "Operador" else pitch_cli
            key = hashlib.md5(f"{voice}|{rate}|{pitch}|{txt}".encode("utf-8"), usedforsecurity=False).hexdigest()
            mp3_f = cache_dir / f"{key}.mp3"

            if not (mp3_f.exists() and mp3_f.stat().st_size > 200):
                for attempt in range(7):
                    try:
                        use_pitch = pitch if attempt < 2 else "+0Hz"
                        use_rate = rate if attempt < 2 else "+0%"
                        comm = edge_tts.Communicate(txt, voice=voice, rate=use_rate, pitch=use_pitch)
                        await comm.save(str(mp3_f))
                        if mp3_f.exists() and mp3_f.stat().st_size > 200:
                            await asyncio.sleep(0.30)
                            break
                    except Exception:
                        if attempt == 6:
                            raise
                        await asyncio.sleep(min(30.0, 2.5 * (attempt + 1) ** 1.4))
            pcm_blocks.append(_mp3_to_pcm(ffmpeg_exe, mp3_f, 8000))
            if pause > 0:
                pcm_blocks.append(_silence_pcm(min(pause, 3.0), 8000, noise_amp=45 if is_headset else 16))
        pcm_blocks.append(_silence_pcm(0.35, 8000))
        raw_pcm = b"".join(pcm_blocks)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(8000)
        wf.writeframes(raw_pcm)
    return out_wav.name, out_wav.stat().st_size


async def synthesize_all_wavs(workers: int = 2, overwrite: bool = False):
    import imageio_ffmpeg
    import shutil

    manifest_path = OUT_ROOT / "manifest_60_wavs.json"
    items = json.loads(manifest_path.read_text(encoding="utf-8"))
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    WAV_DIR.mkdir(parents=True, exist_ok=True)
    cache_dir = OUT_ROOT / "_tts_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    sem = asyncio.Semaphore(workers)
    done = 0
    total_kb = 0.0
    failed = []
    # Run in gentle waves of 10 so we never overwhelm Bing TTS rate limits
    for start in range(0, len(items), 10):
        batch = items[start:start + 10]
        tasks = [_synth_one_wav(it, ffmpeg_exe, sem, cache_dir, overwrite=overwrite) for it in batch]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for it, res in zip(batch, results):
            if isinstance(res, Exception):
                failed.append((it["arquivo_base"], str(res)[:120]))
            else:
                name, sz = res
                done += 1
                total_kb += sz / 1024.0
        print(f"  WAV Progress: {done}/{len(items)} ({total_kb/1024.0:.2f} MB total, failed={len(failed)})", flush=True)
        if start + 10 < len(items):
            await asyncio.sleep(1.5)

    # Second pass retry for any failed items sequentially
    if failed:
        print(f"  Retrying {len(failed)} failed WAVs sequentially after cooldown...", flush=True)
        await asyncio.sleep(8.0)
        sem1 = asyncio.Semaphore(1)
        by_base = {it["arquivo_base"]: it for it in items}
        still_failed = []
        for base_name, _ in failed:
            try:
                name, sz = await _synth_one_wav(by_base[base_name], ffmpeg_exe, sem1, cache_dir, overwrite=overwrite)
                done += 1
                total_kb += sz / 1024.0
            except Exception as exc:
                still_failed.append((base_name, str(exc)[:120]))
        failed = still_failed

    if not failed:
        shutil.rmtree(cache_dir, ignore_errors=True)
    print(f"WAV SYNTHESIS FINISHED: {done}/{len(items)} ready in {WAV_DIR} ({total_kb/1024.0:.2f} MB) | failed={len(failed)}")
    if failed:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Generate December 2026 Cajuí Contacts + Salesforce CSV + Neural WAVs")
    parser.add_argument("--wavs", action="store_true", help="Also synthesize 60 neural PT-BR .wav files")
    parser.add_argument("--wavs-only", action="store_true", help="Only synthesize .wav files from existing manifest")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--overwrite-wavs", action="store_true")
    args = parser.parse_args()

    if not args.wavs_only:
        generate_dataset()
    if args.wavs or args.wavs_only:
        asyncio.run(synthesize_all_wavs(workers=args.workers, overwrite=args.overwrite_wavs))


if __name__ == "__main__":
    main()
