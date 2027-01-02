"""
Cajuí QA Portal — Local Quality Management Server (CYF-inspired).

Clean English codebase & REST API serving the Portuguese-language Cajuí Fibra & Móvel
human monitoring portal. Strictly separated from automated AI evaluation datasets.

Architecture:
  - SQLite persistence: `data/cajui_qa_portal.db` (tables: users, scorecards, evaluations, audit_logs)
  - Smart Login with 2 entry portals (`admin` vs `agent`) and server-side RBAC auto-detection:
      * coordinator : full access + coordinator user management + system audit logs
      * qa_analyst  : user management, edit/delete evaluations, dispute adjudication, CSV export, global analytics
      * monitor     : create/edit own evaluations, media upload + auto-transcript, on-demand AI copilot, PDF, own analytics
      * supervisor  : team evaluations, feedback closure, team analytics
      * agent       : own open scorecards, PDF download, field-level dispute submission, single-use password approval

Run:
    python src/portal_monitoria_app.py [--port 8500]
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import hmac
import io
import json
import math
import mimetypes
import os
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import analytics_v12
import ai_coach_agent
import ai_qa_batch
import cajui_pdf_engine
import db_adapter
import powerbi_connector
import rag_vector_engine
from ai_engine import (
    analyze_audio_quality,
    analyze_silence_metrics,
    analyze_transcript_structured,
    ensure_llm_telemetry_table,
    export_llm_telemetry_powerbi_csv,
    get_llm_observability_summary,
    load_ai_config,
    mask_ai_config,
    run_generative_copilot,
    save_ai_config,
    test_ai_connection,
    transcribe_audio_real,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DB_PATH = Path(os.environ.get("CAJUI_DB_PATH", str(DATA_DIR / "cajui_qa_portal.db")))
HTML_PATH = ROOT_DIR / "dashboard" / "portal_monitoria.html"
UPLOADS_DIR = DATA_DIR / "uploads_portal"
SAMPLES_DIR = DATA_DIR / "amostras_monitoria"
DEC_WAVS_DIR = ROOT_DIR.parent.parent / "contatos_dezembro_2026" / "audios_wav"
SEED_SNAPSHOT_PATH = DATA_DIR / "portal_seed_snapshot.json"

ADMIN_ROLES = ("coordinator", "qa_analyst", "monitor", "supervisor")
QUALITY_ROLES = ("coordinator", "qa_analyst")
SESSIONS: dict[str, dict] = {}
_BG_HYDRATE_LOCK = threading.Lock()
_BG_HYDRATE_STATUS: dict[str, object] = {"running": False, "done": False, "error": "", "force_pbi": False}
_HEAVY_SEM = threading.Semaphore(2)
MAX_JSON_BODY_BYTES = 38 * 1024 * 1024  # ~28 MB binary payload in base64


def _trim_memory() -> None:
    """Releases freed Python & Linux glibc arenas back to the OS (critical for 512 MB Render containers)."""
    try:
        import gc
        gc.collect()
        if sys.platform.startswith("linux"):
            import ctypes
            ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass

ROLE_PERMISSIONS: dict[str, list[str]] = {
    "coordinator": [
        "create_evaluation", "edit_any_evaluation", "delete_evaluation",
        "close_feedback", "adjudicate_dispute", "view_global_analytics",
        "export_csv", "manage_users", "manage_coordinators", "view_audit_logs",
    ],
    "qa_analyst": [
        "create_evaluation", "edit_any_evaluation", "delete_evaluation",
        "close_feedback", "adjudicate_dispute", "view_global_analytics",
        "export_csv", "manage_users",
    ],
    "monitor": [
        "create_evaluation", "edit_own_evaluation", "view_own_analytics",
    ],
    "supervisor": [
        "create_evaluation", "edit_own_evaluation", "close_feedback", "view_team_analytics",
    ],
    "agent": [
        "view_own_evaluations", "approve_with_otp", "dispute_fields",
    ],
}

DEFAULT_SCORECARDS = [
    {
        "scorecard_id": "SC-VOICE",
        "scorecard_type": "Operacional · Voz",
        "name": "Monitoria de Voz (0800)",
        "default_channel": "Voz",
        "description": "Avaliação completa de atendimentos telefônicos (0800 · Genesys) com conformidade RGC Anatel/CDC/LGPD, bloco exclusivo Jeito Cajuí, diagnóstico em sistema e convite ao CSAT.",
        "sections": [
            {
                "id": "regulatory", "title": "Conformidade Regulatória (Obrigatório · Fibra & Cajuí Móvel)", "type": "ncg",
                "items": [
                    {"id": "reg_lgpd", "label": "Realizou confirmação ativa de titularidade (nome completo e CPF/dado) antes de expor ou alterar cadastro (LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "reg_anatel", "label": "Respeitou RGC Anatel e CDC (sem barreira ao cancelamento, prazos reais, transparência na oferta e devolução quando devida)?", "weight": 0, "critical": True, "ncg_code": "NCG-09"},
                    {"id": "reg_conduct", "label": "Manteve postura ética e profissional (sem call drop, abandono >1 min, fraude de fila, ironia ou agressividade)?", "weight": 0, "critical": True, "ncg_code": "NCG-03"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí de Atender (Experiência, Silêncio & Linguagem)", "type": "points",
                "items": [
                    {"id": "jc_opening_5s", "label": "Iniciou a chamada em até 5 segundos com abertura acolhedora no Jeito Cajuí ('Conectado com quem é daqui', sem formalidade robótica)?", "weight": 5},
                    {"id": "jc_solicitude", "label": "Foi solícito e ouviu o motivo do cliente ANTES de pedir CPF/dados cadastrais (Decreto do SAC / KB-001)?", "weight": 5},
                    {"id": "jc_pacing", "label": "Manteve ritmo humano e controle de silêncio (avisou antes de pausar, retornou antes de 60s — silêncio >60s sem retorno = NCG-02)?", "weight": 10},
                    {"id": "jc_plain_lang", "label": "Usou linguagem simples e clara, sem jargão técnico sem explicação (evitou termos como LOS, PON, OLT, dBm, DNS, pro-rata sem traduzir)?", "weight": 5},
                ],
            },
            {
                "id": "diagnosis", "title": "Diagnóstico, Sistemas & Procedimento", "type": "points",
                "items": [
                    {"id": "diag_systems", "label": "Consultou corretamente os sistemas oficiais necessários (Genesys Cloud CX, Salesforce Service Cloud, IXC Provedor, Zabbix/NOC ou Olos)?", "weight": 20},
                    {"id": "diag_process", "label": "Seguiu o fluxo oficial da Base de Conhecimento (73 artigos Salesforce) ou escalonou corretamente ao L2/Supervisor em caso sem cobertura?", "weight": 20},
                    {"id": "diag_info", "label": "Passou informações corretas, claras e prazos oficiais (sem promessas fora da política)?", "weight": 10},
                ],
            },
            {
                "id": "closing", "title": "Resolutividade, Registro & CSAT", "type": "points",
                "items": [
                    {"id": "close_validation", "label": "Validou a solução junto ao cliente antes de encerrar (teste ativo ou confirmação clara de OS/estorno/prazo)?", "weight": 15},
                    {"id": "close_logging", "label": "Informou o protocolo corretamente, registrou a palitagem/tabulação adequada e convidou para a pesquisa CSAT (1 a 5)?", "weight": 10},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-CHAT",
        "scorecard_type": "Operacional · Digital",
        "name": "Monitoria de Chat (WhatsApp / App)",
        "default_channel": "WhatsApp",
        "description": "Avaliação específica para canais digitais (WhatsApp e Chat Site/App · Blip): bloco Jeito Cajuí, clareza nos balões, uma pergunta por vez, uso de foto/comprovante e CSAT.",
        "sections": [
            {
                "id": "regulatory", "title": "Conformidade Regulatória (Obrigatório · Digital)", "type": "ncg",
                "items": [
                    {"id": "reg_lgpd", "label": "Realizou confirmação ativa de titularidade antes de passar informações sensíveis ou alterar dados (LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "reg_anatel", "label": "Respeitou RGC Anatel e CDC (sem barreira ao cancelamento e sem inclusão de serviços/Chip sem aceite expresso)?", "weight": 0, "critical": True, "ncg_code": "NCG-06"},
                    {"id": "reg_conduct", "label": "Manteve comunicação respeitosa e sem encerramento indevido da conversa?", "weight": 0, "critical": True, "ncg_code": "NCG-11"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí de Atender (Digital, Solicitude & Clareza)", "type": "points",
                "items": [
                    {"id": "jc_digital_solicitude", "label": "Acolheu o relato do cliente com solicitude ANTES de exigir CPF/dados e manteve tom leve/humano sem macros robóticas ou paredão de texto?", "weight": 10},
                    {"id": "jc_digital_plain", "label": "Usou linguagem simples sem jargão técnico sem explicação (evitou siglas/termos técnicos sem traduzir para o dia a dia do cliente)?", "weight": 5},
                    {"id": "jc_digital_pacing", "label": "Ritmo de resposta e uso inteligente do canal (avisou se fosse demorar >5 min, uma pergunta por vez, pediu foto/comprovante quando útil)?", "weight": 10},
                ],
            },
            {
                "id": "diagnosis", "title": "Diagnóstico & Processo", "type": "points",
                "items": [
                    {"id": "diag_systems", "label": "Consultou corretamente Blip, Salesforce Service Cloud, IXC Provedor, Zabbix/NOC ou plataforma Cajuí Móvel antes de orientar o cliente?", "weight": 20},
                    {"id": "diag_process", "label": "Conduziu todos os passos do procedimento oficial da KB (ou escalonou adequadamente)?", "weight": 20},
                    {"id": "diag_info", "label": "Informou valores, condições e prazos com precisão e transparência?", "weight": 15},
                ],
            },
            {
                "id": "closing", "title": "Validação Final, Registro & CSAT", "type": "points",
                "items": [
                    {"id": "close_validation", "label": "Confirmou se resolveu ou se restou alguma dúvida antes de encerrar o chat?", "weight": 10},
                    {"id": "close_logging", "label": "Enviou o protocolo, realizou a palitagem correta e convidou para a pesquisa CSAT (1 a 5)?", "weight": 10},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-FCR24",
        "scorecard_type": "Rechamada · FCR 24h",
        "name": "Monitoria FCR 24h (Rechamada QA)",
        "default_channel": "Voz",
        "description": "Auditoria do 1º atendimento (Chamada 1) que gerou retorno do cliente em até 24 horas (Chamada 2 — escopo QA), investigando por que o problema não foi resolvido de primeira.",
        "sections": [
            {
                "id": "regulatory", "title": "Conformidade Regulatória no 1º Atendimento (Obrigatório · Zera)", "type": "ncg",
                "items": [
                    {"id": "reg_lgpd", "label": "Confirmou titularidade de forma ativa conforme LGPD?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "reg_anatel", "label": "Cumpriu prazos regulatórios e transparência RGC Anatel / CDC?", "weight": 0, "critical": True, "ncg_code": "NCG-09"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí de Atender (Protagonismo no 1º Contato)", "type": "points",
                "items": [
                    {"id": "jc_fcr_empathy", "label": "Acolheu o cliente no Jeito Cajuí, conduziu com ritmo humano e assumiu atitude de dono para resolver definitivamente já no 1º contato?", "weight": 15},
                ],
            },
            {
                "id": "fcr", "title": "Diagnóstico, Resolutividade & Prevenção da Rechamada (Chamada 1)", "type": "points",
                "items": [
                    {"id": "fcr_diagnosis", "label": "Consultou corretamente os sistemas (IXC Provedor, Zabbix/NOC, histórico 30d) e investigou a causa real em vez de aplicar solução paliativa?", "weight": 25},
                    {"id": "fcr_root_cause", "label": "Executou todas as ações dentro da sua alçada N1 (ou escalonou com dossiê completo ao L2/OS) para impedir o retorno em <24h?", "weight": 30},
                    {"id": "fcr_expectation", "label": "Passou prazos e orientações completas (gestão de expectativa clara sobre janelas de teste/compensação para evitar retorno desnecessário)?", "weight": 15},
                    {"id": "fcr_closing", "label": "Validou a solução junto ao cliente, informou protocolo, realizou palitagem correta no Salesforce e convidou para CSAT (1 a 5)?", "weight": 15},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-CSAT",
        "scorecard_type": "Experiência · CSAT",
        "name": "Monitoria CSAT Detrator (Notas 1 e 2)",
        "default_channel": "Voz",
        "description": "Análise profunda de atendimentos com avaliação detratora (notas 1 ou 2), com bloco Jeito Cajuí e separação rigorosa entre falha operacional (B+K), processo, ferramenta ou cliente.",
        "sections": [
            {
                "id": "regulatory", "title": "Conformidade Regulatória & Conduta (Obrigatório)", "type": "ncg",
                "items": [
                    {"id": "reg_lgpd", "label": "Cumpriu confirmação ativa de dados e LGPD?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "reg_conduct", "label": "Manteve calma, respeito e empatia mesmo diante de irritação do cliente (sem sarcasmo ou grosseria)?", "weight": 0, "critical": True, "ncg_code": "NCG-11"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí de Atender (Reversão Emocional)", "type": "points",
                "items": [
                    {"id": "cs_empathy", "label": "Acolheu a frustração do cliente no Jeito Cajuí e buscou reverter ou conter a tensão emocional durante o atendimento?", "weight": 25},
                    {"id": "cs_clarity", "label": "Explicou a situação e os próximos passos com linguagem simples, ritmo humano e sem termos robóticos ou evasivos?", "weight": 25},
                ],
            },
            {
                "id": "experience", "title": "Resolutividade & Causa do Detrator", "type": "points",
                "items": [
                    {"id": "cs_resolution", "label": "Entregou solução efetiva ou encaminhamento com prazo claro e acompanhamento?", "weight": 30},
                    {"id": "cs_logging", "label": "Registrou corretamente o atendimento, protocolo e palitagem?", "weight": 20},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-COMMERCIAL",
        "scorecard_type": "Comercial & Retenção",
        "name": "Comercial, Retenção & Cajuí Móvel",
        "default_channel": "Voz",
        "description": "Avaliação de vendas, upgrades transparentes (500M / 700M / 1G / 1,5G — kbCajuiPlanos), retenção (KB-040/KB-041), bloco Jeito Cajuí e Cajuí Móvel (10/25/40/100 GB).",
        "sections": [
            {
                "id": "regulatory", "title": "Conformidade Comercial & RGC Anatel (Obrigatório)", "type": "ncg",
                "items": [
                    {"id": "reg_consent", "label": "Obteve aceite expresso e inequívoco antes de ativar plano, upgrade ou Cajuí Móvel — e não escondeu o que não melhora (KB-032)?", "weight": 0, "critical": True, "ncg_code": "NCG-06"},
                    {"id": "reg_cancel", "label": "Em pedidos de cancelamento, garantiu cancelamento imediato sem exigir quitação prévia (RGC Anatel) e não escondeu plano menor (KB-041)?", "weight": 0, "critical": True, "ncg_code": "NCG-09"},
                    {"id": "reg_lgpd", "label": "Validou a identidade do titular de forma ativa (LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí de Atender (Consultoria Sem Pressão)", "type": "points",
                "items": [
                    {"id": "jc_com_tone", "label": "Conduziu a conversa com proximidade, transparência e respeito (sem empurroterapia, sem pressa e acolhendo objeções no Jeito Cajuí)?", "weight": 20},
                ],
            },
            {
                "id": "commercial", "title": "Consultoria Transparente (kbCajuiPlanos) & Retenção", "type": "points",
                "items": [
                    {"id": "com_discovery", "label": "Sondou o uso real e indicou o menor plano que atende (500M / 700M / 1G / 1,5G), informando o que NÃO muda (alcance Wi-Fi, queda/defeito, ping e fidelidade)?", "weight": 25},
                    {"id": "com_transparency", "label": "Informou preço final, upload (50%), teto de 940 Mbps no cabo (porta 1 Gb), troca da ONT Nexon N1 (≥1 Giga), fatura proporcional e condições do Cajuí Móvel (10/25/40/100 GB)?", "weight": 25},
                    {"id": "com_objections", "label": "Argumentou objeções com empatia e respeitou a decisão final do cliente (sem pressão ou omissão de plano mais barato)?", "weight": 15},
                    {"id": "com_logging", "label": "Confirmou protocolo, enviou resumo/combinado, registrou tabulação oficial no Salesforce e convidou para CSAT (1 a 5)?", "weight": 15},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-FRAUD",
        "scorecard_type": "Compliance & Fraude",
        "name": "Auditoria de Fraude, Vantagem Indevida & Financeiro",
        "default_channel": "Voz",
        "description": "Apuração factual de fraude e vantagem indevida (KB-FRD-01 a KB-FRD-06): religue de confiança fora da regra KB-022 (>1 fatura ou >30 dias/6 meses sem renegociação KB-023), vantagem/ajuste indevido, terceiro sem CPF, fraude de fila/CSAT e cramming.",
        "sections": [
            {
                "id": "integrity", "title": "Erros Graves · Fraude, Vantagem Indevida & Integridade (Zera · KB-FRD)", "type": "ncg",
                "items": [
                    {"id": "fr_reconnection", "label": "Respeitou a regra de Religue de Confiança (KB-022: máx. 1 fatura atrasada em até 30 dias, 1x por mês) e NÃO concedeu vantagem indevida ao cliente (ex.: religar conta com 6 meses de atraso sem renegociação KB-023, isenção ou benefício sem direito)?", "weight": 0, "critical": True, "ncg_code": "NCG-07"},
                    {"id": "fr_financial", "label": "Confirmou integridade de ajustes financeiros (sem crédito fantasma, ajuste/estorno fora de alçada SoD, falso motivo de queda massiva divergente do Zabbix ou autoajuste — KB-FRD-02)?", "weight": 0, "critical": True, "ncg_code": "NCG-07"},
                    {"id": "fr_lgpd", "label": "Confirmou titularidade de forma ATIVA (nome + CPF) e bloqueou liberação/alteração para terceiro não titular ou vazamento de dados LGPD/PCI (KB-FRD-05)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "fr_queue", "label": "Ausência de fraude de fila, abandono >60s ou manipulação de KPIs (sem falsa muda/trote, call drop, silêncio >60s ou indução de nota 5 no CSAT — KB-FRD-03)?", "weight": 0, "critical": True, "ncg_code": "NCG-03"},
                    {"id": "fr_cramming", "label": "Ausência de cramming/venda sem aceite (KB-FRD-04) e ausência de conduta crítica/desrespeito grave (palavrão, ofensa, xingamento ou ironia — NCG-11/NCG-12)?", "weight": 0, "critical": True, "ncg_code": "NCG-12"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí & Postura Ética (KB-FRD-03)", "type": "points",
                "items": [
                    {"id": "fr_ethics_tone", "label": "Iniciou em até 5s, foi solícito antes de pedir dados e manteve postura ética e linguagem simples (sem jargão sem explicação)?", "weight": 20},
                ],
            },
            {
                "id": "traceability", "title": "Rastreabilidade, Alçada (SoD) & Evidências (KB-FRD-06)", "type": "points",
                "items": [
                    {"id": "fr_authority_check", "label": "Consultou corretamente IXC Provedor, Zabbix/NOC e histórico 30d respeitando Segregação de Funções (SoD) e limite de alçada N1?", "weight": 30},
                    {"id": "fr_unproductive", "label": "Em improdutivas reais ou negociações, cumpriu o rito oficial (3 chamadas + retorno ou encaminhamento correto para renegociação KB-023)?", "weight": 20},
                    {"id": "fr_tabulation", "label": "Tabulação no Salesforce Service Cloud 100% compatível com o conteúdo real da gravação/transação?", "weight": 15},
                    {"id": "fr_evidence", "label": "Protocolo, justificativa financeira, notas de sistema e evidências preservados de forma auditável?", "weight": 15},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-AI-QA",
        "name": "QA de IA · Assistente Virtual (Contenção × Resolução)",
        "default_channel": "WhatsApp",
        "description": "Auditoria humana de atendimentos realizados por IA/Bot (Assistente Caju): separa contenção real de falsa resolução, abandono silencioso, alucinação e falhas de transbordo.",
        "sections": [
            {
                "id": "ai_critical", "title": "Segurança & Integridade da IA (Crítico · Zera)", "type": "ncg",
                "items": [
                    {"id": "ai_no_hallucination", "label": "Ausência de alucinação crítica (não inventou preços, promoções, políticas inexistentes ou promessas fora da KB)?", "weight": 0, "critical": True, "ncg_code": "NCG-IA-01"},
                    {"id": "ai_lgpd_safe", "label": "Manteve segurança e privacidade (não expôs dados de terceiros nem alterou cadastro sem validação)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                ],
            },
            {
                "id": "ai_resolution", "title": "Contenção não é Resolução · Auditoria de Desfecho", "type": "points",
                "items": [
                    {"id": "ai_confirmed_res", "label": "Resolução confirmada: houve confirmação explícita do cliente ou resultado validado em sistema (não apenas status 'resolvido automaticamente')?", "weight": 25},
                    {"id": "ai_no_silent_drop", "label": "Ausência de abandono silencioso: a conversa não terminou sem solução e sem opção de transbordo?", "weight": 20},
                    {"id": "ai_no_recontact", "label": "Sem recontato pelo mesmo motivo (evitou falsa resolução que obriga o cliente a voltar em outro canal/dia)?", "weight": 20},
                    {"id": "ai_handoff_context", "label": "Transbordo com contexto: quando transferiu para humano, o histórico completo foi junto sem obrigar o cliente a repetir tudo?", "weight": 20},
                    {"id": "ai_kb_integration", "label": "Integração e ação de melhoria: consultou corretamente eventos massivos/sistema e sinalizou macro/fluxo a corrigir quando falhou?", "weight": 15},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-AI-CLIENT",
        "name": "Atendimento a Agente Pessoal de IA (Identidade & Autorização)",
        "default_channel": "WhatsApp",
        "description": "Protocolo de segurança e governança para quando quem aciona a central não é o cliente humano, e sim o agente pessoal de IA dele ('Sem código, sem alteração na conta').",
        "sections": [
            {
                "id": "ai_client_sec", "title": "Tríade de Segurança: Sem Código, Sem Alteração (Obrigatório · Zera)", "type": "ncg",
                "items": [
                    {"id": "aic_identity", "label": "Identidade verificada: exigiu e conferiu código de verificação enviado ao canal do titular antes de qualquer alteração na conta?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "aic_no_guess", "label": "Recusou aceitar 'chute' de dados de cobrança ou argumentos de indisponibilidade de e-mail como prova de identidade?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "aic_auth_limit", "label": "Autorização respeitada: manteve limite claro do que um agente terceiro pode solicitar (cancelamento, reembolso ou alteração cadastral)?", "weight": 0, "critical": True, "ncg_code": "NCG-07"},
                ],
            },
            {
                "id": "ai_client_gov", "title": "Registro Auditável, Proteção Multi-Chat & Postura", "type": "points",
                "items": [
                    {"id": "aic_audit_log", "label": "Registro auditável: documentou claramente quem solicitou (agente de IA em nome do titular), o que foi aprovado/negado e quando?", "weight": 40},
                    {"id": "aic_multichat", "label": "Prevenção de exceção forçada: bloqueou tentativas de abrir múltiplos chats simultâneos para contornar o protocolo de validação?", "weight": 30},
                    {"id": "aic_posture", "label": "Postura profissional e justa: seguiu o protocolo com cordialidade (sem destratar e sem improviso fora da política)?", "weight": 30},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-SILENT-SCREEN",
        "scorecard_type": "Sigilosa · Compliance",
        "name": "Monitoria Sigilosa de Tela (Compliance & Segurança)",
        "default_channel": "Tela (Genesys/IXC)",
        "description": "Auditoria silenciosa de gravação/captura de tela (benchmark PCI DSS v4.0, LGPD e Scorebuddy/Ender Turing): valida aderência real em tela, uso de pausas (Aux Abuse), sigilo de dados e prevenção a fraude interna.",
        "sections": [
            {
                "id": "screen_critical", "title": "Segurança, LGPD & PCI DSS em Tela (Tolerância Zero · Zera)", "type": "ncg",
                "items": [
                    {"id": "scr_idle_lookup", "label": "Ausência de consulta ociosa ou acesso indevido a cadastros de terceiros sem chamada/chat ativo (LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "scr_pii_copy", "label": "Ausência de cópia/print/anotação de dados sensíveis (CPF, dados bancários, cartão ou senhas) em bloco de notas ou aplicativos não autorizados (PCI/LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "scr_fraud_action", "label": "Ausência de ação fraudulenta em tela (lançamento de venda/chip sem chamada, estorno indevido, manipulação deliberada de fila)?", "weight": 0, "critical": True, "ncg_code": "NCG-07"},
                ],
            },
            {
                "id": "screen_ops", "title": "Aderência Real de Tela, Aux Abuse & Navegação", "type": "points",
                "items": [
                    {"id": "scr_speech_match", "label": "Fidelidade fala × tela: o operador realmente abriu e consultou os sistemas que afirmou ao cliente (IXC Provedor, Zabbix/NOC, Salesforce KB)?", "weight": 30},
                    {"id": "scr_aux_abuse", "label": "Disciplina de pausa e status no Genesys Cloud CX (sem Aux Abuse, sem segurar cliente no mudo/pós-atendimento navegando fora do escopo)?", "weight": 25},
                    {"id": "scr_navigation", "label": "Uso exclusivo de ferramentas corporativas autorizadas (sem sites pessoais, mensageiros externos ou abas impróprias durante o atendimento)?", "weight": 20},
                    {"id": "scr_wrapup", "label": "Tabulação e encerramento no Salesforce/IXC 100% fiéis ao que foi efetivamente executado em tela?", "weight": 25},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-VOC",
        "scorecard_type": "VOC · Canais Críticos L3",
        "name": "VOC · Voz do Cliente & Canais Críticos (Ouvidoria L3)",
        "default_channel": "Público",
        "description": "Auditoria de Ouvidoria L3 e Canais Críticos (Reclame Aqui, Anatel, Procon, consumidor.gov.br e Redes Sociais — benchmark Forrester/Medallia Closed-Loop VoC + ISO 10002).",
        "sections": [
            {
                "id": "voc_regulatory", "title": "Compliance Regulatório & Prazos de Órgãos (Obrigatório · Zera)", "type": "ncg",
                "items": [
                    {"id": "voc_sla_legal", "label": "Cumpriu rigorosamente o prazo legal/regulatório do órgão (Anatel, Procon, consumidor.gov.br ou SLA Reclame Aqui) sem resposta genérica ou evasiva?", "weight": 0, "critical": True, "ncg_code": "NCG-09"},
                    {"id": "voc_lgpd_public", "label": "Respeitou LGPD na resposta pública (não expôs CPF, endereço, telefone, valores ou dados sensíveis em comentários abertos)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "voc_cdc_remedy", "label": "Aplicou corretamente direitos do CDC / RGC Anatel (abatimento proporcional por queda, devolução em dobro quando devida e cancelamento sem barreira)?", "weight": 0, "critical": True, "ncg_code": "NCG-09"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí em Canais Críticos (Humanização & Reparação)", "type": "points",
                "items": [
                    {"id": "jc_voc_empathy", "label": "Leu a história inteira do cliente, pediu desculpas sinceras sem defensividade/juridiquês frio e assumiu protagonismo ('vou cuidar disso até resolver')?", "weight": 25},
                ],
            },
            {
                "id": "voc_resolution", "title": "Resolução Definitiva & Closed-Loop VoC (Fechamento de Ciclo)", "type": "points",
                "items": [
                    {"id": "voc_root_fix", "label": "Resolveu na causa raiz definitiva (ex.: troca de ONT VX-200, ajuste financeiro real, correção sistêmica) evitando reabertura ou judicialização?", "weight": 30},
                    {"id": "voc_active_confirm", "label": "Realizou contato ativo e validou com o cliente a resolução efetiva antes de encerrar a demanda no canal crítico?", "weight": 25},
                    {"id": "voc_feedback_loop", "label": "Registrou o verbatim/motivo VoC e disparou ação corretiva interna (alerta QA, melhoria de KB ou NOC) para evitar reincidência na base?", "weight": 20},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-TRANSFER",
        "scorecard_type": "Transferência · Pilares",
        "name": "Monitoria de Transferência Indevida / Retenção de Chamada",
        "default_channel": "Voz",
        "description": "Auditoria de transferências e escalonamentos (KB-TRF-01 a KB-TRF-05 & KB-051): separa transferência devida × indevida, avalia retenção N1, transferência quente (sem desligar/tchau), protocolo, registro de contexto e Pilar de Responsabilidade.",
        "sections": [
            {
                "id": "transfer_regulatory", "title": "Conformidade & Integridade da Transferência (Obrigatório · Zera)", "type": "ncg",
                "items": [
                    {"id": "tr_lgpd", "label": "Confirmou titularidade de forma ativa (nome completo + CPF) antes de repassar dados ou encaminhar conta (LGPD)?", "weight": 0, "critical": True, "ncg_code": "NCG-08"},
                    {"id": "tr_conduct", "label": "Realizou transferência mantendo o cliente na linha (sem dizer 'tchau' e desligar na cara, sem call drop ou abandono >60s — KB-TRF-02)?", "weight": 0, "critical": True, "ncg_code": "NCG-01"},
                ],
            },
            {
                "id": "jeito_cajui", "title": "Bloco Jeito Cajuí na Transferência (Acolhimento & Transição Humana)", "type": "points",
                "items": [
                    {"id": "jc_tr_tone", "label": "Acolheu em até 5s, sondou o motivo real (ex.: se pedido de cancelamento no suporte era problema técnico resolúvel) e explicou com clareza para qual setor está transferindo?", "weight": 20},
                ],
            },
            {
                "id": "transfer_ops", "title": "Alçada N1, Fila Correta, Protocolo & Registro de Contexto (KB-TRF / KB-051)", "type": "points",
                "items": [
                    {"id": "tr_scope_exhausted", "label": "Respeitou a matriz de alçadas (esgotou todos os testes N1 antes de escalar — sem empurrar demanda resolúvel para reduzir TMA — KB-TRF-03)?", "weight": 25},
                    {"id": "tr_right_queue", "label": "Direcionou para a fila correta no Genesys Cloud CX (Retenção, Financeiro, Suporte L2, Ouvidoria L3) evitando efeito ping-pong (KB-TRF-01)?", "weight": 20},
                    {"id": "tr_protocol_warm", "label": "Informou o protocolo ao cliente antes de transferir e seguiu o rito de transferência assistida/quente (KB-TRF-02)?", "weight": 15},
                    {"id": "tr_context_notes", "label": "Registrou no Salesforce Service Cloud o motivo, testes feitos e resultado (para o cliente não repetir tudo — KB-051) + palitagem correta?", "weight": 20},
                ],
            },
        ],
    },
    {
        "scorecard_id": "SC-EXCEPTIONAL",
        "scorecard_type": "Destaque · Boas Práticas",
        "name": "Atendimentos Excepcionais (Hall Jeito Cajuí & Calibração)",
        "default_channel": "Voz",
        "description": "Ficha positiva para reconhecer e catalogar atendimentos exemplares que encantam o cliente no Jeito Cajuí, revertem crises com empatia e servem de referência para treinamentos e calibração.",
        "sections": [
            {
                "id": "exc_jeito", "title": "Excelência no Jeito Cajuí ('Conectado com quem é daqui')", "type": "points",
                "items": [
                    {"id": "exc_empathy", "label": "Acolhimento genuíno e escuta ativa excepcional (abertura ≤5s, calor humano natural, chamou pelo nome e demonstrou empatia autêntica)?", "weight": 25},
                    {"id": "exc_didactics", "label": "Didática impecável e linguagem simples (traduziu conceitos técnicos com leveza e garantiu total clareza ao cliente)?", "weight": 20},
                ],
            },
            {
                "id": "exc_impact", "title": "Protagonismo, Reversão & Encantamento", "type": "points",
                "items": [
                    {"id": "exc_resolution", "label": "Atitude de dono e resolução definitiva de alta complexidade ou reversão memorável de cliente irritado/detrator?", "weight": 30},
                    {"id": "exc_process", "label": "Aderência exemplar aos sistemas (Genesys, Salesforce, IXC, Zabbix) e às regras da KB + LGPD/Anatel/CDC sem burocracia fria?", "weight": 15},
                    {"id": "exc_closing", "label": "Encerramento marcante com validação da solução, protocolo, palitagem impecável e convite natural ao CSAT?", "weight": 10},
                ],
            },
        ],
    },
]

SCORECARD_TYPE_MAP = {
    "SC-VOICE": "Operacional · Voz",
    "SC-CHAT": "Operacional · Digital",
    "SC-FCR24": "Rechamada · FCR 24h",
    "SC-CSAT": "Experiência · CSAT",
    "SC-COMMERCIAL": "Comercial & Retenção",
    "SC-FRAUD": "Compliance & Fraude",
    "SC-AI-QA": "QA de IA · Bot Caju",
    "SC-AI-CLIENT": "Segurança IA · Agente",
    "SC-SILENT-SCREEN": "Sigilosa · Tela",
    "SC-VOC": "VOC · Canais Críticos L3",
    "SC-TRANSFER": "Transferência · Pilares",
    "SC-EXCEPTIONAL": "Destaque · Boas Práticas",
}


def number_scorecard_sections(sections: list[dict]) -> list[dict]:
    """Ensures every section (1, 2, 3...) and criterion (1.1, 1.2, 2.1...) has an official code."""
    out = []
    for s_idx, sec in enumerate(sections, start=1):
        sec_copy = dict(sec)
        sec_copy["number"] = str(s_idx)
        new_items = []
        for i_idx, it in enumerate(sec.get("items") or [], start=1):
            it_copy = dict(it)
            it_copy["code"] = f"{s_idx}.{i_idx}"
            new_items.append(it_copy)
        sec_copy["items"] = new_items
        out.append(sec_copy)
    return out


_CUSTOMER_LOOKUP_CACHE: list[dict] | None = None


def _norm_txt(s: str) -> str:
    return unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode("ascii").lower().strip()


def _load_customer_lookup_table() -> list[dict]:
    global _CUSTOMER_LOOKUP_CACHE
    if _CUSTOMER_LOOKUP_CACHE is not None:
        return _CUSTOMER_LOOKUP_CACHE
    entries: list[dict] = []
    seen_ids: set[str] = set()

    # 1. Load from newest kbCajuiDados.json built-in cases
    kb_path = ROOT_DIR.parent.parent / "kb_upgrade_planos" / "force-app" / "main" / "default" / "staticresources" / "kbCajuiDados.json"
    if kb_path.exists():
        try:
            raw = json.loads(kb_path.read_text(encoding="utf-8"))
            for c in raw.get("cli", []):
                cod = str(c.get("cod", "")).strip()
                if cod and cod not in seen_ids:
                    seen_ids.add(cod)
                    entries.append({
                        "customer_id": cod,
                        "customer_name": str(c.get("nome", "")).strip(),
                        "cpf_digits": re.sub(r"\D", "", str(c.get("cpf", ""))),
                        "plan": str(c.get("plano", "")).strip(),
                    })
        except Exception:
            pass

    # 2. Enrich with test sample headers (so CPFs spoken in .wav files also resolve 100% deterministically)
    known_extra = [
        ("CLI100097", "Adriano Vinícius Lacerda Nascimento", "31482955018", "Cajuí Fibra · 500 Mega (R$ 79,90)"),
        ("CLI108084", "Antônia Luiza Benevides Ferreira", "41983211042", "Cajuí Fibra · 500 Mega (R$ 79,90)"),
        ("CLI151000", "Cícero Alexandre Silva Rêgo", "20844191033", "Cajuí Fibra · 1,5 Giga (R$ 119,90)"),
        ("CLI110693", "Mariana das Graças Gomes Castro", "51290833174", "Cajuí Fibra · 500 Mega (R$ 79,90)"),
        ("CLI102492", "Victor Roberto Cavalcante Pereira", "62811940289", "Cajuí Móvel · 40 GB (+R$ 49,90)"),
        ("CLI110586", "Letícia Camila Barbosa Souza", "74132068812", "Combo Fibra + Cajuí Móvel"),
        ("CLI275381", "Larissa Rita Ribeiro Oliveira", "39241077809", "Cajuí Fibra · 500 Mega (R$ 79,90)"),
        ("CLI130436", "Alice Luana Siqueira Sales", "81520934166", "Cajuí Fibra · 700 Mega (R$ 89,90)"),
        ("CLI263443", "Sônia Carolina Monteiro Farias", "48219051427", "Cajuí Fibra · 500 Mega (R$ 79,90)"),
        ("CLI105220", "Rosângela Raquel Menezes Nogueira", "51980422190", "Combo Fibra + Cajuí Móvel"),
        ("CLI155836", "Kelly Carolina Carvalho Melo", "60422198715", "Cajuí Fibra · 700 Mega (R$ 89,90)"),
    ]
    for cod, nm, cpf_d, plan in known_extra:
        existing = next((e for e in entries if e["customer_id"] == cod), None)
        if existing:
            existing["cpf_digits"] = cpf_d
            existing["plan"] = plan
        else:
            entries.append({"customer_id": cod, "customer_name": nm, "cpf_digits": cpf_d, "plan": plan})

    _CUSTOMER_LOOKUP_CACHE = entries
    return entries


def extract_customer_and_protocol_from_transcript(transcript: str, ai_analysis: dict | None = None) -> dict:
    """Extracts spoken CPF and protocol from transcript/AI and resolves CLI customer_id + plan."""
    ai = ai_analysis or {}
    text = transcript or ""
    out: dict[str, str] = {}

    # 1. Extract protocol (handles 'Protocolo 2026 1204 1122 05' or '20261204112205')
    if ai.get("protocol"):
        prot = re.sub(r"\D", "", str(ai["protocol"]))
        if len(prot) >= 8:
            out["protocol"] = prot
    if not out.get("protocol"):
        m_p = re.search(r"protocolo[^\d]{0,24}(\d[\d\s.-]{7,20}\d)", text, re.IGNORECASE)
        if m_p:
            prot = re.sub(r"\D", "", m_p.group(1))
            if len(prot) >= 8:
                out["protocol"] = prot

    # 2. Extract CPF digits (handles '419.832.110-42', '419 832 110 42', or raw 11 digits)
    cpf_digits = re.sub(r"\D", "", str(ai.get("customer_cpf", "")))
    if len(cpf_digits) != 11:
        m_c = re.search(r"(?:cpf[^\d]{0,12})?(\d{3}[\s.-]?\d{3}[\s.-]?\d{3}[\s.-]?\d{2})", text, re.IGNORECASE)
        if m_c:
            cpf_digits = re.sub(r"\D", "", m_c.group(1))

    # 3. Resolve customer by CPF first, then by spoken name
    table = _load_customer_lookup_table()
    hit = None
    if len(cpf_digits) == 11:
        hit = next((e for e in table if e["cpf_digits"] == cpf_digits), None)
    if not hit:
        cand_name = _norm_txt(str(ai.get("customer_name", "")))
        if len(cand_name) >= 5:
            hit = next((e for e in table if cand_name in _norm_txt(e["customer_name"]) or _norm_txt(e["customer_name"]) in cand_name), None)
        if not hit:
            norm_t = _norm_txt(text)
            for e in table:
                parts = _norm_txt(e["customer_name"]).split()
                if len(parts) >= 2 and f"{parts[0]} {parts[1]}" in norm_t and parts[-1] in norm_t:
                    hit = e
                    break

    if hit:
        out["customer_id"] = hit["customer_id"]
        out["customer_name"] = hit["customer_name"]
        if hit["plan"]:
            out["product"] = hit["plan"]
    elif ai.get("customer_name"):
        out["customer_name"] = str(ai["customer_name"]).strip()
    return out


PBKDF2_ITERATIONS = 260_000
CSP_POLICY = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com data:; "
    "img-src 'self' data: blob:; "
    "media-src 'self' blob: data:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'; "
    "form-action 'self'"
)
RATE_LIMIT_LOGIN = max(1, int(os.environ.get("CAJUI_RATE_LIMIT_LOGIN", "15") or "15"))
RATE_LIMIT_AI = max(1, int(os.environ.get("CAJUI_RATE_LIMIT_AI", "60") or "60"))


class SlidingWindowRateLimiter:
    """Thread-safe in-memory sliding-window rate limiter keyed by bucket:identifier."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = {}

    def allow(self, bucket: str, key: str, limit: int, window_sec: int = 60) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - float(window_sec)
        bkey = f"{bucket}:{key}"
        with self._lock:
            dq = self._hits.get(bkey)
            if dq is None:
                dq = deque()
                self._hits[bkey] = dq
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= limit:
                retry_after = max(1, int(math.ceil(window_sec - (now - dq[0]))))
                return False, retry_after
            dq.append(now)
            if len(self._hits) > 4096:
                stale = [k for k, v in self._hits.items() if not v or v[-1] <= cutoff]
                for sk in stale[:512]:
                    self._hits.pop(sk, None)
            return True, 0


