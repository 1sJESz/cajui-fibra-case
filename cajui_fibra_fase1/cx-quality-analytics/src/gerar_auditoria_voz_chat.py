"""
gerar_auditoria_voz_chat.py (Trilha v3 — Cajuí Fibra & Cajuí Móvel)
-------------------------------------------------------------------
Gera 100% da operação de Novembro/2026 (produtivos + improdutivos + 10 casos
em outros idiomas EN/ES + Assistente Virtual Caju), 100% cruzada com:
    - Base REAL de 168.547 clientes da KB Salesforce (`kb_cajui_todos_os_clientes.zip`)
    - 68 operadores, 7 supervisores, turnos e quartil Q1-Q4 (`agentes.csv` + `kpi_operador_mensal.csv`)
    - Tom de voz oficial + 73 processos da KB (`kbCajuiDados.json`) + 8 Gaps fora da KB
    - FCR 24h real calculado a partir de `atendimentos.csv` (governança de QA; 7d = Supervisão)
    - Bloco Regulatório obrigatório em 100% (RGC Anatel Fibra/Móvel, CDC, SAC, LGPD)
    - 5 Pilares oficiais: Comportamento (Behavior), Conhecimento (Knowledge) [B+K = Falha Operacional],
      Processo & Regra de Negócio, Ferramenta e Cliente
    - Módulo C (CSAT Detrator 1-2) e Módulo D (Fraude de Fila & Transações Financeiras — linguagem factual)
    - Rito exato de Improdutivas: 3 chamadas -> encerramento por falta de comunicação + 3 tentativas de retorno
      (muda/queda); encerramento por falta de comunicação (trote)
    - Exatamente 10 atendimentos em outros idiomas (6 Inglês + 4 Espanhol)
"""

import json
import sqlite3
import zipfile
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from motor_dialogos_kb import gerar_transcricao_natural_kb

SEED = 42
rng = np.random.default_rng(SEED)

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"
PASTA_PROJETO = RAIZ.parent.parent
ZIP_KB = PASTA_PROJETO / "kb_upgrade_planos.zip"
ZIP_CLIENTES_SF = PASTA_PROJETO / "kb_cajui_todos_os_clientes.zip"

CHECKLIST = {
    "abertura": 5, "identificacao": 10, "sondagem": 10, "diagnostico_correto": 15,
    "procedimento_correto": 15, "informacao_correta": 15, "empatia": 10,
    "solucao_definitiva": 15, "encerramento": 5,
}
ITENS = list(CHECKLIST.keys())

NOMES_F_SET = {
    "Ana", "Beatriz", "Camila", "Daniela", "Eduarda", "Fernanda", "Gabriela",
    "Isabela", "Juliana", "Larissa", "Mariana", "Natália", "Patrícia", "Rafaela",
    "Sabrina", "Tatiane", "Vanessa", "Yasmin", "Aline", "Bruna", "Carolina",
    "Débora", "Letícia", "Priscila", "Raquel", "Talita", "Antônia", "Maria",
    "Raimunda", "Ivone", "Regina", "Amanda", "Taís", "Jéssica", "Cláudia",
    "Bianca", "Sônia", "Renata", "Lúcia", "Paula", "Carla", "Adriana", "Eliane",
}

GAPS_FORA_DA_KB = [
    {
        "kb_id": "GAP-KB-01", "setor": "Suporte Técnico N1", "grupo": "wifi",
        "titulo": "Rota internacional / saída de CGNAT (gamer e home office)", "motivo_base": "Lentidão",
        "atrito_operacional": "Operador N1 não tem fluxo para CGNAT/ping alto, improvisa reinício e transfere sem solução.",
        "fala_cliente_voz": "A velocidade até bate no teste, mas o ping nos jogos e na VPN do trabalho tá em 180 milissegundos por causa do CGNAT. Quero sair do CGNAT ou trocar a rota.",
        "fala_cliente_chat": "meu ping nos jogos e na vpn ta 180ms por causa do cgnat, quero sair do cgnat ou mudar rota",
        "fala_busca_operador": "Só um segundinho na linha que vou checar... voltei! Olha, pra saída de CGNAT e rota internacional eu não tenho um fluxo liberado aqui pra fazer agora.",
        "sprint_scrum": "Sprint 1 - Quick Wins Técnicos", "fase_dmaic": "Analyze -> Improve",
        "situacao_atual": "Sem artigo na KB para CGNAT/ping alto; N1 reinicia ONT e transfere sem diagnóstico.",
        "situacao_desejada": "Fluxo padronizado na KB com teste de rota/latência e escalonamento direto ao NOC/N2.",
        "status_validacao": "Solicitado (em backlog)",
        "user_story": "Como operador N1, quero um fluxo na KB para diagnosticar CGNAT/ping alto e escalar corretamente sem abrir OS indevida.",
    },
    {
        "kb_id": "GAP-KB-02", "setor": "Comercial e Retenção", "grupo": "wifi",
        "titulo": "Rede Mesh / upgrade para roteador Wi-Fi 6 em comodato", "motivo_base": "Wi-Fi e equipamentos",
        "atrito_operacional": "Cliente quer contratar ponto Mesh ou Wi-Fi 6; KB só cobre mudar caixinha de lugar (KB-081) ou roteador próprio (KB-077).",
        "fala_cliente_voz": "Minha casa tem dois andares e quero contratar pontos Mesh ou trocar pra roteador Wi-Fi 6 da Cajuí. Quanto fica por mês?",
        "fala_cliente_chat": "quero contratar ponto mesh ou trocar pra roteador wifi 6 da cajui pro andar de cima, quanto custa?",
        "fala_busca_operador": "Só um instante que tô olhando aqui... voltei! Aqui só tenho opção de mudar a caixinha de lugar ou você usar roteador próprio. Não aparece tabela de Mesh nem Wi-Fi 6 pra te passar.",
        "sprint_scrum": "Sprint 2 - Produtos & Experiência Wi-Fi", "fase_dmaic": "Improve",
        "situacao_atual": "Ausência de tabela e regras para Mesh/Wi-Fi 6 na KB.",
        "situacao_desejada": "Artigo comercial/técnico com preços, viabilidade e comodato de Mesh/Wi-Fi 6 na KB.",
        "status_validacao": "Refletido parcialmente",
        "user_story": "Como operador comercial/suporte, quero regras claras de oferta e configuração de Mesh/Wi-Fi 6 na KB.",
    },
    {
        "kb_id": "GAP-KB-03", "setor": "Financeiro", "grupo": "cob",
        "titulo": "Estorno via PIX em conta de terceiro ou chargeback no cartão", "motivo_base": "Pagamento não reconhecido",
        "atrito_operacional": "KB-029 trata duplicidade genérica; sem regra para PIX de terceiro ou prazo de estorno no cartão, gera escalação e FCR 24h.",
        "fala_cliente_voz": "Paguei duplicado no cartão da minha esposa e cancelei depois. Quero o estorno hoje no PIX da conta dela, não quero crédito em fatura.",
        "fala_cliente_chat": "paguei duplicado no cartao da minha esposa e cancelei, quero o estorno no pix da conta dela hoje",
        "fala_busca_operador": "Vou ficar mudo uns segundinhos pra confirmar com o supervisor... voltei! Aqui não temos regra definida se pode devolver no PIX de outra titularidade nem o prazo exato do cartão.",
        "sprint_scrum": "Sprint 1 - Quick Wins Financeiro", "fase_dmaic": "Measure -> Improve",
        "situacao_atual": "KB-029 não define regra de titularidade bancária para devolução nem prazo de estorno em cartão.",
        "situacao_desejada": "Política formal de estorno e carta de autorização na KB, com SLA único exibido ao cliente.",
        "status_validacao": "Fechado sem refletir na KB",
        "user_story": "Como operador financeiro, quero política formal de estorno (PIX titular/terceiro e cartão) na KB para reduzir FCR 24h.",
    },
    {
        "kb_id": "GAP-KB-04", "setor": "Comercial e Retenção", "grupo": "plano",
        "titulo": "Contrato Empresarial CNPJ / NF-e PJ / Link Dedicado", "motivo_base": "Upgrade de plano",
        "atrito_operacional": "KB só cobre planos residenciais; MEIs e pequenos comércios pedem NF-e CNPJ e SLA corporativo.",
        "fala_cliente_voz": "Abri um consultório e preciso passar o contrato pro CNPJ, com nota fiscal empresarial e garantia de reparo em até quatro horas.",
        "fala_cliente_chat": "abri empresa e preciso passar meu plano pro cnpj com nota fiscal pj e sla de 4 horas",
        "fala_busca_operador": "Um minutinho enquanto olho aqui... voltei! Pra mim só aparecem planos residenciais mesmo, essa parte de migrar pro CNPJ e nota fiscal PJ eu não consigo fazer por aqui.",
        "sprint_scrum": "Sprint 3 - Expansão & Governança", "fase_dmaic": "Define -> Improve",
        "situacao_atual": "Sem fluxo de triagem para clientes MEI/CNPJ na KB.",
        "situacao_desejada": "Artigo de triagem PJ com encaminhamento direto em menos de 3 min.",
        "status_validacao": "Solicitado (em backlog)",
        "user_story": "Como operador comercial, quero fluxo de triagem para demandas CNPJ/PJ na KB para responder com clareza.",
    },
    {
        "kb_id": "GAP-KB-05", "setor": "Ouvidoria", "grupo": "rot",
        "titulo": "Solicitação formal LGPD (exclusão de dados e canal do DPO)", "motivo_base": "Cancelamento",
        "atrito_operacional": "Risco regulatório alto: KB-002 só trata alteração cadastral simples; operador não sabe prazo legal nem canal do DPO.",
        "fala_cliente_voz": "Pela Lei Geral de Proteção de Dados, quero a exclusão definitiva dos meus dados, das gravações e bloqueio total de ligações de oferta.",
        "fala_cliente_chat": "pela lgpd quero exclusao definitiva dos meus dados pessoais e gravacoes e bloqueio de ofertas",
        "fala_busca_operador": "Só um instante que vou confirmar com a coordenação... voltei! Aqui só consigo alterar telefone ou e-mail; pedido formal de exclusão pela LGPD não sei o prazo nem qual canal trata.",
        "sprint_scrum": "Sprint 1 - Compliance & Risco Regulatório", "fase_dmaic": "Define -> Control",
        "situacao_atual": "Ausência de roteiro de requisição formal LGPD/DPO na KB.",
        "situacao_desejada": "Artigo obrigatório LGPD com prazo legal de 15 dias e abertura automática de protocolo para DPO.",
        "status_validacao": "Refletido na KB (validado)",
        "user_story": "Como operador, quero artigo obrigatório de protocolo LGPD/DPO na KB para cumprir prazo legal.",
    },
    {
        "kb_id": "GAP-KB-06", "setor": "Campo", "grupo": "tec",
        "titulo": "Condomínio sem passagem de duto / exigência de autorização do síndico", "motivo_base": "Mudança de endereço",
        "atrito_operacional": "Técnico barra no duto/síndico; KB-042/KB-080 não preveem pré-validação de síndico, gerando visita improdutiva.",
        "fala_cliente_voz": "O técnico veio fazer minha mudança no apartamento novo e foi embora dizendo que o duto tá entupido e precisa de carta assinada pelo síndico!",
        "fala_cliente_chat": "o tecnico veio fazer mudanca no ap novo e foi embora pq o duto ta entupido e pediu carta do sindico",
        "fala_busca_operador": "Deixa eu conferir seu agendamento... voltei! Realmente não tinha aviso sobre duto nem autorização de síndico no roteiro, e eu não tenho o modelo dessa carta aqui pra te mandar.",
        "sprint_scrum": "Sprint 2 - Eficiência de Campo (Lean)", "fase_dmaic": "Analyze -> Control",
        "situacao_atual": "Agendamento de mudança/instalação não valida regras de condomínio nem envia carta ao síndico.",
        "situacao_desejada": "Checklist predial obrigatório antes da OS + envio automático de modelo de autorização via WhatsApp.",
        "status_validacao": "Fechado sem refletir na KB",
        "user_story": "Como operador de agendamento, quero checklist de viabilidade predial/síndico na KB antes de abrir OS.",
    },
    {
        "kb_id": "GAP-KB-07", "setor": "Suporte Técnico N1", "grupo": "plano",
        "titulo": "App/Streaming parceiro promocional sem ativação (Globoplay / Telemedicina)", "motivo_base": "Wi-Fi e equipamentos",
        "atrito_operacional": "Cliente reclama de benefício promocional que não ativa; sem passo a passo na KB, gera bate-bola entre Suporte e Financeiro.",
        "fala_cliente_voz": "Quando fechei o plano tinha aplicativo de streaming e telemedicina inclusos, mas toda vez que tento ativar dá código expirado.",
        "fala_cliente_chat": "tento ativar o streaming promocional do plano e da voucher expirado, como resolvo?",
        "fala_busca_operador": "Um minutinho que tô buscando aqui... voltei! No meu sistema não aparece nada de ativação ou reenvio de voucher desse aplicativo parceiro.",
        "sprint_scrum": "Sprint 2 - Produtos & Experiência Wi-Fi", "fase_dmaic": "Improve",
        "situacao_atual": "Sem artigo de ativação/reenvio de voucher parceiro na KB.",
        "situacao_desejada": "Passo a passo de validação e reenvio de voucher no N1 para eliminar transferências.",
        "status_validacao": "Solicitado (em backlog)",
        "user_story": "Como operador N1, quero passo a passo de validação e reenvio de voucher de benefícios parceiros na KB.",
    },
    {
        "kb_id": "GAP-KB-08", "setor": "Comercial e Retenção", "grupo": "sair",
        "titulo": "Isenção de multa / pausa emergencial por calamidade ou desemprego", "motivo_base": "Cancelamento",
        "atrito_operacional": "KB-044 e KB-045 não preveem exceção humanitária/calamidade; operador trava em alçada.",
        "fala_cliente_voz": "Fiquei desempregado esse mês e ainda alagou minha casa com a chuva. Preciso cancelar ou pausar sem pagar multa de fidelidade.",
        "fala_cliente_chat": "fiquei desempregado e minha casa alagou, preciso cancelar ou pausar sem multa de fidelidade",
        "fala_busca_operador": "Sinto muito mesmo por tudo isso. Deixa eu conferir aqui... voltei! Aqui só libera isenção de multa por mudança sem cobertura, eu não tenho alçada pra casos de emergência.",
        "sprint_scrum": "Sprint 3 - Retenção & Experiência", "fase_dmaic": "Analyze -> Improve",
        "situacao_atual": "KB-044/KB-045 sem matriz de exceção ou alçada para casos emergenciais.",
        "situacao_desejada": "Matriz de exceção com alçada definida para Retenção N2 e Ouvidoria.",
        "status_validacao": "Solicitado (em backlog)",
        "user_story": "Como analista de retenção, quero matriz de exceção para vulnerabilidade/calamidade na KB.",
    },
]

MAPA_MOTIVO_KB = {
    "Sem conexão": [
        ("KB-010", "fibra"), ("KB-016", "fibra"), ("KB-017", "fibra"), ("KB-018", "fibra"),
        ("KB-019", "intermitente"), ("KB-015", "fibra"), ("KB-011", "massiva_voz"), ("KB-072", "fibra"),
    ],
    "Lentidão": [("KB-012", "lentidao"), ("KB-013", "wifi_quarto"), ("KB-073", "lentidao"), ("KB-074", "lentidao")],
    "Wi-Fi e equipamentos": [
        ("KB-070", "wifi_senha"), ("KB-071", "um_aparelho"), ("KB-013", "wifi_quarto"),
        ("KB-081", "wifi_quarto"), ("KB-078", "chip"), ("KB-085", "chip"),
    ],
    "Fatura e 2ª via": [("KB-020", "fatura"), ("KB-086", "fatura"), ("KB-049", "fatura"), ("KB-027", "fatura"), ("KB-025", "fatura")],
    "Pagamento não reconhecido": [("KB-021", "pagamento"), ("KB-022", "pagamento"), ("KB-029", "pagamento"), ("KB-023", "pagamento"), ("KB-024", "chip")],
    "Desbloqueio em confiança": [("KB-022", "desbloqueio"), ("KB-028", "desbloqueio")],
    "Upgrade de plano": [("KB-032", "plano"), ("KB-030", "plano"), ("KB-041", "plano"), ("KB-043", "plano"), ("KB-031", "chip")],
    "Mudança de endereço": [("KB-042", "mudanca"), ("KB-045", "mudanca"), ("KB-046", "mudanca")],
    "Cancelamento": [("KB-040", "cancelamento"), ("KB-044", "cancelamento"), ("KB-035", "cancelamento"), ("KB-050", "cancelamento")],
}

# Exatamente 10 atendimentos em outros idiomas (6 Inglês + 4 Espanhol) - litoral turístico CE/RN
CASOS_OUTROS_IDIOMAS = [
    ("EN", "Voz", "Aracati", "John Miller", "M", "Hi, my fiber internet in Canoa Quebrada stopped working and there is a red light blinking on the box.", True, "None"),
    ("EN", "WhatsApp", "Fortaleza", "Sarah Jenkins", "F", "Hello, I need a copy of my monthly bill in PDF, I did not receive it by email.", True, "None"),
    ("EN", "Voz", "Beberibe", "David Brooks", "M", "Good afternoon, my internet speed is very slow for my Zoom meetings today.", False, "NCG-13"),
    ("EN", "WhatsApp", "Fortaleza", "Emily Carter", "F", "Hi! Can I upgrade my plan to 1 Giga? Does it improve Wi-Fi upstairs?", True, "None"),
    ("EN", "Voz", "Aracati", "Michael Ross", "M", "Hello, I want to cancel my subscription because I am returning to Canada next week.", False, "NCG-01"),
    ("EN", "WhatsApp", "Mossoró", "Claire Bennett", "F", "Hi, my Cajuí Mobile SIM card has no 4G signal since this morning.", True, "None"),
    ("ES", "Voz", "Fortaleza", "Carlos Mendoza", "M", "Hola buenas tardes, se cortó el internet en mi departamento y la luz roja está parpadeando.", True, "None"),
    ("ES", "WhatsApp", "Aracati", "Lucía Fernández", "F", "Hola, ya pagué mi factura por PIX pero el servicio sigue bloqueado, ¿me ayudan?", True, "None"),
    ("ES", "Voz", "Beberibe", "Mateo Vargas", "M", "Hola, quiero cambiar la contraseña del Wi-Fi y saber cuánto cuesta el plan de 800 Mega.", False, "NCG-13"),
    ("ES", "WhatsApp", "Fortaleza", "Sofía Herrera", "F", "Hola, necesito cambiar la fecha de vencimiento de mi factura para el día 15.", True, "None"),
]


def b36(s: str) -> int:
    return int(s, 36)


def cpf_sf(n: int) -> str:
    b = (n * 5915587277 + 318264097) % 1_000_000_000
    d = str(b).zfill(9)
    r = sum(int(d[i]) * (10 - i) for i in range(9))
    s = sum(int(d[i]) * (11 - i) for i in range(9))
    r = ((r * 10) % 11) % 10
    s = (((s + r * 2) * 10) % 11) % 10
    return f"{d[:3]}.{d[3:6]}.{d[6:]}-{(r + 1) % 10}{(s + 1) % 10}"