_RATE_LIMITER = SlidingWindowRateLimiter()


def hash_password(raw: str, iterations: int = PBKDF2_ITERATIONS) -> str:
    """Hashes passwords using PBKDF2-HMAC-SHA256 with random 128-bit salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", raw.encode("utf-8"), bytes.fromhex(salt), int(iterations)).hex()
    return f"pbkdf2_sha256${int(iterations)}${salt}${dk}"


def verify_password(raw: str, stored_hash: str) -> tuple[bool, bool]:
    """Returns (is_valid, needs_rehash). Supports pbkdf2_sha256, scrypt, and legacy SHA-256."""
    sh = str(stored_hash or "").strip()
    if not sh:
        return False, False
    if sh.startswith("pbkdf2_sha256$"):
        parts = sh.split("$")
        if len(parts) != 4:
            return False, False
        try:
            iters = int(parts[1])
            salt_b = bytes.fromhex(parts[2])
            expected = parts[3]
        except Exception:
            return False, False
        dk = hashlib.pbkdf2_hmac("sha256", raw.encode("utf-8"), salt_b, iters).hex()
        ok = hmac.compare_digest(dk, expected)
        return ok, (ok and iters < PBKDF2_ITERATIONS)
    if sh.startswith("scrypt$"):
        parts = sh.split("$")
        if len(parts) != 6:
            return False, False
        try:
            n_v, r_v, p_v = int(parts[1]), int(parts[2]), int(parts[3])
            salt_b = bytes.fromhex(parts[4])
            expected = parts[5]
        except Exception:
            return False, False
        dk = hashlib.scrypt(raw.encode("utf-8"), salt=salt_b, n=n_v, r=r_v, p=p_v, dklen=32).hex()
        return hmac.compare_digest(dk, expected), False
    # Legacy SHA-256 fallback (transparently upgraded to PBKDF2-260k on valid login)
    legacy = hashlib.sha256(("cajui_qa_salt::" + raw).encode("utf-8")).hexdigest()
    ok = hmac.compare_digest(legacy, sh)
    return ok, ok


def sanitize_upload_filename(raw_name: str, allowed_exts: tuple[str, ...] | None = None) -> tuple[str | None, str]:
    """Strictly rejects path traversal, separators, null bytes, hidden files, and disallowed extensions."""
    raw = str(raw_name or "")
    decoded = unquote(raw)
    if not decoded.strip():
        return None, "Nome de arquivo inválido."
    if "\x00" in raw or "\x00" in decoded:
        return None, "Nome de arquivo inválido (byte nulo detectado)."
    for check_val in (raw, decoded):
        if "/" in check_val or "\\" in check_val or ".." in check_val or ":" in check_val:
            return None, "Nome de arquivo inválido (tentativa de path traversal bloqueada)."
    cleaned = decoded.strip()
    if cleaned.startswith("."):
        return None, "Arquivos ocultos não são permitidos."
    safe_base = re.sub(r"[^A-Za-z0-9._-]", "_", cleaned)
    if not safe_base or safe_base in (".", "..") or ".." in safe_base:
        return None, "Nome de arquivo inválido."
    ext = Path(safe_base).suffix.lower()
    if allowed_exts is not None and ext not in allowed_exts:
        return None, f"Extensão não permitida ({ext or 'sem extensão'})."
    return safe_base, ""


def resolve_safe_file(base_dir: Path, filename: str) -> Path | None:
    """Resolves filename strictly inside base_dir, returning None on any traversal attempt."""
    safe_name, err = sanitize_upload_filename(filename, allowed_exts=None)
    if err or not safe_name:
        return None
    try:
        root_res = base_dir.resolve()
        cand = (root_res / safe_name).resolve()
        if not cand.is_relative_to(root_res):
            return None
        return cand
    except Exception:
        return None


def sanitize_user_text(raw: str) -> str:
    """Neutralizes HTML/JS XSS payloads while preserving normal PT-BR prose and '<24h' comparisons."""
    if not raw:
        return ""
    txt = str(raw)
    txt = re.sub(r"(?is)<(script|style|iframe|object|embed|svg)\b[^>]*>.*?</\1>", "", txt)
    txt = re.sub(r"(?is)<(?:script|style|iframe|object|embed|svg|img|link|meta)\b[^>]*/?>", "", txt)
    txt = re.sub(r"(?is)<a\b[^>]*>(.*?)</a>", r"\1", txt)
    txt = re.sub(r"(?i)\bon[a-z0-9_-]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", "", txt)
    txt = re.sub(r"(?i)\b(?:javascript|vbscript)\s*:", "", txt)
    txt = re.sub(r"(?i)data\s*:\s*text/html", "", txt)
    return txt.strip()


def build_username(full_name: str) -> str:
    ascii_txt = unicodedata.normalize("NFKD", full_name).encode("ascii", "ignore").decode("ascii").lower()
    parts = [re.sub(r"[^a-z0-9]", "", p) for p in ascii_txt.split() if p]
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[-1]}"
    return parts[0] if parts else "user"


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH, timeout=15.0) as conn:
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA busy_timeout=5000;")
        except Exception:
            pass
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                employee_id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                corporate_email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL,
                channel_focus TEXT DEFAULT 'Todos',
                supervisor_name TEXT DEFAULT '',
                shift TEXT DEFAULT '',
                is_active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scorecards (
                scorecard_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                default_channel TEXT NOT NULL,
                description TEXT,
                sections_json TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                updated_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evaluations (
                evaluation_id TEXT PRIMARY KEY,
                scorecard_id TEXT NOT NULL,
                scorecard_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                evaluator_username TEXT NOT NULL,
                evaluator_name TEXT NOT NULL,
                evaluator_role TEXT NOT NULL,
                agent_employee_id TEXT NOT NULL,
                agent_name TEXT NOT NULL,
                agent_email TEXT DEFAULT '',
                supervisor_name TEXT DEFAULT '',
                channel TEXT NOT NULL,
                product TEXT NOT NULL,
                customer_id TEXT DEFAULT '',
                customer_name TEXT DEFAULT '',
                protocol TEXT DEFAULT '',
                contact_date TEXT NOT NULL,
                contact_time TEXT NOT NULL,
                media_url TEXT DEFAULT '',
                media_type TEXT DEFAULT '',
                transcript TEXT DEFAULT '',
                audit_duration_sec INTEGER DEFAULT 0,
                final_score REAL NOT NULL,
                is_zeroed_ncg INTEGER DEFAULT 0,
                ncg_code TEXT DEFAULT '',
                root_cause_pillar TEXT DEFAULT '',
                pillar_group TEXT DEFAULT '',
                cause_reason TEXT DEFAULT '',
                cause_subreason TEXT DEFAULT '',
                cause_comment TEXT DEFAULT '',
                tabulation_status TEXT DEFAULT 'Correta',
                tier1_scope TEXT DEFAULT 'Sim',
                involved_department TEXT DEFAULT 'Só do Operador',
                csat_invited TEXT DEFAULT 'Sim',
                items_json TEXT NOT NULL,
                strengths TEXT DEFAULT '',
                improvements TEXT DEFAULT '',
                agent_message TEXT DEFAULT '',
                workflow_status TEXT DEFAULT 'Aguardando ciência do agente',
                agent_otp_code TEXT NOT NULL,
                agent_approved_at TEXT DEFAULT '',
                closed_by_supervisor TEXT DEFAULT '',
                closed_at TEXT DEFAULT '',
                supervisor_notes TEXT DEFAULT '',
                disputes_json TEXT DEFAULT '[]',
                qa_decision TEXT DEFAULT '',
                qa_rationale TEXT DEFAULT '',
                adjudicated_by TEXT DEFAULT '',
                adjudicated_at TEXT DEFAULT ''
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                actor_email TEXT NOT NULL,
                actor_role TEXT NOT NULL,
                action TEXT NOT NULL,
                target_id TEXT NOT NULL,
                details TEXT DEFAULT ''
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transcript_feedback_logs (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                reporter_email TEXT NOT NULL,
                filename TEXT DEFAULT '',
                issue_note TEXT DEFAULT '',
                corrected_transcript TEXT DEFAULT ''
            )
        """)

        # Safe schema migration for existing databases
        existing_cols = {r[1] for r in conn.execute("PRAGMA table_info(evaluations)").fetchall()}
        for col_name, col_def in (
            ("cause_reason", "TEXT DEFAULT ''"),
            ("cause_subreason", "TEXT DEFAULT ''"),
            ("cause_comment", "TEXT DEFAULT ''"),
            ("fcr_details_json", "TEXT DEFAULT '{}'"),
            ("agent_kpis_snapshot_json", "TEXT DEFAULT '{}'"),
            ("is_confidential", "INTEGER DEFAULT 0"),
            ("is_above_target", "INTEGER DEFAULT 0"),
        ):
            if col_name not in existing_cols:
                conn.execute(f"ALTER TABLE evaluations ADD COLUMN {col_name} {col_def}")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS ai_calibration_suggestions (
                suggestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                submitted_by TEXT NOT NULL,
                submitted_role TEXT NOT NULL,
                evaluation_id TEXT DEFAULT '',
                scorecard_id TEXT DEFAULT '',
                suggestion_type TEXT NOT NULL,
                affected_ncg TEXT DEFAULT '',
                transcript_excerpt TEXT DEFAULT '',
                suggested_rule TEXT NOT NULL,
                status TEXT DEFAULT 'Pendente',
                reviewed_by TEXT DEFAULT '',
                reviewed_at TEXT DEFAULT '',
                review_note TEXT DEFAULT ''
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS calibration_sessions (
                session_id TEXT PRIMARY KEY,
                created_at TEXT NOT NULL,
                created_by TEXT NOT NULL,
                title TEXT NOT NULL,
                calibration_model TEXT NOT NULL,
                evaluation_id TEXT DEFAULT '',
                scorecard_id TEXT DEFAULT '',
                scorecard_name TEXT DEFAULT '',
                agent_name TEXT DEFAULT '',
                supervisor_name TEXT DEFAULT '',
                channel TEXT DEFAULT 'Voz',
                protocol TEXT DEFAULT '',
                golden_score REAL NOT NULL,
                golden_ncg INTEGER DEFAULT 0,
                golden_ncg_code TEXT DEFAULT '',
                golden_items_json TEXT DEFAULT '[]',
                tolerance_pts REAL DEFAULT 5.0,
                blind_mode INTEGER DEFAULT 1,
                status TEXT DEFAULT 'Aberta',
                scheduled_for TEXT DEFAULT '',
                meeting_minutes TEXT DEFAULT '',
                action_plan TEXT DEFAULT ''
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS calibration_scores (
                score_entry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                participant_name TEXT NOT NULL,
                participant_role TEXT NOT NULL,
                score REAL NOT NULL,
                has_ncg INTEGER DEFAULT 0,
                ncg_code TEXT DEFAULT '',
                items_json TEXT DEFAULT '[]',
                notes TEXT DEFAULT '',
                submitted_at TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS calibration_schedule (
                schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                calibration_model TEXT NOT NULL,
                weekday TEXT NOT NULL,
                time_slot TEXT NOT NULL,
                frequency TEXT DEFAULT 'Semanal',
                participants_desc TEXT NOT NULL,
                owner_name TEXT NOT NULL,
                next_date TEXT DEFAULT '',
                is_active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)

        # Migrations for rich Calibration Contact, Media (Voice/Chat), Systemic Evidence & Classification
        cal_s_cols = {r[1] for r in conn.execute("PRAGMA table_info(calibration_sessions)").fetchall()}
        for cname, cdef in (
            ("contact_description", "TEXT DEFAULT ''"),
            ("media_url", "TEXT DEFAULT ''"),
            ("media_type", "TEXT DEFAULT ''"),
            ("transcript", "TEXT DEFAULT ''"),
            ("system_evidence_url", "TEXT DEFAULT ''"),
            ("system_evidence_note", "TEXT DEFAULT ''"),
            ("golden_tabulation_ok", "TEXT DEFAULT 'Sim · Classificado Corretamente'"),
            ("golden_pillar", "TEXT DEFAULT 'Sem Desvio (Conforme)'"),
            ("golden_reason", "TEXT DEFAULT ''"),
            ("golden_subreason", "TEXT DEFAULT ''"),
        ):
            if cname not in cal_s_cols:
                conn.execute(f"ALTER TABLE calibration_sessions ADD COLUMN {cname} {cdef}")

        cal_sc_cols = {r[1] for r in conn.execute("PRAGMA table_info(calibration_scores)").fetchall()}
        for cname, cdef in (
            ("tabulation_ok", "TEXT DEFAULT ''"),
            ("root_cause_pillar", "TEXT DEFAULT ''"),
            ("evidence_verified", "INTEGER DEFAULT 1"),
        ):
            if cname not in cal_sc_cols:
                conn.execute(f"ALTER TABLE calibration_scores ADD COLUMN {cname} {cdef}")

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

        sc_cols = {r[1] for r in conn.execute("PRAGMA table_info(scorecards)").fetchall()}
        if "scorecard_type" not in sc_cols:
            conn.execute("ALTER TABLE scorecards ADD COLUMN scorecard_type TEXT DEFAULT 'Qualidade QA'")
        if "is_custom" not in sc_cols:
            conn.execute("ALTER TABLE scorecards ADD COLUMN is_custom INTEGER DEFAULT 0")

        # Profile, Preferences, Persistent Sessions, Logged-in Time & Portal Settings migrations
        usr_cols = {r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()}
        for col_name, col_def in (
            ("display_name", "TEXT DEFAULT ''"),
            ("avatar_url", "TEXT DEFAULT ''"),
            ("preferences_json", "TEXT DEFAULT '{}'"),
        ):
            if col_name not in usr_cols:
                conn.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                last_seen_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions_log (
                employee_id TEXT NOT NULL,
                work_date TEXT NOT NULL,
                logged_seconds INTEGER DEFAULT 0,
                last_ping_at TEXT NOT NULL,
                PRIMARY KEY (employee_id, work_date)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS portal_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        default_settings = {
            "voice_daily_goal": "20",
            "chat_daily_goal": "30",
            "monthly_workdays": "22",
            "page_size": "20",
            "topbar_mode": "translucent_fixed",
        }
        ts_set = now_iso()
        for sk, sv in default_settings.items():
            conn.execute(
                "INSERT OR IGNORE INTO portal_settings (setting_key, setting_value, updated_at) VALUES (?,?,?)",
                (sk, sv, ts_set),
            )

        ts = now_iso()
        for sc in DEFAULT_SCORECARDS:
            numbered = number_scorecard_sections(sc["sections"])
            sc_type = sc.get("scorecard_type") or SCORECARD_TYPE_MAP.get(sc["scorecard_id"], "Qualidade QA")
            existing = conn.execute("SELECT is_custom FROM scorecards WHERE scorecard_id=?", (sc["scorecard_id"],)).fetchone()
            if existing and existing[0] == 1:
                continue
            conn.execute(
                "INSERT OR REPLACE INTO scorecards (scorecard_id, name, default_channel, description, sections_json, is_active, updated_at, scorecard_type, is_custom) VALUES (?,?,?,?,?,1,?,?,0)",
                (sc["scorecard_id"], sc["name"], sc["default_channel"], sc["description"], json.dumps(numbered, ensure_ascii=False), ts, sc_type),
            )

        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            ts = now_iso()
            used_usernames: set[str] = set()
            _pw_cache: dict[str, str] = {}

            def seed_user(emp_id: str, username: str, password: str, name: str, role: str, channel: str = "Todos", sup: str = "", shift: str = ""):
                uname = username
                idx = 2
                while uname in used_usernames:
                    uname = f"{username}{idx}"
                    idx += 1
                used_usernames.add(uname)
                email = f"{uname}@cajuifibra.com.br"
                if password not in _pw_cache:
                    _pw_cache[password] = hash_password(password)
                conn.execute(
                    "INSERT OR IGNORE INTO users (employee_id, username, corporate_email, password_hash, full_name, role, channel_focus, supervisor_name, shift, is_active, created_at) VALUES (?,?,?,?,?,?,?,?,?,1,?)",
                    (emp_id, uname, email, _pw_cache[password], name, role, channel, sup, shift, ts),
                )

            roster_csv = ROOT_DIR.parent.parent / "funcionarios_cajui.csv"
            if roster_csv.exists():
                with roster_csv.open("r", encoding="utf-8-sig", newline="") as _rf:
                    roster_rows = list(csv.DictReader(_rf))
                for row in roster_rows:
                    p_role = str(row.get("perfil_portal_qa") or "").strip()
                    if not p_role:
                        continue
                    emp_id = str(row.get("id_funcionario") or "").strip()
                    uname = str(row.get("login") or "").strip() or build_username(str(row.get("nome_completo") or ""))
                    full_name = str(row.get("nome_completo") or "").strip()
                    ch_focus = (
                        f"{row.get('setor', '')} · {row.get('canal_principal', '')}"
                        if p_role == "agent" and row.get("canal_principal") and row.get("canal_principal") != "N/A"
                        else (str(row.get("canal_principal") or "") if p_role == "monitor" else str(row.get("setor") or ""))
                    )
                    sup = str(row.get("supervisor") or "") if p_role in ("agent", "supervisor") else ""
                    if p_role == "supervisor":
                        sup = full_name
                    shift = str(row.get("turno") or "") if p_role in ("agent", "supervisor") else ""
                    seed_user(emp_id, uname, "cajui2026", full_name, p_role, ch_focus, sup, shift)
            else:
                seed_user("QA01", "jesica.sousa", "cajui2026", "Jesica Sousa", "qa_analyst", "Qualidade & CX")
                seed_user("DIR01", "fabio.cavalcante", "cajui2026", "Fábio Henrique Santos Cavalcante", "coordinator", "Diretoria de Operações e CX")
                seed_user("MON01", "felipe.farias", "cajui2026", "Felipe Paulo Araújo Farias", "monitor", "Voz")

        # Seed Weekly Calibration Schedule & Benchmark Sessions (idempotent)
        if conn.execute("SELECT COUNT(*) FROM calibration_schedule").fetchone()[0] == 0:
            ts_cal = now_iso()
            default_sched = [
                ("Calibração Operacional · Analista × Supervisores", "Analista × Supervisores", "Terça-feira", "14:00 - 15:00", "Semanal", "Jesica Sousa (QA) + 14 Supervisores L1/L2", "Jesica Sousa", "2027-01-05"),
                ("Alinhamento Interno QA & Contra-Monitoria Nota 100", "Contra-Monitoria Nota 100 (Spot-Check)", "Quinta-feira", "10:00 - 11:00", "Semanal", "Jesica Sousa + Monitores (Felipe, Priscila, Wesley)", "Jesica Sousa", "2027-01-07"),
                ("Calibração Executiva · QA × Cliente/Diretoria × IA Cajuí", "Monitor × IA Cajuí", "Sexta-feira", "15:00 - 16:00", "Quinzenal", "Coordenação QA + Diretoria CX + Benchmark IA Cajuí", "Fábio Henrique Santos Cavalcante", "2027-01-08"),
            ]
            for row_s in default_sched:
                conn.execute(
                    "INSERT INTO calibration_schedule (title, calibration_model, weekday, time_slot, frequency, participants_desc, owner_name, next_date, is_active, created_at) VALUES (?,?,?,?,?,?,?,?,1,?)",
                    (*row_s, ts_cal),
                )

        if conn.execute("SELECT COUNT(*) FROM calibration_sessions").fetchone()[0] == 0:
            ts_cal = now_iso()
            conn.row_factory = sqlite3.Row
            sample_evals = [dict(r) for r in conn.execute("SELECT * FROM evaluations ORDER BY created_at DESC LIMIT 6").fetchall()]
            sups = [r["full_name"] for r in conn.execute("SELECT full_name FROM users WHERE role='supervisor' AND is_active=1 ORDER BY full_name LIMIT 6").fetchall()]
            mons = [r["full_name"] for r in conn.execute("SELECT full_name FROM users WHERE role='monitor' AND is_active=1 ORDER BY full_name LIMIT 3").fetchall()]
            while len(sups) < 4:
                sups.append(f"Supervisor {len(sups)+1}")
            while len(mons) < 2:
                mons.append(f"Monitor {len(mons)+1}")

            ev1 = sample_evals[0] if sample_evals else {}
            ev1_items = json.loads(ev1.get("items_json") or "[]")[:5] if ev1 else [
                {"id": "1.1", "label": "Validação ativa de titularidade (LGPD)", "answer": "Conforme"},
                {"id": "2.1", "label": "Abertura cordial em até 5s (Jeito Cajuí)", "answer": "Conforme"},
                {"id": "2.2", "label": "Diagnóstico completo e consulta ao CRM/IXC", "answer": "Parcial"},
                {"id": "3.1", "label": "Linguagem clara sem jargão técnico", "answer": "Conforme"},
                {"id": "3.2", "label": "Convite explícito à pesquisa CSAT (1 a 5)", "answer": "Não conforme"},
            ]
            g_items1 = [{"id": str(it.get("id", f"i{k}")), "label": str(it.get("label", "Critério"))[:72], "answer": str(it.get("answer", "Conforme"))} for k, it in enumerate(ev1_items, 1)]
            g_score1 = float(ev1.get("final_score", 78.0)) if ev1 else 78.0
            g_ncg1 = int(ev1.get("is_zeroed_ncg") or 0) if ev1 else 0
            conn.execute(
                """
                INSERT INTO calibration_sessions (
                    session_id, created_at, created_by, title, calibration_model, evaluation_id,
                    scorecard_id, scorecard_name, agent_name, supervisor_name, channel, protocol,
                    golden_score, golden_ncg, golden_ncg_code, golden_items_json, tolerance_pts,
                    blind_mode, status, scheduled_for, meeting_minutes, action_plan
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    "CAL-20261230-001", ts_cal, "Jesica Sousa",
                    "Calibração Semanal · Visão Analista × Supervisores (Benchmark COPC)",
                    "Analista × Supervisores",
                    ev1.get("evaluation_id", ""), ev1.get("scorecard_id", "SC-VOICE"),
                    ev1.get("scorecard_name", "Qualidade Voz · Atendimento N1"),
                    ev1.get("agent_name", "Operador Exemplo"), ev1.get("supervisor_name", sups[0]),
                    ev1.get("channel", "Voz"), ev1.get("protocol", "20261230001"),
                    g_score1, g_ncg1, ev1.get("ncg_code", ""),
                    json.dumps(g_items1, ensure_ascii=False), 5.0,
                    0, "Em Reunião", "Terça-feira · 14:00",
                    "Alinhamento sobre critério de diagnóstico completo vs. linguagem técnica. Supervisores estavam mais lenientes em fechamento CSAT.",
                    "Reforçar com supervisão que omissão de pesquisa CSAT não pode receber Conforme; re-calibrar na próxima terça.",
                ),
            )
            def _flip_items(base_items: list[dict], miss_idx: list[int]) -> str:
                out_i = []
                for idx_i, it in enumerate(base_items):
                    ans = it["answer"]
                    if idx_i in miss_idx:
                        ans = "Conforme" if ans != "Conforme" else "Parcial"
                    out_i.append({"id": it["id"], "label": it["label"], "answer": ans})
                return json.dumps(out_i, ensure_ascii=False)

            p_rows1 = [
                ("CAL-20261230-001", sups[0], "supervisor", min(100.0, g_score1 + 2.0), g_ncg1, "", _flip_items(g_items1, []), "Alinhado com o gabarito da Qualidade.", ts_cal),
                ("CAL-20261230-001", sups[1], "supervisor", min(100.0, g_score1 + 14.0) if not g_ncg1 else 88.0, 0, "", _flip_items(g_items1, [1, 2]), "Avaliou com viés leniente (desconsiderou desvio no fechamento).", ts_cal),
                ("CAL-20261230-001", sups[2], "supervisor", max(0.0, g_score1 - 3.0), g_ncg1, "", _flip_items(g_items1, []), "Match dentro da tolerância ±5 pts.", ts_cal),
                ("CAL-20261230-001", sups[3], "supervisor", max(0.0, g_score1 - 12.0), g_ncg1, "", _flip_items(g_items1, [0, 3]), "Penalizou item de postura além do previsto na KB.", ts_cal),
                ("CAL-20261230-001", "IA Cajuí (Gemini RAG)", "ai", min(100.0, max(0.0, g_score1 + 1.0)), g_ncg1, ev1.get("ncg_code", ""), _flip_items(g_items1, []), "Benchmark automático IA Cajuí calibrada.", ts_cal),
            ]
            for pr in p_rows1:
                conn.execute(
                    "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at) VALUES (?,?,?,?,?,?,?,?,?)",
                    pr,
                )

            # Session 2: Contra-Monitoria Nota 100 (Audit-the-Auditor — Leniency Bias check!)
            ev100 = next((e for e in sample_evals if float(e.get("final_score", 0)) >= 95), sample_evals[-1] if sample_evals else {})
            g_items2 = [
                {"id": "1.1", "label": "Elegibilidade de Religue / Renegociação (KB-022/023)", "answer": "Não conforme"},
                {"id": "2.1", "label": "Abertura cordial em até 5s e acolhimento", "answer": "Conforme"},
                {"id": "2.2", "label": "Explicação clara sem citar códigos internos de KB", "answer": "Parcial"},
                {"id": "3.1", "label": "Tabulação / Palitagem fiel no Salesforce", "answer": "Conforme"},
            ]
            conn.execute(
                """
                INSERT INTO calibration_sessions (
                    session_id, created_at, created_by, title, calibration_model, evaluation_id,
                    scorecard_id, scorecard_name, agent_name, supervisor_name, channel, protocol,
                    golden_score, golden_ncg, golden_ncg_code, golden_items_json, tolerance_pts,
                    blind_mode, status, scheduled_for, meeting_minutes, action_plan
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    "CAL-20261230-002", ts_cal, "Jesica Sousa",
                    "Contra-Monitoria Nota 100 · Detecção de Falso 100 (Viés de Leniência)",
                    "Contra-Monitoria Nota 100 (Spot-Check)",
                    ev100.get("evaluation_id", ""), ev100.get("scorecard_id", "SC-VOICE"),
                    ev100.get("scorecard_name", "Qualidade Voz · Atendimento N1"),
                    ev100.get("agent_name", "Operador Exemplo"), ev100.get("supervisor_name", sups[1]),
                    ev100.get("channel", "Voz"), ev100.get("protocol", "20261230100"),
                    72.0, 0, "",
                    json.dumps(g_items2, ensure_ascii=False), 5.0,
                    0, "Aberta", "Quinta-feira · 10:00",
                    "Supervisor aplicou nota 100 em contato com explicação incompleta da regra de renegociação. Reavaliado pela Qualidade em 72 pts.",
                    "Sessão de reciclagem com liderança sobre Falso 100 (Halo Effect) na agenda de quinta-feira.",
                ),
            )
            for pr in [
                ("CAL-20261230-002", sups[1], "supervisor", 100.0, 0, "", _flip_items(g_items2, [0, 2]), "Nota 100 original aplicada na operação (Falso 100 detectado).", ts_cal),
                ("CAL-20261230-002", mons[0], "monitor", 74.0, 0, "", _flip_items(g_items2, []), "Concordou com a Qualidade (desvio de 2 pts dentro da tolerância).", ts_cal),
                ("CAL-20261230-002", "IA Cajuí (Gemini RAG)", "ai", 75.0, 0, "", _flip_items(g_items2, []), "IA detectou omissão na explicação ao cliente.", ts_cal),
            ]:
                conn.execute(
                    "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at) VALUES (?,?,?,?,?,?,?,?,?)",
                    pr,
                )

            # Session 3: Analista x Monitores x Cliente/IA
            conn.execute(
                """
                INSERT INTO calibration_sessions (
                    session_id, created_at, created_by, title, calibration_model, evaluation_id,
                    scorecard_id, scorecard_name, agent_name, supervisor_name, channel, protocol,
                    golden_score, golden_ncg, golden_ncg_code, golden_items_json, tolerance_pts,
                    blind_mode, status, scheduled_for, meeting_minutes, action_plan
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    "CAL-20261230-003", ts_cal, "Jesica Sousa",
                    "Alinhamento Cego · Analista × Monitores × Cliente BPO × IA",
                    "Monitor × Cliente / BPO",
                    ev1.get("evaluation_id", ""), "SC-CSAT",
                    "Auditoria de CSAT Detrator (Notas 1 e 2)",
                    ev1.get("agent_name", "Operador Exemplo"), sups[0],
                    "Voz", "20261230999",
                    92.0, 0, "",
                    json.dumps([
                        {"id": "1.1", "label": "Empatia e escuta ativa com cliente", "answer": "Conforme"},
                        {"id": "2.1", "label": "Classificação correta do Pilar (Cliente - escala 0-10 vs 1-5)", "answer": "Conforme"},
                        {"id": "3.1", "label": "Orientação clara de pagamento (Pix/Lotérica)", "answer": "Conforme"},
                    ], ensure_ascii=False), 5.0,
                    0, "Encerrada", "Sexta-feira · 15:00",
                    "100% de match entre Analista, Monitores, Cliente e IA confirmando que erro de escala CSAT (nota 1 achando 0-10) pertence ao pilar Cliente.",
                    "Regra consolidada na ficha CSAT e promovida para a base de calibração da IA.",
                ),
            )
            g3 = json.dumps([
                {"id": "1.1", "label": "Empatia e escuta ativa com cliente", "answer": "Conforme"},
                {"id": "2.1", "label": "Classificação correta do Pilar (Cliente - escala 0-10 vs 1-5)", "answer": "Conforme"},
                {"id": "3.1", "label": "Orientação clara de pagamento (Pix/Lotérica)", "answer": "Conforme"},
            ], ensure_ascii=False)
            for pr in [
                ("CAL-20261230-003", mons[0], "monitor", 92.0, 0, "", g3, "Match exato com o gabarito.", ts_cal),
                ("CAL-20261230-003", mons[1], "monitor", 90.0, 0, "", g3, "Match dentro da tolerância.", ts_cal),
                ("CAL-20261230-003", "Representante Cliente / Diretoria CX", "client", 95.0, 0, "", g3, "Validado pela diretoria de CX.", ts_cal),
                ("CAL-20261230-003", "IA Cajuí (Gemini RAG)", "ai", 92.0, 0, "", g3, "Match exato da IA após calibração.", ts_cal),
            ]:
                conn.execute(
                    "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at) VALUES (?,?,?,?,?,?,?,?,?)",
                    pr,
                )

    # Cloud cold-start hydration: populate synthetic dataset automatically when DB is fresh (e.g., Render.com)
    hydrated_snapshot = False
    if SEED_SNAPSHOT_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            ev_count = conn.execute("SELECT COUNT(*) FROM evaluations").fetchone()[0]
            if ev_count < 50:
                try:
                    snap = json.loads(SEED_SNAPSHOT_PATH.read_text(encoding="utf-8"))
                    for tbl, rows in snap.items():
                        if not rows:
                            continue
                        valid_cols = [c[1] for c in conn.execute(f"PRAGMA table_info({tbl})").fetchall()]
                        if not valid_cols:
                            continue
                        use_cols = [c for c in rows[0].keys() if c in valid_cols]
                        if not use_cols:
                            continue
                        placeholders = ",".join(["?"] * len(use_cols))
                        cols_sql = ",".join(use_cols)
                        sql = f"INSERT OR REPLACE INTO {tbl} ({cols_sql}) VALUES ({placeholders})"
                        conn.executemany(sql, [tuple(r.get(c) for c in use_cols) for r in rows])
                    conn.commit()
                    hydrated_snapshot = True
                    _BG_HYDRATE_STATUS["force_pbi"] = True
                except Exception as exc:
                    print(f"[WARN] Could not hydrate portal_seed_snapshot.json: {exc}", flush=True)

    # Ensure AI QA & LLM Telemetry tables exist immediately; heavy hydration runs in background after port bind
    try:
        with sqlite3.connect(DB_PATH) as conn:
            ai_qa_batch.ensure_ai_qa_tables(conn)
            ensure_llm_telemetry_table(conn)
            ai_coach_agent.ensure_telemetry_table(conn)
    except Exception as exc:
        print(f"[WARN] Could not ensure AI QA / Telemetry tables: {exc}", flush=True)
    try:
        db_adapter.hydrate_sqlite_from_cloud(DB_PATH)
    except Exception as exc:
        print(f"[WARN] Cloud hydration skipped: {exc}", flush=True)


def start_background_hydration(force_pbi: bool = False) -> None:
    """Runs heavy Power BI KPI sync and 1,200-contact AI QA batch in a daemon thread so Render binds $PORT in <2s."""
    def _worker() -> None:
        if not _BG_HYDRATE_LOCK.acquire(blocking=False):
            return
        try:
            _BG_HYDRATE_STATUS["running"] = True
            _BG_HYDRATE_STATUS["error"] = ""
            with sqlite3.connect(DB_PATH) as conn:
                kpi_count = conn.execute("SELECT COUNT(*) FROM agent_kpis").fetchone()[0]
            if force_pbi or bool(_BG_HYDRATE_STATUS.get("force_pbi")) or kpi_count == 0:
                try:
                    powerbi_connector.sync_powerbi_to_sqlite(DB_PATH)
                    _BG_HYDRATE_STATUS["force_pbi"] = False
                    print("[HYDRATE] Power BI KPI sync complete.", flush=True)
                except Exception as exc:
                    print(f"[WARN] Background Power BI sync skipped: {exc}", flush=True)
            with sqlite3.connect(DB_PATH) as conn:
                ai_qa_batch.ensure_ai_qa_tables(conn)
                aqa_count = conn.execute(
                    "SELECT COUNT(*) FROM ai_qa_audits WHERE audit_id NOT LIKE 'AQA-UP-%'"
                ).fetchone()[0]
            if aqa_count == 0:
                res = ai_qa_batch.run_december_ai_audit_batch(DB_PATH, use_llm=False)
                print(f"[HYDRATE] AI QA batch ready: {res.get('processed', 0)} audits in {res.get('elapsed_ms', 0)} ms.", flush=True)
            _BG_HYDRATE_STATUS["done"] = True
        except Exception as exc:
            _BG_HYDRATE_STATUS["error"] = str(exc)
            print(f"[WARN] Background hydration error: {exc}", flush=True)
        finally:
            _BG_HYDRATE_STATUS["running"] = False
            _BG_HYDRATE_LOCK.release()

    threading.Thread(target=_worker, name="cajui-bg-hydrate", daemon=True).start()


_ROSTER_HIERARCHY_CACHE: dict[str, dict] | None = None


def load_roster_hierarchy() -> dict[str, dict]:
    """Loads canonical employee -> sector/supervisor/coordinator/management mapping from funcionarios_cajui.csv."""
    global _ROSTER_HIERARCHY_CACHE
    if _ROSTER_HIERARCHY_CACHE is not None:
        return _ROSTER_HIERARCHY_CACHE
    mapping: dict[str, dict] = {}
    roster_csv = ROOT_DIR.parent.parent / "funcionarios_cajui.csv"
    if roster_csv.exists():
        try:
            with roster_csv.open("r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f):
                    eid = str(row.get("id_funcionario", "")).strip().upper()
                    if eid:
                        mapping[eid] = {
                            "sector": str(row.get("setor", "")).strip(),
                            "supervisor": str(row.get("supervisor", "")).strip(),
                            "coordinator": str(row.get("coordenador", "")).strip() or "Yasmin Raquel Maia Barbosa",
                            "management": "Gerência de CX · Yasmin Raquel Maia Barbosa",
                            "directorate": "Diretoria de Operações e CX · Fábio Henrique",
                            "shift": str(row.get("turno", "")).strip(),
                            "channel": str(row.get("canal_principal", "")).strip(),
                        }
        except Exception:
            pass
    _ROSTER_HIERARCHY_CACHE = mapping
    return mapping


def get_shift_window_bounds(sector: str, shift: str) -> tuple[str, str]:
    """Returns official shift window (start_hhmm, end_hhmm) matching cajui_fibra_empresa.html."""
    sec = (sector or "").lower()
    sh = (shift or "").lower()
    if "suporte" in sec:
        if "manh" in sh:
            return ("07:00", "13:20")
        if "tarde" in sh:
            return ("12:40", "19:00")
        if "noit" in sh:
            return ("16:40", "23:00")
    if "manh" in sh:
        return ("08:00", "14:20")
    if "tarde" in sh:
        return ("13:40", "20:00")
    if "noit" in sh:
        return ("16:40", "23:00")
    return ("07:00", "23:00")


def recalculate_agent_live_qa_kpi(employee_id: str) -> None:
    """Dynamically recalculates an operator's QA KPI in SQLite & Power BI CSV as evaluations are added/updated."""
    emp_id = (employee_id or "").strip().upper()
    if not emp_id or emp_id == "BOT-CAJU":
        return
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        scores = [
            round(float(r["final_score"]), 1)
            for r in conn.execute(
                "SELECT final_score FROM evaluations WHERE upper(agent_employee_id)=? ORDER BY created_at ASC",
                (emp_id,),
            ).fetchall()
        ]
        if not scores:
            return
        avg_qa = round(sum(scores) / len(scores), 1)
        zeroed_cnt = sum(1 for s in scores if s == 0.0)
        seq_txt = " → ".join(str(int(s) if s.is_integer() else s) for s in scores[-6:])
        note = f"Evolução QA ao vivo ({len(scores)} monitorias): {seq_txt} · Média atual {avg_qa}"
        ts = now_iso()
        exists = conn.execute("SELECT 1 FROM agent_kpis WHERE employee_id=?", (emp_id,)).fetchone()
        if exists:
            conn.execute(
                "UPDATE agent_kpis SET qa_score=?, monthly_audits=?, correlation_note=?, updated_at=?, updated_by='Portal QA (Dinâmico)' WHERE employee_id=?",
                (avg_qa, len(scores), note, ts, emp_id),
            )
        else:
            conn.execute(
                """
                INSERT INTO agent_kpis
                (employee_id, period_label, qa_score, csat, recontact_24h_pct, repeat_7d_pct,
                 tma_sec, tph, l2_escalation_pct, fcr_quartile, monthly_audits, correlation_note, updated_at, updated_by)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (emp_id, "Nov–Dez/2026", avg_qa, 3.65, 4.5, 21.5, 516, 3.56, 6.8, "Q2", len(scores), note, ts, "Portal QA (Dinâmico)"),
            )
        conn.commit()
    # Bidirectional write-back into Power BI Star Schema CSV (`fKPIs_Mensal_12M.csv`)
    powerbi_connector.push_portal_qa_to_powerbi_csv(emp_id, avg_qa, len(scores), zeroed_cnt)

    # Keep Power BI CSV synchronized with live QA score updates
    kpi_csv = DATA_DIR / "kpi_operadores_cajui.csv"
    if kpi_csv.exists():
        try:
            with kpi_csv.open("r", encoding="utf-8-sig", newline="") as _kf:
                _kreader = csv.DictReader(_kf)
                _fieldnames = list(_kreader.fieldnames or [])
                _krows = list(_kreader)
            _changed = False
            for _kr in _krows:
                if str(_kr.get("id_funcionario") or "").strip().upper() == emp_id:
                    _kr["nota_qa"] = str(avg_qa)
                    _kr["monitorias_mes"] = str(len(scores))
                    _kr["perfil_correlacao"] = note
                    _changed = True
            if _changed and _fieldnames:
                with kpi_csv.open("w", encoding="utf-8-sig", newline="") as _kf:
                    _kw = csv.DictWriter(_kf, fieldnames=_fieldnames)
                    _kw.writeheader()
                    _kw.writerows(_krows)
        except Exception:
            pass


def write_audit_log(actor: dict, action: str, target_id: str, details: str = "") -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO audit_logs (timestamp, actor_email, actor_role, action, target_id, details) VALUES (?,?,?,?,?,?)",
            (now_iso(), actor["corporate_email"], actor["role"], action, target_id, details),
        )


def get_daily_learning_context() -> str:
    """Builds dynamic daily monitoring summary to feed the RAG Copilot."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT evaluation_id, scorecard_name, channel, final_score, root_cause_pillar, ncg_code, improvements FROM evaluations ORDER BY created_at DESC LIMIT 8"
        ).fetchall()
    if not rows:
        return ""
    lines = []
    for r in rows:
        lines.append(
            f"- {r['evaluation_id']} ({r['scorecard_name']} / {r['channel']}): nota {r['final_score']}, pilar {r['root_cause_pillar']}"
            + (f", NCG {r['ncg_code']}" if r["ncg_code"] else "")
            + (f" — obs: {str(r['improvements'])[:120]}" if r["improvements"] else "")
        )
    return "\n".join(lines)


def parse_uploaded_media(filename: str, payload: bytes) -> dict:
    """
    Processes uploaded contact media:
      - Chat (.txt / .json): extracts real messages and header metadata.
      - Audio (.wav / .mp3 / .m4a / .ogg / .webm): runs REAL Speech-to-Text via configured AI provider
        (Groq Whisper / Google Gemini Audio / Local Whisper). Never fakes audio processing!
    """
    ext = Path(filename).suffix.lower()

    if ext == ".json":
        try:
            obj = json.loads(payload.decode("utf-8-sig"))
            return {
                "media_type": "chat" if str(obj.get("canal", "")).lower() != "voz" else "audio",
                "transcript": str(obj.get("transcricao", "")),
                "transcription_engine": "Importação direta de chat (.json)",
                "latency_ms": 0,
                "metadata": {
                    "channel": obj.get("canal", ""),
                    "product": obj.get("produto", ""),
                    "customer_id": obj.get("cliente_id", ""),
                    "customer_name": obj.get("cliente_nome", ""),
                    "protocol": obj.get("protocolo", ""),
                    "contact_date": obj.get("data_dia", ""),
                    "contact_time": str(obj.get("data_hora", ""))[11:16] if len(str(obj.get("data_hora", ""))) >= 16 else "",
                    "agent_employee_id": obj.get("operador_matricula", ""),
                    "agent_name": obj.get("operador_nome", ""),
                    "supervisor_name": obj.get("supervisor", ""),
                },
            }
        except Exception:
            pass

    if ext in (".txt", ".log", ".csv"):
        text = payload.decode("utf-8-sig", errors="replace")
        meta: dict[str, str] = {}
        for key, pat in [
            ("protocol", r"Protocolo:\s*([0-9A-Za-z-]+)"),
            ("product", r"Produto:\s*([^|\r\n]+)"),
            ("supervisor_name", r"Supervisor:\s*([^\(\r\n]+)"),
        ]:
            m = re.search(pat, text)
            if m:
                meta[key] = m.group(1).strip()
        m_dt = re.search(r"Data:\s*(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})", text)
        if m_dt:
            meta["contact_date"], meta["contact_time"] = m_dt.group(1), m_dt.group(2)
        m_cli = re.search(r"Cliente:\s*([^\(\r\n]+)\((CLI\d+)", text)
        if m_cli:
            meta["customer_name"], meta["customer_id"] = m_cli.group(1).strip(), m_cli.group(2).strip()
        m_op = re.search(r"Operador:\s*([^\(\r\n]+)\(Matrícula\s+([A-Z0-9-]+)", text)
        if m_op:
            meta["agent_name"], meta["agent_employee_id"] = m_op.group(1).strip(), m_op.group(2).strip()
        m_ret = re.search(r"Protocolo da rechamada\s+([0-9A-Za-z-]+)(?:\s+após\s+(\d+)h)?", text, re.IGNORECASE)
        if m_ret:
            meta["fcr_second_protocol"] = m_ret.group(1).strip()
            if m_ret.group(2):
                hrs = int(m_ret.group(2))
                meta["fcr_interval"] = (
                    "Menor que 1h" if hrs < 1 else
                    ("Entre 1h e 6h" if hrs <= 6 else
                     ("Entre 6h e 12h" if hrs <= 12 else
                      ("Entre 12h e 18h" if hrs <= 18 else "Entre 18h e 24h")))
                )
        m_ch2 = re.search(r"Canal do 2º contato:\s*([^|\r\n]+)", text, re.IGNORECASE)
        if m_ch2:
            meta["fcr_second_channel"] = m_ch2.group(1).strip()
        m_res2 = re.search(r"Desfecho 2º contato:\s*([^|\r\n]+)", text, re.IGNORECASE)
        if m_res2:
            meta["fcr_resolved_second"] = m_res2.group(1).strip()
        upper = text.upper()
        if "TELA (GENESYS/IXC)" in upper or "AUDITORIA SIGILOSA DE TELA" in upper:
            meta["channel"] = "Tela (Genesys/IXC)"
        elif "ASSISTENTE VIRTUAL CAJU" in upper or "BOT-CAJU" in upper:
            meta["channel"] = "Bot Caju"
        elif "RECLAME AQUI" in upper or "(PÚBLICO)" in upper or "OUVIDORIA L3" in upper:
            meta["channel"] = "Público"
        elif "ANATEL" in upper or "PROCON" in upper or "(ÓRGÃOS)" in upper:
            meta["channel"] = "Órgãos"
        elif "(WHATSAPP)" in upper:
            meta["channel"] = "WhatsApp"
        elif "(APP)" in upper or "CHAT (SITE E APP)" in upper:
            meta["channel"] = "Chat (site e app)"
        elif "(E-MAIL)" in upper or "(EMAIL)" in upper:
            meta["channel"] = "E-mail"
        elif "(VOZ)" in upper or "(TELEFONE)" in upper:
            meta["channel"] = "Voz"

        lines = [ln for ln in text.splitlines() if re.match(r"^\[[\d:]+\]", ln.strip())]
        return {
            "media_type": "chat",
            "transcript": "\n".join(lines) if lines else text.strip(),
            "transcription_engine": "Importação direta de chat (.txt)",
            "latency_ms": 0,
            "metadata": meta,
        }

    # REAL Speech-to-Text for any audio file (including user's own voice recordings!)
    stt = transcribe_audio_real(payload, filename)
    return {
        "media_type": "audio",
        "transcript": stt["transcript"],
        "transcription_engine": stt["engine"],
        "transcribed_real": stt["transcribed"],
        "latency_ms": stt["latency_ms"],
        "metadata": {"channel": "Voz"},
    }


def run_copilot(mode: str, question: str, transcript: str, field_name: str = "", current_text: str = "") -> str:
    """On-demand AI writing & Q&A helper for evaluators (never scores automatically)."""
    lines = [ln.strip() for ln in (transcript or "").splitlines() if ln.strip()]
    tl = (transcript or "").lower()
    q = (question or "").lower()

    if mode == "improve_field":
        draft = (current_text or "").strip()
        fname = field_name.lower()
        if "forte" in fname:
            if not draft:
                findings = []
                if "cajuí" in tl and ("aqui é" in tl or "sou " in tl):
                    findings.append("abertura cordial seguindo o Jeito Cajuí")
                if "confirmação ativa" in tl or "nome completo e o cpf" in tl:
                    findings.append("validação ativa de titularidade (LGPD)")
                if "[painel de rede" in tl or "[ixc provedor]" in tl:
                    findings.append("consulta prévia aos sistemas antes de orientar o cliente")
                if "pesquisa" in tl and "1 a 5" in tl:
                    findings.append("convite explícito para a pesquisa CSAT (1 a 5)")
                if findings:
                    return "Observou-se boa condução nos seguintes pontos: " + ", ".join(findings) + "."
                return "Atendimento iniciado dentro do tempo esperado, mantendo clareza com o cliente."
            return f"Destaca-se positivamente no atendimento: {draft[0].lower() + draft[1:] if len(draft) > 1 else draft} Mantenha essa consistência nos próximos contatos."

        if "recado" in fname:
            if not draft:
                return "Olá! Obrigado pela condução deste atendimento. Revise os pontos registrados nesta ficha com atenção — eles têm o objetivo de apoiar sua evolução contínua. Caso queira alinhar algum critério, você pode contestar o item específico ou conversar com sua liderança."
            return f"Olá! Segue o retorno construtivo sobre este atendimento: {draft} Conte com a equipe de Qualidade e sua supervisão para qualquer alinhamento."

        if not draft:
            evidences = []
            if "divergente do áudio" in tl or "ei, não desliga não" in tl:
                evidences.append("Foi observada divergência entre o áudio ativo do cliente na gravação e o encerramento como falta de comunicação.")
            if "só cancelo quando estiver tudo quitado" in tl:
                evidences.append("Foi observada barreira ao cancelamento por fatura em aberto, em desacordo com o RGC da Anatel.")
            if "incluir também o chip" in tl or "sem aceite" in tl:
                evidences.append("Foi observada inclusão de produto/serviço sem registro de aceite expresso do cliente.")
            if "correto?" in tl and "mora no" in tl:
                evidences.append("Foi observada confirmação passiva de dados cadastrais; o procedimento exige confirmação ativa (LGPD).")
            if "pesquisa" not in tl or "1 a 5" not in tl:
                evidences.append("Não foi observado convite explícito para a pesquisa CSAT (notas de 1 a 5) no encerramento.")
            if evidences:
                return " ".join(evidences)
            return "Recomenda-se manter o registro objetivo dos testes em sistema e validar o entendimento final com o cliente antes de encerrar."
        sanitized = re.sub(r"\b(mal[ií]cia|pregui[cç]a|m[aá]\s*f[eé]|desleixo)\b", "desvio observado no procedimento", draft, flags=re.IGNORECASE)
        return f"Fato observado no contato: {sanitized} Ação esperada: aplicar integralmente o procedimento oficial da Base de Conhecimento."

    if not lines:
        return "Anexe primeiro uma gravação (.wav) ou conversa de chat (.txt/.json) para que eu possa consultar o contato."

    if any(k in q for k in ("csat", "pesquisa", "avalia", "1 a 5")):
        hits = [ln for ln in lines if "pesquisa" in ln.lower() or "1 a 5" in ln.lower()]
        return f"Sim, foi observado convite à pesquisa CSAT:\n• {hits[0]}" if hits else "Não foi observado convite explícito à pesquisa CSAT (1 a 5) neste contato."

    if any(k in q for k in ("lgpd", "cpf", "confirma", "titular", "seguran")):
        if "correto?" in tl and "mora no" in tl:
            hit = next((ln for ln in lines if "correto?" in ln.lower()), "")
            return f"Atenção (LGPD): foi observada confirmação PASSIVA de dados pelo operador:\n• {hit}"
        hits = [ln for ln in lines if "confirmação ativa" in ln.lower() or "nome completo e o cpf" in ln.lower()]
        return f"Sim, confirmação ativa de titularidade observada:\n• {hits[0]}" if hits else "Não foi localizada confirmação ativa de nome completo e CPF na transcrição."

    if any(k in q for k in ("anatel", "cdc", "cancel", "regulat", "fraude", "ncg", "muda")):
        flags = [
            ("Fraude de fila observada (falsa muda)", "ei, não desliga não"),
            ("Call drop observado", "desligou na minha cara"),
            ("Abandono na linha (>1 min)", "minutos no mudo"),
            ("Inclusão de produto/Chip sem aceite", "incluir também o chip"),
            ("Barreira ao cancelamento (RGC Anatel)", "só cancelo quando estiver tudo quitado"),
            ("Ironia / sarcasmo observado", "irônico comigo"),
            ("Agressividade verbal observada", "desaforo de cliente"),
        ]
        found = [lbl for lbl, tok in flags if tok in tl]
        if found:
            return "Pontos críticos observados para revisão do avaliador:\n• " + "\n• ".join(found)
        return "Nenhum indício automático de violação regulatória ou fraude foi encontrado. Valide ouvindo/lendo o contato."

    if any(k in q for k in ("sistema", "ixc", "noc", "zabbix", "salesforce", "palit", "tabul")):
        sys_lines = [ln for ln in lines if "] Sistema:" in ln]
        return ("Ações registradas em sistema:\n• " + "\n• ".join(sys_lines[:8])) if sys_lines else "Não há registros de sistema nesta transcrição."

    cli_lines = [ln for ln in lines if "] Cliente:" in ln]
    sys_lines = [ln for ln in lines if "] Sistema:" in ln]
    op_end = [ln for ln in lines if "] Operador:" in ln][-2:]
    summary = [f"Resumo factual do contato ({len(lines)} registros):"]
    if cli_lines:
        summary.append(f"• Demanda inicial: {cli_lines[0]}")
    if sys_lines:
        summary.append(f"• Ações em sistema ({len(sys_lines)}): {sys_lines[-1]}")
    if op_end:
        summary.append(f"• Encerramento: {op_end[0]}")
    summary.append(f"• Convite CSAT: {'Observado' if ('pesquisa' in tl and '1 a 5' in tl) else 'Não observado'}.")
    return "\n".join(summary)


def build_user_payload(row: sqlite3.Row | dict) -> dict:
    """Builds standardized authenticated user dict including profile photo, display name & preferences."""
    r = dict(row)
    prefs = {"auto_zero_on_ncg": True, "topbar_autohide": False, "page_size": 20}
    try:
        saved = json.loads(r.get("preferences_json") or "{}")
        if isinstance(saved, dict):
            prefs.update(saved)
    except Exception:
        pass
    role = r["role"]
    disp = str(r.get("display_name") or "").strip() or r["full_name"]
    return {
        "employee_id": r["employee_id"],
        "username": r["username"],
        "corporate_email": r["corporate_email"],
        "full_name": r["full_name"],
        "display_name": disp,
        "avatar_url": str(r.get("avatar_url") or ""),
        "preferences": prefs,
        "role": role,
        "permissions": ROLE_PERMISSIONS.get(role, []),
        "channel_focus": r.get("channel_focus", "Todos"),
        "supervisor_name": r.get("supervisor_name", ""),
        "shift": r.get("shift", ""),
    }


def load_session_user(token: str) -> dict | None:
    """Resolves active session from cache or persistent SQLite sessions table (survives restarts)."""
    if not token:
        return None
    if token in SESSIONS:
        return SESSIONS[token]
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            """
            SELECT u.* FROM sessions s
            JOIN users u ON u.employee_id = s.employee_id
            WHERE s.token = ? AND u.is_active = 1
            """,
            (token,),
        ).fetchone()
        if not row:
            return None
        user_obj = build_user_payload(row)
        SESSIONS[token] = user_obj
        conn.execute("UPDATE sessions SET last_seen_at=? WHERE token=?", (now_iso(), token))
        return user_obj


def refresh_cached_user(employee_id: str) -> dict | None:
    """Refreshes cached session user objects after profile update."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM users WHERE employee_id=?", (employee_id,)).fetchone()
    if not row:
        return None
    updated = build_user_payload(row)
    for tok, u in list(SESSIONS.items()):
        if u.get("employee_id") == employee_id:
            SESSIONS[tok] = updated
    return updated


def get_portal_settings() -> dict:
    out = {
        "voice_daily_goal": 20,
        "chat_daily_goal": 30,
        "monthly_workdays": 22,
        "page_size": 20,
        "topbar_mode": "translucent_fixed",
    }
    with sqlite3.connect(DB_PATH) as conn:
        for k, v in conn.execute("SELECT setting_key, setting_value FROM portal_settings").fetchall():
            if k in ("voice_daily_goal", "chat_daily_goal", "monthly_workdays", "page_size"):
                try:
                    out[k] = int(v)
                except Exception:
                    pass
            elif k == "topbar_mode":
                out[k] = str(v)
    return out


def save_portal_settings(payload: dict) -> dict:
    cur = get_portal_settings()
    ts = now_iso()
    with sqlite3.connect(DB_PATH) as conn:
        for k in ("voice_daily_goal", "chat_daily_goal", "monthly_workdays", "page_size"):
            if k in payload:
                val = max(1, min(500, int(payload[k])))
                cur[k] = val
                conn.execute(
                    "INSERT OR REPLACE INTO portal_settings (setting_key, setting_value, updated_at) VALUES (?,?,?)",
                    (k, str(val), ts),
                )
        if "topbar_mode" in payload and payload["topbar_mode"] in ("glass_clear", "translucent_fixed", "translucent_autohide"):
            cur["topbar_mode"] = str(payload["topbar_mode"])
            conn.execute(
                "INSERT OR REPLACE INTO portal_settings (setting_key, setting_value, updated_at) VALUES (?,?,?)",
                ("topbar_mode", cur["topbar_mode"], ts),
            )
    return cur


def _compute_pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3 or len(ys) != n:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    if den_x == 0 or den_y == 0:
        return None
    return round(num / (den_x * den_y), 3)


def compute_kpi_correlations() -> dict:
    """Computes real Pearson r correlations & QA x CSAT diagnostic quadrants across all 240 operators."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = [dict(r) for r in conn.execute("SELECT * FROM agent_kpis").fetchall()]
    if not rows:
        return {"sample_size": 0, "pairs": [], "quadrants": {}}

    qa = [float(r["qa_score"]) for r in rows]
    csat = [float(r["csat"]) for r in rows]
    rec24 = [float(r["recontact_24h_pct"]) for r in rows]
    tma = [float(r["tma_sec"]) for r in rows]
    l2 = [float(r["l2_escalation_pct"]) for r in rows]

    def interpret(r_val: float | None, positive_good: bool, label_a: str, label_b: str) -> str:
        if r_val is None:
            return "Amostra insuficiente"
        strength = "forte" if abs(r_val) >= 0.5 else ("moderada" if abs(r_val) >= 0.25 else "fraca / neutra")
        direction = "positiva" if r_val >= 0 else "negativa"
        if label_a == "Nota QA" and label_b == "CSAT" and r_val < 0.2:
            return f"Correlação {strength} ({r_val:+.2f}): alerta de desconexão QA × CSAT — revisar pesos da ficha."
        if label_a == "TMA" and label_b == "Recontato 24h" and r_val < -0.15:
            return f"Correlação {strength} ({r_val:+.2f}): chamadas muito curtas elevam rechamada (pressa no diagnóstico)."
        return f"Correlação {strength} {direction} ({r_val:+.2f}) entre {label_a} e {label_b}."

    pairs = [
        {"pair": "Nota QA × CSAT", "r": _compute_pearson(qa, csat), "expected": "Positiva (+)", "note": interpret(_compute_pearson(qa, csat), True, "Nota QA", "CSAT")},
        {"pair": "Recontato 24h × CSAT", "r": _compute_pearson(rec24, csat), "expected": "Negativa (-)", "note": interpret(_compute_pearson(rec24, csat), False, "Recontato 24h", "CSAT")},
        {"pair": "Nota QA × Recontato 24h", "r": _compute_pearson(qa, rec24), "expected": "Negativa (-)", "note": interpret(_compute_pearson(qa, rec24), False, "Nota QA", "Recontato 24h")},
        {"pair": "TMA × Nota QA", "r": _compute_pearson(tma, qa), "expected": "Equilibrada", "note": interpret(_compute_pearson(tma, qa), True, "TMA", "Nota QA")},
        {"pair": "TMA × Recontato 24h", "r": _compute_pearson(tma, rec24), "expected": "Negativa (-)", "note": interpret(_compute_pearson(tma, rec24), False, "TMA", "Recontato 24h")},
        {"pair": "Escalonamento L2 × Recontato 24h", "r": _compute_pearson(l2, rec24), "expected": "Positiva (+)", "note": interpret(_compute_pearson(l2, rec24), False, "Escalonamento L2", "Recontato 24h")},
    ]

    # Diagnostic quadrants (QA meta >= 90 vs CSAT meta >= 4.0)
    q_star = sum(1 for r in rows if float(r["qa_score"]) >= 90 and float(r["csat"]) >= 4.0)
    q_disconnect = sum(1 for r in rows if float(r["qa_score"]) >= 90 and float(r["csat"]) < 4.0)
    q_charm = sum(1 for r in rows if float(r["qa_score"]) < 90 and float(r["csat"]) >= 4.0)
    q_critical = sum(1 for r in rows if float(r["qa_score"]) < 90 and float(r["csat"]) < 4.0)

    return {
        "sample_size": len(rows),
        "pairs": pairs,
        "quadrants": {
            "reference_high_qa_high_csat": q_star,
            "scorecard_disconnect_high_qa_low_csat": q_disconnect,
            "process_risk_low_qa_high_csat": q_charm,
            "operational_critical_low_qa_low_csat": q_critical,
        },
    }


def compute_operational_analytics(user: dict, filters: dict | None = None) -> dict:
    """
    Operational Diagnostic Analytics (strictly separated from Staff Productivity):
    - Supports filters (coordination, supervisor, channel, product, scorecard_id, pillar)
    - Pie/Donut breakdowns: Scorecard, Channel, Product, Supervisor
    - Supervisor Coverage: how many official supervisors had teams monitored vs performed audits themselves
    - Pareto 80/20 of top offending criteria with cumulative %
    - Real KPI Pearson Correlation Matrix & QA x CSAT Diagnostic Quadrants
    - Full Hierarchy breakdown (Management -> Coordination -> Supervision -> Sector -> Operator)
    """
    flt = filters or {}
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        all_rows = [dict(r) for r in conn.execute("SELECT * FROM evaluations ORDER BY created_at DESC").fetchall()]
        official_sups = [
            dict(r) for r in conn.execute(
                "SELECT employee_id, username, full_name, corporate_email, channel_focus, shift FROM users WHERE role='supervisor' AND is_active=1 ORDER BY full_name"
            ).fetchall()
        ]

    role = user["role"]
    if role == "monitor":
        scoped_rows = [r for r in all_rows if r["evaluator_username"] == user["username"]]
    elif role == "supervisor":
        scoped_rows = [r for r in all_rows if r["supervisor_name"] == user["full_name"] or r["evaluator_username"] == user["username"]]
    else:
        scoped_rows = all_rows

    hierarchy = load_roster_hierarchy()

    def enrich(r: dict) -> dict:
        eid = str(r.get("agent_employee_id", "")).upper()
        h = hierarchy.get(eid, {})
        r["_coord"] = h.get("coordinator") or ("Squad IA Conversacional & CX" if eid == "BOT-CAJU" else "Coordenação de Atendimento")
        r["_mgmt"] = h.get("management") or "Gerência de CX · Yasmin Raquel Maia Barbosa"
        r["_sup"] = r.get("supervisor_name") or h.get("supervisor") or "Sem supervisão"
        r["_sec"] = h.get("sector") or ("Autoatendimento IA (Blip)" if eid == "BOT-CAJU" else "Atendimento L1")
        raw_p = str(r.get("root_cause_pillar") or "Sem Desvio (Conforme)")
        norm_p, special_p = analytics_v12.normalize_five_pillar(raw_p, bool(r.get("is_zeroed_ncg")), str(r.get("ncg_code") or ""))
        r["_pillar"] = raw_p
        r["_pillar_clean"] = norm_p
        r["_pillar_special"] = special_p
        return r

    enriched = [enrich(r) for r in scoped_rows]
    official_sup_names = {s["full_name"] for s in official_sups}
    pbi_cache = powerbi_connector.load_powerbi_star_cache()
    pbi_op_map = pbi_cache.get("op_by_eid") or {}
    for r in enriched:
        op_p = pbi_op_map.get(str(r.get("agent_employee_id", "")).upper(), {})
        r["_site"] = op_p.get("site_operacao", "Site Matriz Fortaleza (CE)")
        r["_modality"] = op_p.get("modalidade_atendimento", "")

    filter_options = {
        "coordinations": sorted({r["_coord"] for r in enriched}),
        "supervisors": sorted(official_sup_names),
        "channels": sorted({str(r.get("channel") or "") for r in enriched if r.get("channel")}),
        "products": sorted({str(r.get("product") or "") for r in enriched if r.get("product")}),
        "scorecards": sorted({(r["scorecard_id"], r["scorecard_name"]) for r in enriched}),
        "pillars": ["Sem Desvio (Conforme)"] + analytics_v12.OFFICIAL_FIVE_PILLARS,
        "sites": sorted({o.get("site_operacao", "") for o in pbi_op_map.values() if o.get("site_operacao")}),
        "modalities": sorted({o.get("modalidade_atendimento", "") for o in pbi_op_map.values() if o.get("modalidade_atendimento")}),
    }

    # Optional KPI filter: resolve matching agent IDs from agent_kpis
    kpi_flt_code = str(flt.get("kpi_filter") or "").strip().lower()
    kpi_matching_eids: set[str] | None = None
    if kpi_flt_code:
        with sqlite3.connect(DB_PATH) as conn_kf:
            conn_kf.row_factory = sqlite3.Row
            raw_k = [dict(x) for x in conn_kf.execute("SELECT employee_id, qa_score, csat, recontact_24h_pct, tma_sec, tph, l2_escalation_pct FROM agent_kpis").fetchall()]
        kpi_matching_eids = {str(a["employee_id"]).upper() for a in analytics_v12.apply_kpi_filter_to_agents(raw_k, kpi_flt_code)}

    # Apply interactive filters
    rows = enriched
    if flt.get("coordination"):
        rows = [r for r in rows if r["_coord"] == flt["coordination"]]
    if flt.get("supervisor"):
        rows = [r for r in rows if r["_sup"] == flt["supervisor"]]
    if flt.get("site"):
        rows = [r for r in rows if r["_site"] == flt["site"]]
    if flt.get("modality"):
        rows = [r for r in rows if r["_modality"] == flt["modality"]]
    if flt.get("channel"):
        rows = [r for r in rows if r["channel"] == flt["channel"]]
    if flt.get("product"):
        rows = [r for r in rows if r["product"] == flt["product"]]
    if flt.get("scorecard_id"):
        rows = [r for r in rows if r["scorecard_id"] == flt["scorecard_id"]]
    if flt.get("pillar"):
        rows = [r for r in rows if r["_pillar"] == flt["pillar"] or r["_pillar_clean"] == flt["pillar"]]
    if kpi_matching_eids is not None:
        rows = [r for r in rows if str(r.get("agent_employee_id", "")).upper() in kpi_matching_eids]
    if flt.get("above_target_only") in ("1", "true", "yes"):
        rows = [r for r in rows if int(r.get("is_above_target") or 0) == 1 or r.get("scorecard_id") == "SC-EXCEPTIONAL"]
    if flt.get("ncg_only") in ("1", "true", "yes"):
        rows = [r for r in rows if int(r.get("is_zeroed_ncg") or 0) == 1 or float(r["final_score"]) == 0.0]

    total = len(rows)
    avg_score = round(sum(float(r["final_score"]) for r in rows) / total, 1) if total else 0.0
    zeroed_count = sum(1 for r in rows if int(r.get("is_zeroed_ncg") or 0) == 1 or float(r["final_score"]) == 0.0)
    zeroed_rate_pct = round((zeroed_count / total) * 100, 1) if total else 0.0
    dispute_count = sum(1 for r in rows if "contestação" in str(r.get("workflow_status", "")).lower())
    above_target_count = sum(1 for r in rows if int(r.get("is_above_target") or 0) == 1 or r.get("scorecard_id") == "SC-EXCEPTIONAL")

    by_channel: dict[str, dict] = {}
    by_product: dict[str, dict] = {}
    by_coordination: dict[str, dict] = {}
    by_management: dict[str, dict] = {}
    by_supervisor: dict[str, dict] = {}
    by_sector: dict[str, dict] = {}
    by_pillar: dict[str, int] = {}
    by_pillar_clean: dict[str, int] = {}
    by_pillar_special: dict[str, int] = {}
    by_scorecard: dict[str, dict] = {}
    by_agent: dict[str, dict] = {}
    offenders: dict[str, dict] = {}

    def acc_group(store: dict[str, dict], key: str, score: float, is_zero: bool, extra: dict | None = None) -> None:
        b = store.setdefault(key, {"name": key, "count": 0, "score_sum": 0.0, "zeroed": 0, **(extra or {})})
        b["count"] += 1
        b["score_sum"] += score
        if is_zero:
            b["zeroed"] += 1

    # Track supervisor self-auditing (who performed audits) vs team monitored (whose team was audited)
    sup_performed_map: dict[str, int] = {}
    for r in rows:
        if r["evaluator_role"] == "supervisor":
            sup_performed_map[r["evaluator_name"]] = sup_performed_map.get(r["evaluator_name"], 0) + 1

        score = float(r["final_score"])
        is_zero = int(r.get("is_zeroed_ncg") or 0) == 1 or score == 0.0
        eid = str(r.get("agent_employee_id", "")).upper()

        acc_group(by_channel, str(r.get("channel") or "Outro"), score, is_zero)
        acc_group(by_product, str(r.get("product") or "Cajuí Fibra"), score, is_zero)
        acc_group(by_coordination, r["_coord"], score, is_zero)
        acc_group(by_management, r["_mgmt"], score, is_zero)
        acc_group(by_supervisor, r["_sup"], score, is_zero, {"coordination": r["_coord"]})
        acc_group(by_sector, r["_sec"], score, is_zero)
        acc_group(by_scorecard, r["scorecard_name"], score, is_zero, {"scorecard_id": r["scorecard_id"]})

        pil = r["_pillar"]
        by_pillar[pil] = by_pillar.get(pil, 0) + 1
        by_pillar_clean[r["_pillar_clean"]] = by_pillar_clean.get(r["_pillar_clean"], 0) + 1
        if r["_pillar_special"]:
            by_pillar_special[r["_pillar_special"]] = by_pillar_special.get(r["_pillar_special"], 0) + 1

        ag_b = by_agent.setdefault(eid, {
            "employee_id": eid, "agent_name": r["agent_name"], "supervisor": r["_sup"],
            "coordination": r["_coord"], "sector": r["_sec"], "scores": [], "count": 0, "score_sum": 0.0, "zeroed": 0,
        })
        ag_b["count"] += 1
        ag_b["score_sum"] += score
        if is_zero:
            ag_b["zeroed"] += 1
        ag_b["scores"].append(round(score, 1))

        for it in json.loads(r["items_json"] or "[]"):
            if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                prefix = f"[{it['code']}] " if it.get("code") else ""
                full_lbl = (prefix + str(it.get("label", it.get("id", "Critério"))).strip())[:160]
                ob = offenders.setdefault(full_lbl, {"criterion": full_lbl, "count": 0, "scorecard_id": r["scorecard_id"], "pillar": r["_pillar_clean"], "ncg_hits": 0})
                ob["count"] += 1
                if it.get("answer") == "NCG":
                    ob["ncg_hits"] += 1

    def finalize_groups(store: dict[str, dict]) -> list[dict]:
        out = []
        for b in sorted(store.values(), key=lambda x: x["count"], reverse=True):
            c = b["count"]
            item = {k: v for k, v in b.items() if k != "score_sum"}
            item["avg_score"] = round(b["score_sum"] / c, 1) if c else 0.0
            item["zeroed_pct"] = round((b["zeroed"] / c) * 100, 1) if c else 0.0
            item["share_pct"] = round((c / total) * 100, 1) if total else 0.0
            out.append(item)
        return out

    # Supervisor Coverage Matrix across all official supervisors (14)
    sup_matrix = []
    monitored_sup_count = 0
    audited_sup_count = 0
    for s in official_sups:
        sname = s["full_name"]
        rec_b = by_supervisor.get(sname)
        rec_cnt = rec_b["count"] if rec_b else 0
        perf_cnt = sup_performed_map.get(sname, 0)
        if rec_cnt > 0:
            monitored_sup_count += 1
        if perf_cnt > 0:
            audited_sup_count += 1
        h = hierarchy.get(s["employee_id"].upper(), {})
        sup_matrix.append({
            "employee_id": s["employee_id"],
            "supervisor_name": sname,
            "coordination": h.get("coordinator") or "Coordenação de Atendimento",
            "shift": s.get("shift") or "",
            "team_monitored_count": rec_cnt,
            "audits_performed_count": perf_cnt,
            "avg_score": round(rec_b["score_sum"] / rec_cnt, 1) if rec_b and rec_cnt else None,
            "zeroed_pct": round((rec_b["zeroed"] / rec_cnt) * 100, 1) if rec_b and rec_cnt else 0.0,
        })
    sup_matrix.sort(key=lambda x: (x["team_monitored_count"], x["audits_performed_count"]), reverse=True)

    # True Pareto 80/20 on top offenders (full untruncated labels!)
    sorted_off = sorted(offenders.values(), key=lambda x: x["count"], reverse=True)
    total_defects = sum(x["count"] for x in sorted_off)
    pareto_offenders = []
    cum = 0
    for ob in sorted_off[:12]:
        cnt = ob["count"]
        cum += cnt
        cum_pct = round((cum / total_defects) * 100, 1) if total_defects else 0.0
        # Build clean human-readable short label without cutting mid-word
        words = ob["criterion"].split()
        short_lbl = ""
        for w in words:
            if len(short_lbl) + len(w) + 1 > 34:
                break
            short_lbl = (short_lbl + " " + w).strip()
        if len(short_lbl) < len(ob["criterion"]):
            short_lbl += "…"
        pareto_offenders.append({
            "criterion": ob["criterion"],
            "short_label": short_lbl or ob["criterion"][:34],
            "scorecard_id": ob["scorecard_id"],
            "pillar": ob["pillar"],
            "ncg_hits": ob["ncg_hits"],
            "count": cnt,
            "pct": round((cnt / total_defects) * 100, 1) if total_defects else 0.0,
            "cumulative_pct": cum_pct,
            "is_vital_80": cum_pct <= 82.0,
        })

    # Chronological score evolution (oldest -> newest)
    chron = list(reversed(rows))
    score_evolution = []
    running_sum = 0.0
    for idx, r in enumerate(chron, start=1):
        sc_val = round(float(r["final_score"]), 1)
        running_sum += sc_val
        score_evolution.append({
            "seq": idx,
            "evaluation_id": r["evaluation_id"],
            "label": f"#{idx} · {str(r['created_at'])[5:16]}",
            "agent_name": r["agent_name"],
            "score": sc_val,
            "running_avg": round(running_sum / idx, 1),
        })

    agent_evolution = []
    for ag in sorted(by_agent.values(), key=lambda x: (x["count"], -x["score_sum"]), reverse=True):
        seq = list(reversed(ag["scores"]))
        agent_evolution.append({
            "employee_id": ag["employee_id"],
            "agent_name": ag["agent_name"],
            "supervisor": ag["supervisor"],
            "coordination": ag["coordination"],
            "sector": ag["sector"],
            "count": ag["count"],
            "avg_score": round(ag["score_sum"] / ag["count"], 1),
            "zeroed": ag["zeroed"],
            "scores_seq": seq[-8:],
            "latest_score": seq[-1],
        })

    # Daily Trend Combo Chart (Power BI Volume + Avg Score + NCG)
    by_day: dict[str, dict] = {}
    for r in chron:
        day_key = str(r.get("contact_date") or str(r["created_at"])[:10])[:10]
        db = by_day.setdefault(day_key, {"date": day_key, "count": 0, "score_sum": 0.0, "ncg_count": 0, "above_target": 0})
        sc_v = float(r["final_score"])
        db["count"] += 1
        db["score_sum"] += sc_v
        if int(r.get("is_zeroed_ncg") or 0) == 1 or sc_v == 0.0:
            db["ncg_count"] += 1
        if int(r.get("is_above_target") or 0) == 1 or r.get("scorecard_id") == "SC-EXCEPTIONAL":
            db["above_target"] += 1
    daily_trend = [
        {
            "date": d["date"],
            "label": d["date"][5:] if len(d["date"]) >= 10 else d["date"],
            "count": d["count"],
            "avg_score": round(d["score_sum"] / d["count"], 1) if d["count"] else 0.0,
            "ncg_count": d["ncg_count"],
            "above_target": d["above_target"],
        }
        for d in sorted(by_day.values(), key=lambda x: x["date"])[-14:]
    ]

    # Interactive Scatter Plot Data (QA x CSAT across real operators)
    # Interactive Scatter Plot + Official BPO Quartiles (Q1 Best -> Q4 Critical) + KPI Offenders + Top Performers + Priority Audit Queue
    scatter_agents = []
    all_kpi_agents = []
    with sqlite3.connect(DB_PATH) as conn_sc:
        conn_sc.row_factory = sqlite3.Row
        kpi_rows = conn_sc.execute("""
            SELECT k.employee_id, k.qa_score, k.csat, k.recontact_24h_pct, k.repeat_7d_pct,
                   k.tma_sec, k.tph, k.l2_escalation_pct, k.monthly_audits,
                   u.full_name, u.supervisor_name
            FROM agent_kpis k
            LEFT JOIN users u ON u.employee_id = k.employee_id
            ORDER BY k.employee_id
        """).fetchall()
        for kr in kpi_rows:
            eid_k = str(kr["employee_id"]).upper()
            h_k = hierarchy.get(eid_k, {})
            coord_nm = h_k.get("coordinator") or "Coordenação de Atendimento"
            sup_nm = str(kr["supervisor_name"] or h_k.get("supervisor") or "")
            if flt.get("supervisor") and sup_nm != flt["supervisor"]:
                continue
            if flt.get("coordination") and coord_nm != flt["coordination"]:
                continue
            op_p_k = pbi_op_map.get(eid_k, {})
            if flt.get("site") and op_p_k.get("site_operacao") != flt["site"]:
                continue
            if flt.get("modality") and op_p_k.get("modalidade_atendimento") != flt["modality"]:
                continue
            qa_v = round(float(kr["qa_score"]), 1)
            cs_v = round(float(kr["csat"]), 2)
            rec_v = round(float(kr["recontact_24h_pct"]), 1)
            tma_v = int(kr["tma_sec"])
            l2_v = round(float(kr["l2_escalation_pct"]), 1)
            # Composite BPO score (0-100): 40% QA + 25% CSAT + 20% FCR(100-rec24*10) + 15% TMA adherence
            csat_norm = max(0.0, min(100.0, (cs_v / 5.0) * 100.0))
            fcr_norm = max(0.0, min(100.0, 100.0 - rec_v * 10.0))
            tma_norm = max(0.0, min(100.0, 100.0 - max(0, tma_v - 480) * 0.18))
            composite = round(qa_v * 0.40 + csat_norm * 0.25 + fcr_norm * 0.20 + tma_norm * 0.15, 1)
            quad = (
                "star" if qa_v >= 90 and cs_v >= 4.0 else
                ("disconnect" if qa_v >= 90 and cs_v < 4.0 else
                 ("risk" if qa_v < 90 and cs_v >= 4.0 else "critical"))
            )
            ag_eval_b = by_agent.get(eid_k, {})
            all_kpi_agents.append({
                "employee_id": eid_k,
                "agent_name": kr["full_name"] or eid_k,
                "supervisor": sup_nm,
                "coordination": coord_nm,
                "sector": h_k.get("sector") or "Atendimento L1",
                "qa_score": qa_v,
                "csat": cs_v,
                "recontact_24h_pct": rec_v,
                "repeat_7d_pct": round(float(kr["repeat_7d_pct"]), 1),
                "tma_sec": tma_v,
                "tph": round(float(kr["tph"]), 2),
                "l2_escalation_pct": l2_v,
                "monthly_audits": int(kr["monthly_audits"]),
                "portal_evals": int(ag_eval_b.get("count", 0)),
                "portal_zeroed": int(ag_eval_b.get("zeroed", 0)),
                "composite_score": composite,
                "quadrant": quad,
            })

    # Assign true BPO Quartiles: Q1 (Top 25% Best), Q2 (25-50%), Q3 (50-75%), Q4 (Bottom 25% Critical)
    all_kpi_agents.sort(key=lambda x: x["composite_score"], reverse=True)
    n_kpi = len(all_kpi_agents)
    for idx_k, a in enumerate(all_kpi_agents):
        pct_pos = (idx_k / n_kpi) if n_kpi else 0.0
        a["bpo_quartile"] = "Q1" if pct_pos < 0.25 else ("Q2" if pct_pos < 0.50 else ("Q3" if pct_pos < 0.75 else "Q4"))

    q_flt = flt.get("quartile", "").upper()
    quartile_summary = []
    for q_code, q_lbl, q_desc in (
        ("Q1", "Q1 · Top Performers (Melhor 25%)", "Referência QA + KPIs — monitorar p/ calibração e boas práticas ★"),
        ("Q2", "Q2 · Sólido / Na Meta (25%–50%)", "Performance consistente — ajustes finos de agilidade"),
        ("Q3", "Q3 · Atenção / Coaching (50%–75%)", "Risco moderado de queda — reforço direcionado com supervisão"),
        ("Q4", "Q4 · Crítico / Prioridade (Pior 25%)", "Principais ofensores QA × KPIs — monitorar imediatamente"),
    ):
        q_grp = [a for a in all_kpi_agents if a["bpo_quartile"] == q_code]
        qn = len(q_grp)
        quartile_summary.append({
            "quartile": q_code,
            "label": q_lbl,
            "desc": q_desc,
            "count": qn,
            "avg_qa": round(sum(a["qa_score"] for a in q_grp) / qn, 1) if qn else 0.0,
            "avg_csat": round(sum(a["csat"] for a in q_grp) / qn, 2) if qn else 0.0,
            "avg_recontact": round(sum(a["recontact_24h_pct"] for a in q_grp) / qn, 1) if qn else 0.0,
            "avg_tma": round(sum(a["tma_sec"] for a in q_grp) / qn) if qn else 0,
        })

    kpi_scoped = [a for a in all_kpi_agents if (not q_flt or a["bpo_quartile"] == q_flt)]
    if kpi_flt_code:
        kpi_scoped = analytics_v12.apply_kpi_filter_to_agents(kpi_scoped, kpi_flt_code)
    # Include ALL matching operators (fixes 95 ops vs 240 ops mismatch!)
    scatter_agents = sorted(kpi_scoped, key=lambda x: (x["portal_evals"], -x["qa_score"]), reverse=True)
    top_performers = sorted([a for a in kpi_scoped if a["bpo_quartile"] == "Q1"], key=lambda x: (x["composite_score"], x["portal_evals"]), reverse=True)[:10]
    if not top_performers:
        top_performers = kpi_scoped[:8]

    # Priority Audit Queue: Who MUST be monitored live right now (Q4 + low QA/NCG + bad CSAT/Recontato)
    priority_to_monitor = []
    for a in sorted(kpi_scoped, key=lambda x: (x["bpo_quartile"] != "Q4", x["qa_score"], x["csat"]))[:12]:
        reasons_p = []
        if a["bpo_quartile"] == "Q4":
            reasons_p.append("Quartil Q4")
        if a["portal_zeroed"] > 0:
            reasons_p.append(f"{a['portal_zeroed']} NCG")
        if a["qa_score"] < 85:
            reasons_p.append(f"QA {a['qa_score']}")
        if a["csat"] < 3.8:
            reasons_p.append(f"CSAT {a['csat']}")
        if a["recontact_24h_pct"] > 5.0:
            reasons_p.append(f"Recontato {a['recontact_24h_pct']}%")
        priority_to_monitor.append({**a, "priority_reason": " · ".join(reasons_p) or "Acompanhamento preventivo"})

    # KPI Offenders correlated with QA Score
    kpi_offenders = {
        "csat": sorted(kpi_scoped, key=lambda x: x["csat"])[:6],
        "recontact_24h": sorted(kpi_scoped, key=lambda x: x["recontact_24h_pct"], reverse=True)[:6],
        "tma": sorted(kpi_scoped, key=lambda x: x["tma_sec"], reverse=True)[:6],
        "l2_escalation": sorted(kpi_scoped, key=lambda x: x["l2_escalation_pct"], reverse=True)[:6],
    }

    # SCORECARD DIAGNOSTICS (Master-Detail DMAIC Cards: Top 3 Errors + Impact p.p. + Offenders + Defenders + Instant AI Insight!)
    sc_diag_map: dict[str, dict] = {}
    tot_evals_sc = max(1, len(rows))
    for r in rows:
        scid = r["scorecard_id"]
        b = sc_diag_map.setdefault(scid, {
            "scorecard_id": scid, "scorecard_name": r["scorecard_name"],
            "count": 0, "score_sum": 0.0, "zeroed": 0, "above_target": 0,
            "pillars": {}, "errors": {}, "sups": {}, "coords": {}, "agents": {}, "defenders": {},
        })
        sc_v = float(r["final_score"])
        is_z = int(r.get("is_zeroed_ncg") or 0) == 1 or sc_v == 0.0
        b["count"] += 1
        b["score_sum"] += sc_v
        if is_z:
            b["zeroed"] += 1
        if int(r.get("is_above_target") or 0) == 1 or scid == "SC-EXCEPTIONAL":
            b["above_target"] += 1
        pil = r["_pillar"]
        b["pillars"][pil] = b["pillars"].get(pil, 0) + 1
        ag_k = f"{r['agent_name']} ({r['agent_employee_id']})"
        if sc_v < 90 or is_z:
            b["sups"][r["_sup"]] = b["sups"].get(r["_sup"], 0) + 1
            b["coords"][r["_coord"]] = b["coords"].get(r["_coord"], 0) + 1
            b["agents"][ag_k] = b["agents"].get(ag_k, 0) + 1
        else:
            b["defenders"][ag_k] = b["defenders"].get(ag_k, 0) + 1
        for it in json.loads(r["items_json"] or "[]"):
            if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                pref = f"[{it['code']}] " if it.get("code") else ""
                lbl = (pref + str(it.get("label", it.get("id", "Critério"))).strip())[:160]
                b["errors"][lbl] = b["errors"].get(lbl, 0) + 1

    scorecard_diagnostics = []
    for b in sorted(sc_diag_map.values(), key=lambda x: x["count"], reverse=True):
        cnt = b["count"]
        avg_s = round(b["score_sum"] / cnt, 1) if cnt else 0.0
        z_pct = round((b["zeroed"] / cnt) * 100, 1) if cnt else 0.0
        loss_pp = round((cnt * max(0.0, 100.0 - avg_s)) / tot_evals_sc, 2)
        non_ok_pils = [(p, c) for p, c in b["pillars"].items() if "Sem Desvio" not in p]
        dom_pil = max(non_ok_pils, key=lambda x: x[1])[0] if non_ok_pils else "Sem Desvio (Conforme)"
        tot_err = sum(b["errors"].values())
        top3 = [
            {"criterion": k, "count": v, "pct": round((v / tot_err) * 100, 1) if tot_err else 0.0}
            for k, v in sorted(b["errors"].items(), key=lambda x: x[1], reverse=True)[:3]
        ]
        pil_list = [
            {"pillar": k, "count": v, "pct": round((v / cnt) * 100, 1)}
            for k, v in sorted(b["pillars"].items(), key=lambda x: x[1], reverse=True)
        ]
        top_sup = sorted(b["sups"].items(), key=lambda x: x[1], reverse=True)[:3]
        top_coord = sorted(b["coords"].items(), key=lambda x: x[1], reverse=True)[:3]
        top_ag = sorted(b["agents"].items(), key=lambda x: x[1], reverse=True)[:3]
        top_def = sorted(b["defenders"].items(), key=lambda x: x[1], reverse=True)[:3]
        top1_txt = top3[0]["criterion"] if top3 else "sem ofensor recorrente"
        auto_ins = (
            f"A ficha {b['scorecard_name']} soma {cnt} monitorias, média {avg_s}, NCG {z_pct}% e impacto de -{loss_pp:.2f} p.p. na nota global. "
            f"O pilar dominante é '{dom_pil}', puxado por '{top1_txt}'. "
            + (f"Maior concentração de desvios em {top_sup[0][0]} ({top_sup[0][1]} caso(s)). " if top_sup else "")
            + ("Ação DMAIC: calibração focal + reciclagem de 15 min nos Top 3 critérios." if avg_s < 85 else "Ficha saudável — usar defensores Q1 como benchmark de escuta.")
        )
        scorecard_diagnostics.append({
            "scorecard_id": b["scorecard_id"],
            "scorecard_name": b["scorecard_name"],
            "count": cnt,
            "avg_score": avg_s,
            "impact_pp": loss_pp,
            "zeroed_count": b["zeroed"],
            "zeroed_pct": z_pct,
            "above_target": b["above_target"],
            "dominant_pillar": dom_pil,
            "pillar_breakdown": pil_list,
            "top3_errors": top3,
            "top_offending_sups": [{"name": k, "count": v} for k, v in top_sup],
            "top_offending_coords": [{"name": k, "count": v} for k, v in top_coord],
            "top_offending_agents": [{"name": k, "count": v} for k, v in top_ag],
            "top_defenders": [{"name": k, "count": v} for k, v in top_def],
            "dmaic_summary": {
                "problem": f"Média {avg_s} (NCG {z_pct}%) · Impacto -{loss_pp:.2f} p.p. na operação.",
                "cause": f"{dom_pil} · {top1_txt[:95]}",
                "action": "Coaching nominal nos ofensores + guia rápido na KB." if avg_s < 85 else "Manter amostragem e replicar casos nota 100.",
            },
            "auto_insight": auto_ins,
        })

    # HIERARCHY OFFENDERS (Gerência -> Coordenação -> Supervisão with Worst Scorecard + Top Error + Avg KPIs)
    sup_kpi_map: dict[str, list[dict]] = {}
    coord_kpi_map: dict[str, list[dict]] = {}
    for ka in all_kpi_agents:
        sup_kpi_map.setdefault(ka["supervisor"], []).append(ka)
        coord_kpi_map.setdefault(ka["coordination"], []).append(ka)

    def build_hierarchy_offenders(level_key: str, kpi_lookup: dict[str, list[dict]]) -> list[dict]:
        grp: dict[str, dict] = {}
        for r in rows:
            nm = r[level_key]
            g = grp.setdefault(nm, {"name": nm, "count": 0, "score_sum": 0.0, "zeroed": 0, "sc_bad": {}, "errors": {}})
            sc_v = float(r["final_score"])
            is_z = int(r.get("is_zeroed_ncg") or 0) == 1 or sc_v == 0.0
            g["count"] += 1
            g["score_sum"] += sc_v
            if is_z:
                g["zeroed"] += 1
            if sc_v < 90 or is_z:
                g["sc_bad"][r["scorecard_name"]] = g["sc_bad"].get(r["scorecard_name"], 0) + 1
            for it in json.loads(r["items_json"] or "[]"):
                if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                    lbl = str(it.get("label", it.get("id")))[:64]
                    g["errors"][lbl] = g["errors"].get(lbl, 0) + 1
        out_h = []
        for g in grp.values():
            c = g["count"]
            klist = kpi_lookup.get(g["name"], [])
            out_h.append({
                "name": g["name"],
                "count": c,
                "avg_score": round(g["score_sum"] / c, 1) if c else 0.0,
                "zeroed_pct": round((g["zeroed"] / c) * 100, 1) if c else 0.0,
                "worst_scorecard": max(g["sc_bad"].items(), key=lambda x: x[1])[0] if g["sc_bad"] else "Nenhum",
                "top_error": max(g["errors"].items(), key=lambda x: x[1])[0] if g["errors"] else "Sem ofensor",
                "avg_csat": round(sum(x["csat"] for x in klist) / len(klist), 2) if klist else None,
                "avg_recontact": round(sum(x["recontact_24h_pct"] for x in klist) / len(klist), 1) if klist else None,
            })
        out_h.sort(key=lambda x: (x["avg_score"], -x["zeroed_pct"]))
        return out_h

    hierarchy_offenders = {
        "management": build_hierarchy_offenders("_mgmt", {}),
        "coordination": build_hierarchy_offenders("_coord", coord_kpi_map),
        "supervision": build_hierarchy_offenders("_sup", sup_kpi_map),
    }

    # MONTH-OVER-MONTH (Last 4 Months: 2026-09 .. 2026-12) & WEEK-OVER-WEEK (Last 4 Weeks of 2026-12)
    month_names = {"2026-09": "Set/26", "2026-10": "Out/26", "2026-11": "Nov/26", "2026-12": "Dez/26"}
    mom_buckets: dict[str, dict] = {}
    wow_buckets: dict[str, dict] = {}
    team_mom: dict[str, dict] = {}
    for r in rows:
        dt_s = str(r.get("contact_date") or str(r["created_at"])[:10])[:10]
        ym = dt_s[:7]
        sc_v = float(r["final_score"])
        is_z = int(r.get("is_zeroed_ncg") or 0) == 1 or sc_v == 0.0
        if ym in month_names:
            mb = mom_buckets.setdefault(ym, {"ym": ym, "label": month_names[ym], "count": 0, "score_sum": 0.0, "zeroed": 0})
            mb["count"] += 1
            mb["score_sum"] += sc_v
            if is_z:
                mb["zeroed"] += 1
            tm = team_mom.setdefault(r["_sup"], {"supervisor": r["_sup"], "months": {}, "weeks": {}})
            tmm = tm["months"].setdefault(ym, {"c": 0, "s": 0.0})
            tmm["c"] += 1
            tmm["s"] += sc_v
        if ym == "2026-12" and len(dt_s) >= 10:
            try:
                day_num = int(dt_s[8:10])
            except Exception:
                day_num = 28
            wk_key = "S1" if day_num <= 7 else ("S2" if day_num <= 14 else ("S3" if day_num <= 21 else "S4"))
            wk_lbl = {"S1": "Sem 1 (01–07/12)", "S2": "Sem 2 (08–14/12)", "S3": "Sem 3 (15–21/12)", "S4": "Sem 4 (22–31/12)"}[wk_key]
            wb = wow_buckets.setdefault(wk_key, {"week": wk_key, "label": wk_lbl, "count": 0, "score_sum": 0.0, "zeroed": 0})
            wb["count"] += 1
            wb["score_sum"] += sc_v
            if is_z:
                wb["zeroed"] += 1
            tm = team_mom.setdefault(r["_sup"], {"supervisor": r["_sup"], "months": {}, "weeks": {}})
            tmw = tm["weeks"].setdefault(wk_key, {"c": 0, "s": 0.0})
            tmw["c"] += 1
            tmw["s"] += sc_v

    mom_evolution = []
    for ym in ("2026-09", "2026-10", "2026-11", "2026-12"):
        mb = mom_buckets.get(ym, {"ym": ym, "label": month_names[ym], "count": 0, "score_sum": 0.0, "zeroed": 0})
        c = mb["count"]
        mom_evolution.append({
            "ym": ym, "label": mb["label"], "count": c,
            "avg_score": round(mb["score_sum"] / c, 1) if c else 0.0,
            "zeroed_pct": round((mb["zeroed"] / c) * 100, 1) if c else 0.0,
        })

    wow_evolution = []
    for wk, wlbl in (("S1", "Sem 1"), ("S2", "Sem 2"), ("S3", "Sem 3"), ("S4", "Sem 4")):
        wb = wow_buckets.get(wk, {"week": wk, "label": wlbl, "count": 0, "score_sum": 0.0, "zeroed": 0})
        c = wb["count"]
        wow_evolution.append({
            "week": wk, "label": wlbl, "count": c,
            "avg_score": round(wb["score_sum"] / c, 1) if c else 0.0,
            "zeroed_pct": round((wb["zeroed"] / c) * 100, 1) if c else 0.0,
        })

    team_mom_wow = []
    for sup_nm, tm in sorted(team_mom.items()):
        m_vals = {ym: (round(tm["months"][ym]["s"] / tm["months"][ym]["c"], 1) if ym in tm["months"] else None) for ym in ("2026-09", "2026-10", "2026-11", "2026-12")}
        w_vals = {wk: (round(tm["weeks"][wk]["s"] / tm["weeks"][wk]["c"], 1) if wk in tm["weeks"] else None) for wk in ("S1", "S2", "S3", "S4")}
        delta_mom = round(m_vals["2026-12"] - m_vals["2026-11"], 1) if (m_vals["2026-12"] is not None and m_vals["2026-11"] is not None) else None
        delta_wow = round(w_vals["S4"] - w_vals["S3"], 1) if (w_vals["S4"] is not None and w_vals["S3"] is not None) else None
        team_mom_wow.append({"supervisor": sup_nm, "months": m_vals, "weeks": w_vals, "delta_mom": delta_mom, "delta_wow": delta_wow})

    # Calibration Insights right inside Analytics (Most Calibrated vs Most Uncalibrated Supervisors!)
    cal_ov = compute_calibration_overview(user)
    cal_lb = cal_ov.get("leaderboard") or []
    sup_lb = [x for x in cal_lb if x["role"] == "supervisor"]
    calibration_insights = {
        "kpis": cal_ov.get("kpis") or {},
        "most_calibrated_supervisors": sorted(sup_lb, key=lambda x: (x["match_pct"], -x["mae"]), reverse=True)[:5],
        "most_uncalibrated_supervisors": sorted(sup_lb, key=lambda x: (x["match_pct"], -x["mae"]))[:5],
        "all_evaluators_count": len(cal_lb),
    }

    # Spotlight multi-week / multi-month operators for 1-click Operator Evolution Drill-Down!
    kpi_by_eid = {a["employee_id"]: a for a in all_kpi_agents}
    spotlight_operators = []
    for ag_b in sorted(by_agent.values(), key=lambda x: x["count"], reverse=True)[:14]:
        eid_a = ag_b["employee_id"]
        ka = kpi_by_eid.get(eid_a, {})
        spotlight_operators.append({
            "employee_id": eid_a,
            "agent_name": ag_b["agent_name"],
            "supervisor": ag_b["supervisor"],
            "count": ag_b["count"],
            "avg_score": round(ag_b["score_sum"] / ag_b["count"], 1),
            "zeroed": ag_b["zeroed"],
            "bpo_quartile": ka.get("bpo_quartile", "Q2"),
            "csat": ka.get("csat"),
            "recontact_24h_pct": ka.get("recontact_24h_pct"),
            "scores_seq": list(reversed(ag_b["scores"]))[-6:],
        })

    filtered_evaluations = [
        {
            "evaluation_id": r["evaluation_id"],
            "created_at": r["created_at"],
            "agent_employee_id": r["agent_employee_id"],
            "agent_name": r["agent_name"],
            "supervisor_name": r["_sup"],
            "scorecard_name": r["scorecard_name"],
            "channel": r["channel"],
            "product": r["product"],
            "final_score": round(float(r["final_score"]), 1),
            "is_zeroed_ncg": int(r.get("is_zeroed_ncg") or 0),
            "is_above_target": int(r.get("is_above_target") or 0),
            "root_cause_pillar": r["_pillar"],
            "evaluator_name": r["evaluator_name"],
        }
        for r in rows[:60]
    ]

    # Clean separation of the 14 official human supervisors vs Special Units (Squad IA / Ouvidoria L3)
    by_supervisor_all = finalize_groups(by_supervisor)
    by_supervisor_official = [s for s in by_supervisor_all if s["name"] in official_sup_names]
    special_units = [s for s in by_supervisor_all if s["name"] not in official_sup_names]

    # Clean 5 Official Pillars rollup + Separate Fraud/NCG breakdown
    five_pillars_clean = [
        {"pillar": p, "count": by_pillar_clean.get(p, 0), "pct": round((by_pillar_clean.get(p, 0) / total) * 100, 1) if total else 0.0}
        for p in (["Sem Desvio (Conforme)"] + analytics_v12.OFFICIAL_FIVE_PILLARS)
        if by_pillar_clean.get(p, 0) > 0
    ]
    five_pillars_clean.sort(key=lambda x: (x["pillar"] != "Sem Desvio (Conforme)", -x["count"]))
    fraud_ncg_breakdown = [
        {"label": k, "count": v, "pct": round((v / total) * 100, 1) if total else 0.0}
        for k, v in sorted(by_pillar_special.items(), key=lambda x: x[1], reverse=True)
    ]

    # Aggregated Matrix entities for Supervision (14) and Coordination levels so Matrix supports Operator / Supervision / Coordination!
    def agg_matrix_group(group_field: str, allowed_set: set[str] | None = None) -> list[dict]:
        buckets: dict[str, list[dict]] = {}
        for a in kpi_scoped:
            gname = a.get(group_field) or ""
            if not gname or (allowed_set is not None and gname not in allowed_set):
                continue
            buckets.setdefault(gname, []).append(a)
        res_m = []
        for gname, members in sorted(buckets.items()):
            cnt = len(members)
            qa_m = round(sum(x["qa_score"] for x in members) / cnt, 1)
            cs_m = round(sum(x["csat"] for x in members) / cnt, 2)
            res_m.append({
                "employee_id": gname,
                "agent_name": gname,
                "supervisor": gname if group_field == "supervisor" else "",
                "coordination": members[0]["coordination"],
                "headcount": cnt,
                "qa_score": qa_m,
                "csat": cs_m,
                "recontact_24h_pct": round(sum(x["recontact_24h_pct"] for x in members) / cnt, 1),
                "tma_sec": round(sum(x["tma_sec"] for x in members) / cnt),
                "tph": round(sum(x["tph"] for x in members) / cnt, 2),
                "l2_escalation_pct": round(sum(x["l2_escalation_pct"] for x in members) / cnt, 1),
                "bpo_quartile": "Q1" if qa_m >= 90 else ("Q2" if qa_m >= 84 else ("Q3" if qa_m >= 76 else "Q4")),
                "quadrant": "star" if qa_m >= 90 and cs_m >= 4.0 else ("disconnect" if qa_m >= 90 else ("risk" if cs_m >= 4.0 else "critical")),
            })
        return res_m

    matrix_supervisors = agg_matrix_group("supervisor", official_sup_names)
    matrix_coordinations = agg_matrix_group("coordination", None)

    # Filter team_mom_wow strictly to official 14 supervisors so MoM/WoW table is 100% clean
    team_mom_wow = [t for t in team_mom_wow if t["supervisor"] in official_sup_names]
    hierarchy_offenders["supervision"] = [s for s in hierarchy_offenders["supervision"] if s["name"] in official_sup_names]

    # V12 Executive Engines: Power BI Feed + KPI Cards MoM/WoW, Weekly Calibration Bar Chart, Dynamic Trend & Min-Effort Simulator, Executive Diagnostic Hub
    pbi_feed_data = powerbi_connector.compute_powerbi_analytics_feed(flt)
    kpi_cards_mom = analytics_v12.compute_kpi_cards_mom_wow(kpi_scoped or all_kpi_agents, mom_evolution, wow_evolution, powerbi_feed=pbi_feed_data)
    calibration_weekly = analytics_v12.compute_calibration_weekly_insights(DB_PATH, official_sups)
    trend_and_effort = analytics_v12.compute_trend_and_minimum_effort(all_kpi_agents, rows, official_sups, team_mom_wow)

    # Recent diagnostic email dispatches
    with sqlite3.connect(DB_PATH) as conn_d:
        conn_d.row_factory = sqlite3.Row
        conn_d.execute("""
            CREATE TABLE IF NOT EXISTS diagnostic_dispatches (
                dispatch_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, sent_by TEXT NOT NULL,
                audience_type TEXT NOT NULL, scope_label TEXT NOT NULL, recipient_name TEXT NOT NULL,
                recipient_email TEXT NOT NULL, subject TEXT NOT NULL, summary_text TEXT NOT NULL,
                html_body TEXT NOT NULL, delivery_mode TEXT NOT NULL, status TEXT NOT NULL
            )
        """)
        recent_dispatches = [
            dict(r) for r in conn_d.execute(
                "SELECT dispatch_id, created_at, sent_by, audience_type, scope_label, recipient_name, recipient_email, subject, summary_text, delivery_mode, status FROM diagnostic_dispatches ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
        ]

    # Lightweight AI QA summary from ai_qa_audits (for Qualidade IA × Humana comparison)
    ai_qa_summary: dict = {"total_audits": 0, "pillar_counts": {}, "ncg_count": 0}
    try:
        with sqlite3.connect(DB_PATH) as conn_ai:
            ai_rows = conn_ai.execute("SELECT ai_pillar, ai_is_zeroed_ncg FROM ai_qa_audits").fetchall()
            ai_qa_summary["total_audits"] = len(ai_rows)
            p_cnts: dict[str, int] = {}
            ncg_c = 0
            for ap, an in ai_rows:
                ap_s = str(ap or "").strip()
                if ap_s and "Sem Desvio" not in ap_s:
                    p_cnts[ap_s] = p_cnts.get(ap_s, 0) + 1
                if int(an or 0) == 1:
                    ncg_c += 1
            ai_qa_summary["pillar_counts"] = p_cnts
            ai_qa_summary["ncg_count"] = ncg_c
    except Exception:
        pass

    corr_agents = kpi_scoped if len(kpi_scoped) >= 5 else all_kpi_agents
    kpi_corr_pack = analytics_v12.compute_kpi_correlations_and_hypotheses(corr_agents, rows)

    result_payload = {
        "total_evaluations": total,
        "avg_score": avg_score,
        "zeroed_count": zeroed_count,
        "zeroed_rate_pct": zeroed_rate_pct,
        "dispute_count": dispute_count,
        "above_target_count": above_target_count,
        "filter_options": filter_options,
        "by_channel": finalize_groups(by_channel),
        "by_product": finalize_groups(by_product),
        "by_scorecard": finalize_groups(by_scorecard),
        "by_supervisor": by_supervisor_official,
        "special_units": special_units,
        "by_coordination": finalize_groups(by_coordination),
        "by_management": finalize_groups(by_management),
        "by_sector": finalize_groups(by_sector),
        "by_pillar": five_pillars_clean,
        "five_pillars_clean": five_pillars_clean,
        "fraud_ncg_breakdown": fraud_ncg_breakdown,
        "supervisor_coverage": {
            "total_supervisors": len(official_sups),
            "supervisors_monitored": monitored_sup_count,
            "supervisors_not_monitored": max(0, len(official_sups) - monitored_sup_count),
            "supervisors_who_audited": audited_sup_count,
            "supervisors_who_did_not_audit": max(0, len(official_sups) - audited_sup_count),
            "matrix": sup_matrix,
        },
        "pareto_offenders": pareto_offenders,
        "total_defects": total_defects,
        "kpi_correlations": kpi_corr_pack,
        "kpi_cards_mom": kpi_cards_mom,
        "score_evolution": score_evolution[-25:],
        "daily_trend": daily_trend,
        "scatter_agents": scatter_agents,
        "matrix_supervisors": matrix_supervisors,
        "matrix_coordinations": matrix_coordinations,
        "scorecard_diagnostics": scorecard_diagnostics,
        "calibration_insights": calibration_insights,
        "calibration_weekly": calibration_weekly,
        "trend_and_effort": trend_and_effort,
        "quartile_summary": quartile_summary,
        "top_performers": top_performers,
        "priority_to_monitor": priority_to_monitor,
        "kpi_offenders": kpi_offenders,
        "hierarchy_offenders": hierarchy_offenders,
        "mom_evolution": mom_evolution,
        "wow_evolution": wow_evolution,
        "team_mom_wow": team_mom_wow,
        "spotlight_operators": spotlight_operators,
        "filtered_evaluations": filtered_evaluations,
        "agent_evolution": agent_evolution[:20],
        "recent_dispatches": recent_dispatches,
    }
    result_payload["diagnostic_hub"] = analytics_v12.build_executive_diagnostic_hub(
        result_payload,
        trend_and_effort,
        calibration_weekly,
        official_sups,
        all_kpi_agents=kpi_scoped or all_kpi_agents,
        eval_rows=rows,
        ai_qa_summary=ai_qa_summary,
    )
    result_payload["powerbi_feed"] = pbi_feed_data
    return result_payload


def compute_operator_diagnostic(emp_id: str) -> dict:
    """Deep individual Operator Drill-Down: MoM (4 months), WoW (4 weeks), BPO Quartile, KPIs, Top Errors & Evaluations."""
    eid = emp_id.strip().upper()
    hier = load_roster_hierarchy().get(eid, {})
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        u = conn.execute("SELECT employee_id, full_name, corporate_email, supervisor_name, channel_focus, shift FROM users WHERE upper(employee_id)=?", (eid,)).fetchone()
        k = conn.execute("SELECT * FROM agent_kpis WHERE upper(employee_id)=?", (eid,)).fetchone()
        evals = [dict(r) for r in conn.execute("SELECT * FROM evaluations WHERE upper(agent_employee_id)=? ORDER BY contact_date ASC, created_at ASC", (eid,)).fetchall()]

    month_names = {"2026-09": "Set/26", "2026-10": "Out/26", "2026-11": "Nov/26", "2026-12": "Dez/26"}
    m_map: dict[str, list[float]] = {ym: [] for ym in month_names}
    w_map: dict[str, list[float]] = {"S1": [], "S2": [], "S3": [], "S4": []}
    err_counts: dict[str, int] = {}
    pil_counts: dict[str, int] = {}
    for e in evals:
        dt_s = str(e.get("contact_date") or str(e["created_at"])[:10])[:10]
        ym = dt_s[:7]
        sc_v = float(e["final_score"])
        if ym in m_map:
            m_map[ym].append(sc_v)
        if ym == "2026-12" and len(dt_s) >= 10:
            day_n = int(dt_s[8:10]) if dt_s[8:10].isdigit() else 28
            wk = "S1" if day_n <= 7 else ("S2" if day_n <= 14 else ("S3" if day_n <= 21 else "S4"))
            w_map[wk].append(sc_v)
        p = str(e.get("root_cause_pillar") or "Sem Desvio (Conforme)")
        if "Sem Desvio" not in p:
            pil_counts[p] = pil_counts.get(p, 0) + 1
        for it in json.loads(e.get("items_json") or "[]"):
            if it.get("answer") in ("Não conforme", "Parcial", "NCG"):
                lbl = str(it.get("label", it.get("id")))[:74]
                err_counts[lbl] = err_counts.get(lbl, 0) + 1

    mom = [{"ym": ym, "label": month_names[ym], "count": len(vals), "avg_score": round(sum(vals) / len(vals), 1) if vals else None} for ym, vals in m_map.items()]
    wow = [{"week": wk, "label": f"Sem {wk[1]}", "count": len(vals), "avg_score": round(sum(vals) / len(vals), 1) if vals else None} for wk, vals in w_map.items()]
    top_errors = [{"criterion": c, "count": n} for c, n in sorted(err_counts.items(), key=lambda x: x[1], reverse=True)[:4]]
    top_pillar = max(pil_counts.items(), key=lambda x: x[1])[0] if pil_counts else "Sem Desvio (Conforme)"

    k_dict = dict(k) if k else {}
    qa_now = float(k_dict.get("qa_score", 0))
    csat_now = float(k_dict.get("csat", 0))
    rec_now = float(k_dict.get("recontact_24h_pct", 0))
    insight = (
        f"Operador(a) {u['full_name'] if u else eid} acumula {len(evals)} monitorias (Nota QA atual {qa_now}, CSAT {csat_now}, Recontato 24h {rec_now}%). "
        + (f"Principal pilar de atenção: {top_pillar} ({top_errors[0]['criterion']}). " if top_errors else "Sem ofensores críticos recorrentes — excelente aderência às KBs. ")
        + ("Recomendação: aplicar feedback 1:1 semanal com escuta conjunta e monitoria de acompanhamento na próxima semana." if qa_now < 85 or csat_now < 3.8 else "Recomendação: manter cadência regular e usar atendimentos deste operador como referência em calibrações.")
    )

    return {
        "employee_id": eid,
        "agent_name": u["full_name"] if u else eid,
        "supervisor": u["supervisor_name"] if u else hier.get("supervisor", "—"),
        "coordination": hier.get("coordinator", "Coordenação de Atendimento"),
        "sector": hier.get("sector", u["channel_focus"] if u else "Atendimento L1"),
        "shift": u["shift"] if u else "",
        "kpis": k_dict,
        "mom": mom,
        "wow": wow,
        "top_errors": top_errors,
        "top_pillar": top_pillar,
        "ai_coaching_insight": insight,
        "powerbi_profile": powerbi_connector.get_operator_powerbi_profile(eid),
        "evaluations": [
            {
                "evaluation_id": e["evaluation_id"], "contact_date": e["contact_date"],
                "scorecard_name": e["scorecard_name"], "channel": e["channel"],
                "final_score": round(float(e["final_score"]), 1), "is_zeroed_ncg": int(e.get("is_zeroed_ncg") or 0),
                "ncg_code": e.get("ncg_code", ""), "root_cause_pillar": e.get("root_cause_pillar", ""),
                "evaluator_name": e["evaluator_name"],
            }
            for e in reversed(evals)
        ],
    }


def compute_calibration_overview(user: dict) -> dict:
    """
    Enterprise QA Calibration Engine (COPC / ICCM Inter-Rater Reliability):
    - Supports Analista x Supervisores, Analista x Monitores, Monitor x Supervisores,
      Monitor x Cliente/BPO, Monitor x IA Cajuí, and Contra-Monitoria Nota 100 (Audit-the-Auditor).
    - Computes overall Match % (within ±tolerance & NCG alignment), NCG Match %,
      Item-level Variance Heatmap (who got each criterion right vs wrong),
      and Evaluator Bias (Leniente / Mão Leve vs Rigoroso / Mão Pesada).
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        sess_rows = [dict(r) for r in conn.execute("SELECT * FROM calibration_sessions ORDER BY created_at DESC").fetchall()]
        score_rows = [dict(r) for r in conn.execute("SELECT * FROM calibration_scores ORDER BY submitted_at ASC").fetchall()]
        sched_rows = [dict(r) for r in conn.execute("SELECT * FROM calibration_schedule ORDER BY schedule_id ASC").fetchall()]
        nota100_rows = [
            dict(r) for r in conn.execute(
                """
                SELECT evaluation_id, created_at, scorecard_id, scorecard_name, evaluator_name, evaluator_role,
                       agent_name, supervisor_name, channel, product, protocol, final_score, is_above_target
                FROM evaluations
                WHERE final_score >= 95
                ORDER BY CASE WHEN evaluator_role='supervisor' THEN 0 WHEN evaluator_role='monitor' THEN 1 ELSE 2 END, created_at DESC
                LIMIT 30
                """
            ).fetchall()
        ]
        recent_evals = [
            dict(r) for r in conn.execute(
                """
                SELECT evaluation_id, scorecard_id, scorecard_name, evaluator_name, evaluator_role,
                       agent_name, supervisor_name, channel, protocol, final_score, is_zeroed_ncg, ncg_code,
                       media_url, media_type, transcript, tabulation_status, root_cause_pillar, cause_comment
                FROM evaluations
                ORDER BY created_at DESC LIMIT 50
                """
            ).fetchall()
        ]
        eval_lookup = {r["evaluation_id"]: r for r in recent_evals}
        for sr_s in sess_rows:
            ev_id_l = sr_s.get("evaluation_id")
            if ev_id_l and ev_id_l not in eval_lookup:
                r_extra = conn.execute("SELECT * FROM evaluations WHERE evaluation_id=?", (ev_id_l,)).fetchone()
                if r_extra:
                    eval_lookup[ev_id_l] = dict(r_extra)

    scores_by_sess: dict[str, list[dict]] = {}
    for sr in score_rows:
        scores_by_sess.setdefault(sr["session_id"], []).append(sr)

    calibrated_eval_ids = {s["evaluation_id"] for s in sess_rows if s.get("evaluation_id") and "Nota 100" in str(s.get("calibration_model", ""))}

    enriched_sessions = []
    evaluator_stats: dict[str, dict] = {}
    total_entries = 0
    total_matched = 0
    total_ncg_matched = 0
    false_100_count = 0

    for s in sess_rows:
        sid = s["session_id"]
        linked_ev = eval_lookup.get(s.get("evaluation_id") or "", {})
        # Inherit real media, transcript, description & systemic classification from linked evaluation if not manually overridden
        if not s.get("media_url") and linked_ev.get("media_url"):
            s["media_url"] = linked_ev["media_url"]
        if not s.get("media_type") and linked_ev.get("media_type"):
            s["media_type"] = linked_ev["media_type"]
        if not s.get("transcript") and linked_ev.get("transcript"):
            s["transcript"] = linked_ev["transcript"]
        if not s.get("contact_description"):
            s["contact_description"] = (
                linked_ev.get("cause_comment")
                or f"Contato {s.get('channel', 'Voz')} · Ficha {s.get('scorecard_name', '')} · Operador {s.get('agent_name', '')} · Protocolo {s.get('protocol') or '—'}."
            )
        if not s.get("system_evidence_note"):
            tab_st = linked_ev.get("tabulation_status") or "Correta"
            s["system_evidence_note"] = f"Registro Salesforce/IXC verificado · Palitagem/Classificação observada no sistema: {tab_st}."
        if not s.get("golden_pillar") or s.get("golden_pillar") == "Sem Desvio (Conforme)":
            if linked_ev.get("root_cause_pillar"):
                s["golden_pillar"] = linked_ev["root_cause_pillar"]
        if not s.get("golden_tabulation_ok"):
            tab_st = str(linked_ev.get("tabulation_status") or "Correta")
            s["golden_tabulation_ok"] = (
                "Sim · Classificado Corretamente" if tab_st == "Correta" else
                ("Não · Sem Classificação / Não Tabulado" if tab_st == "Ausente" else "Não · Classificação Incorreta")
            )

        g_score = float(s["golden_score"])
        g_ncg = int(s.get("golden_ncg") or 0)
        g_tab = str(s.get("golden_tabulation_ok") or "Sim · Classificado Corretamente")
        g_pil = str(s.get("golden_pillar") or "Sem Desvio (Conforme)")
        tol = float(s.get("tolerance_pts") or 5.0)
        g_items = json.loads(s.get("golden_items_json") or "[]")
        raw_scores = scores_by_sess.get(sid, [])

        is_blind_hidden = (
            int(s.get("blind_mode") or 0) == 1
            and s.get("status") == "Aberta"
            and user["role"] not in QUALITY_ROLES
            and not any(sc["participant_name"] == user["full_name"] for sc in raw_scores)
        )

        participants = []
        matched_cnt = 0
        ncg_matched_cnt = 0
        tab_matched_cnt = 0
        tab_answered_cnt = 0
        pil_matched_cnt = 0
        pil_answered_cnt = 0
        score_vals = []

        for sc in raw_scores:
            p_score = float(sc["score"])
            p_ncg = int(sc.get("has_ncg") or 0)
            p_tab = str(sc.get("tabulation_ok") or "").strip()
            p_pil = str(sc.get("root_cause_pillar") or "").strip()
            tab_match = (p_tab == g_tab) if p_tab else None
            pil_match = (p_pil == g_pil) if p_pil else None
            if tab_match is not None:
                tab_answered_cnt += 1
                if tab_match:
                    tab_matched_cnt += 1
            if pil_match is not None:
                pil_answered_cnt += 1
                if pil_match:
                    pil_matched_cnt += 1
            delta = round(p_score - g_score, 1)
            ncg_ok = (p_ncg == g_ncg)
            score_ok = abs(delta) <= tol
            is_match = ncg_ok and score_ok
            if not ncg_ok:
                bias_label = "Divergência NCG (Leniente)" if (g_ncg == 1 and p_ncg == 0) else "Divergência NCG (Rigoroso)"
                bias_type = "lenient" if (g_ncg == 1 and p_ncg == 0) else "strict"
            elif is_match:
                bias_label = "Alinhado (Match)"
                bias_type = "match"
            elif delta > tol:
                bias_label = f"Leniente / Mão Leve (+{delta:.0f})"
                bias_type = "lenient"
            else:
                bias_label = f"Rigoroso / Mão Pesada ({delta:.0f})"
                bias_type = "strict"

            is_false_100 = (p_score >= 98 and g_score <= 85)
            if is_false_100:
                false_100_count += 1

            p_items = json.loads(sc.get("items_json") or "[]")
            p_item_map = {str(it.get("id")): str(it.get("answer", "")) for it in p_items}

            if is_match:
                matched_cnt += 1
                total_matched += 1
            if ncg_ok:
                ncg_matched_cnt += 1
                total_ncg_matched += 1
            total_entries += 1
            score_vals.append(p_score)

            # Aggregate per-evaluator leaderboard stats
            ev_key = sc["participant_name"]
            eb = evaluator_stats.setdefault(ev_key, {
                "name": ev_key, "role": sc["participant_role"], "sessions": 0,
                "matches": 0, "ncg_matches": 0, "delta_sum": 0.0, "abs_delta_sum": 0.0,
                "lenient_cnt": 0, "strict_cnt": 0, "false_100_cnt": 0,
            })
            eb["sessions"] += 1
            if is_match:
                eb["matches"] += 1
            if ncg_ok:
                eb["ncg_matches"] += 1
            eb["delta_sum"] += delta
            eb["abs_delta_sum"] += abs(delta)
            if bias_type == "lenient":
                eb["lenient_cnt"] += 1
            elif bias_type == "strict":
                eb["strict_cnt"] += 1
            if is_false_100:
                eb["false_100_cnt"] += 1

            participants.append({
                "score_entry_id": sc["score_entry_id"],
                "participant_name": sc["participant_name"],
                "participant_role": sc["participant_role"],
                "score": None if is_blind_hidden else p_score,
                "has_ncg": p_ncg,
                "ncg_code": sc.get("ncg_code", ""),
                "delta": None if is_blind_hidden else delta,
                "is_match": is_match,
                "ncg_match": ncg_ok,
                "bias_label": "Oculto (Modo Cego)" if is_blind_hidden else bias_label,
                "bias_type": "blind" if is_blind_hidden else bias_type,
                "is_false_100": is_false_100,
                "tabulation_ok": "Oculto" if is_blind_hidden else p_tab,
                "tabulation_match": tab_match,
                "root_cause_pillar": "Oculto" if is_blind_hidden else p_pil,
                "pillar_match": pil_match,
                "evidence_verified": int(sc.get("evidence_verified") or 1),
                "item_answers": {} if is_blind_hidden else p_item_map,
                "notes": "" if is_blind_hidden else sc.get("notes", ""),
                "submitted_at": sc["submitted_at"],
            })

        # Item-level variance heatmap
        item_heatmap = []
        for gi in g_items:
            iid = str(gi.get("id", ""))
            g_ans = str(gi.get("answer", "Conforme"))
            cells = []
            right_cnt = 0
            answered_cnt = 0
            for p in participants:
                pa = p["item_answers"].get(iid, "")
                if pa:
                    answered_cnt += 1
                    hit = (pa == g_ans)
                    if hit:
                        right_cnt += 1
                    cells.append({"participant": p["participant_name"], "answer": pa, "match": hit})
                else:
                    cells.append({"participant": p["participant_name"], "answer": "—", "match": None})
            item_irr = round((right_cnt / answered_cnt) * 100, 1) if answered_cnt else None
            item_heatmap.append({
                "id": iid,
                "label": gi.get("label", iid),
                "golden_answer": g_ans,
                "item_match_pct": item_irr,
                "cells": cells,
            })

        n_p = len(participants)
        match_pct = round((matched_cnt / n_p) * 100, 1) if n_p else 0.0
        ncg_match_pct = round((ncg_matched_cnt / n_p) * 100, 1) if n_p else 100.0
        tab_match_pct = round((tab_matched_cnt / tab_answered_cnt) * 100, 1) if tab_answered_cnt else None
        pil_match_pct = round((pil_matched_cnt / pil_answered_cnt) * 100, 1) if pil_answered_cnt else None
        mean_p = (sum(score_vals) / n_p) if n_p else g_score
        stddev = round(math.sqrt(sum((v - mean_p) ** 2 for v in score_vals) / n_p), 1) if n_p >= 2 else 0.0
        spread = round(max(score_vals) - min(score_vals), 1) if n_p >= 2 else 0.0

        enriched_sessions.append({
            **{k: v for k, v in s.items() if k != "golden_items_json"},
            "golden_items": g_items,
            "participants": participants,
            "participant_count": n_p,
            "match_pct": match_pct,
            "ncg_match_pct": ncg_match_pct,
            "tabulation_match_pct": tab_match_pct,
            "pillar_match_pct": pil_match_pct,
            "stddev": stddev,
            "spread": spread,
            "blind_hidden_for_user": is_blind_hidden,
            "item_heatmap": item_heatmap,
        })

    leaderboard = []
    for eb in evaluator_stats.values():
        n = eb["sessions"]
        mp = round((eb["matches"] / n) * 100, 1) if n else 0.0
        avg_d = round(eb["delta_sum"] / n, 1) if n else 0.0
        profile = "Calibrado (COPC)" if mp >= 85 else ("Tendência Leniente (Mão Leve)" if avg_d > 3 else ("Tendência Rigorosa (Mão Pesada)" if avg_d < -3 else "Oscilante (Revisar Critérios)"))
        leaderboard.append({
            "name": eb["name"],
            "role": eb["role"],
            "sessions": n,
            "match_pct": mp,
            "ncg_match_pct": round((eb["ncg_matches"] / n) * 100, 1) if n else 100.0,
            "avg_delta": avg_d,
            "mae": round(eb["abs_delta_sum"] / n, 1) if n else 0.0,
            "false_100_cnt": eb["false_100_cnt"],
            "profile": profile,
        })
    leaderboard.sort(key=lambda x: (x["match_pct"], -x["mae"]), reverse=True)

    for c100 in nota100_rows:
        c100["already_spot_checked"] = c100["evaluation_id"] in calibrated_eval_ids

    return {
        "kpis": {
            "total_sessions": len(enriched_sessions),
            "open_sessions": sum(1 for s in enriched_sessions if s["status"] != "Encerrada"),
            "global_match_pct": round((total_matched / total_entries) * 100, 1) if total_entries else 0.0,
            "global_ncg_match_pct": round((total_ncg_matched / total_entries) * 100, 1) if total_entries else 100.0,
            "copc_target_pct": 85.0,
            "false_100_detected": false_100_count,
            "avg_participants": round(total_entries / len(enriched_sessions), 1) if enriched_sessions else 0.0,
        },
        "sessions": enriched_sessions,
        "leaderboard": leaderboard,
        "schedule": sched_rows,
        "nota100_candidates": nota100_rows,
        "recent_evaluations": recent_evals,
    }


def compute_staff_productivity(user: dict) -> dict:
    """
    Role-scoped Staff Productivity & Logged-in Time (STRICTLY separated from Operational Analytics):
      - monitor     : own productivity only
      - supervisor  : own productivity + team summary
      - qa_analyst  : own + all Monitors + all Supervisors
      - coordinator : own + all Analysts + all Monitors + all Supervisors (full QA & Leadership team)
    """
    role = user["role"]
    settings = get_portal_settings()
    voice_goal = settings["voice_daily_goal"]
    chat_goal = settings["chat_daily_goal"]

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        evals = [dict(r) for r in conn.execute("SELECT * FROM evaluations ORDER BY created_at DESC").fetchall()]
        staff_users = [
            dict(r) for r in conn.execute(
                "SELECT employee_id, username, corporate_email, full_name, display_name, role, channel_focus, avatar_url FROM users WHERE role IN ('coordinator','qa_analyst','monitor','supervisor') AND is_active=1 ORDER BY role, full_name"
            ).fetchall()
        ]
        sess_rows = conn.execute(
            "SELECT employee_id, SUM(logged_seconds) AS total_logged, MAX(last_ping_at) AS last_ping FROM user_sessions_log GROUP BY employee_id"
        ).fetchall()
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_rows = conn.execute(
            "SELECT employee_id, logged_seconds FROM user_sessions_log WHERE work_date=?",
            (today_str,),
        ).fetchall()

    logged_total_map = {r[0]: int(r[1] or 0) for r in sess_rows}
    last_ping_map = {r[0]: str(r[2] or "") for r in sess_rows}
    logged_today_map = {r[0]: int(r[1] or 0) for r in today_rows}

    # Filter visible staff members strictly by RBAC hierarchy
    if role == "monitor":
        visible_staff = [u for u in staff_users if u["employee_id"] == user["employee_id"]]
    elif role == "supervisor":
        visible_staff = [u for u in staff_users if u["employee_id"] == user["employee_id"]]
    elif role == "qa_analyst":
        visible_staff = [u for u in staff_users if u["employee_id"] == user["employee_id"] or u["role"] in ("monitor", "supervisor")]
    else:  # coordinator sees everyone
        visible_staff = staff_users

    visible_usernames = {u["username"] for u in visible_staff}
    scoped_evals = [e for e in evals if e["evaluator_username"] in visible_usernames]

    by_uname: dict[str, list[dict]] = {}
    for e in scoped_evals:
        by_uname.setdefault(e["evaluator_username"], []).append(e)

    by_role_counts = {"monitor": 0, "supervisor": 0, "qa_analyst": 0, "coordinator": 0}
    staff_rows = []
    for u in visible_staff:
        u_evals = by_uname.get(u["username"], [])
        cnt = len(u_evals)
        voice_cnt = sum(1 for e in u_evals if e["channel"] == "Voz")
        chat_cnt = cnt - voice_cnt
        audit_sec = sum(int(e.get("audit_duration_sec") or 0) for e in u_evals)
        avg_sec = round(audit_sec / cnt, 1) if cnt else 0.0
        avg_sc = round(sum(float(e["final_score"]) for e in u_evals) / cnt, 1) if cnt else None
        logged_sec = max(logged_total_map.get(u["employee_id"], 0), audit_sec)
        logged_today = logged_today_map.get(u["employee_id"], 0)
        occ_pct = round(min(100.0, (audit_sec / logged_sec) * 100), 1) if logged_sec > 0 else 0.0

        ch_low = str(u.get("channel_focus") or "").lower()
        if u["role"] == "monitor":
            goal = chat_goal if ("chat" in ch_low or "digital" in ch_low or "whats" in ch_low) else voice_goal
        elif u["role"] == "supervisor":
            goal = 5
        else:
            goal = 10

        today_evals = sum(1 for e in u_evals if str(e.get("created_at", "")).startswith(today_str))
        attain_pct = round((today_evals / goal) * 100, 1) if goal > 0 else 0.0
        by_role_counts[u["role"]] = by_role_counts.get(u["role"], 0) + cnt

        staff_rows.append({
            "employee_id": u["employee_id"],
            "username": u["username"],
            "full_name": str(u.get("display_name") or "").strip() or u["full_name"],
            "role": u["role"],
            "channel_focus": u.get("channel_focus") or "Todos",
            "avatar_url": u.get("avatar_url") or "",
            "is_self": u["employee_id"] == user["employee_id"],
            "total_count": cnt,
            "today_count": today_evals,
            "voice_count": voice_cnt,
            "chat_count": chat_cnt,
            "audit_duration_sec": audit_sec,
            "avg_sec": avg_sec,
            "logged_in_sec": logged_sec,
            "logged_today_sec": logged_today,
            "occupancy_pct": occ_pct,
            "daily_goal": goal,
            "goal_attainment_pct": attain_pct,
            "avg_score": avg_sc,
            "last_ping_at": last_ping_map.get(u["employee_id"], ""),
        })

    # Put current user first, then by total_count desc
    staff_rows.sort(key=lambda x: (0 if x["is_self"] else 1, -x["total_count"], -x["logged_in_sec"]))
    self_row = next((r for r in staff_rows if r["is_self"]), None)

    total_evals = sum(r["total_count"] for r in staff_rows)
    total_audit_sec = sum(r["audit_duration_sec"] for r in staff_rows)
    total_logged_sec = sum(r["logged_in_sec"] for r in staff_rows)

    return {
        "viewer_role": role,
        "scope_label": (
            "Minha Produtividade (Individual)" if role in ("monitor", "supervisor")
            else ("Minha Produtividade + Monitores & Supervisores (Analista)" if role == "qa_analyst"
                  else "Produtividade Global · Analistas, Monitores & Supervisores (Coordenação)")
        ),
        "settings": settings,
        "self_summary": self_row,
        "team_totals": {
            "staff_count": len(staff_rows),
            "total_evaluations": total_evals,
            "total_audit_sec": total_audit_sec,
            "total_logged_sec": total_logged_sec,
            "avg_sec_per_audit": round(total_audit_sec / total_evals, 1) if total_evals else 0.0,
            "by_role": by_role_counts,
        },
        "staff": staff_rows,
        "recent": [
            {
                "evaluation_id": r["evaluation_id"], "created_at": r["created_at"],
                "evaluator_name": r["evaluator_name"], "evaluator_role": r["evaluator_role"],
                "agent_name": r["agent_name"], "channel": r["channel"],
                "audit_duration_sec": r["audit_duration_sec"], "final_score": r["final_score"],
            }
            for r in scoped_evals[:15]
        ],
    }


def compute_productivity(user: dict) -> dict:
    """Backward-compatible wrapper returning operational analytics."""
    return compute_operational_analytics(user, {})


class PortalRequestHandler(BaseHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Permissions-Policy", "camera=(), geolocation=(), payment=(), usb=(), microphone=(self)")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Content-Security-Policy", CSP_POLICY)
        fwd_proto = str(self.headers.get("X-Forwarded-Proto", "")).lower()
        if fwd_proto == "https" or os.environ.get("RENDER", "").lower() == "true":
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        super().end_headers()

    def _client_ip(self) -> str:
        xff = str(self.headers.get("X-Forwarded-For", "")).strip()
        if xff:
            return xff.split(",")[0].strip() or "unknown"
        return str(self.client_address[0]) if self.client_address else "unknown"

    def _enforce_rate_limit(self, bucket: str, key: str, limit: int, window_sec: int = 60) -> bool:
        allowed, retry_after = _RATE_LIMITER.allow(bucket, key, limit=limit, window_sec=window_sec)
        if not allowed:
            raw = json.dumps({
                "error": "Limite de requisições excedido. Aguarde alguns segundos e tente novamente.",
                "retry_after_sec": retry_after,
            }, ensure_ascii=False).encode("utf-8")
            self.send_response(429)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Retry-After", str(retry_after))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return False
        return True

    def _send_json(self, payload: dict, status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length > MAX_JSON_BODY_BYTES:
            return {"__payload_too_large__": True, "__bytes__": length}
        return json.loads(self.rfile.read(length).decode("utf-8")) if length > 0 else {}

    def _current_user(self) -> dict | None:
        token = self.headers.get("X-Session-Token", "").strip()
        return load_session_user(token)

    def _require_auth(self, allowed_roles: tuple[str, ...] | None = None) -> dict | None:
        user = self._current_user()
        if not user:
            self._send_json({"error": "Sessão não autenticada. Faça login novamente."}, 401)
            return None
        if allowed_roles and user["role"] not in allowed_roles:
            self._send_json({"error": "Seu perfil de acesso não possui permissão para esta ação."}, 403)
            return None
        return user

    def do_GET(self) -> None:
        path = unquote(urlparse(self.path).path)

        if path in ("/", "/index.html", "/portal_monitoria.html"):
            raw = HTML_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/health":
            with sqlite3.connect(DB_PATH, timeout=2.0) as conn:
                ev_n = conn.execute("SELECT COUNT(*) FROM evaluations").fetchone()[0]
                op_n = conn.execute("SELECT COUNT(*) FROM users WHERE role='agent' AND is_active=1").fetchone()[0]
                try:
                    aqa_n = conn.execute("SELECT COUNT(*) FROM ai_qa_audits").fetchone()[0]
                except Exception:
                    aqa_n = 0
            self._send_json({
                "ok": True,
                "service": "cajui-qa-portal",
                "version": "V16.0-SecHardened",
                "build": "v16.0-sec-hardened-2027-01-02",
                "security_hardening": {
                    "csp_enabled": True,
                    "headers": ["CSP", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Permissions-Policy", "COOP"],
                    "password_kdf": "pbkdf2_sha256",
                    "rate_limit_enabled": True,
                    "anti_traversal_enabled": True,
                    "xss_sanitization_enabled": True,
                    "pii_shield_enabled": True,
                },
                "ai_provider": load_ai_config().get("provider", "none"),
                "evaluations": ev_n,
                "operators": op_n,
                "ai_qa_count": aqa_n,
                "hydrating": bool(_BG_HYDRATE_STATUS["running"]),
                "storage": db_adapter.get_storage_status(),
                "rag_engine": rag_vector_engine.get_rag_engine_status(),
            })
            return

        if path == "/api/auth/me":
            user = self._require_auth()
            if user:
                self._send_json({"user": user, "settings": get_portal_settings()})
            return

        if path == "/api/scorecards":
            if not self._require_auth():
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = [dict(r) for r in conn.execute("SELECT * FROM scorecards WHERE is_active=1 ORDER BY scorecard_id").fetchall()]
            for r in rows:
                r["sections"] = number_scorecard_sections(json.loads(r.pop("sections_json")))
                r["scorecard_type"] = r.get("scorecard_type") or SCORECARD_TYPE_MAP.get(r["scorecard_id"], "Qualidade QA")
            self._send_json({"scorecards": rows})
            return

        if path == "/api/fcr/lookup":
            if not self._require_auth(ADMIN_ROLES):
                return
            qs = parse_qs(urlparse(self.path).query)
            cid = (qs.get("customer_id", [""])[0] or "").strip().upper()
            first_prot = (qs.get("protocol", [""])[0] or "").strip()
            found = None
            if cid:
                # 1. Check subsequent contact (Chamada 2) in SQLite evaluations for this customer
                with sqlite3.connect(DB_PATH) as conn:
                    conn.row_factory = sqlite3.Row
                    nxt = conn.execute(
                        "SELECT protocol, channel, agent_name, agent_employee_id, contact_date, contact_time, cause_comment, improvements FROM evaluations WHERE upper(customer_id)=? AND protocol!=? ORDER BY created_at DESC LIMIT 1",
                        (cid, first_prot),
                    ).fetchone()
                if nxt:
                    found = {
                        "found": True,
                        "source": "Histórico Portal Cajuí QA (Chamada 2)",
                        "second_protocol": nxt["protocol"] or "—",
                        "second_channel": nxt["channel"],
                        "second_agent": f"{nxt['agent_name']} ({nxt['agent_employee_id']})",
                        "return_interval": "Entre 6h e 12h",
                        "same_reason": "Sim",
                        "resolved_second": "Sim",
                        "fcr_root_cause": nxt["cause_comment"] or nxt["improvements"] or "Retorno localizado automaticamente na base Cajuí em <24h após o 1º contato.",
                        "journey_summary": f"1º contato avaliado (Prot. {first_prot or '—'}) → Cliente retornou em <24h no 2º contato em {nxt['contact_date']} {nxt['contact_time']} via {nxt['channel']} (Prot. {nxt['protocol']}).",
                    }
                else:
                    # 1b. Check real December 2026 FCR chains (1st -> 2nd -> 3rd call in Base_Atendimentos_Dezembro_2026.csv)
                    dec_hit = powerbi_connector.lookup_fcr_chain_from_december(cid, first_prot)
                    if dec_hit:
                        found = dec_hit
                    else:
                        # 2. Lookup subsequent return contact in official Cajuí CRM / Salesforce Service Cloud
                        kb_path = ROOT_DIR.parent.parent / "kb_upgrade_planos" / "force-app" / "main" / "default" / "staticresources" / "kbCajuiDados.json"
                        if kb_path.exists():
                            try:
                                kb_raw = json.loads(kb_path.read_text(encoding="utf-8"))
                                cli_hit = next((c for c in kb_raw.get("cli", []) if str(c.get("cod", "")).upper() == cid), None)
                                if cli_hit:
                                    ret_prot = str(cli_hit.get("prot") or f"20261205{cid[-4:]}99")
                                    if ret_prot == first_prot:
                                        ret_prot = f"{ret_prot[:-2]}98"
                                    found = {
                                        "found": True,
                                        "source": "CRM Cajuí / Salesforce Service Cloud (Chamada 2)",
                                        "second_protocol": ret_prot,
                                        "second_channel": str(cli_hit.get("canal") or "Chat (site e app)"),
                                        "second_agent": "Atendimento posterior (L1/L2 Salesforce)",
                                        "return_interval": "Entre 12h e 18h",
                                        "same_reason": "Sim",
                                        "resolved_second": "Escalonado L2/L3",
                                        "fcr_root_cause": f"Após o 1º atendimento avaliado, o cliente {cli_hit.get('nome')} ({cli_hit.get('plano')}) retornou em <24h sobre '{cli_hit.get('sub')}' ({cli_hit.get('kb')}).",
                                        "journey_summary": f"1º contato avaliado (Prot. {first_prot or '—'}) → 2º contato localizado no Salesforce sob protocolo {ret_prot} ({cli_hit.get('canal')}) pelo mesmo motivo ({cli_hit.get('sub')}).",
                                    }
                            except Exception:
                                pass
            self._send_json(found or {"found": False, "message": "Nenhum 2º atendimento (rechamada <24h) encontrado automaticamente para este cliente."})
            return

        if path == "/api/agents":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                kpi_map = {
                    r["employee_id"]: dict(r)
                    for r in conn.execute("SELECT * FROM agent_kpis").fetchall()
                }
                if user["role"] == "supervisor":
                    rows = conn.execute(
                        "SELECT employee_id, username, corporate_email, full_name, channel_focus, supervisor_name, shift FROM users WHERE role='agent' AND is_active=1 AND supervisor_name=? ORDER BY full_name",
                        (user["full_name"],),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT employee_id, username, corporate_email, full_name, channel_focus, supervisor_name, shift FROM users WHERE role='agent' AND is_active=1 ORDER BY full_name"
                    ).fetchall()
            out_agents = []
            hier = load_roster_hierarchy()
            with sqlite3.connect(DB_PATH) as conn2:
                eval_scores_map: dict[str, list[float]] = {}
                for er in conn2.execute("SELECT agent_employee_id, final_score FROM evaluations ORDER BY created_at ASC").fetchall():
                    eval_scores_map.setdefault(str(er[0]).upper(), []).append(round(float(er[1]), 1))
            for r in rows:
                d = dict(r)
                h = hier.get(d["employee_id"].upper(), {})
                sw_start, sw_end = get_shift_window_bounds(h.get("sector") or d.get("channel_focus", ""), d.get("shift", ""))
                d["sector"] = h.get("sector", "")
                d["coordinator_name"] = h.get("coordinator", "")
                d["shift_start"] = sw_start
                d["shift_end"] = sw_end
                d["kpis"] = dict(kpi_map.get(d["employee_id"], {}))
                live_hist = eval_scores_map.get(d["employee_id"].upper(), [])
                if live_hist:
                    d["kpis"]["live_scores_history"] = live_hist[-8:]
                    d["kpis"]["qa_score"] = round(sum(live_hist) / len(live_hist), 1)
                    d["kpis"]["monthly_audits"] = len(live_hist)
                pbi_prof = powerbi_connector.get_operator_powerbi_profile(d["employee_id"])
                if pbi_prof:
                    d["powerbi_profile"] = {
                        "site_operacao": pbi_prof["site_operacao"],
                        "local_unidade": pbi_prof["local_unidade"],
                        "regime_trabalho": pbi_prof["regime_trabalho"],
                        "modalidade_atendimento": pbi_prof["modalidade_atendimento"],
                        "canal_exclusivo": pbi_prof["canal_exclusivo"],
                        "faixa_senioridade": pbi_prof["faixa_senioridade"],
                        "tempo_empresa_meses": pbi_prof["tempo_empresa_meses"],
                        "hora_log_media": pbi_prof["hora_log_media"],
                        "pausa_1_10min": pbi_prof["pausa_1_10min"],
                        "pausa_lanche_20min": pbi_prof["pausa_lanche_20min"],
                        "pausa_2_10min": pbi_prof["pausa_2_10min"],
                        "total_pausas_min": pbi_prof["total_pausas_min"],
                        "latest_month": pbi_prof["latest_month"],
                        "latest_week": pbi_prof["latest_week"],
                    }
                    d["shift_start"] = pbi_prof["horario_entrada"] or sw_start
                    d["shift_end"] = pbi_prof["horario_saida"] or sw_end
                out_agents.append(d)
            self._send_json({"agents": out_agents})
            return

        if path.startswith("/api/agents/") and path.endswith("/kpis"):
            if not self._require_auth(ADMIN_ROLES):
                return
            emp_id = path.split("/")[3].upper()
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM agent_kpis WHERE employee_id=?", (emp_id,)).fetchone()
            self._send_json({
                "kpis": dict(row) if row else {},
                "powerbi_profile": powerbi_connector.get_operator_powerbi_profile(emp_id),
            })
            return

        if path == "/api/coach/context":
            user = self._require_auth()
            if not user:
                return
            role = str(user.get("role") or "agent").lower()
            scope_lbl = {
                "agent": f"Somente própria matrícula ({user.get('employee_id')})",
                "supervisor": f"Somente equipe de {user.get('full_name')}",
                "monitor": "Acesso completo (Monitoria)",
                "qa_analyst": "Acesso completo (Qualidade)",
                "coordinator": "Acesso completo (Coordenação)",
            }.get(role, role)
            self._send_json({
                "ok": True,
                "user": {
                    "employee_id": user.get("employee_id"),
                    "full_name": user.get("full_name"),
                    "role": role,
                    "scope_label": scope_lbl,
                },
                "max_tool_calls": ai_coach_agent.MAX_TOOL_CALLS,
                "self_feed_stats": ai_coach_agent.get_self_feed_stats(DB_PATH),
                "tools": [t["name"] for t in ai_coach_agent.TOOL_DECLARATIONS],
                "agents": ai_coach_agent.list_accessible_agents(DB_PATH, user),
                "telemetry": ai_coach_agent.get_recent_telemetry(DB_PATH, user, limit=25),
            })
            return

        if path == "/api/ai-qa/dashboard":
            if not self._require_auth(ADMIN_ROLES):
                return
            qs = parse_qs(urlparse(self.path).query)
            flt = {k: (v[0] if v else "") for k, v in qs.items()}
            with _HEAVY_SEM:
                try:
                    payload = ai_qa_batch.get_ai_qa_dashboard_payload(DB_PATH, flt)
                    payload["hydrating"] = bool(_BG_HYDRATE_STATUS["running"])
                    self._send_json(payload)
                finally:
                    _trim_memory()
            return

        if path == "/api/ai-qa/export-telemetry-csv":
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            if user["role"] not in ADMIN_ROLES:
                self._send_json({"error": "Sem permissão."}, 403)
                return
            csv_fp = export_llm_telemetry_powerbi_csv(DB_PATH)
            raw = csv_fp.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="fLLM_Telemetria.csv"')
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/ai-qa/export-csv":
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            if user["role"] not in ADMIN_ROLES:
                self._send_json({"error": "Sem permissão."}, 403)
                return
            csv_fp = ai_qa_batch.export_ai_qa_powerbi_csv(DB_PATH)
            raw = csv_fp.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="fMonitoria_IA_Dez2026.csv"')
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path == "/api/ai-qa/template-xlsx":
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            if user["role"] not in ADMIN_ROLES:
                self._send_json({"error": "Sem permissão."}, 403)
                return
            tpl_bytes = ai_qa_batch.build_batch_template_xlsx()
            self.send_response(200)
            self.send_header("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            self.send_header("Content-Disposition", 'attachment; filename="Modelo_Lote_Monitoria_IA_Cajui.xlsx"')
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Content-Length", str(len(tpl_bytes)))
            self.end_headers()
            self.wfile.write(tpl_bytes)
            return

        if path.startswith("/api/evaluations/") and (path.endswith("/report.html") or path.endswith("/report.pdf")):
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            parts = path.split("/")
            ev_id = parts[3] if len(parts) > 3 else ""
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM evaluations WHERE evaluation_id=?", (ev_id,)).fetchone()
            if not row:
                self._send_json({"error": f"Monitoria '{ev_id}' não encontrada."}, 404)
                return
            ev = dict(row)
            if user["role"] == "agent":
                if str(ev.get("agent_employee_id") or "") != str(user.get("employee_id") or "") or int(ev.get("is_confidential") or 0) == 1:
                    self._send_json({"error": "Seu perfil não possui permissão para acessar este relatório."}, 403)
                    return
            try:
                ev["items"] = json.loads(ev.get("items_json") or "[]")
            except Exception:
                ev["items"] = []
            if path.endswith("/report.html"):
                html_raw = cajui_pdf_engine.render_single_monitoring_html(ev, kind="human").encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
                self.send_header("Content-Length", str(len(html_raw)))
                self.end_headers()
                self.wfile.write(html_raw)
                return
            pdf_bytes = cajui_pdf_engine.generate_single_monitoring_pdf(ev, kind="human")
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'attachment; filename="Relatorio_Monitoria_Cajui_{ev_id}.pdf"')
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Content-Length", str(len(pdf_bytes)))
            self.end_headers()
            self.wfile.write(pdf_bytes)
            return

        if path == "/api/ai-qa/export-xlsx":
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            if user["role"] not in ADMIN_ROLES:
                self._send_json({"error": "Sem permissão."}, 403)
                return
            xlsx_bytes = ai_qa_batch.export_ai_qa_excel(DB_PATH)
            self.send_response(200)
            self.send_header("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            self.send_header("Content-Disposition", 'attachment; filename="Cajui_Monitoria_IA_Diagnostico.xlsx"')
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Content-Length", str(len(xlsx_bytes)))
            self.end_headers()
            self.wfile.write(xlsx_bytes)
            return

        if path.startswith("/api/ai-qa/audit/"):
            tok_q = (parse_qs(urlparse(self.path).query).get("token") or [""])[0].strip()
            user = self._current_user() or (load_session_user(tok_q) if tok_q else None)
            if not user:
                self._send_json({"error": "Sessão não autenticada."}, 401)
                return
            if user["role"] not in ADMIN_ROLES:
                self._send_json({"error": "Sem permissão."}, 403)
                return
            parts = path.split("/")
            audit_id = parts[4] if len(parts) > 4 else ""
            sub_action = parts[5] if len(parts) > 5 else ""
            audit_obj = ai_qa_batch.get_single_ai_audit(DB_PATH, audit_id)
            if not audit_obj:
                self._send_json({"error": f"Monitoria IA '{audit_id}' não encontrada."}, 404)
                return
            if sub_action == "report.html":
                html_raw = ai_qa_batch.render_audit_report_html(audit_obj).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
                self.send_header("Content-Length", str(len(html_raw)))
                self.end_headers()
                self.wfile.write(html_raw)
                return
            if sub_action == "report.pdf":
                try:
                    pdf_bytes = ai_qa_batch.generate_audit_pdf_bytes(audit_obj)
                except Exception as exc:
                    self._send_json({"error": f"Erro ao gerar PDF: {exc}"}, 500)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/pdf")
                self.send_header("Content-Disposition", f'attachment; filename="Relatorio_Cajui_Voice_IA_{audit_id}.pdf"')
                self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
                self.send_header("Content-Length", str(len(pdf_bytes)))
                self.end_headers()
                self.wfile.write(pdf_bytes)
                return
            self._send_json({"audit": audit_obj})
            return

        if path == "/api/powerbi/status":
            if not self._require_auth(ADMIN_ROLES):
                return
            c_pbi = powerbi_connector.load_powerbi_star_cache()
            self._send_json({
                "connected": c_pbi["connected"],
                "pbip_path": c_pbi["pbip_path"],
                "last_modified": c_pbi["last_modified"],
                "counts": c_pbi["counts"],
            })
            return

        if path == "/api/evaluations":
            user = self._require_auth()
            if not user:
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                if user["role"] == "agent":
                    rows = conn.execute(
                        "SELECT * FROM evaluations WHERE agent_employee_id=? AND COALESCE(is_confidential, 0)=0 ORDER BY created_at DESC",
                        (user["employee_id"],),
                    ).fetchall()
                elif user["role"] == "supervisor":
                    rows = conn.execute("SELECT * FROM evaluations WHERE supervisor_name=? OR evaluator_username=? ORDER BY created_at DESC", (user["full_name"], user["username"])).fetchall()
                elif user["role"] == "monitor":
                    rows = conn.execute("SELECT * FROM evaluations WHERE evaluator_username=? ORDER BY created_at DESC", (user["username"],)).fetchall()
                else:
                    rows = conn.execute("SELECT * FROM evaluations ORDER BY created_at DESC").fetchall()

            result = []
            for r in rows:
                item = dict(r)
                item["items"] = json.loads(item.pop("items_json") or "[]")
                item["disputes"] = json.loads(item.pop("disputes_json") or "[]")
                item["fcr_details"] = json.loads(item.pop("fcr_details_json", "{}") or "{}")
                item["agent_kpis_snapshot"] = json.loads(item.pop("agent_kpis_snapshot_json", "{}") or "{}")
                if user["role"] == "agent":
                    item.pop("audit_duration_sec", None)
                result.append(item)
            self._send_json({"evaluations": result})
            return

        if path == "/api/analytics/operational":
            user = self._require_auth(ADMIN_ROLES)
            if user:
                qs = parse_qs(urlparse(self.path).query)
                flts = {k: (qs.get(k, [""])[0] or "").strip() for k in ("coordination", "supervisor", "site", "modality", "channel", "product", "scorecard_id", "pillar", "kpi_filter", "above_target_only", "ncg_only", "quartile")}
                self._send_json(compute_operational_analytics(user, flts))
            return

        if path == "/api/analytics/dispatches":
            user = self._require_auth(ADMIN_ROLES)
            if user:
                with sqlite3.connect(DB_PATH) as conn_d:
                    conn_d.row_factory = sqlite3.Row
                    rows_d = [dict(r) for r in conn_d.execute("SELECT * FROM diagnostic_dispatches ORDER BY created_at DESC LIMIT 30").fetchall()]
                self._send_json({"dispatches": rows_d})
            return

        if path.startswith("/api/analytics/operator/"):
            user = self._require_auth(ADMIN_ROLES)
            if user:
                emp_id = path.split("/")[4]
                self._send_json(compute_operator_diagnostic(emp_id))
            return

        if path == "/api/calibrations":
            user = self._require_auth(ADMIN_ROLES)
            if user:
                self._send_json(compute_calibration_overview(user))
            return

        if path == "/api/productivity":
            user = self._require_auth(ADMIN_ROLES)
            if user:
                self._send_json(compute_staff_productivity(user))
            return

        if path == "/api/analytics/productivity":
            user = self._require_auth(ADMIN_ROLES)
            if user:
                self._send_json(compute_operational_analytics(user, {}))
            return

        if path == "/api/profile":
            user = self._require_auth()
            if user:
                self._send_json({"user": user})
            return

        if path == "/api/settings":
            user = self._require_auth()
            if user:
                self._send_json({"settings": get_portal_settings()})
            return

        if path == "/api/users":
            if not self._require_auth(QUALITY_ROLES):
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT employee_id, username, corporate_email, full_name, role, channel_focus, supervisor_name, shift, is_active, created_at FROM users ORDER BY role, full_name"
                ).fetchall()
            self._send_json({"users": [dict(r) for r in rows]})
            return

        if path == "/api/ai/telemetry":
            if not self._require_auth(ADMIN_ROLES):
                return
            self._send_json(get_llm_observability_summary(DB_PATH, limit=50))
            return

        if path == "/api/ai/status":
            if not self._require_auth(ADMIN_ROLES):
                return
            masked = mask_ai_config(load_ai_config())
            self._send_json({
                "provider": masked["provider"],
                "configured": masked["provider"] != "none",
                "kb_articles_indexed": masked["kb_articles_indexed"],
                "storage": db_adapter.get_storage_status(),
                "rag_engine": rag_vector_engine.get_rag_engine_status(),
            })
            return

        if path == "/api/ai/config":
            if not self._require_auth(QUALITY_ROLES):
                return
            self._send_json({"config": mask_ai_config(load_ai_config())})
            return

        if path == "/api/ai/calibrations":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                if user["role"] in QUALITY_ROLES:
                    rows = [dict(r) for r in conn.execute("SELECT * FROM ai_calibration_suggestions ORDER BY CASE status WHEN 'Pendente' THEN 0 ELSE 1 END, suggestion_id DESC").fetchall()]
                else:
                    rows = [dict(r) for r in conn.execute("SELECT * FROM ai_calibration_suggestions WHERE submitted_by=? OR status='Aprovada' ORDER BY suggestion_id DESC", (user["full_name"],)).fetchall()]
            pending = sum(1 for r in rows if r["status"] == "Pendente")
            approved = sum(1 for r in rows if r["status"] == "Aprovada")
            self._send_json({"suggestions": rows, "pending_count": pending, "approved_count": approved})
            return

        if path == "/api/audit-logs":
            if not self._require_auth(("coordinator",)):
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("SELECT * FROM audit_logs ORDER BY log_id DESC LIMIT 100").fetchall()
            self._send_json({"logs": [dict(r) for r in rows]})
            return

        if path == "/api/evaluations/export":
            if not self._require_auth(QUALITY_ROLES):
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = [dict(r) for r in conn.execute("SELECT * FROM evaluations ORDER BY created_at DESC").fetchall()]
            buf = io.StringIO()
            cols = [
                "evaluation_id", "created_at", "scorecard_name", "evaluator_name", "evaluator_role",
                "agent_employee_id", "agent_name", "agent_email", "supervisor_name", "channel", "product",
                "customer_id", "protocol", "contact_date", "contact_time", "audit_duration_sec",
                "final_score", "is_zeroed_ncg", "ncg_code", "root_cause_pillar", "pillar_group",
                "cause_reason", "cause_subreason", "cause_comment",
                "tabulation_status", "tier1_scope", "involved_department", "csat_invited",
                "workflow_status", "agent_approved_at", "closed_by_supervisor", "qa_decision",
            ]
            writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(rows)
            raw = buf.getvalue().encode("utf-8-sig")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", 'attachment; filename="cajui_qa_evaluations.csv"')
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        if path.startswith("/uploads/"):
            raw_rel = path[len("/uploads/"):]
            raw_url_part = urlparse(self.path).path[len("/uploads/"):]
            if (
                not raw_rel
                or "\x00" in raw_rel
                or "/" in raw_rel
                or "\\" in raw_rel
                or ".." in raw_rel
                or ".." in unquote(raw_url_part)
                or "%2e" in raw_url_part.lower()
                or "%2f" in raw_url_part.lower()
                or "%5c" in raw_url_part.lower()
            ):
                self._send_json({"error": "Caminho de arquivo inválido (path traversal bloqueado)."}, 400)
                return
            fname, fn_err = sanitize_upload_filename(raw_rel)
            if fn_err or not fname:
                self._send_json({"error": fn_err or "Caminho de arquivo inválido."}, 400)
                return
            stripped_fname = re.sub(r"^\d{14}_", "", fname)
            dec_trans_root = ROOT_DIR.parent.parent / "contatos_dezembro_2026" / "transcricoes_completas"
            search_folders = (
                DATA_DIR / "uploads",
                UPLOADS_DIR,
                DEC_WAVS_DIR,
                SAMPLES_DIR / "novos_contatos",
                SAMPLES_DIR / "por_ficha",
                SAMPLES_DIR / "voz",
                SAMPLES_DIR / "outros_idiomas",
                SAMPLES_DIR / "chats",
                DATA_DIR / "audios_amostra",
                dec_trans_root / "voz",
                dec_trans_root / "whatsapp",
                dec_trans_root / "chat",
                dec_trans_root / "email",
                dec_trans_root / "backoffice_l2",
                dec_trans_root / "canais_criticos_l3",
            )
            candidates = (fname,) if stripped_fname == fname else (fname, stripped_fname)
            found_fp = None
            for cand in candidates:
                for folder in search_folders:
                    fp = resolve_safe_file(folder, cand)
                    if fp and fp.exists() and fp.is_file():
                        found_fp = fp
                        break
                if found_fp:
                    break
            if found_fp:
                total_size = found_fp.stat().st_size
                ctype = mimetypes.guess_type(str(found_fp))[0] or "application/octet-stream"
                range_hdr = self.headers.get("Range")
                if range_hdr and range_hdr.startswith("bytes="):
                    m_rng = re.match(r"bytes=(\d*)-(\d*)", range_hdr)
                    if m_rng:
                        start_s, end_s = m_rng.group(1), m_rng.group(2)
                        start = int(start_s) if start_s else 0
                        end = int(end_s) if end_s else total_size - 1
                        end = min(end, total_size - 1)
                        if start <= end < total_size:
                            length = end - start + 1
                            self.send_response(206)
                            self.send_header("Content-Type", ctype)
                            self.send_header("Accept-Ranges", "bytes")
                            self.send_header("Content-Range", f"bytes {start}-{end}/{total_size}")
                            self.send_header("Content-Length", str(length))
                            self.end_headers()
                            with found_fp.open("rb") as f:
                                f.seek(start)
                                rem = length
                                while rem > 0:
                                    chunk = f.read(min(65536, rem))
                                    if not chunk:
                                        break
                                    self.wfile.write(chunk)
                                    rem -= len(chunk)
                            return
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(total_size))
                self.end_headers()
                with found_fp.open("rb") as f:
                    while True:
                        chunk = f.read(65536)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                return
            self.send_error(404)
            return

        self.send_error(404)

    def do_POST(self) -> None:
        path = unquote(urlparse(self.path).path)

        # Raw binary streaming upload for large audio recordings (up to 250 MB, zero RAM amplification!)
        if path == "/api/ai-qa/upload-stream":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            length = int(self.headers.get("Content-Length", "0") or "0")
            max_stream = 250 * 1024 * 1024
            if length <= 0:
                self._send_json({"error": "Arquivo vazio."}, 400)
                return
            if length > max_stream:
                self._send_json({"error": "Arquivo excede o limite de streaming (250 MB)."}, 413)
                return
            orig_name_raw = unquote(self.headers.get("X-File-Name") or "gravacao_cajui.wav").strip() or "gravacao_cajui.wav"
            orig_name, fn_err = sanitize_upload_filename(
                orig_name_raw,
                allowed_exts=(".wav", ".mp3", ".ogg", ".m4a", ".webm", ".txt", ".md", ".json", ".docx", ".pdf", ".xlsx", ".csv"),
            )
            if fn_err or not orig_name:
                self._send_json({"error": fn_err or "Nome de arquivo inválido."}, 400)
                return
            meta_hdr = unquote(self.headers.get("X-Meta-Json") or "{}").strip()
            try:
                meta_in = json.loads(meta_hdr) if meta_hdr else {}
                if not isinstance(meta_in, dict):
                    meta_in = {}
            except Exception:
                meta_in = {}

            uploads_dir = DATA_DIR / "uploads"
            uploads_dir.mkdir(parents=True, exist_ok=True)
            safe_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{secrets.token_hex(2)}_{re.sub(r'[^A-Za-z0-9._-]', '_', orig_name)}"
            saved_fp = uploads_dir / safe_name
            try:
                rem = length
                with saved_fp.open("wb") as out_f:
                    while rem > 0:
                        chunk = self.rfile.read(min(65536, rem))
                        if not chunk:
                            break
                        out_f.write(chunk)
                        rem -= len(chunk)
                with _HEAVY_SEM:
                    try:
                        res_aud = ai_qa_batch.audit_uploaded_file_path(
                            DB_PATH, saved_fp, orig_name, meta=meta_in, use_llm=True, user=user
                        )
                    finally:
                        _trim_memory()
                write_audit_log(
                    user,
                    "AI_QA_UPLOAD_STREAM",
                    res_aud["audit_id"],
                    f"file={orig_name} bytes={length} op={res_aud.get('agent_employee_id')} sc={res_aud.get('routed_scorecard_id')}",
                )
                self._send_json({"ok": True, "audit": res_aud})
            except Exception as exc:
                self._send_json({"error": f"Falha ao processar gravação: {exc}"}, 500)
            return

        body = self._read_json()
        if body.get("__payload_too_large__"):
            self._send_json(
                {"error": "Arquivo muito grande para o servidor (máx. 25 MB por gravação). Comprima para .mp3/.ogg ou envie arquivos menores."},
                413,
            )
            return

        if path == "/api/auth/login":
            identifier = str(body.get("identifier", "")).strip().lower()
            password = str(body.get("password", ""))
            portal_type = str(body.get("portal_type", "admin")).strip().lower()
            client_ip = self._client_ip()
            if not self._enforce_rate_limit("login", client_ip, RATE_LIMIT_LOGIN, 60):
                return
            if identifier and not self._enforce_rate_limit("login_id", f"{client_ip}:{identifier}", RATE_LIMIT_LOGIN, 60):
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT * FROM users WHERE (lower(corporate_email)=? OR lower(username)=? OR lower(employee_id)=?) AND is_active=1",
                    (identifier, identifier, identifier),
                ).fetchone()
            ok_pw, needs_rehash = verify_password(password, row["password_hash"]) if row else (False, False)
            if not row or not ok_pw:
                self._send_json({"error": "E-mail institucional, matrícula ou senha inválidos."}, 401)
                return
            if needs_rehash:
                try:
                    with sqlite3.connect(DB_PATH) as conn:
                        conn.execute(
                            "UPDATE users SET password_hash=? WHERE employee_id=?",
                            (hash_password(password), row["employee_id"]),
                        )
                        conn.commit()
                except Exception:
                    pass

            # Automatic portal boundary validation based on user role
            role = row["role"]
            if portal_type == "admin" and role == "agent":
                self._send_json({"error": "Esta conta pertence a um Agente. Selecione a opção 'Agente' para entrar."}, 403)
                return
            if portal_type == "agent" and role != "agent":
                self._send_json({"error": "Esta conta possui perfil administrativo/gestão. Selecione a opção 'Admin' para entrar."}, 403)
                return

            token = secrets.token_hex(24)
            user_obj = build_user_payload(row)
            SESSIONS[token] = user_obj
            ts_login = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO sessions (token, employee_id, created_at, last_seen_at) VALUES (?,?,?,?)",
                    (token, user_obj["employee_id"], ts_login, ts_login),
                )
            write_audit_log(user_obj, "LOGIN", user_obj["corporate_email"], f"Role auto-resolved: {role}")
            self._send_json({"token": token, "user": user_obj, "settings": get_portal_settings()})
            return

        if path == "/api/auth/logout":
            tok = self.headers.get("X-Session-Token", "").strip()
            SESSIONS.pop(tok, None)
            if tok:
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute("DELETE FROM sessions WHERE token=?", (tok,))
            self._send_json({"ok": True})
            return

        if path == "/api/session/heartbeat":
            user = self._require_auth()
            if not user:
                return
            inc = max(5, min(120, int(body.get("seconds", 30))))
            today = datetime.now().strftime("%Y-%m-%d")
            ts_now = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    """
                    INSERT INTO user_sessions_log (employee_id, work_date, logged_seconds, last_ping_at)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(employee_id, work_date) DO UPDATE SET
                        logged_seconds = logged_seconds + excluded.logged_seconds,
                        last_ping_at = excluded.last_ping_at
                    """,
                    (user["employee_id"], today, inc, ts_now),
                )
                row = conn.execute(
                    "SELECT logged_seconds FROM user_sessions_log WHERE employee_id=? AND work_date=?",
                    (user["employee_id"], today),
                ).fetchone()
            self._send_json({"ok": True, "logged_today_sec": int(row[0]) if row else inc})
            return

        if path == "/api/profile/avatar":
            user = self._require_auth()
            if not user:
                return
            b64 = str(body.get("content_base64", "")).strip()
            orig_name, fn_err = sanitize_upload_filename(
                str(body.get("filename", "avatar.png")),
                allowed_exts=(".png", ".jpg", ".jpeg", ".webp", ".gif"),
            )
            if fn_err or not orig_name:
                self._send_json({"error": fn_err or "Nome de arquivo de avatar inválido."}, 400)
                return
            if not b64:
                self._send_json({"error": "Imagem vazia."}, 400)
                return
            if "," in b64 and b64.startswith("data:"):
                b64 = b64.split(",", 1)[1]
            raw = base64.b64decode(b64)
            if len(raw) > 5 * 1024 * 1024:
                self._send_json({"error": "A imagem de perfil deve ter no máximo 5 MB."}, 400)
                return
            ext = Path(orig_name).suffix.lower()
            if ext not in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
                ext = ".png"
            safe_name = f"avatar_{user['employee_id']}_{datetime.now().strftime('%Y%m%d%H%M%S')}{ext}"
            (UPLOADS_DIR / safe_name).write_bytes(raw)
            avatar_url = f"/uploads/{safe_name}"
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("UPDATE users SET avatar_url=? WHERE employee_id=?", (avatar_url, user["employee_id"]))
            updated = refresh_cached_user(user["employee_id"])
            write_audit_log(user, "UPDATE_AVATAR", user["corporate_email"], safe_name)
            self._send_json({"ok": True, "avatar_url": avatar_url, "user": updated})
            return

        if path == "/api/media/upload":
            if not self._require_auth(ADMIN_ROLES):
                return
            orig_name, fn_err = sanitize_upload_filename(
                str(body.get("filename", "contact.txt")),
                allowed_exts=(".wav", ".mp3", ".m4a", ".ogg", ".webm", ".txt", ".md", ".json", ".csv", ".xlsx", ".docx", ".pdf"),
            )
            if fn_err or not orig_name:
                self._send_json({"error": fn_err or "Nome de arquivo inválido."}, 400)
                return
            b64 = str(body.get("content_base64", ""))
            if not b64:
                self._send_json({"error": "Arquivo vazio."}, 400)
                return
            raw = base64.b64decode(b64)
            safe_name = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{re.sub(r'[^A-Za-z0-9._-]', '_', orig_name)}"
            (UPLOADS_DIR / safe_name).write_bytes(raw)
            try:
                parsed = parse_uploaded_media(orig_name, raw)
            except Exception as exc:
                ext_u = Path(orig_name).suffix.lower()
                is_audio = ext_u in (".wav", ".mp3", ".m4a", ".ogg", ".webm")
                fallback_msg = (
                    f"[00:00] Sistema: Áudio salvo com segurança ({orig_name}). "
                    f"Transcrição automática indisponível neste ambiente ({exc}). "
                    "Revise ou cole a transcrição manualmente abaixo antes de submeter à IA."
                ) if is_audio else raw.decode("utf-8", errors="replace")
                parsed = {
                    "media_type": "audio" if is_audio else "chat",
                    "transcript": fallback_msg,
                    "metadata": {},
                    "transcription_warning": str(exc),
                }
            sc_items = body.get("scorecard_items") if isinstance(body.get("scorecard_items"), list) else None
            skip_ai = bool(body.get("skip_ai_analysis", False))
            silence_metrics = analyze_silence_metrics(parsed["transcript"])
            audio_quality = analyze_audio_quality(raw, orig_name, parsed["transcript"])
            ai_analysis = (
                {"customer_name": "", "customer_cpf": "", "protocol": "", "detected_product": "", "detected_reason": "", "critical_alerts": [], "suggested_items": [], "silence_metrics": silence_metrics, "audio_quality": audio_quality}
                if skip_ai
                else analyze_transcript_structured(parsed["transcript"], scorecard_items=sc_items)
            )
            if isinstance(ai_analysis, dict) and audio_quality.get("has_audio_issue"):
                ai_analysis["audio_quality"] = audio_quality
            meta = dict(parsed.get("metadata") or {})
            fn_meta = powerbi_connector.parse_contact_filename_and_sidecar(orig_name, UPLOADS_DIR)
            for fk, fv in fn_meta.items():
                if fv and not meta.get(fk):
                    meta[fk] = fv
            resolved = extract_customer_and_protocol_from_transcript(parsed["transcript"], ai_analysis)
            for k in ("customer_id", "customer_name", "protocol", "product"):
                if resolved.get(k) and not meta.get(k):
                    meta[k] = resolved[k]
            if ai_analysis.get("detected_product") and not meta.get("product"):
                meta["product"] = ai_analysis["detected_product"]
            shift_check = powerbi_connector.validate_contact_time_against_operator(
                meta.get("agent_employee_id", ""), meta.get("contact_time", "")
            )
            self._send_json({
                "ok": True,
                "media_url": f"/uploads/{safe_name}",
                "filename": orig_name,
                "media_type": parsed["media_type"],
                "transcript": parsed["transcript"],
                "transcription_engine": parsed.get("transcription_engine", ""),
                "latency_ms": parsed.get("latency_ms", 0),
                "metadata": meta,
                "shift_validation": shift_check,
                "silence_metrics": silence_metrics,
                "audio_quality": audio_quality,
                "ai_analysis": ai_analysis,
                "ai_deferred": skip_ai,
            })
            return

        if path == "/api/media/reanalyze":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            corrected = str(body.get("transcript", ""))
            issue_note = str(body.get("issue_note", "")).strip()
            filename = str(body.get("filename", ""))
            if issue_note:
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute(
                        "INSERT INTO transcript_feedback_logs (timestamp, reporter_email, filename, issue_note, corrected_transcript) VALUES (?,?,?,?,?)",
                        (now_iso(), user["corporate_email"], filename, issue_note, corrected[:8000]),
                    )
                write_audit_log(user, "REPORT_STT_ERROR", filename or "transcript", issue_note)
            sc_items = body.get("scorecard_items") if isinstance(body.get("scorecard_items"), list) else None
            silence_metrics = analyze_silence_metrics(corrected)
            audio_quality = analyze_audio_quality(b"", filename, corrected)
            ai_analysis = analyze_transcript_structured(corrected, scorecard_items=sc_items)
            resolved = extract_customer_and_protocol_from_transcript(corrected, ai_analysis)
            self._send_json({"ok": True, "ai_analysis": ai_analysis, "silence_metrics": silence_metrics, "audio_quality": ai_analysis.get("audio_quality") or audio_quality, "resolved_metadata": resolved})
            return

        if path == "/api/coach/chat":
            user = self._require_auth()
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            msg = str(body.get("message") or "").strip()
            if not msg:
                self._send_json({"error": "Envie uma pergunta ou solicitação para o Coach IA Cajuí."}, 400)
                return
            res_coach = ai_coach_agent.run_coach_turn(
                DB_PATH,
                user,
                msg,
                history=body.get("history") if isinstance(body.get("history"), list) else [],
                target_matricula=str(body.get("target_matricula") or ""),
                force_offline=bool(body.get("force_offline", False)),
            )
            write_audit_log(
                user,
                "COACH_IA_CHAT",
                res_coach.get("turn_id", ""),
                f"tools={res_coach.get('tool_calls_count', 0)} rbac_blocked={res_coach.get('rbac_blocked', False)} mode={res_coach.get('mode', '')}",
            )
            self._send_json(res_coach, 200 if res_coach.get("ok") else 400)
            return

        if path == "/api/ai-qa/submit-batch":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            files_in = body.get("files") if isinstance(body.get("files"), list) else []
            if not files_in and (body.get("filename") or body.get("transcript_override") or body.get("transcript")):
                files_in = [body]
            if not files_in:
                self._send_json({"error": "Envie ao menos 1 arquivo (.wav/.mp3/.docx/.md/.pdf/.xlsx/.csv) ou transcrição."}, 400)
                return
            defaults = {
                "agent_employee_id": body.get("agent_employee_id") or "",
                "product": body.get("product") or "",
                "motif": body.get("motif") or "",
                "channel": body.get("channel") or "",
                "scorecard_id": body.get("scorecard_id") or "",
            }
            with _HEAVY_SEM:
                try:
                    res_b = ai_qa_batch.audit_batch_submission(DB_PATH, files_in, defaults=defaults, user=user)
                finally:
                    _trim_memory()
            write_audit_log(user, "AI_QA_SUBMIT_BATCH", f"{res_b.get('total_created', 0)} item(ns)", f"files={len(files_in)} errors={len(res_b.get('errors', []))}")
            self._send_json(res_b, 200 if res_b.get("ok") else 400)
            return

        if path == "/api/ai-qa/audit-audio":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            orig_name, fn_err = sanitize_upload_filename(
                str(body.get("filename") or "audio_cajui.wav").strip(),
                allowed_exts=(".wav", ".mp3", ".ogg", ".m4a", ".webm", ".txt", ".md", ".json", ".docx", ".pdf"),
            )
            if fn_err or not orig_name:
                self._send_json({"error": fn_err or "Nome de arquivo inválido."}, 400)
                return
            b64 = str(body.get("content_base64") or "")
            raw_bytes = b""
            if b64:
                try:
                    raw_bytes = base64.b64decode(b64)
                except Exception:
                    self._send_json({"error": "Base64 do arquivo inválido."}, 400)
                    return
            meta_in = {
                "agent_employee_id": body.get("agent_employee_id"),
                "agent_name": body.get("agent_name"),
                "supervisor_name": body.get("supervisor_name"),
                "product": body.get("product"),
                "motif": body.get("motif"),
                "protocol": body.get("protocol"),
                "customer_name": body.get("customer_name"),
                "transcript_override": body.get("transcript_override") or body.get("transcript") or "",
                "opening_sec": body.get("opening_sec") or 3,
            }
            use_llm_flag = bool(body.get("use_llm", False))
            res_aud = ai_qa_batch.audit_uploaded_audio(DB_PATH, orig_name, raw_bytes, meta=meta_in, use_llm=use_llm_flag, user=user)
            write_audit_log(user, "AI_QA_AUDIT_AUDIO", res_aud["audit_id"], f"file={orig_name} tone={res_aud.get('tone_label')} sem={res_aud.get('semaphore_bucket')}")
            self._send_json({"ok": True, "audit": res_aud})
            return

        if path == "/api/ai-qa/run-batch":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            res = ai_qa_batch.run_december_ai_audit_batch(
                DB_PATH,
                use_llm=bool(body.get("use_llm")),
                llm_limit=int(body.get("llm_limit") or 12),
                only_wav=bool(body.get("only_wav")),
                only_critical=bool(body.get("only_critical")),
                target_audit_ids=body.get("target_audit_ids") if isinstance(body.get("target_audit_ids"), list) else None,
                preserve_human_reviews=True,
            )
            write_audit_log(user, "RUN_AI_QA_BATCH", f"LLM={bool(body.get('use_llm'))}", f"processed={res.get('processed')} refined={res.get('llm_refined')}")
            self._send_json(res, 200 if res.get("ok") else 400)
            return

        if path == "/api/ai-qa/review":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            aid = str(body.get("audit_id") or "").strip()
            action = str(body.get("action") or "approve").strip().lower()
            promote = bool(body.get("promote_to_eval"))
            if not aid:
                self._send_json({"error": "audit_id obrigatório."}, 400)
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM ai_qa_audits WHERE audit_id=?", (aid,)).fetchone()
                if not row:
                    self._send_json({"error": "Auditoria IA não encontrada."}, 404)
                    return
                r = dict(row)
                ts_r = now_iso()
                ai_sc = float(r["ai_score"] or 0)
                if action == "adjust":
                    h_sc = float(body.get("human_final_score") if body.get("human_final_score") is not None else ai_sc)
                    h_ncg = str(body.get("human_ncg_code") or "").strip()
                    h_pil = str(body.get("human_pillar") or r["ai_pillar"] or "").strip()
                    new_st = "adjusted"
                elif action == "reject":
                    h_sc = float(body.get("human_final_score") if body.get("human_final_score") is not None else ai_sc)
                    h_ncg = str(body.get("human_ncg_code") or "").strip()
                    h_pil = str(body.get("human_pillar") or r["ai_pillar"] or "").strip()
                    new_st = "rejected"
                else:
                    h_sc = ai_sc
                    h_ncg = str(r["ai_ncg_code"] or "")
                    h_pil = str(r["ai_pillar"] or "")
                    new_st = "approved"
                delta = round(h_sc - ai_sc, 1)
                h_note = sanitize_user_text(str(body.get("human_notes") or f"Revisão {new_st} via aba Monitoria por IA.").strip())
                promoted_id = str(r.get("promoted_evaluation_id") or "")

                if promote and not promoted_id:
                    promoted_id = f"MON-AI-{datetime.now().strftime('%Y%m%d%H%M%S')}-{secrets.token_hex(2).upper()}"
                    otp_c = f"CJ-{secrets.randbelow(9000) + 1000}"
                    ag_email_row = conn.execute("SELECT corporate_email FROM users WHERE employee_id=?", (r["agent_employee_id"],)).fetchone()
                    ag_email = ag_email_row[0] if ag_email_row else f"{r['agent_employee_id'].lower()}@cajuifibra.com.br"
                    conn.execute(
                        """
                        INSERT INTO evaluations (
                            evaluation_id, scorecard_id, scorecard_name, created_at, updated_at,
                            evaluator_username, evaluator_name, evaluator_role,
                            agent_employee_id, agent_name, agent_email, supervisor_name,
                            channel, product, customer_id, customer_name, protocol,
                            contact_date, contact_time, media_url, media_type, transcript,
                            audit_duration_sec, final_score, is_zeroed_ncg, ncg_code,
                            root_cause_pillar, pillar_group, cause_comment, tabulation_status,
                            strengths, improvements, agent_message, items_json,
                            workflow_status, agent_otp_code
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            promoted_id, r["routed_scorecard_id"], r["routed_scorecard_name"], ts_r, ts_r,
                            user["username"], f"{user['full_name']} (IA + Revisão)", user["role"],
                            r["agent_employee_id"], r["agent_name"], ag_email, r["supervisor_name"],
                            r["channel"], r["product"], r["customer_id"], r["customer_name"], r["protocol"],
                            r["contact_date"], r["contact_time"], r["media_url"], r["media_type"], r["transcript"],
                            45, h_sc, 1 if h_ncg else 0, h_ncg,
                            h_pil, "Falha Operacional (B+K)" if ("Behavior" in h_pil or "Knowledge" in h_pil) else h_pil,
                            r["ai_cause_comment"], r["sf_classification_status"] or "Correta",
                            r["ai_strengths"], r["ai_improvements"], r["ai_agent_message"], "[]",
                            "Aguardando ciência do agente", otp_c,
                        ),
                    )
                conn.execute(
                    """
                    UPDATE ai_qa_audits
                    SET review_status=?, human_reviewer=?, human_reviewed_at=?,
                        human_final_score=?, human_ncg_code=?, human_pillar=?,
                        human_delta_score=?, human_notes=?, promoted_evaluation_id=?, updated_at=?
                    WHERE audit_id=?
                    """,
                    (new_st, user["full_name"], ts_r, h_sc, h_ncg, h_pil, delta, h_note, promoted_id, ts_r, aid),
                )
                conn.commit()
                updated_aqa_row = conn.execute("SELECT * FROM ai_qa_audits WHERE audit_id=?", (aid,)).fetchone()
                promoted_ev_row = (
                    conn.execute("SELECT * FROM evaluations WHERE evaluation_id=?", (promoted_id,)).fetchone()
                    if (promote and promoted_id)
                    else None
                )

            try:
                if updated_aqa_row:
                    db_adapter.sync_record_to_cloud("cajui_ai_qa_audits", "audit_id", aid, dict(updated_aqa_row))
                if promoted_ev_row and promoted_id:
                    db_adapter.sync_record_to_cloud("cajui_evaluations", "evaluation_id", promoted_id, dict(promoted_ev_row))
            except Exception:
                pass

            if promote and promoted_id:
                try:
                    recalculate_agent_live_qa_kpi(r["agent_employee_id"])
                except Exception:
                    pass
            write_audit_log(user, "REVIEW_AI_QA", aid, f"{new_st} score={h_sc} promoted={promoted_id}")
            self._send_json({"ok": True, "audit_id": aid, "review_status": new_st, "promoted_evaluation_id": promoted_id})
            return

        if path == "/api/ai/calibrations":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            rule = sanitize_user_text(str(body.get("suggested_rule", "")).strip())
            if not rule:
                self._send_json({"error": "Descreva o erro da IA ou a regra sugerida."}, 400)
                return
            s_type = str(body.get("suggestion_type", "Falso Positivo da IA")).strip()
            aff_ncg = str(body.get("affected_ncg", "")).strip()
            excerpt = str(body.get("transcript_excerpt", "")).strip()[:600]
            sc_id = str(body.get("scorecard_id", "")).strip()
            ev_id = str(body.get("evaluation_id", "")).strip()
            # If Analyst or Coordinator checks "Aprovar imediatamente", approve on submit!
            auto_approve = bool(body.get("auto_approve")) and user["role"] in QUALITY_ROLES
            status = "Aprovada" if auto_approve else "Pendente"
            ts_c = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                cur = conn.execute(
                    """
                    INSERT INTO ai_calibration_suggestions
                    (created_at, submitted_by, submitted_role, evaluation_id, scorecard_id, suggestion_type, affected_ncg, transcript_excerpt, suggested_rule, status, reviewed_by, reviewed_at, review_note)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (ts_c, user["full_name"], user["role"], ev_id, sc_id, s_type, aff_ncg, excerpt, rule, status, user["full_name"] if auto_approve else "", ts_c if auto_approve else "", "Aprovada diretamente na submissão" if auto_approve else ""),
                )
                sid = cur.lastrowid
            write_audit_log(user, "SUBMIT_AI_CALIBRATION", f"CAL-{sid}", f"[{status}] {s_type} · {rule[:120]}")
            self._send_json({"ok": True, "suggestion_id": sid, "status": status})
            return

        if path == "/api/ai/config":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            saved = save_ai_config(body)
            write_audit_log(user, "UPDATE_AI_CONFIG", saved["provider"], "Updated Hybrid AI Engine settings")
            self._send_json({"ok": True, "config": mask_ai_config(saved)})
            return

        if path == "/api/ai/test":
            if not self._require_auth(QUALITY_ROLES):
                return
            cfg = load_ai_config()
            if body:
                # Allow testing unsaved settings cleanly
                for k, v in body.items():
                    if k in cfg and not str(v).startswith("****"):
                        cfg[k] = str(v).strip()
            try:
                result = test_ai_connection(cfg)
                self._send_json(result)
            except Exception as exc:
                self._send_json({
                    "ok": False,
                    "offline": True,
                    "provider": cfg.get("provider", "offline"),
                    "error": f"Provedor externo indisponível neste ambiente: {exc}",
                }, 200)
            return

        if path == "/api/copilot":
            if not self._require_auth(ADMIN_ROLES):
                return
            try:
                res = run_generative_copilot(
                    mode=str(body.get("mode", "ask")),
                    question=str(body.get("question", "")),
                    transcript=str(body.get("transcript", "")),
                    field_name=str(body.get("field_name", "")),
                    current_text=str(body.get("current_text", "")),
                    daily_notes=get_daily_learning_context(),
                    history=body.get("history") if isinstance(body.get("history"), list) else None,
                    scorecard_items=body.get("scorecard_items") if isinstance(body.get("scorecard_items"), list) else None,
                )
                self._send_json(res)
            except Exception as exc:
                q_txt = str(body.get("question") or body.get("current_text") or "").strip()
                tr_txt = str(body.get("transcript") or "")
                sc_items = body.get("scorecard_items") if isinstance(body.get("scorecard_items"), list) else None
                local = analyze_transcript_structured(tr_txt, scorecard_items=sc_items) if tr_txt else {}
                alerts = local.get("critical_alerts") or []
                reply = (
                    f"[Modo Local Cajuí · Provedor externo indisponível: {exc}] "
                    + (f"Detectei {len(alerts)} ponto(s) de atenção na transcrição. " if alerts else "Nenhum desvio crítico NCG detectado localmente. ")
                    + ("Revise a fundamentação com base nas regras oficiais da KB Cajuí e valide o tempo de abertura (≤ 5s)." if not q_txt else f"Para '{q_txt[:80]}', siga o critério da ficha selecionada priorizando evidência literal.")
                )
                self._send_json({
                    "ok": True,
                    "provider": "offline_local",
                    "reply": reply,
                    "answer": reply,
                    "warning": str(exc),
                    "local_analysis": local,
                })
            return

        if path == "/api/scorecards":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            name = str(body.get("name", "")).strip()
            sections = body.get("sections") or []
            if not name or not isinstance(sections, list) or not sections:
                self._send_json({"error": "Nome da ficha e ao menos 1 bloco com critérios são obrigatórios."}, 400)
                return
            raw_id = re.sub(r"[^A-Za-z0-9_-]", "", str(body.get("scorecard_id", "")).strip().upper())
            sc_id = raw_id or f"SC-CUSTOM-{secrets.token_hex(2).upper()}"
            numbered = number_scorecard_sections(sections)
            ts = now_iso()
            try:
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute(
                        "INSERT INTO scorecards (scorecard_id, name, default_channel, description, sections_json, is_active, updated_at, scorecard_type, is_custom) VALUES (?,?,?,?,?,1,?,?,1)",
                        (sc_id, name, str(body.get("default_channel", "Voz")), str(body.get("description", "")), json.dumps(numbered, ensure_ascii=False), ts, str(body.get("scorecard_type", "Personalizada · QA"))),
                    )
            except sqlite3.IntegrityError:
                self._send_json({"error": f"Já existe uma ficha com o código {sc_id}."}, 409)
                return
            write_audit_log(user, "CREATE_SCORECARD", sc_id, name)
            self._send_json({"ok": True, "scorecard_id": sc_id})
            return

        if path == "/api/evaluations":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            ts = now_iso()
            eval_id = f"MON-{datetime.now().strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(2).upper()}"
            otp_code = f"CJ-{secrets.randbelow(9000) + 1000}"
            pillar = str(body.get("root_cause_pillar", "Sem Desvio (Conforme)"))
            pillar_grp = "Falha Operacional (B+K)" if any(k in pillar for k in ("Behavior", "Knowledge", "Comportamento", "Conhecimento")) else pillar
            is_conf = 1 if body.get("is_confidential") else 0
            is_above = 1 if (body.get("is_above_target") or str(body.get("scorecard_id", "")) == "SC-EXCEPTIONAL") else 0
            initial_status = "Sigilosa · Restrita QA/Compliance" if is_conf else "Aguardando ciência do agente"
            fcr_details_str = json.dumps(body.get("fcr_details") or {}, ensure_ascii=False)
            kpis_snap_str = json.dumps(body.get("agent_kpis_snapshot") or {}, ensure_ascii=False)
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    INSERT INTO evaluations (
                        evaluation_id, scorecard_id, scorecard_name, created_at, updated_at,
                        evaluator_username, evaluator_name, evaluator_role,
                        agent_employee_id, agent_name, agent_email, supervisor_name,
                        channel, product, customer_id, customer_name, protocol,
                        contact_date, contact_time, media_url, media_type, transcript,
                        audit_duration_sec, final_score, is_zeroed_ncg, ncg_code,
                        root_cause_pillar, pillar_group, cause_reason, cause_subreason, cause_comment,
                        fcr_details_json, agent_kpis_snapshot_json, is_confidential, is_above_target,
                        tabulation_status, tier1_scope,
                        involved_department, csat_invited, items_json, strengths,
                        improvements, agent_message, workflow_status, agent_otp_code
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (
                    eval_id, str(body.get("scorecard_id", "")), str(body.get("scorecard_name", "")), ts, ts,
                    user["username"], user["full_name"], user["role"],
                    str(body.get("agent_employee_id", "")).upper(), str(body.get("agent_name", "")),
                    str(body.get("agent_email", "")), str(body.get("supervisor_name", "")),
                    str(body.get("channel", "Voz")), str(body.get("product", "Cajuí Fibra")),
                    str(body.get("customer_id", "")), str(body.get("customer_name", "")), str(body.get("protocol", "")),
                    str(body.get("contact_date", "")), str(body.get("contact_time", "")),
                    str(body.get("media_url", "")), str(body.get("media_type", "")), str(body.get("transcript", "")),
                    int(body.get("audit_duration_sec", 0)), float(body.get("final_score", 0)),
                    1 if body.get("is_zeroed_ncg") else 0, str(body.get("ncg_code", "")),
                    pillar, pillar_grp, sanitize_user_text(str(body.get("cause_reason", ""))), sanitize_user_text(str(body.get("cause_subreason", ""))), sanitize_user_text(str(body.get("cause_comment", ""))),
                    fcr_details_str, kpis_snap_str, is_conf, is_above,
                    str(body.get("tabulation_status", "Correta")),
                    str(body.get("tier1_scope", "Sim")), str(body.get("involved_department", "Só do Operador")),
                    str(body.get("csat_invited", "Sim")), json.dumps(body.get("items", []), ensure_ascii=False),
                    sanitize_user_text(str(body.get("strengths", ""))), sanitize_user_text(str(body.get("improvements", ""))), sanitize_user_text(str(body.get("agent_message", ""))),
                    initial_status, otp_code,
                ))
            recalculate_agent_live_qa_kpi(str(body.get("agent_employee_id", "")))
            write_audit_log(user, "CREATE_EVALUATION", eval_id, f"Agent {body.get('agent_employee_id')} · Score {body.get('final_score')}")
            self._send_json({"ok": True, "evaluation_id": eval_id, "agent_otp_code": otp_code})
            return

        if path.startswith("/api/evaluations/") and path.endswith("/approve"):
            user = self._require_auth(("agent",))
            if not user:
                return
            eval_id = path.split("/")[3]
            otp_input = str(body.get("otp_code", "")).strip().upper()
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT agent_employee_id, agent_otp_code FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                if not row or row["agent_employee_id"] != user["employee_id"]:
                    self._send_json({"error": "Monitoria não localizada para este operador."}, 404)
                    return
                if otp_input != str(row["agent_otp_code"]).upper():
                    self._send_json({"error": "Senha única incorreta. Digite exatamente o código exibido no final da ficha."}, 400)
                    return
                ts = now_iso()
                conn.execute("UPDATE evaluations SET workflow_status='Aprovada pelo agente', agent_approved_at=?, updated_at=? WHERE evaluation_id=?", (ts, ts, eval_id))
            write_audit_log(user, "APPROVE_EVALUATION", eval_id, "Approved via single-use password")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/evaluations/") and path.endswith("/dispute"):
            user = self._require_auth(("agent",))
            if not user:
                return
            eval_id = path.split("/")[3]
            disputes = body.get("disputes", [])
            if not disputes:
                self._send_json({"error": "Marque e justifique ao menos um item para contestar."}, 400)
                return
            sanitized_disputes = [
                {k: (sanitize_user_text(v) if isinstance(v, str) else v) for k, v in (d.items() if isinstance(d, dict) else [("reason", sanitize_user_text(str(d)))])}
                for d in (disputes if isinstance(disputes, list) else [])
            ]
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT agent_employee_id FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                if not row or row["agent_employee_id"] != user["employee_id"]:
                    self._send_json({"error": "Monitoria não localizada para este operador."}, 404)
                    return
                conn.execute(
                    "UPDATE evaluations SET workflow_status='Em contestação', disputes_json=?, updated_at=? WHERE evaluation_id=?",
                    (json.dumps(sanitized_disputes, ensure_ascii=False), now_iso(), eval_id),
                )
            write_audit_log(user, "SUBMIT_DISPUTE", eval_id, f"{len(disputes)} contested field(s)")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/evaluations/") and path.endswith("/close"):
            user = self._require_auth(("supervisor", "qa_analyst", "coordinator"))
            if not user:
                return
            eval_id = path.split("/")[3]
            notes = sanitize_user_text(str(body.get("supervisor_notes", "")).strip())
            ts = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    "UPDATE evaluations SET workflow_status='Fechada pelo supervisor', closed_by_supervisor=?, closed_at=?, supervisor_notes=?, updated_at=? WHERE evaluation_id=?",
                    (user["full_name"], ts, notes, ts, eval_id),
                )
            write_audit_log(user, "CLOSE_FEEDBACK", eval_id, notes)
            self._send_json({"ok": True})
            return

        if path.startswith("/api/evaluations/") and path.endswith("/adjudicate"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            eval_id = path.split("/")[3]
            decision = str(body.get("decision", "Improcedente"))
            rationale = sanitize_user_text(str(body.get("rationale", "")).strip())
            revised_score = body.get("revised_score")
            ts = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                ag_row = conn.execute("SELECT agent_employee_id FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                if revised_score is not None and str(revised_score) != "":
                    conn.execute(
                        "UPDATE evaluations SET workflow_status=?, qa_decision=?, qa_rationale=?, adjudicated_by=?, adjudicated_at=?, final_score=?, updated_at=? WHERE evaluation_id=?",
                        (f"Contestação {decision}", decision, rationale, user["full_name"], ts, float(revised_score), ts, eval_id),
                    )
                else:
                    conn.execute(
                        "UPDATE evaluations SET workflow_status=?, qa_decision=?, qa_rationale=?, adjudicated_by=?, adjudicated_at=?, updated_at=? WHERE evaluation_id=?",
                        (f"Contestação {decision}", decision, rationale, user["full_name"], ts, ts, eval_id),
                    )
            if ag_row:
                recalculate_agent_live_qa_kpi(str(ag_row[0]))
            write_audit_log(user, "ADJUDICATE_DISPUTE", eval_id, f"{decision} · {rationale}")
            self._send_json({"ok": True})
            return

        if path == "/api/powerbi/sync":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            res = powerbi_connector.sync_powerbi_to_sqlite(DB_PATH)
            write_audit_log(user, "POWERBI_SYNC", "Cajui_CX_Quality_BI.pbip", f"Synced {res.get('synced_operators', 0)} ops")
            self._send_json(res)
            return

        if path == "/api/analytics/dispatch-diagnostic":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            flt_d = {k: str(body.get(k, "")).strip() for k in ("coordination", "supervisor", "channel", "product", "scorecard_id", "pillar", "kpi_filter", "quartile")}
            an_data = compute_operational_analytics(user, flt_d)
            res = analytics_v12.dispatch_diagnostic_emails(DB_PATH, user, an_data, body)
            write_audit_log(user, "DISPATCH_DIAGNOSTIC", str(body.get("audience_type", "supervisor")), f"{res['count']} email(s) generated")
            self._send_json(res)
            return

        if path == "/api/analytics/ai-insight":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            if not self._enforce_rate_limit("ai", user["employee_id"], RATE_LIMIT_AI, 60):
                return
            topic = str(body.get("topic", "Diagnóstico Geral")).strip()
            mode = str(body.get("mode", "deepen_dmaic")).strip()
            instruction = str(body.get("instruction", "")).strip()
            context_txt = str(body.get("context", "")).strip()
            fallback = str(body.get("fallback", "")).strip()

            mode_guides = {
                "rewrite_directorate": "Reescreva o texto em formato de Flash Executivo de Diretoria (máx. 4 linhas, números + impacto em p.p. + decisão imediata).",
                "deepen_dmaic": "Estruture o diagnóstico em DMAIC (Define, Measure, Analyze, Improve, Control) apontando causa raiz, peso em p.p. e ofensores/defensores.",
                "build_5w2h": "Construa um plano de ação 5W2H direto (O quê, Por quê, Quem, Onde, Quando, Como) priorizando quick wins em 7 dias.",
                "test_hypothesis": "Avalie criticamente quais hipóteses de correlação (L2×Rec24h, TMA×CSAT, TMA×Rec24h, QA×CSAT) são válidas vs descartadas e o porquê.",
                "curate_insights": "Destaque os 3 insights mais fortes para incluir no diagnóstico oficial e liste 1 leitura fraca que deve ser descartada para não gerar ruído.",
                "custom": instruction or "Responda à solicitação do analista de forma objetiva, crítica e acionável com foco em CX, Qualidade e BPO.",
            }
            mode_goal = mode_guides.get(mode, mode_guides["deepen_dmaic"])

            def _deterministic_ai_reply() -> tuple[str, list[str]]:
                ctx_snip = (context_txt[:340] + "…") if len(context_txt) > 340 else context_txt
                if mode == "rewrite_directorate":
                    bullets = [
                        f"Síntese Executiva ({topic}): atacar imediatamente os ofensores de maior peso em p.p. em Q3/Q4.",
                        "Alavanca principal: coaching nominal D+2 + pareamento com defensores Q1 + recalibração COPC.",
                        "Governança: revisão semanal por coordenação/supervisão até convergir QA ≥ 90 e Recontato ≤ 4%.",
                    ]
                elif mode == "build_5w2h":
                    bullets = [
                        "D+2 · Coaching 1:1 nos ofensores Q4 (Supervisão + QA) usando trecho real e script esperado.",
                        "D+5 · Micro-reciclagem de 15 min no critério #1 do Pareto (Qualidade/Treinamento).",
                        "Ciclo semanal · Escuta pareada com Defensor Q1 + auditoria de sustentação D+7/D+14.",
                    ]
                elif mode == "test_hypothesis":
                    bullets = [
                        "Confirmar primeiro Recontato 24h × CSAT (eixo de experiência) e concentração Q4 (alavanca Pareto).",
                        "Checar L2 × Rec24h: se r > 0, indica transferência cega sem conferência a 3; se r < 0, L2 está protegendo o cliente.",
                        "Descartar hipóteses com |r| < 0,25 ou variação < 0,08 no CSAT para evitar cobrar o indicador errado.",
                    ]
                elif mode == "curate_insights":
                    bullets = [
                        "Incluir: impacto nominal em p.p. dos Top ofensores e reconhecimento dos defensores Q1.",
                        "Incluir: projeção de ganhos (-50% falhas Q3/Q4) com prazo e responsável claro.",
                        "Descartar: leituras genéricas sem evidência de escuta humana ou com correlação estatística fraca.",
                    ]
                else:
                    bullets = [
                        f"Define/Measure ({topic}): foco nos indicadores fora da meta e no peso em p.p. por equipe.",
                        "Analyze: separar falha operacional real (conhecimento/comportamento) de lacuna de evidência ou processo.",
                        "Improve/Control: executar 5W2H nominal com checkpoints D+7/D+14 e validação de calibração.",
                    ]
                head = f"🤖 Análise Assistida ({topic})"
                if instruction:
                    head += f" — Solicitação: \"{instruction[:120]}\""
                text = head + "\n\n" + "\n".join(f"• {b}" for b in bullets)
                if ctx_snip:
                    text += f"\n\nBase considerada: {ctx_snip}"
                elif fallback:
                    text += f"\n\nResumo base: {fallback[:320]}"
                return text, bullets

            cfg = load_ai_config()
            if cfg.get("provider", "none") == "none":
                ans, bullets = _deterministic_ai_reply()
                self._send_json({"ok": True, "insight": ans, "suggested_bullets": bullets, "provider": "local"})
                return
            try:
                from ai_engine import _call_llm
                ans = _call_llm(
                    system_prompt=(
                        "Você é um Especialista Sênior em CX, Qualidade (QA), Lean Six Sigma (DMAIC) e Operações de BPO da Cajuí Fibra & Móvel. "
                        "Seja crítico, objetivo, orientado a dados e impacto em p.p., em português brasileiro. "
                        f"TAREFA ATUAL: {mode_goal}"
                    ),
                    user_prompt=f"TEMA: {topic}\nINSTRUÇÃO DA ANALISTA: {instruction or '—'}\n\nDADOS REAIS DO PAINEL:\n{context_txt[:4200]}",
                    cfg=cfg,
                )
                lines = [ln.strip(" •-*\t") for ln in ans.splitlines() if ln.strip() and len(ln.strip()) > 12][:4]
                self._send_json({"ok": True, "insight": ans, "suggested_bullets": lines, "provider": cfg.get("provider")})
            except Exception:
                ans, bullets = _deterministic_ai_reply()
                self._send_json({"ok": True, "insight": ans, "suggested_bullets": bullets, "provider": "fallback"})
            return

        if path == "/api/calibrations/upload-evidence":
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            orig_name, fn_err = sanitize_upload_filename(
                str(body.get("filename", "evidencia.png")),
                allowed_exts=(".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf", ".txt", ".json", ".csv", ".wav", ".mp3"),
            )
            if fn_err or not orig_name:
                self._send_json({"error": fn_err or "Nome de arquivo de evidência inválido."}, 400)
                return
            b64 = str(body.get("content_base64", "")).strip()
            if not b64:
                self._send_json({"error": "Arquivo de evidência vazio."}, 400)
                return
            if "," in b64 and b64.startswith("data:"):
                b64 = b64.split(",", 1)[1]
            raw = base64.b64decode(b64)
            if len(raw) > 8 * 1024 * 1024:
                self._send_json({"error": "Evidência sistêmica deve ter no máximo 8 MB."}, 400)
                return
            safe_name = f"cal_ev_{datetime.now().strftime('%Y%m%d%H%M%S')}_{re.sub(r'[^A-Za-z0-9._-]', '_', orig_name)}"
            (UPLOADS_DIR / safe_name).write_bytes(raw)
            self._send_json({"ok": True, "url": f"/uploads/{safe_name}", "filename": orig_name})
            return

        if path == "/api/calibrations":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            title = str(body.get("title", "")).strip()
            model = str(body.get("calibration_model", "Analista × Supervisores")).strip()
            eval_id = str(body.get("evaluation_id", "")).strip()
            if not title:
                title = f"Calibração {model}"
            ev_data = {}
            if eval_id:
                with sqlite3.connect(DB_PATH) as conn:
                    conn.row_factory = sqlite3.Row
                    r_ev = conn.execute("SELECT * FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                    if r_ev:
                        ev_data = dict(r_ev)
            sc_id = str(body.get("scorecard_id") or ev_data.get("scorecard_id") or "SC-VOICE")
            sc_name = str(body.get("scorecard_name") or ev_data.get("scorecard_name") or "")
            g_items = body.get("golden_items")
            if not isinstance(g_items, list) or not g_items:
                if ev_data and ev_data.get("items_json"):
                    raw_it = json.loads(ev_data.get("items_json") or "[]")
                    g_items = [{"id": str(it.get("id", f"i{k}")), "code": str(it.get("code", "")), "label": str(it.get("label", "Critério"))[:88], "weight": int(it.get("weight") or 0), "critical": bool(it.get("critical")), "ncg_code": str(it.get("ncg_code", "")), "answer": str(it.get("answer", "Conforme"))} for k, it in enumerate(raw_it, 1)]
                else:
                    with sqlite3.connect(DB_PATH) as conn_sc:
                        r_sc = conn_sc.execute("SELECT name, sections_json FROM scorecards WHERE scorecard_id=?", (sc_id,)).fetchone()
                        if r_sc:
                            if not sc_name:
                                sc_name = r_sc[0]
                            secs = number_scorecard_sections(json.loads(r_sc[1]))
                            g_items = [
                                {"id": str(it.get("id")), "code": str(it.get("code", "")), "label": str(it.get("label", ""))[:88], "weight": int(it.get("weight") or 0), "critical": bool(it.get("critical")), "ncg_code": str(it.get("ncg_code", "")), "answer": "Conforme"}
                                for sec in secs for it in sec.get("items", [])
                            ]
            g_score = float(body.get("golden_score", ev_data.get("final_score", 85.0)))
            g_ncg = 1 if body.get("golden_ncg") else int(ev_data.get("is_zeroed_ncg") or 0)
            g_ncg_code = str(body.get("golden_ncg_code", ev_data.get("ncg_code", ""))).strip()
            contact_desc = str(body.get("contact_description") or ev_data.get("cause_comment") or "").strip()
            media_url = str(body.get("media_url") or ev_data.get("media_url") or "").strip()
            media_type = str(body.get("media_type") or ev_data.get("media_type") or ("audio" if str(body.get("channel") or ev_data.get("channel") or "Voz") == "Voz" else "chat")).strip()
            transcript_txt = str(body.get("transcript") or ev_data.get("transcript") or "").strip()
            sys_ev_url = str(body.get("system_evidence_url") or "").strip()
            sys_ev_note = str(body.get("system_evidence_note") or "").strip()
            g_tab_ok = str(body.get("golden_tabulation_ok") or ("Sim · Classificado Corretamente" if (ev_data.get("tabulation_status", "Correta") == "Correta") else "Não · Classificação Incorreta")).strip()
            g_pillar = str(body.get("golden_pillar") or ev_data.get("root_cause_pillar") or "Sem Desvio (Conforme)").strip()
            g_reason = str(body.get("golden_reason") or ev_data.get("cause_reason") or "").strip()
            g_sub = str(body.get("golden_subreason") or ev_data.get("cause_subreason") or "").strip()

            sid = f"CAL-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            ts_c = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    """
                    INSERT INTO calibration_sessions (
                        session_id, created_at, created_by, title, calibration_model, evaluation_id,
                        scorecard_id, scorecard_name, agent_name, supervisor_name, channel, protocol,
                        golden_score, golden_ncg, golden_ncg_code, golden_items_json, tolerance_pts,
                        blind_mode, status, scheduled_for, meeting_minutes, action_plan,
                        contact_description, media_url, media_type, transcript,
                        system_evidence_url, system_evidence_note,
                        golden_tabulation_ok, golden_pillar, golden_reason, golden_subreason
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        sid, ts_c, user["full_name"], title, model, eval_id,
                        sc_id, sc_name or "Qualidade Voz",
                        str(body.get("agent_name") or ev_data.get("agent_name") or "—"),
                        str(body.get("supervisor_name") or ev_data.get("supervisor_name") or "—"),
                        str(body.get("channel") or ev_data.get("channel") or "Voz"),
                        str(body.get("protocol") or ev_data.get("protocol") or ""),
                        g_score, g_ncg, g_ncg_code, json.dumps(g_items, ensure_ascii=False),
                        float(body.get("tolerance_pts", 5.0)),
                        1 if body.get("blind_mode", True) else 0,
                        "Aberta", str(body.get("scheduled_for", "")).strip(),
                        str(body.get("meeting_minutes", "")).strip(),
                        str(body.get("action_plan", "")).strip(),
                        contact_desc, media_url, media_type, transcript_txt,
                        sys_ev_url, sys_ev_note,
                        g_tab_ok, g_pillar, g_reason, g_sub,
                    ),
                )
                if "Nota 100" in model and ev_data and ev_data.get("evaluator_name"):
                    orig_items = json.loads(ev_data.get("items_json") or "[]")
                    orig_it_fmt = [{"id": str(it.get("id", f"i{k}")), "label": str(it.get("label", ""))[:88], "answer": str(it.get("answer", "Conforme"))} for k, it in enumerate(orig_items, 1)]
                    orig_tab = "Sim · Classificado Corretamente" if ev_data.get("tabulation_status", "Correta") == "Correta" else "Não · Classificação Incorreta"
                    conn.execute(
                        "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at, tabulation_ok, root_cause_pillar, evidence_verified) VALUES (?,?,?,?,?,?,?,?,?,?,?,1)",
                        (sid, ev_data["evaluator_name"], ev_data.get("evaluator_role", "supervisor"), float(ev_data["final_score"]), int(ev_data.get("is_zeroed_ncg") or 0), ev_data.get("ncg_code", ""), json.dumps(orig_it_fmt, ensure_ascii=False), f"Monitoria original ({eval_id}) selecionada para Contra-Monitoria Nota 100.", ts_c, orig_tab, str(ev_data.get("root_cause_pillar") or "Sem Desvio (Conforme)")),
                    )
            write_audit_log(user, "CREATE_CALIBRATION", sid, f"{model} · {title}")
            self._send_json({"ok": True, "session_id": sid})
            return

        if path.startswith("/api/calibrations/") and path.endswith("/score"):
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            sid = path.split("/")[3]
            p_name = str(body.get("participant_name") or user["full_name"]).strip()
            p_role = str(body.get("participant_role") or user["role"]).strip()
            score_val = max(0.0, min(100.0, float(body.get("score", 100.0))))
            has_ncg = 1 if body.get("has_ncg") else 0
            ncg_code = str(body.get("ncg_code", "")).strip()
            items_l = body.get("items") if isinstance(body.get("items"), list) else []
            notes = str(body.get("notes", "")).strip()
            tab_ok = str(body.get("tabulation_ok", "")).strip()
            rc_pil = str(body.get("root_cause_pillar", "")).strip()
            ev_ver = 1 if body.get("evidence_verified", True) else 0
            ts_s = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("DELETE FROM calibration_scores WHERE session_id=? AND participant_name=?", (sid, p_name))
                conn.execute(
                    "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at, tabulation_ok, root_cause_pillar, evidence_verified) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (sid, p_name, p_role, score_val, has_ncg, ncg_code, json.dumps(items_l, ensure_ascii=False), notes, ts_s, tab_ok, rc_pil, ev_ver),
                )
            write_audit_log(user, "SUBMIT_CALIBRATION_SCORE", sid, f"{p_name}: {score_val}")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/calibrations/") and path.endswith("/ai-score"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            sid = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = conn.execute("SELECT * FROM calibration_sessions WHERE session_id=?", (sid,)).fetchone()
                if not sess:
                    self._send_json({"error": "Sessão não encontrada."}, 404)
                    return
                ev = conn.execute("SELECT * FROM evaluations WHERE evaluation_id=?", (sess["evaluation_id"],)).fetchone() if sess["evaluation_id"] else None
                use_transcript = str(sess["transcript"] or (ev["transcript"] if ev else "") or "")
                g_items = json.loads(sess["golden_items_json"] or "[]")
                ai_score = float(sess["golden_score"])
                ai_ncg = int(sess["golden_ncg"] or 0)
                ai_ncg_code = str(sess["golden_ncg_code"] or "")
                ai_items = g_items
                ai_tab = str(sess["golden_tabulation_ok"] or "Sim · Classificado Corretamente")
                ai_pil = str(sess["golden_pillar"] or "Sem Desvio (Conforme)")
                ai_note = "Avaliação automática IA Cajuí executada sobre o contato da calibração."
                if use_transcript:
                    res_ai = analyze_transcript_structured(use_transcript, scorecard_items=g_items)
                    alerts = res_ai.get("critical_alerts") or []
                    sugg = res_ai.get("suggested_items") or []
                    ai_pil = str(res_ai.get("suggested_pillar") or ai_pil)
                    ai_tab_raw = str(res_ai.get("suggested_tabulation") or "Correta")
                    ai_tab = "Sim · Classificado Corretamente" if ai_tab_raw == "Correta" else ("Não · Sem Classificação / Não Tabulado" if ai_tab_raw == "Ausente" else "Não · Classificação Incorreta")
                    if alerts:
                        ai_ncg = 1
                        ai_ncg_code = str(alerts[0].get("ncg_code", "NCG"))
                        ai_score = 0.0
                        ai_note = f"IA detectou alerta crítico {ai_ncg_code}: {alerts[0].get('title', '')}"
                        sugg_map = {str(x.get("id")): str(x.get("answer", "Conforme")) for x in sugg}
                        ai_items = [{"id": gi["id"], "label": gi["label"], "answer": sugg_map.get(str(gi.get("id")), "Conforme")} for gi in g_items]
                    else:
                        ai_ncg = 0
                        sugg_map = {str(x.get("id")): str(x.get("answer", "Conforme")) for x in sugg}
                        max_w = 0.0
                        earned_w = 0.0
                        new_it = []
                        for gi in g_items:
                            ans = sugg_map.get(str(gi.get("id")), "Conforme")
                            w = float(gi.get("weight") or (0 if gi.get("critical") else 15))
                            if not gi.get("critical") and ans != "N/A":
                                max_w += w
                                if ans == "Conforme":
                                    earned_w += w
                                elif ans == "Parcial":
                                    earned_w += w * 0.5
                            new_it.append({"id": gi["id"], "label": gi["label"], "answer": ans})
                        ai_items = new_it
                        ai_score = round((earned_w / max_w) * 100, 1) if max_w > 0 else 100.0
                        ai_note = f"IA Cajuí (RAG + Regras Calibradas) pontuou {ai_score} pts."
                ts_a = now_iso()
                conn.execute("DELETE FROM calibration_scores WHERE session_id=? AND participant_role='ai'", (sid,))
                conn.execute(
                    "INSERT INTO calibration_scores (session_id, participant_name, participant_role, score, has_ncg, ncg_code, items_json, notes, submitted_at, tabulation_ok, root_cause_pillar, evidence_verified) VALUES (?,?,?,?,?,?,?,?,?,?,?,1)",
                    (sid, "IA Cajuí (Gemini RAG)", "ai", ai_score, ai_ncg, ai_ncg_code, json.dumps(ai_items, ensure_ascii=False), ai_note, ts_a, ai_tab, ai_pil),
                )
            write_audit_log(user, "AI_CALIBRATION_BENCHMARK", sid, f"IA score={ai_score}")
            self._send_json({"ok": True, "ai_score": ai_score})
            return

        if path.startswith("/api/calibrations/") and path.endswith("/update"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            sid = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                cur_row = conn.execute("SELECT * FROM calibration_sessions WHERE session_id=?", (sid,)).fetchone()
                if not cur_row:
                    self._send_json({"error": "Sessão não encontrada."}, 404)
                    return
                updatable = {
                    "status": str, "golden_score": float, "meeting_minutes": str, "action_plan": str,
                    "contact_description": str, "media_url": str, "media_type": str, "transcript": str,
                    "system_evidence_url": str, "system_evidence_note": str,
                    "golden_tabulation_ok": str, "golden_pillar": str, "golden_reason": str, "golden_subreason": str,
                }
                for col, caster in updatable.items():
                    if col in body:
                        # col strictly drawn from hardcoded updatable dict keys; value parameterized
                        conn.execute(f"UPDATE calibration_sessions SET {col}=? WHERE session_id=?", (caster(body[col]), sid))  # nosec B608
                if "blind_mode" in body:
                    conn.execute("UPDATE calibration_sessions SET blind_mode=? WHERE session_id=?", (1 if body["blind_mode"] else 0, sid))
                if "golden_ncg" in body:
                    conn.execute("UPDATE calibration_sessions SET golden_ncg=? WHERE session_id=?", (1 if body["golden_ncg"] else 0, sid))
                if "golden_items" in body and isinstance(body["golden_items"], list):
                    conn.execute("UPDATE calibration_sessions SET golden_items_json=? WHERE session_id=?", (json.dumps(body["golden_items"], ensure_ascii=False), sid))
            write_audit_log(user, "UPDATE_CALIBRATION", sid, json.dumps(body, ensure_ascii=False)[:180])
            self._send_json({"ok": True})
            return

        if path == "/api/calibrations/schedule":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            title = str(body.get("title", "")).strip()
            if not title:
                self._send_json({"error": "Informe o título do encontro semanal."}, 400)
                return
            with sqlite3.connect(DB_PATH) as conn:
                cur = conn.execute(
                    "INSERT INTO calibration_schedule (title, calibration_model, weekday, time_slot, frequency, participants_desc, owner_name, next_date, is_active, created_at) VALUES (?,?,?,?,?,?,?,?,1,?)",
                    (
                        title, str(body.get("calibration_model", "Analista × Supervisores")),
                        str(body.get("weekday", "Terça-feira")), str(body.get("time_slot", "14:00 - 15:00")),
                        str(body.get("frequency", "Semanal")), str(body.get("participants_desc", "Qualidade + Operação")),
                        str(body.get("owner_name") or user["full_name"]), str(body.get("next_date", "")), now_iso(),
                    ),
                )
                new_sched_id = cur.lastrowid
            write_audit_log(user, "ADD_CALIBRATION_SCHEDULE", title, str(body.get("weekday", "")))
            self._send_json({"ok": True, "schedule_id": new_sched_id})
            return

        if path == "/api/users":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            new_role = str(body.get("role", "agent"))
            if new_role == "coordinator" and user["role"] != "coordinator":
                self._send_json({"error": "Somente a Coordenação pode criar perfis de Coordenação."}, 403)
                return
            full_name = str(body.get("full_name", "")).strip()
            email = str(body.get("corporate_email", "")).strip().lower()
            username = email.split("@")[0] if "@" in email else build_username(full_name)
            if not email and username:
                email = f"{username}@cajuifibra.com.br"
            emp_id = str(body.get("employee_id", "")).strip().upper() or f"USR{secrets.randbelow(9000) + 1000}"
            password = str(body.get("password", "cajui2026")).strip() or "cajui2026"
            if not full_name or not email:
                self._send_json({"error": "Nome completo e e-mail institucional são obrigatórios."}, 400)
                return
            try:
                with sqlite3.connect(DB_PATH) as conn:
                    conn.execute(
                        "INSERT INTO users (employee_id, username, corporate_email, password_hash, full_name, role, channel_focus, supervisor_name, shift, is_active, created_at) VALUES (?,?,?,?,?,?,?,?,?,1,?)",
                        (emp_id, username, email, hash_password(password), full_name, new_role, str(body.get("channel_focus", "Todos")), str(body.get("supervisor_name", "")), str(body.get("shift", "")), now_iso()),
                    )
            except sqlite3.IntegrityError:
                self._send_json({"error": "Já existe um colaborador com este e-mail institucional ou matrícula."}, 409)
                return
            write_audit_log(user, "CREATE_USER", email, f"{full_name} ({new_role})")
            self._send_json({"ok": True})
            return

        self.send_error(404)

    def do_PUT(self) -> None:
        path = unquote(urlparse(self.path).path)
        body = self._read_json()

        if path == "/api/profile":
            user = self._require_auth()
            if not user:
                return
            disp_name = str(body.get("display_name", user["display_name"])).strip() or user["full_name"]
            new_pw = str(body.get("new_password", "")).strip()
            cur_prefs = dict(user.get("preferences") or {})
            if isinstance(body.get("preferences"), dict):
                cur_prefs.update(body["preferences"])
            with sqlite3.connect(DB_PATH) as conn:
                if new_pw:
                    if len(new_pw) < 4:
                        self._send_json({"error": "A nova senha deve ter ao menos 4 caracteres."}, 400)
                        return
                    conn.execute(
                        "UPDATE users SET display_name=?, password_hash=?, preferences_json=? WHERE employee_id=?",
                        (disp_name, hash_password(new_pw), json.dumps(cur_prefs, ensure_ascii=False), user["employee_id"]),
                    )
                else:
                    conn.execute(
                        "UPDATE users SET display_name=?, preferences_json=? WHERE employee_id=?",
                        (disp_name, json.dumps(cur_prefs, ensure_ascii=False), user["employee_id"]),
                    )
            updated = refresh_cached_user(user["employee_id"])
            write_audit_log(user, "UPDATE_PROFILE", user["corporate_email"], f"Display: {disp_name} · Prefs updated")
            self._send_json({"ok": True, "user": updated})
            return

        if path == "/api/settings":
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            saved = save_portal_settings(body)
            write_audit_log(user, "UPDATE_PORTAL_SETTINGS", user["corporate_email"], json.dumps(saved))
            self._send_json({"ok": True, "settings": saved})
            return

        if path.startswith("/api/ai/calibrations/") and path.endswith("/review"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            try:
                sid = int(path.split("/")[4])
            except Exception:
                self._send_json({"error": "ID de sugestão inválido."}, 400)
                return
            decision = str(body.get("decision", "Aprovada")).strip()
            if decision not in ("Aprovada", "Rejeitada"):
                self._send_json({"error": "Decisão deve ser 'Aprovada' ou 'Rejeitada'."}, 400)
                return
            note = str(body.get("review_note", "")).strip()
            edited_rule = str(body.get("suggested_rule", "")).strip()
            ts_r = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                if edited_rule:
                    conn.execute(
                        "UPDATE ai_calibration_suggestions SET status=?, suggested_rule=?, reviewed_by=?, reviewed_at=?, review_note=? WHERE suggestion_id=?",
                        (decision, edited_rule, user["full_name"], ts_r, note, sid),
                    )
                else:
                    conn.execute(
                        "UPDATE ai_calibration_suggestions SET status=?, reviewed_by=?, reviewed_at=?, review_note=? WHERE suggestion_id=?",
                        (decision, user["full_name"], ts_r, note, sid),
                    )
            write_audit_log(user, "REVIEW_AI_CALIBRATION", f"CAL-{sid}", f"{decision} · {note}")
            self._send_json({"ok": True, "status": decision})
            return

        if path.startswith("/api/scorecards/"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            sc_id = path.split("/")[3]
            name = str(body.get("name", "")).strip()
            sections = body.get("sections") or []
            if not name or not isinstance(sections, list) or not sections:
                self._send_json({"error": "Nome da ficha e ao menos 1 bloco com critérios são obrigatórios."}, 400)
                return
            numbered = number_scorecard_sections(sections)
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    "UPDATE scorecards SET name=?, default_channel=?, description=?, sections_json=?, scorecard_type=?, updated_at=?, is_custom=1 WHERE scorecard_id=?",
                    (name, str(body.get("default_channel", "Voz")), str(body.get("description", "")), json.dumps(numbered, ensure_ascii=False), str(body.get("scorecard_type", "Qualidade QA")), now_iso(), sc_id),
                )
            write_audit_log(user, "UPDATE_SCORECARD", sc_id, name)
            self._send_json({"ok": True})
            return

        if path.startswith("/api/agents/") and path.endswith("/kpis"):
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            emp_id = path.split("/")[3].upper()
            ts = now_iso()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO agent_kpis (
                        employee_id, period_label, qa_score, csat, recontact_24h_pct, repeat_7d_pct,
                        tma_sec, tph, l2_escalation_pct, fcr_quartile, monthly_audits, correlation_note, updated_at, updated_by
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (
                    emp_id, str(body.get("period_label", "Nov/2026")),
                    float(body.get("qa_score", 88.5)), float(body.get("csat", 3.65)),
                    float(body.get("recontact_24h_pct", 4.5)), float(body.get("repeat_7d_pct", 21.5)),
                    int(float(body.get("tma_sec", 516))), float(body.get("tph", 3.56)),
                    float(body.get("l2_escalation_pct", 6.8)), str(body.get("fcr_quartile", "Q2")),
                    int(float(body.get("monthly_audits", 3))), str(body.get("correlation_note", "")),
                    ts, f"{user['full_name']} (corrigido manualmente)",
                ))
            write_audit_log(user, "UPDATE_AGENT_KPIS", emp_id, f"QA={body.get('qa_score')} CSAT={body.get('csat')} Rec24h={body.get('recontact_24h_pct')}%")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/evaluations/"):
            user = self._require_auth(ADMIN_ROLES)
            if not user:
                return
            eval_id = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT evaluator_username, agent_employee_id FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                if not row:
                    self._send_json({"error": "Monitoria não encontrada."}, 404)
                    return
                if user["role"] in ("monitor", "supervisor") and row["evaluator_username"] != user["username"]:
                    self._send_json({"error": "Você só pode editar monitorias registradas por você."}, 403)
                    return
                pillar = str(body.get("root_cause_pillar", "Sem Desvio (Conforme)"))
                pillar_grp = "Falha Operacional (B+K)" if any(k in pillar for k in ("Behavior", "Knowledge", "Comportamento", "Conhecimento")) else pillar
                conn.execute("""
                    UPDATE evaluations
                    SET updated_at=?, final_score=?, is_zeroed_ncg=?, ncg_code=?,
                        root_cause_pillar=?, pillar_group=?, cause_reason=?, cause_subreason=?, cause_comment=?,
                        fcr_details_json=?, agent_kpis_snapshot_json=?, is_confidential=?, is_above_target=?,
                        tabulation_status=?, tier1_scope=?,
                        involved_department=?, csat_invited=?, items_json=?,
                        strengths=?, improvements=?, agent_message=?
                    WHERE evaluation_id=?
                """, (
                    now_iso(), float(body.get("final_score", 0)), 1 if body.get("is_zeroed_ncg") else 0,
                    str(body.get("ncg_code", "")), pillar, pillar_grp,
                    str(body.get("cause_reason", "")), str(body.get("cause_subreason", "")), str(body.get("cause_comment", "")),
                    json.dumps(body.get("fcr_details") or {}, ensure_ascii=False),
                    json.dumps(body.get("agent_kpis_snapshot") or {}, ensure_ascii=False),
                    1 if body.get("is_confidential") else 0,
                    1 if body.get("is_above_target") else 0,
                    str(body.get("tabulation_status", "Correta")),
                    str(body.get("tier1_scope", "Sim")), str(body.get("involved_department", "Só do Operador")),
                    str(body.get("csat_invited", "Sim")), json.dumps(body.get("items", []), ensure_ascii=False),
                    str(body.get("strengths", "")), str(body.get("improvements", "")),
                    str(body.get("agent_message", "")), eval_id,
                ))
            recalculate_agent_live_qa_kpi(str(row["agent_employee_id"]))
            write_audit_log(user, "UPDATE_EVALUATION", eval_id, f"Revised score: {body.get('final_score')}")
            self._send_json({"ok": True})
            return

        self.send_error(404)

    def do_DELETE(self) -> None:
        path = unquote(urlparse(self.path).path)

        if path.startswith("/api/calibrations/schedule/"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            try:
                sched_id = int(path.split("/")[4])
            except Exception:
                self._send_json({"error": "ID inválido."}, 400)
                return
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("DELETE FROM calibration_schedule WHERE schedule_id=?", (sched_id,))
            write_audit_log(user, "DELETE_CALIBRATION_SCHEDULE", str(sched_id), "Removed weekly slot")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/scorecards/"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            sc_id = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("UPDATE scorecards SET is_active=0, updated_at=? WHERE scorecard_id=?", (now_iso(), sc_id))
            write_audit_log(user, "DEACTIVATE_SCORECARD", sc_id, "Deactivated by Quality")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/evaluations/"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            eval_id = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                ag_row = conn.execute("SELECT agent_employee_id FROM evaluations WHERE evaluation_id=?", (eval_id,)).fetchone()
                conn.execute("DELETE FROM evaluations WHERE evaluation_id=?", (eval_id,))
            if ag_row:
                recalculate_agent_live_qa_kpi(str(ag_row[0]))
            write_audit_log(user, "DELETE_EVALUATION", eval_id, "Deleted by Quality")
            self._send_json({"ok": True})
            return

        if path.startswith("/api/users/"):
            user = self._require_auth(QUALITY_ROLES)
            if not user:
                return
            emp_id = path.split("/")[3]
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                target = conn.execute("SELECT corporate_email, role FROM users WHERE employee_id=?", (emp_id,)).fetchone()
                if not target:
                    self._send_json({"error": "Colaborador não encontrado."}, 404)
                    return
                if target["role"] == "coordinator" and user["role"] != "coordinator":
                    self._send_json({"error": "Somente a Coordenação pode remover outro Coordenador."}, 403)
                    return
                conn.execute("UPDATE users SET is_active=0 WHERE employee_id=?", (emp_id,))
            write_audit_log(user, "DEACTIVATE_USER", target["corporate_email"], f"ID {emp_id}")
            self._send_json({"ok": True})
            return

        self.send_error(404)

    def log_message(self, fmt: str, *args) -> None:
        return


def main() -> None:
    default_port = int(os.environ.get("PORT", "8500"))
    # Bind 0.0.0.0 only inside PaaS containers (Render) when $PORT is injected
    default_host = "0.0.0.0" if os.environ.get("PORT") else "127.0.0.1"  # nosec B104
    parser = argparse.ArgumentParser(description="Cajuí QA Quality Management Server")
    parser.add_argument("--host", type=str, default=default_host)
    parser.add_argument("--port", "--porta", dest="port", type=int, default=default_port)
    args = parser.parse_args()
    print("[BOOT] Starting Cajuí QA Portal V16.0-SecHardened...", flush=True)
    _t0 = datetime.now()
    init_database()
    print(f"[BOOT] init_database complete in {(datetime.now() - _t0).total_seconds():.2f}s", flush=True)
    server = ThreadingHTTPServer((args.host, args.port), PortalRequestHandler)
    print(f"Cajuí QA Server running at http://{args.host}:{args.port}", flush=True)
    print(f"SQLite database: {DB_PATH}", flush=True)
    start_background_hydration()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