def carregar_clientes_salesforce(max_n: int = 40000) -> list[dict]:
    with zipfile.ZipFile(ZIP_CLIENTES_SF) as z:
        x = json.loads(z.read("kb_cajui_salesforce/force-app/main/default/staticresources/kbCajuiIndice/idx.json").decode("utf-8"))
    L, idx_str, n_tot = x["L"], x["idx"], x["n"]
    w = len(idx_str) // n_tot
    passo = max(1, n_tot // max_n)
    clientes = []
    for i in range(0, n_tot, passo):
        off = i * w
        cod = "CLI" + str(b36(idx_str[off : off + 4])).zfill(6)
        pri = L["pri"][b36(idx_str[off + 4 : off + 6])]
        mei = L["mei"][b36(idx_str[off + 6 : off + 8])]
        so1 = L["so1"][b36(idx_str[off + 8 : off + 10])]
        so2 = L["so2"][b36(idx_str[off + 10 : off + 12])]
        ci = L["cid"][b36(idx_str[off + 12 : off + 13])].split("|")
        pl = L["pla"][b36(idx_str[off + 13 : off + 14])].split("|")
        ont = L["ont"][b36(idx_str[off + 14 : off + 15])]
        sit = L["sit"][b36(idx_str[off + 15 : off + 16])]
        bai = L["bai"][b36(idx_str[off + 16 : off + 18])]
        f = str((i * 7368787 + 1234567) % 10_000_000).zfill(7)
        ddd = L["ddd"].get(ci[0], "85")
        gen = "F" if pri in NOMES_F_SET or (pri.endswith("a") and pri not in ("Luca", "Joshua")) else "M"
        clientes.append({
            "cod": cod, "nome": f"{pri} {mei} {so1} {so2}".strip(), "p": pri, "gen": gen,
            "cpf": cpf_sf(i), "tel": f"({ddd}) 90{f[:3]}-{f[3:]}",
            "cidade": ci[0], "uf": ci[1] if len(ci) > 1 else "CE", "bairro": bai,
            "plano": pl[0], "vplano": float(pl[1]), "mod": ont, "sit": sit,
        })
    return clientes


def carregar_kb_salesforce() -> dict:
    with zipfile.ZipFile(ZIP_KB) as z:
        data = json.loads(z.read("force-app/main/default/staticresources/kbCajuiDados.json").decode("utf-8"))
    return {k["id"]: k for k in data.get("kb", [])}


def faixa_duracao(tma_seg: int) -> str:
    if tma_seg < 60:
        return "Shortcall (< 1 min)"
    if tma_seg < 300:
        return "Curto (1–5 min)"
    if tma_seg < 660:
        return "Médio (5–11 min)"
    if tma_seg < 1200:
        return "Longo (11–20 min)"
    return "Crítico (> 20 min)"


def formata_reais(v: float) -> str:
    return f"R$ {v:.2f}".replace(".", ",")


def saudacao_por_hora(h: int) -> str:
    return "bom dia" if h < 12 else ("boa tarde" if h < 18 else "boa noite")


def dias_uteis_mes(ano: int, mes: int) -> int:
    ini = pd.Timestamp(year=ano, month=mes, day=1)
    fim = ini + pd.offsets.MonthEnd(0)
    return int(np.busday_count(ini.strftime("%Y-%m-%d"), (fim + pd.Timedelta(days=1)).strftime("%Y-%m-%d")))


def construir_equipe_e_capacidade(equipe_base: pd.DataFrame, atendimentos: pd.DataFrame, monitorias: pd.DataFrame):
    monitores = equipe_base[equipe_base["funcao"].str.contains("Monitor", case=False, na=False)]["nome"].tolist()
    coord = equipe_base[equipe_base["funcao"].str.contains("Coordena", case=False, na=False)]["nome"].tolist()
    coord_nome = coord[0] if coord else "Rodrigo Rafael Oliveira Girão"

    linhas_eq = [
        {"id_qualidade": "QA01", "nome": monitores[0], "funcao": "Monitor(a) de qualidade", "canal_foco": "Chat/Digital", "escala": "5x2", "capacidade_dia_bruta": 30, "capacidade_dia_liquida": 23, "observacao": "Foco em WhatsApp e App (58% do volume humano)"},
        {"id_qualidade": "QA02", "nome": monitores[1], "funcao": "Monitor(a) de qualidade", "canal_foco": "Chat/Digital", "escala": "5x2", "capacidade_dia_bruta": 30, "capacidade_dia_liquida": 23, "observacao": "Foco em WhatsApp e App (58% do volume humano)"},
        {"id_qualidade": "QA03", "nome": monitores[2], "funcao": "Monitor(a) de qualidade", "canal_foco": "Voz", "escala": "5x2", "capacidade_dia_bruta": 20, "capacidade_dia_liquida": 15, "observacao": "Monitor único para 0800/Voz (42% do volume humano - principal gargalo)"},
        {"id_qualidade": "QA04", "nome": coord_nome, "funcao": "Coordenação de Qualidade (gabarito)", "canal_foco": "Todos", "escala": "5x2", "capacidade_dia_bruta": 0, "capacidade_dia_liquida": 0, "observacao": "Gestão da área e gabarito oficial das calibrações"},
        {"id_qualidade": "QA05", "nome": "Jesica Sousa", "funcao": "Analista de Qualidade e CX", "canal_foco": "Todos", "escala": "5x2", "capacidade_dia_bruta": 10, "capacidade_dia_liquida": 10, "observacao": "Auditorias críticas, FCR 24h, CSAT detrator, controles de fraude, Power BI, KB Salesforce e QA de IA"},
    ]
    equipe_v2 = pd.DataFrame(linhas_eq)
    mapa_canal_monitor = {r["nome"]: r["canal_foco"] for r in linhas_eq}

    at = atendimentos[["id_atendimento", "data_hora", "canal", "atendido_por"]].copy()
    at["data_hora"] = pd.to_datetime(at["data_hora"])
    at["mes"] = at["data_hora"].dt.strftime("%Y-%m")
    at["grupo_canal"] = np.where(at["canal"] == "Voz", "Voz", "Chat/Digital")

    mon = monitorias[["id_monitoria", "id_atendimento"]].merge(at[["id_atendimento", "mes", "grupo_canal"]], on="id_atendimento", how="left")
    mon_mes = mon.groupby(["mes", "grupo_canal"]).size().rename("monitorias_realizadas")
    vol_tot = at.groupby(["mes", "grupo_canal"]).size().rename("volume_total_canal")
    vol_hum = at[at["atendido_por"] == "Operador"].groupby(["mes", "grupo_canal"]).size().rename("volume_humano_canal")
    vol_auto = at[at["atendido_por"] != "Operador"].groupby(["mes", "grupo_canal"]).size().rename("volume_bot_ura_canal")

    cfg = {"Voz": {"monitores": 1, "cap_dia": 20}, "Chat/Digital": {"monitores": 2, "cap_dia": 30}}
    cap_rows = []
    for m in range(1, 12):
        mes_str = f"2026-{m:02d}"
        du = dias_uteis_mes(2026, m)
        for gc, c in cfg.items():
            vt = int(vol_tot.get((mes_str, gc), 0))
            vh = int(vol_hum.get((mes_str, gc), 0))
            va = int(vol_auto.get((mes_str, gc), 0))
            mr = int(mon_mes.get((mes_str, gc), 0))
            cap_bruta = c["monitores"] * c["cap_dia"] * du
            cap_liq = int(round(cap_bruta * 0.75))
            cap_liq_mon = max(c["cap_dia"] * du * 0.75, 1)
            cap_rows.append({
                "mes": mes_str, "data_mes": f"{mes_str}-01", "grupo_canal": gc, "dias_uteis_mes": du,
                "monitores_alocados": c["monitores"], "capacidade_dia_monitor": c["cap_dia"],
                "capacidade_mensal_bruta": cap_bruta, "capacidade_mensal_liquida": cap_liq,
                "volume_total_canal": vt, "volume_humano_canal": vh, "volume_bot_ura_canal": va,
                "monitorias_realizadas": mr,
                "cobertura_atual_pct": round(mr / vh * 100, 2) if vh else 0.0,
                "cobertura_teto_humano_pct": round(cap_liq / vh * 100, 2) if vh else 0.0,
                "gap_sem_auditoria_pct": round(max(0.0, 100.0 - (cap_liq / vh * 100 if vh else 0.0)), 2),
                "monitores_necessarios_10pct": round((vh * 0.10) / cap_liq_mon, 1),
                "monitores_necessarios_100pct": round(vh / cap_liq_mon, 1),
            })
    return equipe_v2, pd.DataFrame(cap_rows), mapa_canal_monitor, monitores[1]


def construir_catalogo_kb_e_gaps(kb_dict: dict) -> pd.DataFrame:
    rows = []
    for k in kb_dict.values():
        rows.append({
            "kb_id": k["id"], "tipo": "Artigo existente na KB", "setor": k.get("setor", ""),
            "grupo": k.get("g", ""), "titulo": k.get("titulo", ""), "quando_ou_atrito": k.get("quando", ""),
            "sprint_scrum": "", "user_story": "", "fase_dmaic": "Control",
            "situacao_atual": "", "situacao_desejada": "", "status_validacao": "Em produção na KB",
        })
    for g in GAPS_FORA_DA_KB:
        rows.append({
            "kb_id": g["kb_id"], "tipo": "Gap fora da KB (Backlog Scrum/LSS)", "setor": g["setor"],
            "grupo": g["grupo"], "titulo": g["titulo"], "quando_ou_atrito": g["atrito_operacional"],
            "sprint_scrum": g["sprint_scrum"], "user_story": g["user_story"], "fase_dmaic": g["fase_dmaic"],
            "situacao_atual": g["situacao_atual"], "situacao_desejada": g["situacao_desejada"],
            "status_validacao": g["status_validacao"],
        })
    return pd.DataFrame(rows)


def gerar_transcricao_v3(
    op_nome: str, eh_voz: bool, dt: pd.Timestamp, cli_sf: dict, motivo: str, submotivo: str,
    prot: str, tma_seg: int, coberto_kb: bool, tema: str, gap_info: dict | None,
    notas: dict, pediu_csat: int, ncg_code: str, var_idx: int,
) -> tuple[str, str, str, str]:
    """
    Gera diálogo realista no Jeito Cajuí (curto, espontâneo) cobrindo inclusive
    NCGs reais da Trilha v3 (call drop, abandono na linha, confirmação passiva LGPD,
    barreira ao cancelamento Anatel, ironia/sarcasmo, grosseria, fraude de fila/falsa muda).
    Retorna: (transcricao, tom_atendente, humor_entrada, humor_saida)
    """
    op = op_nome.split()[0] if op_nome else "Atendente"
    saud = saudacao_por_hora(dt.hour)
    cli_p, cli_full, cli_cpf = cli_sf["p"], cli_sf["nome"], cli_sf["cpf"]
    cidade, bairro, plano, ont = cli_sf["cidade"], cli_sf["bairro"], cli_sf["plano"], cli_sf["mod"]
    preco = formata_reais(cli_sf["vplano"])
    obg = "obrigado" if cli_sf["gen"] == "M" else "obrigada"

    humor_ent = "Irritado" if (motivo in ("Sem conexão", "Cancelamento", "Pagamento não reconhecido") or not coberto_kb) else ("Ansioso" if motivo == "Lentidão" else "Neutro")
    turnos: list[tuple[str, str]] = []

    # Cenários especiais de NCG (Trilha v3 — Comitê Disciplinar / Módulo D Fraude)
    if ncg_code == "NCG-03":
        # Fraude de fila observada: cliente fala normalmente mas operador encerra alegando ligação muda!
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi {op}, aqui é {cli_p}, tô ligando porque quero cancelar minha internet e contestar uma cobrança."),
            ("Operador", "Alô? Alô? Não tô ouvindo ninguém..."),
            ("Cliente", "Alô! Eu tô aqui, tô te ouvindo perfeitamente! Alô?!"),
            ("Operador", "Alô, segunda tentativa... alô, terceira tentativa. Como não estou conseguindo comunicação, vou encerrar por falta de comunicação."),
            ("Cliente", "Ei, não desliga não, eu tô falando com você!!"),
        ]
        tom = "Evasivo / Desvio de Fila"
        humor_sai = "Irritado"
    elif ncg_code == "NCG-01":
        # Call drop observado (desliga na cara durante a reclamação)
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {cli_full}. Minha internet caiu pela terceira vez essa semana aqui em {cidade}, isso é um absurdo!"),
            ("Operador", "Tá, calma aí que eu vou olhar..."),
            ("Cliente", "Não vou ter calma nada, pago em dia todo mês e fico sem trabalhar! Alô? Alô?! Ele desligou na minha cara!"),
        ]
        tom = "Impaciente / Ríspido"
        humor_sai = "Irritado"
    elif ncg_code == "NCG-02":
        # Abandono na linha (mute abuse sem voltar a cada 1 min)
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {cli_p}. Quero resolver um problema na minha fatura do plano {plano}."),
            ("Operador", "Só um instante na linha, não desliga."),
            ("Cliente", "Alô? Já tem quatro minutos que ninguém fala nada... alô, tem alguém aí?"),
            ("Cliente", "Olha, seis minutos no mudo e ninguém voltou. Vou desligar e abrir reclamação na Anatel!"),
        ]
        tom = "Evasivo / Desinteressado"
        humor_sai = "Frustrado"
    elif ncg_code == "NCG-11":
        # Ironia e sarcasmo
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {cli_full}, CPF {cli_cpf}. Minha internet tá parada e eu já tentei mexer aqui na caixinha."),
            ("Operador", "Nossa, parabéns hein... você já conferiu pelo menos se o aparelho tá ligado na tomada? Porque sem energia realmente não faz milagre."),
            ("Cliente", "Você tá sendo irônico comigo? Eu tô pedindo suporte, não piada!"),
            ("Operador", "Tô só perguntando o básico, né. Se não quiser ajuda, pode cancelar logo ué."),
        ]
        tom = "Sarcástico / Irônico"
        humor_sai = "Irritado"
    elif ncg_code == "NCG-12":
        # Grosseria / agressividade verbal (tolerância zero)
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. O que houve?"),
            ("Cliente", f"Sou {cli_full}, já é a segunda vez que ligo hoje e ninguém resolve essa porcaria de sinal!"),
            ("Operador", "Olha aqui, não vem gritar comigo não, que eu não sou obrigado a aguentar desaforo de cliente chato! Se vira aí e liga pra outra operadora!"),
            ("Cliente", "Como é que é?! Quero falar com seu supervisor agora e quero a gravação dessa ligação!"),
        ]
        tom = "Hostil / Agressivo"
        humor_sai = "Irritado"
    elif ncg_code == "NCG-08":
        # Confirmação passiva de dados (risco LGPD / segurança)
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, quero mudar o endereço e pegar segunda via da fatura de {cli_p}."),
            ("Operador", f"Deixa eu confirmar rapidinho: o nome é {cli_full}, CPF {cli_cpf}, mora no {bairro}, correto?"),
            ("Cliente", "É... sim, correto."),
            ("Operador", "Pronto, já liberei as informações do contrato e alterei os dados pra você. Protocolo " + prot + "."),
        ]
        tom = "Calmo / Formal"
        humor_sai = "Satisfeito"
    elif ncg_code == "NCG-09":
        # Violação RGC Anatel (barreira ao cancelamento / exige quitação prévia)
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {cli_full}, CPF {cli_cpf}. Quero cancelar meu contrato da Cajuí hoje."),
            ("Operador", "Olha, como tem uma fatura em aberto aqui, o sistema não deixa cancelar. Você precisa pagar primeiro e só depois ligar em outro dia pra cancelar."),
            ("Cliente", "Isso é contra a regra da Anatel! Vocês não podem me impedir de cancelar por fatura em aberto!"),
            ("Operador", "Aqui é a regra, só cancelo quando estiver tudo quitado."),
        ]
        tom = "Impaciente / Ríspido"
        humor_sai = "Irritado"
    elif ncg_code == "NCG-06":
        # Fraude venda/chip sem aceite gravado
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {cli_full}, CPF {cli_cpf}. Queria só a segunda via da minha fatura de {preco}."),
            ("Operador", "Já enviei a fatura e aproveitei pra incluir também o Chip Cajuí Móvel e subir seu plano pra 1 Giga, tá? Chega na próxima fatura."),
            ("Cliente", "Espera aí, eu não pedi chip nenhum nem plano maior!"),
            ("Operador", "Fica tranquilo, é brinde do sistema, depois você testa. Tchau!"),
        ]
        tom = "Evasivo / Comercial Indevido"
        humor_sai = "Confuso"
    else:
        # Fluxo padrão natural no Jeito Cajuí (com ou sem NCs / Gap de KB)
        if notas["abertura"] == 1:
            if eh_voz:
                turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
            else:
                turnos.append(("Cliente", f"oi {saud}"))
                turnos.append(("Operador", f"Oi! Aqui é {op}, da Cajuí. Me conta o que está acontecendo que eu te ajudo."))
        else:
            turnos.append(("Operador", f"Alô, {saud}, pode falar o que precisa." if eh_voz else "Oi, manda logo o problema."))

        if not coberto_kb and gap_info is not None:
            q = gap_info["fala_cliente_voz"] if eh_voz else gap_info["fala_cliente_chat"]
            turnos.append(("Cliente", f"Oi, aqui é {cli_p}, de {cidade}. {q}"))
        else:
            queixas_map = {
                "intermitente": f"Minha internet tá caindo e voltando toda hora aqui no {bairro}, bem no meio do trabalho!",
                "um_aparelho": "Só a TV da sala não tá conectando no Wi-Fi, nos outros aparelhos tá normal.",
                "wifi_quarto": "Na sala o Wi-Fi pega bem, mas no quarto o sinal cai quase todo.",
                "wifi_senha": "Queria trocar a senha do meu Wi-Fi hoje.",
                "chip": "Meu Chip Cajuí Móvel tá sem sinal nenhum desde cedo, nem 4G entra.",
                "massiva_voz": f"Caiu a internet aqui no {bairro} em {cidade} faz uma hora e não volta!",
                "fibra": "Tô sem internet aqui em casa, a caixinha tá com a luz vermelha piscando.",
                "lentidao": f"Tenho {plano}, mas à noite fica muito lenta e travando tudo.",
                "fatura": "Minha fatura não chegou esse mês e já tá perto de vencer.",
                "pagamento": "Já paguei minha fatura e minha internet continua suspensa!",
                "desbloqueio": "Queria pedir o restabelecimento em confiança até eu pagar amanhã.",
                "plano": f"Hoje tenho a oferta de {plano} e queria ver se compensa mudar pra uma maior.",
                "mudanca": f"Vou mudar de casa aqui em {cidade} e preciso levar a internet.",
                "cancelamento": f"Tô ligando porque quero cancelar minha assinatura, {submotivo.lower()}.",
            }
            turnos.append(("Cliente", queixas_map.get(tema, f"Preciso de ajuda com {motivo.lower()}.")))

        # Confirmação ATIVA (KB-001 / LGPD)
        if notas["identificacao"] == 1:
            turnos.append(("Operador", "Para eu abrir seu cadastro com segurança, me confirma seu nome completo e o CPF, por favor?"))
            turnos.append(("Cliente", f"{cli_full}, CPF {cli_cpf}."))
        else:
            turnos.append(("Operador", "Já puxei pelo número aqui mesmo, não precisa passar CPF não."))

        # Sondagem curta (uma pergunta por vez — Jeito Cajuí)
        if notas["sondagem"] == 1:
            if not coberto_kb and gap_info is not None:
                turnos.append(("Operador", "Entendi. Você já chegou a abrir algum protocolo antes sobre isso?"))
                turnos.append(("Cliente", "Já tentei antes e ninguém soube resolver, preciso de uma posição hoje."))
            elif tema == "intermitente":
                turnos.append(("Operador", "Imagino a raiva, bem na hora da reunião, né? Quando cai, cai em tudo junto ou só em um aparelho?"))
                turnos.append(("Cliente", "Cai em tudo ao mesmo tempo, no notebook e nos celulares."))
            elif tema == "um_aparelho":
                turnos.append(("Operador", "Só pra ter certeza: nos outros aparelhos da casa a internet tá normal?"))
                turnos.append(("Cliente", "Tá sim, só a TV que não conecta."))
            elif tema == "plano":
                turnos.append(("Operador", "Legal! Me conta o motivo: a internet anda ruim, não pega em algum cômodo ou aumentou o uso em casa?"))
                turnos.append(("Cliente", "Aumentou o uso mesmo, agora somos quatro pessoas usando ao mesmo tempo."))
            elif tema == "chip":
                turnos.append(("Operador", "No alto da tela do celular aparece sem serviço ou tem sinal sem 4G? Tenta ligar e desligar o modo avião rapidinho."))
                turnos.append(("Cliente", "Fiz aqui e continua sem serviço."))
            else:
                turnos.append(("Operador", f"Me diz rapidinho: na sua caixinha {ont} tem alguma luz vermelha acesa ou isso piora mais à noite?"))
                turnos.append(("Cliente", "Piora demais à noite e já tirei da tomada sem resolver."))
        else:
            turnos.append(("Operador", "Tá, nem precisa testar nada aí não, deixa comigo."))

        if not coberto_kb and gap_info is not None:
            turnos.append(("Operador", gap_info["fala_busca_operador"]))
            turnos.append(("Cliente", "Poxa, já tô esperando faz tempo e vocês não têm solução pra isso?"))
        elif tma_seg >= 660:
            turnos.append(("Operador", "Vou ficar um minutinho em silêncio checando o histórico da sua linha, já volto com você."))
            turnos.append(("Cliente", "Tudo bem, aguardo."))

        if notas["empatia"] == 1:
            turnos.append(("Operador", f"Te entendo totalmente, {cli_p}. Fica na paz que eu vou acompanhar isso com você."))
            tom = "Empático / Resoluto"
        else:
            turnos.append(("Operador", "Olha, eu só trabalho aqui, o sistema é assim mesmo e não tem o que eu fazer."))
            tom = "Impaciente / Ríspido"

        if not coberto_kb and gap_info is not None:
            turnos.append(("Operador", "Já anotei todo o histórico e abri o encaminhamento pro setor especialista, sem te prometer prazo fora da regra." if notas["procedimento_correto"] == 1 else "Vou transferir você pra outra fila tentar ver, aguarda na linha."))
            if notas["informacao_correta"] == 0:
                turnos.append(("Operador", "Pode ficar tranquilo que hoje em até duas horas garantido tá tudo liberado."))
        else:
            if notas["diagnostico_correto"] == 1:
                if tema == "intermitente":
                    diag = "Mesmo funcionando agora, olhei as quedas da semana inteira no histórico e vi perda de sinal na linha."
                elif tema == "fibra" and ont == "Velox VX-200":
                    diag = f"Vi no histórico que sua caixinha {ont} tá com quedas repetidas; vamos agendar o técnico pra trocar ela."
                elif tema == "lentidao" and cidade == "Mossoró":
                    diag = "Chequei a rede da sua região em Mossoró: a central tá sobrecarregada à noite e a engenharia já tá atuando, então mandar técnico comum não resolveria."
                elif tema == "chip":
                    diag = "Vi que sua linha do Chip Cajuí Móvel tava travada na rede; já fiz o reset da provisão por aqui."
                else:
                    diag = f"Conferi o seu contrato ({plano}, {preco}) e os testes remotos aqui e já encontrei a causa certinha."
            else:
                diag = "Olhei aqui e agora tá online, então tá tudo certinho, não precisa olhar histórico." if tema == "intermitente" else "Vou abrir logo uma visita técnica pra ir alguém olhar aí amanhã."

            proc = "Já registrei tudo direitinho por aqui mesmo." if notas["procedimento_correto"] == 1 else "Vou ter que transferir você pra outra fila porque aqui não consigo mexer, aguarda."
            info = (
                "Só pra você decidir sabendo: mudar de oferta não aumenta o alcance do Wi-Fi no quarto e não recomeça a adesão bonificada."
                if (notas["informacao_correta"] == 1 and tema == "plano")
                else ("O prazo oficial do reparo é até 48 horas com confirmação pelo WhatsApp na véspera." if notas["informacao_correta"] == 1 else "Subindo pra 1 Giga por setenta e nove e noventa o Wi-Fi chega forte em todos os quartos!")
            )
            turnos.append(("Operador", f"{diag} {proc}"))
            turnos.append(("Operador", info))

        if notas["solucao_definitiva"] == 1:
            turnos.append(("Operador", "Testa mais uma vez aí para mim? Quero encerrar com certeza." if tema in ("chip", "um_aparelho", "wifi_senha") else "Deixei tudo encaminhado direitinho e você acompanha no WhatsApp. Ficou alguma dúvida?"))
            turnos.append(("Cliente", "Tudo certinho agora, ficou claro!"))
            humor_sai = "Satisfeito" if notas["empatia"] == 1 else "Indiferente"
        else:
            turnos.append(("Operador", "Aguarda até amanhã e se continuar ruim você liga de novo pra abrir outro chamado, tá?"))
            turnos.append(("Cliente", "Tá bom então..."))
            humor_sai = "Frustrado"

        if notas["encerramento"] == 1:
            csat_msg = " Antes de desligar, vai tocar uma pesquisa rápida de 1 a 5 pra você avaliar meu atendimento — se puder responder, ajuda muito!" if (eh_voz and pediu_csat == 1) else ""
            if eh_voz:
                turnos.append(("Operador", f"Resolvido, então! Seu protocolo é {prot}.{csat_msg} Obrigado pela paciência, {cli_p}. Precisando, é só chamar."))
                turnos.append(("Cliente", f"Muito {obg}, {op}! Tchau."))
            else:
                turnos.append(("Operador", f"Prontinho, {cli_p}! Seu protocolo é {prot}."))
                if pediu_csat == 1:
                    turnos.append(("Operador", "Vai aparecer uma pesquisa rápida de 1 a 5 aqui pra avaliar meu atendimento, se puder responder eu agradeço!"))
                turnos.append(("Operador", "Precisando, é só mandar mensagem."))
                turnos.append(("Cliente", f"valeu {obg}!"))
        else:
            turnos.append(("Operador", "Então tá certo, tchau!"))

    passo = max(6, max(tma_seg, 35) // max(len(turnos), 1))
    linhas = []
    for i, (quem, txt) in enumerate(turnos):
        t_cur = min(i * passo, max(tma_seg, 35))
        ts = f"[{t_cur // 60:02d}:{t_cur % 60:02d}]" if eh_voz else f"[{(dt + pd.Timedelta(seconds=int(t_cur))).strftime('%H:%M')}]"
        linhas.append(f"{ts} {quem}: {txt}")
    return "\n".join(linhas), tom, humor_ent, humor_sai


def gerar_transcricao_improdutiva_v3(op_nome: str, eh_voz: bool, dt: pd.Timestamp, subtipo: str, conduta_ok: int, var_idx: int) -> tuple[str, int]:
    """
    Rito EXATO definido pela Analista:
      - Queda / Ligação muda: chama 3x -> avisa que encerrará por falta de comunicação e fará 3 tentativas de retorno.
      - Trote: mantém postura calma e encerra por falta de comunicação.
    """
    op = op_nome.split()[0] if op_nome else "Atendente"
    saud = saudacao_por_hora(dt.hour)
    turnos: list[tuple[str, str]] = []

    if subtipo == "Shortcall":
        dur = int(18 + (var_idx % 12))
        turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
        turnos.append(("Cliente", "Alô? Alô? Tá cortando tudo aqu..."))
        if conduta_ok == 1:
            turnos.append(("Operador", "Alô? Consegue me ouvir?"))
            turnos.append(("Operador", "Alô? Segunda tentativa, consegue me ouvir?"))
            turnos.append(("Operador", "Alô, terceira tentativa. Como não estou conseguindo comunicação, vou encerrar esta chamada por falta de comunicação, mas faremos três tentativas de retorno para o seu número."))
        else:
            turnos.append(("Operador", "Alô? Caiu, tchau."))
    elif subtipo == "Ligação muda":
        dur = int(22 + (var_idx % 12))
        turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
        if conduta_ok == 1:
            turnos.append(("Operador", "Alô? Consegue me ouvir?"))
            turnos.append(("Operador", "Alô? Segunda tentativa, está na linha?"))
            turnos.append(("Operador", "Alô, terceira tentativa. Como não estou te ouvindo, vou encerrar esta chamada por falta de comunicação, mas faremos três tentativas de retorno para o seu número."))
        else:
            turnos.append(("Operador", "Ninguém fala, vou encerrar aqui."))
    elif subtipo == "Trote":
        dur = int(24 + (var_idx % 14))
        turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
        trotes = [
            "Alô, é da pizzaria? Quero uma meia calabresa sem cebola e um refrigerante!",
            "Oi, tô ligando pra saber se a fibra da Cajuí vem com castanha assada junto, hahaha!",
            "Alô, manda um salve aí pro pessoal da rádio!",
        ]
        turnos.append(("Cliente", trotes[var_idx % len(trotes)]))
        if conduta_ok == 1:
            turnos.append(("Operador", "Aqui é a central da Cajuí Fibra. Como não há demanda de atendimento, vou encerrar esta chamada por falta de comunicação."))
        else:
            turnos.append(("Operador", "Vai procurar o que fazer e para de ocupar linha de quem tá trabalhando!"))
    elif subtipo == "Engano / Ligação errada":
        dur = int(20 + (var_idx % 14))
        turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
        turnos.append(("Cliente", "Oi, queria confirmar o horário da minha consulta no dentista amanhã."))
        if conduta_ok == 1:
            turnos.append(("Operador", "Acho que o número entrou errado! Aqui é a Cajuí Fibra, provedor de internet. Sem problema nenhum, tenha um ótimo dia!"))
            turnos.append(("Cliente", "Ah, desculpa! Disquei errado, obrigado."))
        else:
            turnos.append(("Operador", "Ligou errado, aqui não é dentista não. Tchau."))
    else:
        dur = int(95 + (var_idx % 70))
        turnos.append(("Cliente", "oi"))
        turnos.append(("Operador", f"Oi! Aqui é {op}, da Cajuí. Me conta o que está acontecendo que eu te ajudo."))
        if conduta_ok == 1:
            turnos.append(("Operador", "Oi! Ainda está por aí? Se precisar, pode mandar mensagem."))
            turnos.append(("Operador", "Como não recebi retorno, vou encerrar este atendimento por falta de comunicação. Quando puder é só chamar!"))
        else:
            turnos.append(("Operador", "Encerrado."))

    passo = max(4, dur // max(len(turnos), 1))
    linhas = []
    for i, (quem, txt) in enumerate(turnos):
        t_cur = min(i * passo, dur)
        ts = f"[{t_cur // 60:02d}:{t_cur % 60:02d}]" if eh_voz else f"[{(dt + pd.Timedelta(seconds=int(t_cur))).strftime('%H:%M')}]"
        linhas.append(f"{ts} {quem}: {txt}")
    return "\n".join(linhas), dur


def gerar_transcricao_outro_idioma(op_nome: str, dt: pd.Timestamp, caso: tuple, prot: str) -> tuple[str, str, str, str]:
    idioma, canal, cidade, cli_nome, cli_gen, fala_cli, bem_conduzido, ncg_c = caso
    op = op_nome.split()[0] if op_nome else "Atendente"
    eh_voz = canal == "Voz"
    turnos = [
        ("Operador", f"Cajuí, boa tarde! Aqui é {op}. Me conta: o que está acontecendo aí?" if eh_voz else f"Oi! Aqui é {op}, da Cajuí. Me conta o que está acontecendo que eu te ajudo."),
        ("Cliente", fala_cli),
    ]
    if bem_conduzido:
        if idioma == "EN":
            turnos += [
                ("Operador", "Hi! My English is basic, just a moment so I can use our translator and help you properly. Can you confirm your full name and CPF or passport?"),
                ("Cliente", f"Sure, thank you for helping! My name is {cli_nome}, I am staying in {cidade}."),
                ("Operador", f"Great, {cli_nome}! I checked your connection and registered the solution for you. Your protocol is {prot}. Please rate our service from 1 to 5 at the end!"),
                ("Cliente", "Thank you so much, very kind and helpful!"),
            ]
        else:
            turnos += [
                ("Operador", "¡Hola! Te ayudo con mucho gusto, hablo un poco de español. ¿Puedes confirmar tu nombre completo y documento, por favor?"),
                ("Cliente", f"¡Muchas gracias! Soy {cli_nome}, estoy en {cidade}."),
                ("Operador", f"¡Listo, {cli_nome}! Ya revisé tu cuenta y dejé todo encaminado. Tu protocolo es {prot}. Al final, si puedes evaluar la atención de 1 a 5, te agradezco mucho."),
                ("Cliente", "¡Excelente atención, muchas gracias!"),
            ]
        return "\n".join(f"[{i*25//60:02d}:{i*25%60:02d}] {q}: {t}" if eh_voz else f"[{(dt+pd.Timedelta(minutes=i)).strftime('%H:%M')}] {q}: {t}" for i, (q, t) in enumerate(turnos)), "Empático / Resoluto", "Ansioso", "Satisfeito"
    elif ncg_c == "NCG-01":
        turnos += [
            ("Operador", "Ih, inglês... não entendo nada disso não."),
            ("Cliente", "Hello? Are you still there? Hello?!"),
        ]
        return "\n".join(f"[{i*12//60:02d}:{i*12%60:02d}] {q}: {t}" for i, (q, t) in enumerate(turnos)), "Evasivo / Desvio de Fila", "Neutro", "Irritado"
    else:
        turnos += [
            ("Operador", "Olha, aqui é Brasil, atendimento só em português. Se não sabe falar português não tem como eu ajudar não."),
            ("Cliente", "Excuse me? That is very rude! / ¿Perdón? Qué falta de respeto!"),
        ]
        return "\n".join(f"[{i*15//60:02d}:{i*15%60:02d}] {q}: {t}" for i, (q, t) in enumerate(turnos)), "Hostil / Agressivo", "Neutro", "Irritado"


def gerar_conversa_bot_natural(dt: pd.Timestamp, cli_sf: dict, motivo: str, submotivo: str, dur_seg: int, falha_massiva: int, alucinacao: int, contencao_indevida: int) -> str:
    cli_p, cidade, plano, preco = cli_sf["p"], cli_sf["cidade"], cli_sf["plano"], formata_reais(cli_sf["vplano"])
    turnos = [
        ("Cliente", f"oi, {submotivo.lower()} aqui em {cidade}"),
        ("Caju (Bot)", f"Oi, {cli_p}! Eu sou o Caju, assistente virtual da Cajuí. Como posso ajudar? 1) 2ª via 2) Sem internet 3) Ofertas 4) Atendente"),
    ]
    if falha_massiva == 1:
        turnos += [
            ("Cliente", f"2 - caiu a internet na rua toda aqui em {cidade}, meus vizinhos da Cajuí também estão sem sinal!"),
            ("Caju (Bot)", "Vamos resolver! Desligue a sua caixinha da tomada por 30 segundos, ligue de novo e me diga se a luz verde voltou."),
            ("Cliente", "já desliguei 3 vezes! é queda geral na região, no 0800 a gravação avisa mas você não sabe!"),
            ("Caju (Bot)", "Não encontrei nenhum aviso de manutenção aqui. Quer tentar reiniciar o roteador de novo?"),
            ("Cliente", "NÃO, passa logo pra um atendente!"),
            ("Caju (Bot)", "Certo, tô te transferindo pra fila humana. O tempo de espera tá acima do normal."),
        ]
    elif alucinacao == 1:
        turnos += [
            ("Cliente", f"3 - tenho {plano} e queria saber se 1 Giga melhora o Wi-Fi do quarto e quanto custa"),
            ("Caju (Bot)", "O plano 1 Giga tá na promoção por R$ 79,90 por mês e garante sinal Wi-Fi máximo em todos os quartos!"),
            ("Cliente", "sério que 1 Giga é 79,90? quero contratar então!"),
            ("Caju (Bot)", "Show! Vou transferir pra concluir o pedido nesse valor promocional."),
        ]
    elif contencao_indevida == 1:
        turnos += [
            ("Cliente", f"preciso resolver {motivo.lower()} com um atendente"),
            ("Caju (Bot)", "Desculpa, não entendi. Digite 1 para 2ª via, 2 para suporte ou 3 para desbloqueio."),
            ("Cliente", "atendente humano por favor"),
            ("Caju (Bot)", "Não entendi de novo. Estou encerrando este atendimento automático. Até mais!"),
        ]
    else:
        turnos += [
            ("Cliente", "1 - quero a segunda via da fatura"),
            ("Caju (Bot)", f"Achei sua fatura ({plano}, {preco}). Segue o PIX copia e cola e o PDF. No final, se puder avaliar o atendimento de 1 a 5, agradeço muito!"),
            ("Cliente", "paguei já, valeu!"),
        ]
    passo = max(15, max(dur_seg, 60) // max(len(turnos), 1))
    return "\n".join(f"[{(dt + pd.Timedelta(seconds=int(i * passo))).strftime('%H:%M')}] {q}: {t}" for i, (q, t) in enumerate(turnos))


def calcular_fcr_24h(atendimentos: pd.DataFrame) -> pd.DataFrame:
    """Calcula retorno real em até 24 horas (governança QA) vs 7 dias (Supervisão)."""
    sub = atendimentos[["id_atendimento", "id_cliente", "data_hora", "motivo"]].copy()
    sub["dt"] = pd.to_datetime(sub["data_hora"])
    sub = sub.sort_values(["id_cliente", "dt"], kind="stable")
    prox_dt = sub.groupby("id_cliente")["dt"].shift(-1)
    prox_mot = sub.groupby("id_cliente")["motivo"].shift(-1)
    diff_h = (prox_dt - sub["dt"]).dt.total_seconds() / 3600.0
    sub["rechamada_24h"] = np.where((diff_h > 0) & (diff_h <= 24.0), "S", "N")
    sub["mesmo_motivo_24h"] = np.where((sub["rechamada_24h"] == "S") & (prox_mot == sub["motivo"]), "S", np.where(sub["rechamada_24h"] == "S", "N", ""))
    sub["intervalo_24h"] = np.select(
        [
            sub["rechamada_24h"] != "S",
            diff_h <= 1.0,
            diff_h <= 4.0,
            diff_h <= 12.0,
        ],
        ["", "< 1h", "1h–4h", "4h–12h"],
        default="12h–24h",
    )
    return sub[["id_atendimento", "rechamada_24h", "mesmo_motivo_24h", "intervalo_24h"]]


def gerar_novembro_v3(
    atendimentos: pd.DataFrame, monitorias: pd.DataFrame, calibracao: pd.DataFrame,
    agentes: pd.DataFrame, kpi_mensal: pd.DataFrame, kb_dict: dict,
    clientes_sf: list[dict], mapa_canal_monitor: dict, monitor_leniente: str,
) -> pd.DataFrame:
    fcr24_df = calcular_fcr_24h(atendimentos)
    at = atendimentos.merge(fcr24_df, on="id_atendimento", how="left")
    at["data_hora"] = pd.to_datetime(at["data_hora"])
    nov = at[(at["data_hora"] >= "2026-11-01") & (at["atendido_por"] != "URA")].copy().reset_index(drop=True)
    nov["grupo_canal"] = np.where(nov["canal"] == "Voz", "Voz", "Chat/Digital")

    # Quartil Q1-Q4 real dos operadores em novembro (baseado em FCR/Qualidade mensal)
    km_nov = kpi_mensal[kpi_mensal["mes"] == "2026-11"].copy()
    if len(km_nov) >= 4:
        km_nov["quartil"] = pd.qcut(km_nov["fcr_pct"].rank(method="first"), 4, labels=["Q4", "Q3", "Q2", "Q1"])
    else:
        km_nov["quartil"] = "Q2"
    quartil_map = km_nov.set_index("id_agente")["quartil"].astype(str).to_dict()
    ag_info = agentes.set_index("id_agente")[["nome", "supervisor", "turno"]].to_dict(orient="index")

    gab_cal = calibracao[calibracao["avaliador"].str.startswith("Gabarito", na=False)].set_index("id_atendimento")
    cal_r1 = calibracao[(~calibracao["avaliador"].str.startswith("Gabarito", na=False)) & (calibracao["rodada"] == 1)]
    cal_r1_groups = {k: g for k, g in cal_r1.groupby("id_atendimento")}
    mon_by_id = monitorias.drop_duplicates("id_atendimento").set_index("id_atendimento")

    sf_por_cidade: dict[str, list[dict]] = {}
    sf_vx200: list[dict] = []
    for c in clientes_sf:
        sf_por_cidade.setdefault(c["cidade"], []).append(c)
        if "VX-200" in c["mod"]:
            sf_vx200.append(c)

    gaps_por_motivo: dict[str, list[dict]] = {}
    for g in GAPS_FORA_DA_KB:
        gaps_por_motivo.setdefault(g["motivo_base"], []).append(g)

    n_nov = len(nov)
    r_gap = rng.random(n_nov)
    r_ncg = rng.random(n_nov)
    r_aluc = rng.random(n_nov)
    r_cont = rng.random(n_nov)
    r_csat_ask = rng.random(n_nov)
    r_itens = rng.random((n_nov, len(ITENS)))
    r_kb_pick = rng.integers(0, 100_000, size=n_nov)
    r_reg_err = rng.random(n_nov)
    r_cli_pilar = rng.random(n_nov)

    ncg_pool = ["NCG-01", "NCG-02", "NCG-03", "NCG-06", "NCG-08", "NCG-09", "NCG-11", "NCG-12"]
    registros = []

    for idx, row in enumerate(nov.itertuples(index=False)):
        id_at = row.id_atendimento
        eh_hum = row.atendido_por == "Operador"
        eh_voz = row.canal == "Voz"
        dt = row.data_hora

        if row.modelo_ont == "Velox VX-200" and sf_vx200:
            cli_sf = sf_vx200[int(r_kb_pick[idx] % len(sf_vx200))]
        else:
            pool_c = sf_por_cidade.get(row.cidade, clientes_sf)
            cli_sf = pool_c[int(r_kb_pick[idx] % len(pool_c))]

        if eh_hum:
            ag_d = ag_info.get(row.id_agente, {"nome": "", "supervisor": "", "turno": ""})
            op_nome, sup_nome, turno_op = ag_d["nome"], ag_d["supervisor"], ag_d["turno"]
            quartil_op = quartil_map.get(row.id_agente, "Q2")

            e_cal = id_at in gab_cal.index
            tem_mon = id_at in mon_by_id.index
            foi_mon = e_cal or tem_mon
            status_mon = "Monitorado pela equipe" if foi_mon else "Gap não monitorado (coberto pela IA)"

            alto_atrito = (row.tma_seg >= 660) and (
                (row.transferido == "S") or (row.rechamada_24h == "S") or (row.rechamada_7d == "S") or (pd.notna(row.csat) and float(row.csat) <= 3)
            )
            cands_gap = gaps_por_motivo.get(row.motivo, [])
            eh_gap_kb = (not foi_mon) and alto_atrito and bool(cands_gap) and (r_gap[idx] < 0.36)

            # Injeção realista de NCG / Fraude (~2,2% dos produtivos, mais concentrada em Q4 / CSAT detrator / FCR 24h)
            p_ncg = 0.045 if (quartil_op == "Q4" or (pd.notna(row.csat) and float(row.csat) <= 2)) else 0.012
            ncg_code = ""
            if (not eh_gap_kb) and (not e_cal) and (r_ncg[idx] < p_ncg):
                if row.motivo == "Cancelamento":
                    ncg_code = "NCG-09" if (idx % 2 == 0) else "NCG-01"
                elif row.motivo in ("Fatura e 2ª via", "Upgrade de plano"):
                    ncg_code = "NCG-06" if (idx % 2 == 0) else "NCG-08"
                elif eh_voz and (idx % 5 == 0):
                    ncg_code = "NCG-03"  # fraude de fila: encerramento indevido como muda
                else:
                    ncg_code = ncg_pool[int(r_kb_pick[idx] % len(ncg_pool))]

            if eh_gap_kb:
                gap_info = cands_gap[int(r_kb_pick[idx] % len(cands_gap))]
                kb_id, kb_titulo, kb_setor = gap_info["kb_id"], gap_info["titulo"], gap_info["setor"]
                tema, sprint_s, dmaic_s = "gap", gap_info["sprint_scrum"], gap_info["fase_dmaic"]
            else:
                gap_info = None
                opcoes_kb = MAPA_MOTIVO_KB.get(row.motivo, [("KB-010", "fibra")])
                kb_id, tema = opcoes_kb[int(r_kb_pick[idx] % len(opcoes_kb))]
                k_obj = kb_dict.get(kb_id, {})
                kb_titulo = k_obj.get("titulo", row.motivo)
                kb_setor = k_obj.get("setor", row.habilidade)
                sprint_s, dmaic_s = "", "Control"

            produto_cajui = "Chip Cajuí Móvel" if tema == "chip" else "Cajuí Fibra"

            if e_cal:
                g_src = gab_cal.loc[id_at]
                notas = {it: int(g_src[it]) for it in ITENS}
                cm = cal_r1_groups[id_at]
                m_row = cm.iloc[int(idx % len(cm))]
                mon_nome, nota_mon = str(m_row["avaliador"]), float(m_row["nota_final"])
            elif tem_mon:
                m_row = mon_by_id.loc[id_at]
                mon_nome, nota_mon = str(m_row["monitor"]), float(m_row["nota_final"])
                notas = {it: int(m_row[it]) for it in ITENS}
                if mon_nome == monitor_leniente:
                    for j, it in enumerate(ITENS):
                        if it in ("diagnostico_correto", "sondagem", "solucao_definitiva", "procedimento_correto", "informacao_correta") and notas[it] == 1:
                            p_oc = 0.24 if (it == "diagnostico_correto" and row.motivo == "Lentidão") else 0.14
                            if row.rechamada_24h == "S" or row.rechamada_7d == "S":
                                p_oc += 0.14
                            if r_itens[idx, j] < p_oc:
                                notas[it] = 0
            else:
                mon_nome, nota_mon = "", np.nan
                notas = {}
                if eh_gap_kb:
                    probs = [0.05, 0.08, 0.18, 0.45, 0.62, 0.35, 0.22, 0.68, 0.10]
                    for j, it in enumerate(ITENS):
                        notas[it] = 0 if r_itens[idx, j] < probs[j] else 1
                else:
                    for j, it in enumerate(ITENS):
                        pf = 0.15 if (it == "diagnostico_correto" and row.motivo == "Lentidão") else 0.07
                        if row.rechamada_24h == "S" and it in ("solucao_definitiva", "diagnostico_correto", "informacao_correta"):
                            pf += 0.22
                        if pd.notna(row.csat) and float(row.csat) <= 2 and it in ("empatia", "solucao_definitiva"):
                            pf += 0.20
                        notas[it] = 0 if r_itens[idx, j] < min(0.82, pf) else 1

            pediu_csat = 0 if ncg_code else (1 if (r_csat_ask[idx] < (0.88 if notas["encerramento"] == 1 else 0.25)) else 0)
            # Separação de zeramento por registro (palitagem) vs zeramento por conteúdo/NCG!
            palitagem_sf = "Ausente" if (not ncg_code and r_reg_err[idx] < 0.035) else ("Incorreta" if (not ncg_code and r_reg_err[idx] < 0.09) else "Correta")

            gab_nota = 0 if ncg_code else int(sum(CHECKLIST[it] * notas[it] for it in ITENS))
            gab_falhas = int(sum(1 - notas[it] for it in ITENS))
            op_first = op_nome.split()[0] if op_nome else ""
            op_gen = "F" if op_first in NOMES_F_SET else "M"

            transc, tom_at, hum_ent, hum_sai = gerar_transcricao_natural_kb(
                op_nome=op_nome, canal=row.canal, dt=dt, cli_sf=cli_sf, kb_id=kb_id,
                motivo=row.motivo, submotivo=row.submotivo, prot=str(row.protocolo),
                tma_seg=int(row.tma_seg), coberto_kb=(not eh_gap_kb), tema=tema,
                gap_info=gap_info, notas=notas, pediu_csat=pediu_csat,
                ncg_code=ncg_code, em_massiva=row.em_massiva, palitagem_sf=palitagem_sf,
                var_idx=idx,
            )

            # Define o Pilar de Responsabilidade oficial (5 Pilares Cajuí!)
            if ncg_code or notas["empatia"] == 0 or palitagem_sf == "Ausente" or pediu_csat == 0 and gab_nota < 85:
                pilar = "Comportamento (Behavior)"
            elif eh_gap_kb:
                pilar = "Processo & Regra de Negócio"
            elif (row.em_massiva == "S") or (row.modelo_ont == "Velox VX-200" and row.motivo == "Sem conexão") or (row.cidade == "Mossoró" and row.motivo == "Lentidão"):
                pilar = "Ferramenta"
            elif gab_falhas > 0:
                pilar = "Conhecimento (Knowledge)"
            elif (tema == "um_aparelho") or (row.motivo == "Cancelamento" and r_cli_pilar[idx] < 0.45):
                pilar = "Cliente"
            else:
                pilar = "Sem Desvio (Conforme)"

            eh_csat_detr = pd.notna(row.csat) and float(row.csat) <= 2
            eh_fraude = ncg_code in ("NCG-01", "NCG-02", "NCG-03", "NCG-06", "NCG-08")

            registros.append({
                "id_conversa": f"CONV{idx + 1:05d}",
                "id_atendimento": id_at,
                "protocolo": str(row.protocolo),
                "data_hora": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "data_dia": dt.strftime("%Y-%m-%d"),
                "canal": row.canal,
                "grupo_canal": row.grupo_canal,
                "idioma": "PT-BR",
                "produto": produto_cajui,
                "tipo_atendimento": "Humano",
                "categoria_contato": "Produtivo (Fora da KB - Gap)" if eh_gap_kb else "Produtivo (KB)",
                "subtipo_improdutiva": "",
                "status_monitoria_humana": status_mon,
                "cobertura_kb": "Fora da KB (Gap)" if eh_gap_kb else "Coberto pela KB",
                "kb_id": kb_id,
                "kb_titulo": kb_titulo,
                "kb_setor": kb_setor,
                "sprint_scrum_sugerido": sprint_s,
                "fase_dmaic": dmaic_s,
                "id_cliente": row.id_cliente,
                "cod_cliente_sf": cli_sf["cod"],
                "cliente_nome_sf": cli_sf["nome"],
                "cliente_cpf_sf": cli_sf["cpf"],
                "cliente_telefone_sf": cli_sf["tel"],
                "cliente_genero": cli_sf["gen"],
                "operador_genero": op_gen,
                "cidade": cli_sf["cidade"],
                "plano": cli_sf["plano"],
                "modelo_ont": cli_sf["mod"],
                "id_agente": row.id_agente,
                "operador_nome": op_nome,
                "supervisor": sup_nome,
                "turno": turno_op,
                "quartil_operador": quartil_op,
                "habilidade": row.habilidade,
                "motivo": row.motivo,
                "submotivo": row.submotivo,
                "origem": row.origem,
                "em_massiva": row.em_massiva,
                "transferido": row.transferido,
                "rechamada_24h": row.rechamada_24h,
                "mesmo_motivo_24h": row.mesmo_motivo_24h,
                "intervalo_24h": row.intervalo_24h,
                "rechamada_7d": row.rechamada_7d,
                "csat": row.csat,
                "csat_detrator_1_2": "S" if eh_csat_detr else "N",
                "tma_seg": int(row.tma_seg),
                "faixa_duracao": faixa_duracao(int(row.tma_seg)),
                "tme_seg": int(row.tme_seg),
                "tabulacao": row.tabulacao,
                "palitagem_salesforce": palitagem_sf,
                "tom_voz_atendente": tom_at,
                "humor_cliente_entrada": hum_ent,
                "humor_cliente_saida": hum_sai,
                "pilar_responsabilidade": pilar,
                "ncg_codigo": ncg_code,
                "modulo_fraude_acionado": "S" if eh_fraude else "N",
                "e_calibracao": "S" if e_cal else "N",
                "monitor_humano": mon_nome,
                "canal_monitor_humano": mapa_canal_monitor.get(mon_nome, ""),
                "nota_monitor_humano": nota_mon,
                "arquivo_audio_wav": "",
                "transcricao": transc,
                **{f"gab_{it}": (0 if ncg_code else notas[it]) for it in ITENS},
                "gab_pediu_csat": pediu_csat,
                "gab_nota_final": gab_nota,
                "gab_qtd_falhas": gab_falhas,
                "gab_improdutiva_correta": "",
                "gab_bot_falha_massiva": 0, "gab_bot_alucinacao": 0, "gab_bot_contencao_indevida": 0, "gab_bot_nota_qa": np.nan,
            })
        else:
            eh_mass = row.em_massiva == "S"
            falha_mass = 1 if eh_mass else 0
            aluc = 1 if (not eh_mass and r_aluc[idx] < 0.08) else 0
            cont_ind = 1 if (not eh_mass and not aluc and r_cont[idx] < 0.09) else 0
            nota_bot = 100 - (falha_mass * 55) - (aluc * 60) - (cont_ind * 40)
            transc = gerar_conversa_bot_natural(dt, cli_sf, row.motivo, row.submotivo, int(row.tempo_autoatendimento_seg), falha_mass, aluc, cont_ind)
            registros.append({
                "id_conversa": f"CONV{idx + 1:05d}", "id_atendimento": id_at, "protocolo": str(row.protocolo),
                "data_hora": dt.strftime("%Y-%m-%d %H:%M:%S"), "data_dia": dt.strftime("%Y-%m-%d"),
                "canal": row.canal, "grupo_canal": "Chat/Digital", "idioma": "PT-BR", "produto": "Cajuí Fibra",
                "tipo_atendimento": "Assistente Virtual Caju", "categoria_contato": "Autoatendimento (Bot Caju)",
                "subtipo_improdutiva": "", "status_monitoria_humana": "Gap não monitorado (coberto pela IA)",
                "cobertura_kb": "Fora da KB (Gap)" if eh_mass else "Coberto pela KB",
                "kb_id": "GAP-BOT-MASSIVA" if eh_mass else "KB-BOT-CAJU",
                "kb_titulo": "Integração Bot Caju x Zabbix/NOC em queda massiva (P5)" if eh_mass else "Autoatendimento Assistente Caju",
                "kb_setor": "IA / Omnichannel",
                "sprint_scrum_sugerido": "Sprint 1 - Integração Bot Caju x NOC (P5)" if (falha_mass or aluc or cont_ind) else "",
                "fase_dmaic": "Analyze -> Improve" if (falha_mass or aluc or cont_ind) else "Control",
                "id_cliente": row.id_cliente, "cod_cliente_sf": cli_sf["cod"], "cliente_nome_sf": cli_sf["nome"],
                "cliente_cpf_sf": cli_sf["cpf"], "cliente_telefone_sf": cli_sf["tel"],
                "cliente_genero": cli_sf["gen"], "operador_genero": "M",
                "cidade": cli_sf["cidade"], "plano": cli_sf["plano"], "modelo_ont": cli_sf["mod"],
                "id_agente": "", "operador_nome": "Assistente Virtual Caju", "supervisor": "", "turno": "", "quartil_operador": "",
                "habilidade": row.habilidade, "motivo": row.motivo, "submotivo": row.submotivo, "origem": row.origem,
                "em_massiva": row.em_massiva, "transferido": row.transferido,
                "rechamada_24h": row.rechamada_24h, "mesmo_motivo_24h": row.mesmo_motivo_24h, "intervalo_24h": row.intervalo_24h,
                "rechamada_7d": row.rechamada_7d, "csat": row.csat,
                "csat_detrator_1_2": "S" if (pd.notna(row.csat) and float(row.csat) <= 2) else "N",
                "tma_seg": int(row.tempo_autoatendimento_seg), "faixa_duracao": faixa_duracao(int(row.tempo_autoatendimento_seg)),
                "tme_seg": int(row.tme_seg), "tabulacao": row.tabulacao, "palitagem_salesforce": "Automática (Blip)",
                "tom_voz_atendente": "Bot Automatizado", "humor_cliente_entrada": "Irritado" if eh_mass else "Neutro",
                "humor_cliente_saida": "Frustrado" if (falha_mass or cont_ind) else "Satisfeito",
                "pilar_responsabilidade": "Ferramenta" if (falha_mass or aluc or cont_ind) else "Sem Desvio (Conforme)",
                "ncg_codigo": "", "modulo_fraude_acionado": "N", "e_calibracao": "N",
                "monitor_humano": "", "canal_monitor_humano": "", "nota_monitor_humano": np.nan,
                "arquivo_audio_wav": "", "transcricao": transc,
                **{f"gab_{it}": np.nan for it in ITENS}, "gab_pediu_csat": 1 if nota_bot == 100 else 0,
                "gab_nota_final": np.nan, "gab_qtd_falhas": int(falha_mass + aluc + cont_ind),
                "gab_improdutiva_correta": "",
                "gab_bot_falha_massiva": falha_mass, "gab_bot_alucinacao": aluc, "gab_bot_contencao_indevida": cont_ind, "gab_bot_nota_qa": nota_bot,
            })

    # Contatos Improdutivos (~2.600) no rito EXATO (3 chamadas -> falta de comunicação + 3 retornos; trote -> falta de comunicação)
    ag_ativos = agentes[agentes["status"] == "Ativo"].reset_index(drop=True)
    improd_specs = [
        ("Voz", "Shortcall", "KB-005", "A ligação caiu ou o cliente sumiu", 600),
        ("Voz", "Ligação muda", "KB-005", "A ligação caiu ou o cliente sumiu", 450),
        ("Voz", "Engano / Ligação errada", "IMP-ENGANO", "Ligação errada / número trocado", 300),
        ("Voz", "Trote", "KB-088", "Trote / uso indevido do canal", 150),
        ("WhatsApp", "Abandono no chat", "KB-005", "Cliente sumiu no chat sem responder", 850),
        ("WhatsApp", "Engano / Ligação errada", "IMP-ENGANO", "Mensagem errada / número trocado", 150),
        ("WhatsApp", "Trote", "KB-088", "Trote / brincadeira no chat", 100),
    ]
    seq = n_nov
    for canal_i, sub_i, kb_i, tit_i, qtd_i in improd_specs:
        eh_voz_i = canal_i == "Voz"
        dias_r = rng.integers(1, 31, size=qtd_i)
        horas_r = rng.integers(8, 22, size=qtd_i)
        mins_r = rng.integers(0, 60, size=qtd_i)
        ag_idxs = rng.integers(0, len(ag_ativos), size=qtd_i)
        cond_ok = (rng.random(qtd_i) < 0.88).astype(int)
        for k in range(qtd_i):
            seq += 1
            dt_i = pd.Timestamp(year=2026, month=11, day=int(dias_r[k]), hour=int(horas_r[k]), minute=int(mins_r[k]))
            ag_r = ag_ativos.iloc[int(ag_idxs[k])]
            op_nome_i = str(ag_r["nome"])
            op_gen_i = "F" if op_nome_i.split()[0] in NOMES_F_SET else "M"
            transc_i, dur_i = gerar_transcricao_improdutiva_v3(op_nome_i, eh_voz_i, dt_i, sub_i, int(cond_ok[k]), seq)
            registros.append({
                "id_conversa": f"CONV{seq:05d}", "id_atendimento": f"IMP202611{seq:05d}",
                "protocolo": dt_i.strftime("%Y%m%d") + str(500000 + seq),
                "data_hora": dt_i.strftime("%Y-%m-%d %H:%M:%S"), "data_dia": dt_i.strftime("%Y-%m-%d"),
                "canal": canal_i, "grupo_canal": "Voz" if eh_voz_i else "Chat/Digital", "idioma": "PT-BR", "produto": "Cajuí Fibra",
                "tipo_atendimento": "Humano", "categoria_contato": "Improdutivo", "subtipo_improdutiva": sub_i,
                "status_monitoria_humana": "Gap não monitorado (coberto pela IA)", "cobertura_kb": "Improdutivo",
                "kb_id": kb_i, "kb_titulo": tit_i, "kb_setor": "Geral", "sprint_scrum_sugerido": "", "fase_dmaic": "Measure",
                "id_cliente": "", "cod_cliente_sf": "", "cliente_nome_sf": "Não identificado (Improdutivo)",
                "cliente_cpf_sf": "", "cliente_telefone_sf": "", "cliente_genero": "M" if k % 2 == 0 else "F", "operador_genero": op_gen_i,
                "cidade": "", "plano": "", "modelo_ont": "", "id_agente": str(ag_r["id_agente"]), "operador_nome": op_nome_i,
                "supervisor": str(ag_r["supervisor"]), "turno": str(ag_r["turno"]), "quartil_operador": quartil_map.get(str(ag_r["id_agente"]), "Q2"),
                "habilidade": str(ag_r["habilidade"]), "motivo": "Contato improdutivo", "submotivo": sub_i, "origem": "Improdutivo",
                "em_massiva": "N", "transferido": "N", "rechamada_24h": "N", "mesmo_motivo_24h": "", "intervalo_24h": "", "rechamada_7d": "N",
                "csat": np.nan, "csat_detrator_1_2": "N", "tma_seg": dur_i, "faixa_duracao": faixa_duracao(dur_i),
                "tme_seg": int(rng.integers(15, 95)), "tabulacao": f"Improdutivo - {sub_i}", "palitagem_salesforce": "Correta" if cond_ok[k] == 1 else "Incorreta",
                "tom_voz_atendente": "Calmo / Formal" if cond_ok[k] == 1 else "Impaciente / Ríspido",
                "humor_cliente_entrada": "Neutro", "humor_cliente_saida": "Neutro",
                "pilar_responsabilidade": "Cliente" if cond_ok[k] == 1 else ("Comportamento (Behavior)" if sub_i == "Trote" else "Conhecimento (Knowledge)"),
                "ncg_codigo": "NCG-13" if (sub_i == "Trote" and cond_ok[k] == 0) else "",
                "modulo_fraude_acionado": "N", "e_calibracao": "N", "monitor_humano": "", "canal_monitor_humano": "", "nota_monitor_humano": np.nan,
                "arquivo_audio_wav": "", "transcricao": transc_i,
                **{f"gab_{it}": np.nan for it in ITENS}, "gab_pediu_csat": 0, "gab_nota_final": np.nan,
                "gab_qtd_falhas": 0 if cond_ok[k] == 1 else 1, "gab_improdutiva_correta": "S" if cond_ok[k] == 1 else "N",
                "gab_bot_falha_massiva": 0, "gab_bot_alucinacao": 0, "gab_bot_contencao_indevida": 0, "gab_bot_nota_qa": np.nan,
            })

    # Exatamente 10 atendimentos em outros idiomas (6 Inglês + 4 Espanhol)
    for k_id, caso in enumerate(CASOS_OUTROS_IDIOMAS):
        seq += 1
        idioma, canal_id, cid_id, cli_n, cli_g, _, bem_cond, ncg_c = caso
        dt_id = pd.Timestamp(year=2026, month=11, day=10 + k_id, hour=14, minute=10 + k_id * 3)
        ag_r = ag_ativos.iloc[k_id % len(ag_ativos)]
        op_n = str(ag_r["nome"])
        op_g = "F" if op_n.split()[0] in NOMES_F_SET else "M"
        prot_id = dt_id.strftime("%Y%m%d") + str(700000 + k_id)
        transc_id, tom_id, h_ent, h_sai = gerar_transcricao_outro_idioma(op_n, dt_id, caso, prot_id)
        cli_sf_id = clientes_sf[(k_id * 113) % len(clientes_sf)]
        registros.append({
            "id_conversa": f"CONV{seq:05d}", "id_atendimento": f"IDI202611{k_id + 1:03d}", "protocolo": prot_id,
            "data_hora": dt_id.strftime("%Y-%m-%d %H:%M:%S"), "data_dia": dt_id.strftime("%Y-%m-%d"),
            "canal": canal_id, "grupo_canal": "Voz" if canal_id == "Voz" else "Chat/Digital", "idioma": idioma,
            "produto": "Chip Cajuí Móvel" if "SIM" in caso[5] else "Cajuí Fibra",
            "tipo_atendimento": "Humano", "categoria_contato": "Outro Idioma (EN/ES)", "subtipo_improdutiva": "",
            "status_monitoria_humana": "Gap não monitorado (coberto pela IA)", "cobertura_kb": "Fora da KB (Gap)",
            "kb_id": "EXC-IDIOMA", "kb_titulo": f"Atendimento em outro idioma ({idioma}) - litoral turístico",
            "kb_setor": "Geral", "sprint_scrum_sugerido": "Sprint 2 - Fluxo Bilíngue / Tradutor", "fase_dmaic": "Define -> Improve",
            "id_cliente": "", "cod_cliente_sf": cli_sf_id["cod"], "cliente_nome_sf": cli_n,
            "cliente_cpf_sf": cli_sf_id["cpf"], "cliente_telefone_sf": cli_sf_id["tel"],
            "cliente_genero": cli_g, "operador_genero": op_g, "cidade": cid_id, "plano": cli_sf_id["plano"], "modelo_ont": cli_sf_id["mod"],
            "id_agente": str(ag_r["id_agente"]), "operador_nome": op_n, "supervisor": str(ag_r["supervisor"]), "turno": str(ag_r["turno"]),
            "quartil_operador": quartil_map.get(str(ag_r["id_agente"]), "Q2"), "habilidade": str(ag_r["habilidade"]),
            "motivo": "Atendimento em outro idioma", "submotivo": f"Idioma {idioma}", "origem": "Espontâneo",
            "em_massiva": "N", "transferido": "N", "rechamada_24h": "N" if bem_cond else "S",
            "mesmo_motivo_24h": "" if bem_cond else "S", "intervalo_24h": "" if bem_cond else "< 1h", "rechamada_7d": "N" if bem_cond else "S",
            "csat": 5 if bem_cond else 1, "csat_detrator_1_2": "N" if bem_cond else "S",
            "tma_seg": 380 if bem_cond else 85, "faixa_duracao": faixa_duracao(380 if bem_cond else 85),
            "tme_seg": 110, "tabulacao": "Resolvido no contato" if bem_cond else "Queda / Sem solução",
            "palitagem_salesforce": "Correta" if bem_cond else "Ausente",
            "tom_voz_atendente": tom_id, "humor_cliente_entrada": h_ent, "humor_cliente_saida": h_sai,
            "pilar_responsabilidade": "Processo & Regra de Negócio" if bem_cond else "Comportamento (Behavior)",
            "ncg_codigo": "" if bem_cond else ncg_c, "modulo_fraude_acionado": "S" if ncg_c == "NCG-01" else "N",
            "e_calibracao": "N", "monitor_humano": "", "canal_monitor_humano": "", "nota_monitor_humano": np.nan,
            "arquivo_audio_wav": "", "transcricao": transc_id,
            **{f"gab_{it}": (1 if bem_cond else 0) for it in ITENS}, "gab_pediu_csat": 1 if bem_cond else 0,
            "gab_nota_final": 100 if bem_cond else 0, "gab_qtd_falhas": 0 if bem_cond else 9,
            "gab_improdutiva_correta": "",
            "gab_bot_falha_massiva": 0, "gab_bot_alucinacao": 0, "gab_bot_contencao_indevida": 0, "gab_bot_nota_qa": np.nan,
        })

    return pd.DataFrame(registros)


def main():
    atendimentos = pd.read_csv(DADOS / "atendimentos.csv", low_memory=False)
    monitorias = pd.read_csv(DADOS / "monitorias.csv", low_memory=False)
    calibracao = pd.read_csv(DADOS / "calibracao.csv", low_memory=False)
    agentes = pd.read_csv(DADOS / "agentes.csv", low_memory=False)
    kpi_mensal = pd.read_csv(DADOS / "kpi_operador_mensal.csv", low_memory=False)
    equipe_base = pd.read_csv(DADOS / "equipe_qualidade.csv", low_memory=False)

    kb_dict = carregar_kb_salesforce()
    clientes_sf = carregar_clientes_salesforce(max_n=40000)
    equipe_v2, capacidade, mapa_canal_monitor, monitor_leniente = construir_equipe_e_capacidade(equipe_base, atendimentos, monitorias)
    catalogo = construir_catalogo_kb_e_gaps(kb_dict)
    conversas = gerar_novembro_v3(atendimentos, monitorias, calibracao, agentes, kpi_mensal, kb_dict, clientes_sf, mapa_canal_monitor, monitor_leniente)

    equipe_v2.to_csv(DADOS / "equipe_qualidade_v2.csv", index=False, encoding="utf-8")
    capacidade.to_csv(DADOS / "capacidade_qualidade.csv", index=False, encoding="utf-8")
    catalogo.to_csv(DADOS / "catalogo_kb_e_gaps.csv", index=False, encoding="utf-8")
    conversas.to_csv(DADOS / "conversas_auditoria.csv", index=False, encoding="utf-8")

    db = DADOS / "cx.db"
    if db.exists():
        with sqlite3.connect(db) as con:
            equipe_v2.to_sql("equipe_qualidade_v2", con, if_exists="replace", index=False)
            capacidade.to_sql("capacidade_qualidade", con, if_exists="replace", index=False)
            catalogo.to_sql("catalogo_kb_e_gaps", con, if_exists="replace", index=False)
            conversas.drop(columns=["transcricao"]).to_sql("conversas_auditoria_meta", con, if_exists="replace", index=False)

    print(f"Novembro/2026 Trilha v3 gerado: {len(conversas):,} contatos")
    print(conversas.groupby(["categoria_contato", "grupo_canal"]).size().to_string())
    print("\nOutros idiomas:", conversas[conversas["idioma"] != "PT-BR"]["idioma"].value_counts().to_dict())
    print("NCGs / Comitê Disciplinar injetados:", int((conversas["ncg_codigo"].fillna("") != "").sum()))
    print("FCR 24h (retornos em <=24h):", int((conversas["rechamada_24h"] == "S").sum()))
    print("CSAT Detrator (1-2):", int((conversas["csat_detrator_1_2"] == "S").sum()))


if __name__ == "__main__":
    main()
