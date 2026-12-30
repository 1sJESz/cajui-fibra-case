"""
gerar_dados.py
--------------
Gera a base 100% SINTÉTICA do projeto cx-quality-analytics.

Empresa fictícia: CAJUÍ FIBRA, provedor regional de internet por fibra óptica
no Ceará e no Rio Grande do Norte. Período: 01/01/2026 a 30/11/2026.

A base imita o que chega para a área de Qualidade/CX de um provedor:
clientes, eventos de rede (quedas massivas), atendimentos (URA, assistente
virtual e humano), ordens de serviço de campo, ponto dos operadores,
monitorias, calibração e KPIs por operador (semanal e mensal).

Nenhum dado real de empresa, cliente ou pessoa é usado (LGPD).
Seed fixa (SEED = 42): quem rodar obtém exatamente os mesmos dados.

Saídas (pasta data/): um CSV por tabela, base_cx_quality.xlsx (todas as
tabelas em uma planilha) e cx.db (SQLite).

Como rodar (na raiz do projeto):
    python src/gerar_dados.py
"""

import sqlite3
import unicodedata
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
PASTA_DADOS = Path(__file__).resolve().parent.parent / "data"
PASTA_DADOS.mkdir(exist_ok=True)

# =============================================================================
# 1. CALENDÁRIO
# =============================================================================
INICIO = pd.Timestamp("2026-01-01")
FIM_ANALISE = pd.Timestamp("2026-11-30")
# Gera 7 dias a mais no fim para a rechamada de 7 dias ficar madura
FIM_GERACAO = FIM_ANALISE + pd.Timedelta(days=7)
DIAS = pd.date_range(INICIO, FIM_GERACAO, freq="D")
N_DIAS = len(DIAS)
DOW = DIAS.dayofweek.to_numpy()                    # 0 = segunda, 6 = domingo


def dia_idx(data):
    return (pd.Timestamp(data) - INICIO).days


# Marcos da operação (ações implantadas no ano) - usados no antes x depois
MARCOS = [
    ("2026-02-15", "Campo", "Início da instalação do novo modelo de ONT Velox VX-200 (lote de compra)", "Mudança de fornecedor"),
    ("2026-03-02", "Financeiro", "Migração do sistema de cobrança: envio de fatura por e-mail passa a falhar para parte da base", "Mudança de sistema"),
    ("2026-04-13", "Financeiro", "PDCA ciclo 1: fatura também enviada por WhatsApp e reprocessamento dos e-mails", "PDCA"),
    ("2026-05-01", "Rede", "Crescimento da base em Mossoró sem ampliação da OLT (capacidade)", "Expansão comercial"),
    ("2026-07-01", "Campo", "Fim do uso do lote VX-200 em novas instalações", "Decisão de compras"),
    ("2026-08-04", "Campo", "Confirmação de agenda da visita técnica por WhatsApp na véspera", "Melhoria de processo"),
]
D_VX_INI, D_VX_FIM = dia_idx("2026-02-15"), dia_idx("2026-06-30")
D_COBR_INI, D_COBR_FIX = dia_idx("2026-03-02"), dia_idx("2026-04-13")
D_MOSS = dia_idx("2026-05-01")
D_CONFIRMA = dia_idx("2026-08-04")

# =============================================================================
# 2. EMPRESA: cidades, planos, equipamentos
# =============================================================================
CIDADES = ["Fortaleza", "Aracati", "Mossoró", "Russas", "Limoeiro do Norte",
           "Icapuí", "Beberibe", "Cascavel"]
UF = {"Mossoró": "RN"}
PESO_CIDADE = np.array([0.28, 0.20, 0.19, 0.10, 0.08, 0.05, 0.05,0.05])
I_MOSSORO = CIDADES.index("Mossoró")

PLANOS = ["400 Mega", "600 Mega", "800 Mega", "1 Giga"]
PRECO = {"400 Mega": 89.90, "600 Mega": 99.90, "800 Mega": 119.90, "1 Giga": 149.90}
PESO_PLANO = [0.30, 0.36, 0.20, 0.14]
ONTS = ["Nexon N1", "Nexon N2", "Velox VX-200"]          # modelos fictícios
INSTALADORAS = ["Equipe própria", "Fibra Rápida Serviços (terceirizada)"]

# =============================================================================
# 3. NOMES FICTÍCIOS
# =============================================================================
NOMES_F = ["Ana", "Beatriz", "Camila", "Daniela", "Eduarda", "Fernanda", "Gabriela",
           "Isabela", "Juliana", "Larissa", "Mariana", "Natália", "Patrícia", "Rafaela",
           "Sabrina", "Tatiane", "Vanessa", "Yasmin", "Aline", "Bruna", "Carolina",
           "Débora", "Letícia", "Priscila", "Raquel", "Talita"]
MEIOS_F = ["Clara", "Luíza", "Vitória", "Cristina", "Helena", "Carolina", "Fernanda",
           "Gabriele", "Raquel", "Sofia", "Lúcia", "Beatriz"]
NOMES_M = ["Bruno", "Carlos", "Daniel", "Eduardo", "Felipe", "Gustavo", "Henrique",
           "Igor", "João", "Leonardo", "Marcos", "Mateus", "Otávio", "Pedro", "Rodrigo",
           "Samuel", "Thiago", "Vinícius", "Wesley", "André", "Caio", "Diego", "Fábio",
           "Lucas", "Renan", "Hugo"]
MEIOS_M = ["Augusto", "Henrique", "Gabriel", "Vitor", "Eduardo", "Luiz", "Antônio",
           "Rafael", "Miguel", "José", "Paulo", "César"]
SOBRENOMES = ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Ferreira",
              "Costa", "Rodrigues", "Almeida", "Nascimento", "Carvalho", "Araújo",
              "Ribeiro", "Barbosa", "Rocha", "Moura", "Cavalcante", "Bezerra", "Holanda",
              "Freitas", "Teixeira", "Macedo", "Queiroz", "Sampaio", "Pinheiro",
              "Albuquerque", "Monteiro", "Brandão", "Farias", "Matos", "Siqueira",
              "Maia", "Girão", "Feitosa", "Benevides"]
usados = set()


def nome_completo():
    while True:
        if rng.random() < 0.55:
            nome, meio = rng.choice(NOMES_F), rng.choice(MEIOS_F)
        else:
            nome, meio = rng.choice(NOMES_M), rng.choice(MEIOS_M)
        s1, s2 = rng.choice(SOBRENOMES, size=2, replace=False)
        n = f"{nome} {meio} {s1} {s2}"
        if meio != nome and n not in usados:
            usados.add(n)
            return n


def sem_acento(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()


matriculas = iter(rng.choice(np.arange(100000, 999999), size=600, replace=False))

# =============================================================================
# 4. CLIENTES
# =============================================================================
N_BASE = 63_000                         # clientes ativos em 01/01/2026
ATIVACOES_DIA = 85                      # vendas instaladas por dia (média)

# 4.1 Base inicial (ativados entre 2015 e 2025, mais recentes pesam mais)
dias_antes = (rng.beta(2.2, 1.0, N_BASE) * (INICIO - pd.Timestamp("2015-01-01")).days).astype(int)
ativ_base = -((INICIO - pd.Timestamp("2015-01-01")).days - dias_antes)   # dias antes de jan/26
# 4.2 Novas instalações no período
novas = rng.poisson(ATIVACOES_DIA * np.where(DOW == 6, 0.0, np.where(DOW == 5, 0.6, 1.0)))
ativ_novas = np.repeat(np.arange(N_DIAS), novas)
ativ_novas = ativ_novas[ativ_novas <= dia_idx(FIM_ANALISE)]

cli_ativ = np.concatenate([ativ_base, ativ_novas])          # dia da ativação (int)
N_CLI = len(cli_ativ)
cli_cidade = rng.choice(len(CIDADES), size=N_CLI, p=PESO_CIDADE)
# Mossoró cresce mais rápido em 2026 (expansão comercial)
novos = np.arange(N_CLI) >= N_BASE
mais_moss = novos & (rng.random(N_CLI) < 0.12) & (cli_ativ >= D_MOSS - 60)
cli_cidade[mais_moss] = I_MOSSORO
cli_plano = rng.choice(len(PLANOS), size=N_CLI, p=PESO_PLANO)

# ONT por época da instalação
cli_ont = np.where(cli_ativ < -3 * 365, np.where(rng.random(N_CLI) < 0.7, 0, 1), 1)
lote_vx = (cli_ativ >= D_VX_INI) & (cli_ativ <= D_VX_FIM) & (rng.random(N_CLI) < 0.70)
cli_ont[lote_vx] = 2
# Instaladora: terceirizada passou a instalar a partir de 2025
cli_inst = np.where((cli_ativ >= -365) & (rng.random(N_CLI) < 0.38), 1, 0)

GRANDE = 10_000
cli_cancel = np.full(N_CLI, GRANDE)                 # dia do cancelamento (GRANDE = ativo)
cli_motivo_cancel = np.full(N_CLI, "", dtype=object)
cli_id = np.array([f"CLI{i:06d}" for i in rng.choice(np.arange(100000, 999999), N_CLI, replace=False)])

# =============================================================================
# 5. EVENTOS DE REDE (quedas massivas)
# =============================================================================
CAUSAS_EVENTO = ["Rompimento de fibra (obra/poda)", "Falta de energia no POP",
                 "Falha em OLT", "Vandalismo/furto de cabo", "Manutenção emergencial"]
eventos = []
for k in range(int(rng.poisson(48))):
    d = int(rng.integers(0, dia_idx(FIM_ANALISE) + 1))
    c = int(rng.choice(len(CIDADES), p=PESO_CIDADE))
    ini = d * 86400 + int(rng.integers(6 * 3600, 22 * 3600))
    dur = float(np.clip(rng.lognormal(np.log(3.2), 0.55), 0.8, 14)) * 3600
    eventos.append({"id_evento": f"EV{k + 1:03d}", "cidade": CIDADES[c], "ic": c,
                    "t_ini": ini, "t_fim": ini + int(dur),
                    "causa": rng.choice(CAUSAS_EVENTO, p=[0.38, 0.22, 0.15, 0.12, 0.13]),
                    "frac": float(rng.uniform(0.03, 0.16))})
eventos.sort(key=lambda e: e["t_ini"])

# =============================================================================
# 6. PESSOAS: atendimento, qualidade e campo
# =============================================================================
ESTRUTURA = {  # habilidade: {turno: qtd de operadores}
    "Suporte técnico": {"Manhã": 12, "Tarde": 12, "Noite": 7},
    "Financeiro": {"Manhã": 8, "Tarde": 7},
    "Comercial e Retenção": {"Manhã": 5, "Tarde": 4},
}
JANELA = {"Suporte técnico": {"Manhã": (7, 13), "Tarde": (13, 19), "Noite": (19, 23)},
          "Financeiro": {"Manhã": (8, 14), "Tarde": (14, 20)},
          "Comercial e Retenção": {"Manhã": (8, 14), "Tarde": (14, 20)}}
SITE = "Central de Relacionamento Aracati"

coord_atend = nome_completo()
supervisores = []
for hab, turnos in ESTRUTURA.items():
    for turno in turnos:
        supervisores.append({"supervisor": nome_completo(), "habilidade": hab, "turno": turno,
                             "coordenador": coord_atend})
hier = pd.DataFrame(supervisores)

agentes = []


def novo_agente(hab, turno, sup, adm):
    nome = nome_completo()
    mat = int(next(matriculas))
    p = sem_acento(nome).lower().split()
    folga = 6 if hab != "Suporte técnico" else int(rng.integers(0, 7))   # escala 6x1
    agentes.append({"id_agente": f"AG{len(agentes) + 1:03d}", "matricula": mat, "nome": nome,
                    "login": f"{p[0]}.{p[-1]}{str(mat)[-2:]}", "habilidade": hab, "turno": turno,
                    "supervisor": sup, "data_admissao": adm, "data_desligamento": pd.NaT,
                    "folga_semanal": folga})
    return len(agentes) - 1


for hab, turnos in ESTRUTURA.items():
    for turno, qtd in turnos.items():
        sup = hier.query("habilidade == @hab and turno == @turno")["supervisor"].iloc[0]
        for _ in range(qtd):
            adm = INICIO - pd.Timedelta(days=int(rng.integers(40, 1900)))
            i = novo_agente(hab, turno, sup, adm)
            if rng.random() < 0.20:                           # turnover no ano
                desl = INICIO + pd.Timedelta(days=int(rng.integers(20, 300)))
                agentes[i]["data_desligamento"] = desl
                entra = desl + pd.Timedelta(days=int(rng.integers(5, 15)))
                if entra < FIM_ANALISE:
                    novo_agente(hab, turno, sup, entra)
agentes = pd.DataFrame(agentes)
N_AG = len(agentes)
ag_hab = np.clip(rng.normal(1.0, 0.22, N_AG), 0.5, 1.8)            # >1 = erra mais
ag_retencao = np.clip(rng.normal(0.36, 0.09, N_AG), 0.12, 0.62)    # habilidade de reter
ag_falta = np.clip(rng.lognormal(np.log(0.045), 0.5, N_AG), 0.01, 0.22)
ag_adm = ((agentes["data_admissao"] - INICIO).dt.days).to_numpy()
ag_desl = ((agentes["data_desligamento"] - INICIO).dt.days).fillna(GRANDE).to_numpy().astype(int)

# Qualidade (monitores) e campo (técnicos)
MONITORES = [nome_completo() for _ in range(3)]
MONITOR_LENIENTE = MONITORES[1]
COORD_QUALIDADE = nome_completo()
GABARITO = "Gabarito (Coordenação de Qualidade)"

tecnicos = []
for k in range(32):
    terc = k >= 20                                  # 20 próprios, 12 terceirizados
    tecnicos.append({"id_tecnico": f"TC{k + 1:02d}", "nome": nome_completo(),
                     "empresa": INSTALADORAS[int(terc)],
                     "cidade_base": CIDADES[int(rng.choice(len(CIDADES), p=PESO_CIDADE))]})
tecnicos = pd.DataFrame(tecnicos)
tec_por_cidade = {c: tecnicos.index[tecnicos["cidade_base"] == c].to_numpy() for c in CIDADES}
tec_terc = (tecnicos["empresa"] != INSTALADORAS[0]).to_numpy()

# =============================================================================
# 7. PONTO (escala 6x1, faltas, atrasos) e operadores presentes
# =============================================================================
ponto = []
presentes = defaultdict(list)        # (dia, habilidade, turno) -> índices de agentes
for i, a in agentes.iterrows():
    for d in range(N_DIAS):
        if d < ag_adm[i] or d >= ag_desl[i] or DOW[d] == a["folga_semanal"]:
            continue
        if a["habilidade"] != "Suporte técnico" and DOW[d] == 6:
            continue
        treinamento = d - ag_adm[i] < 5
        falta = (not treinamento) and rng.random() < ag_falta[i]
        sit = ("Treinamento inicial" if treinamento else
               rng.choice(["Falta injustificada", "Atestado médico", "Falta justificada"],
                          p=[0.45, 0.45, 0.10]) if falta else "Trabalhado")
        atraso = 0 if falta else int(rng.exponential(12)) if rng.random() < 0.18 else 0
        logado = 0 if falta else 380 - atraso - (int(rng.exponential(25)) if rng.random() < 0.06 else 0)
        pausa = 0 if falta else 40 + (int(rng.exponential(10)) if rng.random() < 0.45 else 0)
        ader = np.nan if falta else round(min(100, max(0, (logado - pausa) / 340 * 100)), 1)
        ponto.append((DIAS[d], a["id_agente"], sit, "N" if falta else "S", 380, max(logado, 0),
                      atraso, pausa, ader))
        if sit == "Trabalhado":
            presentes[(d, a["habilidade"], a["turno"])].append(i)
ponto = pd.DataFrame(ponto, columns=["data", "id_agente", "situacao", "presente",
                                     "minutos_escalados", "minutos_logados", "atraso_min",
                                     "minutos_pausa", "aderencia_pct"])

# =============================================================================
# 8. MOTIVOS DE CONTATO
# =============================================================================
# motivo: (habilidade, taxa por cliente/dia, TMA médio s, submotivos, pesos)
MOTIVOS = {
    "Sem conexão": ("Suporte técnico", 0.0023, 540,
                    ["ONT com luz vermelha (LOS)", "Sem sinal após queda de energia",
                     "Roteador não liga", "Cabo ou fibra rompida"], [0.45, 0.25, 0.15, 0.15]),
    "Lentidão": ("Suporte técnico", 0.0021, 600,
                 ["Velocidade abaixo do contratado", "Oscilação à noite",
                  "Wi-Fi fraco em alguns cômodos"], [0.45, 0.35, 0.20]),
    "Wi-Fi e equipamentos": ("Suporte técnico", 0.0019, 420,
                             ["Trocar senha do Wi-Fi", "Configurar roteador",
                              "Dispositivo não conecta"], [0.45, 0.30, 0.25]),
    "Fatura e 2ª via": ("Financeiro", 0.0033, 300,
                        ["2ª via da fatura", "Fatura não chegou", "Código PIX/boleto"],
                        [0.50, 0.25, 0.25]),
    "Pagamento não reconhecido": ("Financeiro", 0.0011, 480,
                                  ["Pagou e continua bloqueado", "Pagamento em duplicidade"],
                                  [0.75, 0.25]),
    "Desbloqueio em confiança": ("Financeiro", 0.0008, 240,
                                 ["Desbloqueio por 3 dias"], [1.0]),
    "Mudança de endereço": ("Comercial e Retenção", 0.00028, 480,
                            ["Mudança na mesma cidade"], [1.0]),
    "Upgrade de plano": ("Comercial e Retenção", 0.0006, 420,
                         ["Aumentar velocidade", "Trocar para plano mais barato"], [0.7, 0.3]),
    "Cancelamento": ("Comercial e Retenção", 0.00062, 660,
                     ["Mudança de cidade", "Insatisfação com o serviço",
                      "Preço/concorrência", "Problemas técnicos recorrentes"],
                     [0.22, 0.30, 0.28, 0.20]),
}
NOMES_MOT = list(MOTIVOS)
HAB_MOT = np.array([MOTIVOS[m][0] for m in NOMES_MOT])
I_SEMCON, I_LENT = NOMES_MOT.index("Sem conexão"), NOMES_MOT.index("Lentidão")
I_FAT, I_CANC = NOMES_MOT.index("Fatura e 2ª via"), NOMES_MOT.index("Cancelamento")
I_MUD = NOMES_MOT.index("Mudança de endereço")

# Horário dos contatos (peso por hora), por habilidade
HORAS_SUP = np.array([0, 0, 0, 0, 0, 0, 0, 3, 5, 6, 6, 5, 5, 5, 5, 5, 6, 6, 7, 9, 10, 9, 7, 0], float)
HORAS_ADM = np.array([0] * 8 + [6, 8, 8, 7, 6, 7, 7, 6, 6, 5, 4, 3] + [0] * 4, float)
HORAS = {"Suporte técnico": HORAS_SUP / HORAS_SUP.sum(), "Financeiro": HORAS_ADM / HORAS_ADM.sum(),
         "Comercial e Retenção": HORAS_ADM / HORAS_ADM.sum()}

# Checklist de monitoria: item -> peso (soma 100)
CHECKLIST = {"abertura": 5, "identificacao": 10, "sondagem": 10, "diagnostico_correto": 15,
             "procedimento_correto": 15, "informacao_correta": 15, "empatia": 10,
             "solucao_definitiva": 15, "encerramento": 5}
ITENS = list(CHECKLIST)
FALHA_BASE = {"abertura": 0.04, "identificacao": 0.07, "sondagem": 0.13,
              "diagnostico_correto": 0.12, "procedimento_correto": 0.10,
              "informacao_correta": 0.10, "empatia": 0.09, "solucao_definitiva": 0.12,
              "encerramento": 0.05}


def pesos_motivo(m, d, ativo):
    """Peso (taxa diária) de cada cliente ativo abrir um contato do motivo m no dia d."""
    taxa = np.full(ativo.sum(), MOTIVOS[NOMES_MOT[m]][1])
    ont, cid, inst = cli_ont[ativo], cli_cidade[ativo], cli_inst[ativo]
    idade = d - cli_ativ[ativo]
    if m == I_SEMCON:
        taxa *= np.where(ont == 2, 3.2, np.where(ont == 0, 1.35, 1.0))
        taxa *= np.where(inst == 1, 1.3, 1.0) * np.where(idade < 30, 1.8, 1.0)
    elif m == I_LENT:
        rampa = np.clip((d - D_MOSS) / 60, 0, 1) * 2.4 if d >= D_MOSS else 0
        taxa *= np.where(cid == I_MOSSORO, 1 + rampa, 1.0)
        taxa *= np.where(cli_plano[ativo] == 3, 1.2, 1.0)
    elif m == I_FAT:
        if D_COBR_INI <= d < D_COBR_FIX:
            taxa *= 2.6
        elif d >= D_COBR_FIX:
            taxa *= 0.85
    elif m == I_CANC:
        taxa *= np.where(ont == 2, 1.9, 1.0) * np.where(inst == 1, 1.2, 1.0)
        if d >= D_MOSS + 45:
            taxa *= np.where(cid == I_MOSSORO, 1.7, 1.0)
    if NOMES_MOT[m] in ("Pagamento não reconhecido", "Desbloqueio em confiança"):
        dia_mes = DIAS[d].day
        taxa *= 1.5 if dia_mes in (6, 7, 11, 12, 16, 17, 21, 22, 26, 27) else 1.0
    taxa *= 1.15 if DOW[d] == 0 else 1.0
    return taxa


# =============================================================================
# 9. SIMULAÇÃO DIA A DIA
# =============================================================================
agenda = defaultdict(list)       # dia -> lista de contatos futuros (retornos/reincidências)
blocos, os_blocos = [], []
seq_os = 0


def agendar(clientes, motivos, subs, t_seg, origem, ids_os=None):
    for k in range(len(clientes)):
        d = int(t_seg[k] // 86400)
        if d < N_DIAS:
            agenda[d].append((clientes[k], motivos[k], subs[k], int(t_seg[k]), origem,
                              "" if ids_os is None else ids_os[k]))


def proximo_util(d):
    """Próximo dia com equipe de campo (não trabalha domingo)."""
    d += 1
    while d < N_DIAS and DOW[d] == 6:
        d += 1
    return d


def escolher_tecnico(ic, terceirizado):
    """Técnico da cidade do cliente, da empresa pedida (se houver)."""
    lista = tec_por_cidade.get(CIDADES[ic], np.array([], int))
    if len(lista) == 0:
        lista = np.arange(len(tecnicos))
    cand = [t for t in lista if tec_terc[t] == terceirizado] or list(lista)
    return int(rng.choice(cand))


for d in range(N_DIAS):
    ativo = (cli_ativ <= d) & (cli_cancel > d)
    idx_ativos = np.flatnonzero(ativo)
    cl, mo, su, tt, org, ev, os_ref = [], [], [], [], [], [], []

    # 9.1 Demanda espontânea por motivo
    for m in range(len(NOMES_MOT)):
        hab = HAB_MOT[m]
        if hab != "Suporte técnico" and DOW[d] == 6:
            continue                                       # financeiro/comercial fecham domingo
        w = pesos_motivo(m, d, ativo)
        if hab != "Suporte técnico" and DOW[d] == 0:
            w = w * 1.4                                    # segunda absorve o domingo
        n = rng.poisson(w.sum())
        if n == 0:
            continue
        esc = rng.choice(idx_ativos, size=n, p=w / w.sum())
        _, _, _, subs, ps = MOTIVOS[NOMES_MOT[m]]
        sub = rng.choice(subs, size=n, p=ps)
        if m == I_FAT and D_COBR_INI <= d < D_COBR_FIX:
            sub = np.where(rng.random(n) < 0.62, "Fatura não chegou", sub)
        hora = rng.choice(24, size=n, p=HORAS[hab])
        cl += list(esc); mo += [m] * n; su += list(sub)
        tt += list(d * 86400 + hora * 3600 + rng.integers(0, 3600, n))
        org += ["Espontâneo"] * n; ev += [""] * n; os_ref += [""] * n

    # 9.2 Contatos gerados por quedas massivas
    for e in eventos:
        if e["t_ini"] // 86400 != d:
            continue
        na_cidade = idx_ativos[cli_cidade[idx_ativos] == e["ic"]]
        afet = rng.choice(na_cidade, size=int(len(na_cidade) * e["frac"]), replace=False)
        e["clientes_afetados"] = len(afet)
        quem = afet[rng.random(len(afet)) < 0.24]
        dur = e["t_fim"] - e["t_ini"]
        t = e["t_ini"] + (rng.beta(1.2, 3.0, len(quem)) * dur).astype(int)
        cl += list(quem); mo += [I_SEMCON] * len(quem); su += ["Queda geral na região"] * len(quem)
        tt += list(t); org += ["Massiva"] * len(quem); ev += [e["id_evento"]] * len(quem)
        os_ref += [""] * len(quem)

    # 9.3 Retornos agendados (rechamadas e reincidências) de dias anteriores
    for (c, m, s, t, o, ref) in agenda.pop(d, []):
        if cli_cancel[c] > d:
            cl.append(c); mo.append(m); su.append(s); tt.append(t); org.append(o)
            ev.append(""); os_ref.append(ref)

    n = len(cl)
    if n == 0:
        continue
    cl, mo, tt = np.array(cl), np.array(mo), np.array(tt)
    su, org, ev, os_ref = np.array(su, dtype=object), np.array(org), np.array(ev), np.array(os_ref)
    hab = HAB_MOT[mo]
    massiva = org == "Massiva"

    # 9.4 Canal e autoatendimento (URA na voz, assistente virtual "Caju" no digital)
    canal = rng.choice(["Voz", "WhatsApp", "App"], size=n, p=[0.42, 0.45, 0.13])
    cont_bot = {"Fatura e 2ª via": 0.70, "Pagamento não reconhecido": 0.22,
                "Desbloqueio em confiança": 0.62, "Wi-Fi e equipamentos": 0.30,
                "Sem conexão": 0.12, "Lentidão": 0.07, "Upgrade de plano": 0.18,
                "Mudança de endereço": 0.0, "Cancelamento": 0.0}
    p_auto = np.array([cont_bot[NOMES_MOT[m]] for m in mo])
    p_auto = np.where(canal == "Voz", np.where(mo == I_FAT, 0.30, 0.0), p_auto)
    # Na massiva, a URA avisa a queda (contém 55%); o bot do WhatsApp NÃO sabe da queda
    p_auto = np.where(massiva & (canal == "Voz"), 0.55, p_auto)
    p_auto = np.where(massiva & (canal != "Voz"), 0.04, p_auto)
    p_auto = np.where(org == "Reincidência técnica", 0.0, p_auto)
    auto = rng.random(n) < p_auto
    # Financeiro/comercial fora do horário: só autoatendimento ou fica para o dia seguinte
    hora = (tt % 86400) // 3600
    fora = (hab != "Suporte técnico") & ((hora < 8) | (hora >= 20))
    tt = np.where(fora & ~auto, tt + 12 * 3600, tt)
    humano = ~auto

    # 9.5 Distribuição para o operador presente da habilidade/turno
    ag = np.full(n, -1)
    for i in np.flatnonzero(humano):
        h = (tt[i] % 86400) // 3600
        dd = int(tt[i] // 86400)
        turno = None
        for nome_t, (a, b) in JANELA[hab[i]].items():
            if a <= h < b:
                turno = nome_t
        if turno is None:
            turno = "Manhã" if h < 12 else list(JANELA[hab[i]])[-1]
        lista = presentes.get((dd, hab[i], turno)) or presentes.get((dd, hab[i], "Manhã")) \
            or presentes.get((dd, hab[i], "Tarde"))
        desloc = 0
        while not lista and desloc < 3:       # sem equipe (ex.: domingo): fica para o próximo dia
            desloc += 1
            lista = presentes.get((dd + desloc, hab[i], "Manhã"))
        if lista:
            ag[i] = rng.choice(lista)
            if desloc:
                tt[i] = (dd + desloc) * 86400 + int(rng.integers(8 * 3600, 11 * 3600))
    humano &= ag >= 0
    auto = ~humano

    # 9.6 Qualidade real dos itens do checklist (só contato humano)
    hab_ag = np.where(ag >= 0, ag_hab[np.maximum(ag, 0)], 1.0)
    casa = dd_casa = d - ag_adm[np.maximum(ag, 0)]
    hab_ag = hab_ag * (1 + 0.6 * np.clip(1 - casa / 90, 0, 1))
    q = {}
    for it in ITENS:
        p = FALHA_BASE[it] * hab_ag
        if it == "diagnostico_correto":
            p = np.where(mo == I_LENT, p * 1.7, p)
        if it == "informacao_correta":
            p = np.where(mo == NOMES_MOT.index("Pagamento não reconhecido"), p * 1.6, p)
        q[it] = (rng.random(n) >= np.clip(p, 0, 0.9)).astype(int)
    q = pd.DataFrame(q)

    # 9.7 Defeito físico real e abertura de OS (suporte)
    falha_fisica = np.zeros(n, bool)
    falha_fisica |= (mo == I_SEMCON) & ~massiva & (rng.random(n) < np.where(cli_ont[cl] == 2, 0.60, 0.29))
    falha_fisica |= (mo == I_LENT) & (rng.random(n) < 0.07)
    falha_fisica |= org == "Reincidência técnica"
    diag_ok = q["diagnostico_correto"].to_numpy() == 1
    # Lentidão em Mossoró após maio é saturação de rede: visita não resolve
    saturacao = (mo == I_LENT) & (cli_cidade[cl] == I_MOSSORO) & (d >= D_MOSS + 20) & (rng.random(n) < 0.65)
    abre_os = np.where(diag_ok, falha_fisica | (saturacao & (rng.random(n) < 0.30)),
                       np.where(falha_fisica, rng.random(n) < 0.45, rng.random(n) < 0.38))
    abre_os &= humano & ((mo == I_SEMCON) | (mo == I_LENT) | (mo == NOMES_MOT.index("Wi-Fi e equipamentos")))
    abre_os |= humano & (mo == I_MUD)
    abre_os |= humano & (org == "Reincidência técnica")

    # 9.8 Transferência
    p_tr = np.where(humano, 0.06, 0.0) + np.where(q["procedimento_correto"] == 0, 0.08, 0) * humano
    p_tr += np.where(humano & (mo == NOMES_MOT.index("Pagamento não reconhecido")), 0.20, 0)
    transf = rng.random(n) < p_tr
    destino = np.where(transf, np.where(hab == "Financeiro", "Backoffice Financeiro",
                                        np.where(hab == "Suporte técnico", "Suporte N2", "Retenção N2")), "")

    # 9.9 Retenção (pedidos de cancelamento atendidos por humano)
    retido = np.zeros(n, bool)
    canc = humano & (mo == I_CANC)
    p_ret = ag_retencao[np.maximum(ag, 0)] * np.select(
        [su == "Mudança de cidade", su == "Insatisfação com o serviço", su == "Preço/concorrência"],
        [0.15, 0.9, 1.4], 0.75)
    retido[canc] = rng.random(canc.sum()) < p_ret[canc]
    for i in np.flatnonzero(canc & ~retido):
        c = cl[i]
        if cli_cancel[c] == GRANDE:
            cli_cancel[c] = d + int(rng.integers(1, 4))
            cli_motivo_cancel[c] = su[i]

    # 9.10 Ordens de serviço (campo)
    os_ids = np.full(n, "", dtype=object)
    for i in np.flatnonzero(abre_os):
        seq_os += 1
        c = cl[i]
        tipo = "Mudança de endereço" if mo[i] == I_MUD else "Reparo"
        abertura = int(tt[i])
        d_ag = proximo_util(d) if rng.random() < 0.6 else proximo_util(proximo_util(d))
        tec = escolher_tecnico(cli_cidade[c], rng.random() < 0.35)   # terceirizada ~35% das OS
        p_aus = 0.14 if d_ag < D_CONFIRMA else 0.055
        reag_emp = rng.random() < 0.06
        d_exec = proximo_util(d_ag) if reag_emp else d_ag
        status, resultado, causa = "Executada", "", ""
        if rng.random() < p_aus:
            status, resultado = "Improdutiva", "Cliente ausente"
        elif tipo == "Mudança de endereço":
            resultado, causa = "Serviço concluído", "Mudança de endereço"
        elif falha_fisica[i]:
            resultado = "Defeito corrigido"
            if cli_ont[c] == 2 and rng.random() < 0.6:
                causa = "ONT com defeito (troca)"
            else:
                causa = rng.choice(["Conector/emenda", "Drop rompido", "ONT com defeito (troca)",
                                    "Roteador do cliente", "Fonte da ONT"], p=[0.32, 0.28, 0.14, 0.14, 0.12])
        else:
            resultado, causa = "Sem defeito encontrado", "Nenhum (diagnóstico remoto possível)"
            if saturacao[i]:
                causa = "Nenhum (lentidão na rede da região)"
        hora_exec = int(rng.integers(8, 17))
        t_exec = d_exec * 86400 + hora_exec * 3600
        os_id = f"OS{seq_os:06d}"
        os_ids[i] = os_id
        os_blocos.append((os_id, os_ref[i], c, tipo, abertura, d_ag, t_exec, status, resultado,
                          causa, tec, bool(reag_emp)))
        # Reincidência técnica (problema volta em até 30 dias)
        if resultado == "Defeito corrigido":
            p_re = 0.05 + 0.09 * tec_terc[tec]
            if cli_ont[c] == 2 and causa != "ONT com defeito (troca)":
                p_re += 0.22
            if causa == "Conector/emenda" and tec_terc[tec]:
                p_re += 0.08
            if rng.random() < p_re:
                t_volta = t_exec + int(rng.integers(2, 30)) * 86400 + int(rng.integers(8, 21)) * 3600
                agendar([c], [I_SEMCON], ["Problema voltou após visita"], [t_volta],
                        "Reincidência técnica", [os_id])
        elif status == "Improdutiva" and rng.random() < 0.65:
            t_volta = t_exec + int(rng.uniform(0.2, 2.5) * 86400)
            agendar([c], [mo[i]], ["Reagendar visita (técnico não encontrou cliente)"], [t_volta],
                    "Rechamada", [os_id])

    # 9.11 Rechamada: o cliente volta em até 7 dias se o problema não foi resolvido
    p_re = np.select([mo == I_SEMCON, mo == I_LENT, mo == I_FAT, mo == I_CANC],
                     [0.10, 0.12, 0.05, 0.06], 0.07).astype(float)
    p_re += humano * ((q["solucao_definitiva"].to_numpy() == 0) * 0.10 +
                      (q["informacao_correta"].to_numpy() == 0) * 0.10 +
                      (q["diagnostico_correto"].to_numpy() == 0) * 0.12)
    p_re += transf * 0.05
    p_re += auto * np.where(mo == I_SEMCON, 0.35, np.where(mo == I_LENT, 0.35, 0.03))
    p_re += saturacao * 0.32
    p_re += massiva * np.where(auto, 0.05, 0.12)
    p_re = np.where(abre_os, 0.03, p_re)            # quem tem OS aberta espera a visita
    p_re = np.where(org == "Rechamada", p_re * 0.6, p_re)
    volta = rng.random(n) < np.clip(p_re, 0, 0.9)
    i_v = np.flatnonzero(volta & ~((mo == I_CANC) & ~retido))
    atraso = np.minimum(1800 + rng.exponential(1.6 * 86400, len(i_v)), 6.8 * 86400).astype(int)
    agendar(cl[i_v], mo[i_v], su[i_v], tt[i_v] + atraso, "Rechamada")

    blocos.append(pd.DataFrame({
        "t": tt, "cli": cl, "mot": mo, "submotivo": su, "origem": org, "id_evento": ev,
        "os_origem": os_ref, "canal": canal, "auto": auto, "ag": ag, "transferido": transf,
        "destino_transferencia": destino, "retido": retido, "abriu_os": abre_os,
        "id_os_aberta": os_ids, **{it: q[it].to_numpy() for it in ITENS}}))

# =============================================================================
# 10. TABELA DE ATENDIMENTOS
# =============================================================================
at = pd.concat(blocos, ignore_index=True).sort_values("t", kind="stable").reset_index(drop=True)
n = len(at)
at["data_hora"] = INICIO + pd.to_timedelta(at["t"], unit="s")
at["motivo"] = np.array(NOMES_MOT)[at["mot"]]
at["habilidade"] = HAB_MOT[at["mot"]]
at["id_cliente"] = cli_id[at["cli"]]
at["cidade"] = np.array(CIDADES)[cli_cidade[at["cli"]]]
at["plano"] = np.array(PLANOS)[cli_plano[at["cli"]]]
at["modelo_ont"] = np.array(ONTS)[cli_ont[at["cli"]]]
hum = ~at["auto"].to_numpy()
at["entrada"] = np.where(at["canal"] == "Voz", "URA", "Assistente virtual Caju")
at["atendido_por"] = np.where(hum, "Operador", np.where(at["canal"] == "Voz", "URA", "Assistente virtual"))
at["id_agente"] = np.where(hum, agentes["id_agente"].to_numpy()[at["ag"].clip(0)], "")

# Tempos: autoatendimento, fila (TME) e atendimento humano (TMA)
at["tempo_autoatendimento_seg"] = np.where(at["canal"] == "Voz", rng.integers(40, 150, n),
                                           rng.integers(60, 420, n))
carga = at[hum].groupby([at["data_hora"].dt.date, at["data_hora"].dt.hour, at["habilidade"]]).size()
media_carga = carga.groupby(level=2).transform("mean")
fator = (carga / media_carga).rename("fator")
chave = pd.MultiIndex.from_arrays([at["data_hora"].dt.date, at["data_hora"].dt.hour, at["habilidade"]])
f_carga = fator.reindex(chave).fillna(1).to_numpy()
tme_base = at["canal"].map({"Voz": 45, "WhatsApp": 140, "App": 120}).to_numpy()
at["tme_seg"] = np.where(hum, (tme_base * np.clip(f_carga, 0.4, 4) ** 2.2 * rng.lognormal(0, 0.5, n)).round(), 0).astype(int)
tma_mot = at["motivo"].map({m: v[2] for m, v in MOTIVOS.items()}).to_numpy()
casa_ag = (at["data_hora"] - agentes["data_admissao"].to_numpy()[at["ag"].clip(0)]).dt.days.to_numpy()
tma = tma_mot * at["canal"].map({"Voz": 1.0, "WhatsApp": 1.45, "App": 1.35}).to_numpy() \
    * np.where(casa_ag < 60, 1.15, 1.0) * rng.lognormal(0, 0.35, n)
tma = np.clip(tma, 60, 3600)
acw = tma * rng.uniform(0.08, 0.18, n)
hold = np.where(at["canal"] == "Voz", tma * rng.uniform(0.03, 0.12, n), 0)
at["tempo_conversa_seg"] = np.where(hum, (tma - acw - hold).round(), 0).astype(int)
at["tempo_espera_hold_seg"] = np.where(hum, hold.round(), 0).astype(int)
at["tempo_pos_atendimento_seg"] = np.where(hum, acw.round(), 0).astype(int)
at["tma_seg"] = at["tempo_conversa_seg"] + at["tempo_espera_hold_seg"] + at["tempo_pos_atendimento_seg"]

# Tabulação feita pelo operador (nem sempre reflete a realidade)
at["tabulacao"] = np.select(
    [~hum, at["transferido"], at["abriu_os"], (at["motivo"] == "Cancelamento") & at["retido"],
     (at["motivo"] == "Cancelamento") & ~at["retido"]],
    ["Resolvido no autoatendimento", "Transferido", "OS aberta",
     "Cliente retido", "Cancelamento efetivado"], "Resolvido no contato")
at["em_massiva"] = np.where(at["origem"] == "Massiva", "S", "N")
at["retencao"] = np.where(at["motivo"] == "Cancelamento",
                          np.where(hum, np.where(at["retido"], "Retido", "Não retido"), ""), "")

# Rechamada calculada: o mesmo cliente voltou em até 7 dias?
ordem = at.sort_values(["id_cliente", "t"], kind="stable")
prox = ordem.groupby("id_cliente")["t"].shift(-1)
ant = ordem.groupby("id_cliente")["t"].shift(1)
at.loc[ordem.index, "rechamada_7d"] = np.where((prox - ordem["t"]) <= 7 * 86400, "S", "N")
at.loc[ordem.index, "e_retorno"] = np.where((ordem["t"] - ant) <= 7 * 86400, "S", "N")

# CSAT (1 a 5) e taxa de resposta por canal
csat = rng.normal(4.25, 0.8, n)
csat -= at["transferido"] * 1.0
csat -= hum * (at["empatia"] == 0) * 0.6 + hum * (at["solucao_definitiva"] == 0) * 0.5
csat -= (at["tme_seg"] > 300) * 0.5 + (at["e_retorno"] == "S") * 0.6
csat -= (at["origem"] == "Reincidência técnica") * 0.8 + (at["em_massiva"] == "S") * 0.4
csat -= ((at["origem"] == "Massiva") & (at["canal"] != "Voz") & hum) * 0.4   # bot não avisou
responde = rng.random(n) < at["canal"].map({"Voz": 0.22, "WhatsApp": 0.38, "App": 0.40})
at["csat"] = pd.Series(np.where(responde, np.clip(np.round(csat), 1, 5), np.nan)).astype("Int64")

# Recorte do período e identificadores
at = at[at["data_hora"] <= FIM_ANALISE + pd.Timedelta(hours=23, minutes=59, seconds=59)].reset_index(drop=True)
n = len(at)
at.insert(0, "id_atendimento", [f"AT{i + 1:07d}" for i in range(n)])
seq = at.groupby(at["data_hora"].dt.date).cumcount() + 1
at.insert(1, "protocolo", at["data_hora"].dt.strftime("%Y%m%d") + (seq * 7 + 100000).astype(str))
for it in ITENS:                 # qualidade real fica escondida (só a monitoria enxerga)
    at[it] = np.where(at["atendido_por"] == "Operador", at[it], -1)
qualidade_real = at[ITENS].copy()
at["os_relacionada"] = np.where(at["id_os_aberta"] != "", at["id_os_aberta"], at["os_origem"])
atendimentos = at[[
    "id_atendimento", "protocolo", "data_hora", "id_cliente", "cidade", "plano", "modelo_ont",
    "canal", "entrada", "atendido_por", "habilidade", "id_agente", "motivo", "submotivo",
    "origem", "em_massiva", "id_evento", "tempo_autoatendimento_seg", "tme_seg",
    "tempo_conversa_seg", "tempo_espera_hold_seg", "tempo_pos_atendimento_seg", "tma_seg",
    "transferido", "destino_transferencia", "tabulacao", "retencao", "os_relacionada",
    "rechamada_7d", "e_retorno", "csat"]].copy()
atendimentos["transferido"] = np.where(atendimentos["transferido"], "S", "N")
import gc  # noqa: E402
del at, blocos
gc.collect()

# =============================================================================
# 11. ORDENS DE SERVIÇO
# =============================================================================
os_df = pd.DataFrame(os_blocos, columns=["id_os", "os_anterior", "cli", "tipo", "t_abertura",
                                         "d_agendada", "t_exec", "status", "resultado",
                                         "causa_encontrada", "tec", "reagendada_empresa"])
# OS de instalação das novas vendas
vendas = np.flatnonzero(cli_ativ >= 0)
inst = pd.DataFrame({
    "cli": vendas, "tipo": "Instalação",
    "t_abertura": (cli_ativ[vendas] - rng.integers(2, 8, len(vendas))) * 86400 + 10 * 3600,
    "d_agendada": cli_ativ[vendas], "t_exec": cli_ativ[vendas] * 86400 + rng.integers(8, 17, len(vendas)) * 3600,
    "status": "Executada", "resultado": "Serviço concluído", "causa_encontrada": "Instalação nova",
    "reagendada_empresa": False, "os_anterior": ""})
inst["tec"] = [escolher_tecnico(cli_cidade[c], bool(cli_inst[c])) for c in vendas]
inst["id_os"] = [f"OS{seq_os + k + 1:06d}" for k in range(len(inst))]
os_df = pd.concat([os_df, inst], ignore_index=True)
os_df = os_df[(os_df["t_abertura"] >= 0) & (os_df["t_abertura"] < (dia_idx(FIM_ANALISE) + 1) * 86400)].copy()
os_df["data_abertura"] = INICIO + pd.to_timedelta(os_df["t_abertura"], unit="s")
os_df["data_agendada"] = INICIO + pd.to_timedelta(os_df["d_agendada"], unit="D")
os_df["data_execucao"] = INICIO + pd.to_timedelta(os_df["t_exec"], unit="s")
horas = (os_df["t_exec"] - os_df["t_abertura"]) / 3600
os_df["horas_ate_atendimento"] = horas.round(1)
os_df["prazo_sla_h"] = os_df["tipo"].map({"Reparo": 48, "Mudança de endereço": 120, "Instalação": 168})
os_df["dentro_sla"] = np.where(horas <= os_df["prazo_sla_h"], "S", "N")
os_df["id_cliente"] = cli_id[os_df["cli"]]
os_df["cidade"] = np.array(CIDADES)[cli_cidade[os_df["cli"]]]
os_df["modelo_ont"] = np.array(ONTS)[cli_ont[os_df["cli"]]]
os_df["id_tecnico"] = tecnicos["id_tecnico"].to_numpy()[os_df["tec"]]
os_df["empresa_tecnico"] = tecnicos["empresa"].to_numpy()[os_df["tec"]]
os_df["confirmacao_agenda_whatsapp"] = np.where((os_df["tipo"] != "Instalação") & (os_df["d_agendada"] >= D_CONFIRMA), "S", "N")
os_df["reagendada_pela_empresa"] = np.where(os_df["reagendada_empresa"], "S", "N")
# Reincidência: novo reparo do mesmo cliente até 30 dias após um reparo executado
os_df = os_df.sort_values("t_abertura", kind="stable").reset_index(drop=True)
rep = os_df[os_df["tipo"] == "Reparo"].sort_values(["id_cliente", "t_abertura"], kind="stable")
prox_ab = rep.groupby("id_cliente")["t_abertura"].shift(-1)
os_df.loc[rep.index, "reincidencia_30d"] = np.where(
    (rep["status"] == "Executada") & ((prox_ab - rep["t_exec"]) <= 30 * 86400), "S", "N")
os_df["reincidencia_30d"] = os_df["reincidencia_30d"].fillna("")
ordens_servico = os_df[["id_os", "tipo", "id_cliente", "cidade", "modelo_ont", "data_abertura",
                        "data_agendada", "data_execucao", "horas_ate_atendimento", "prazo_sla_h",
                        "dentro_sla", "status", "resultado", "causa_encontrada", "id_tecnico",
                        "empresa_tecnico", "confirmacao_agenda_whatsapp",
                        "reagendada_pela_empresa", "reincidencia_30d", "os_anterior"]].rename(
    columns={"os_anterior": "os_que_originou"})
del os_df, os_blocos, inst, rep
gc.collect()

# =============================================================================
# 12. CLIENTES E EVENTOS (tabelas finais)
# =============================================================================
clientes = pd.DataFrame({
    "id_cliente": cli_id, "cidade": np.array(CIDADES)[cli_cidade],
    "uf": [UF.get(c, "CE") for c in np.array(CIDADES)[cli_cidade]],
    "plano": np.array(PLANOS)[cli_plano],
    "valor_mensal": [PRECO[p] for p in np.array(PLANOS)[cli_plano]],
    "data_ativacao": INICIO + pd.to_timedelta(cli_ativ, unit="D"),
    "modelo_ont": np.array(ONTS)[cli_ont], "instalado_por": np.array(INSTALADORAS)[cli_inst],
    "data_cancelamento": pd.Series(INICIO + pd.to_timedelta(np.minimum(cli_cancel, 400), unit="D")).where(
        cli_cancel <= dia_idx(FIM_ANALISE)),
    "motivo_cancelamento": np.where(cli_cancel <= dia_idx(FIM_ANALISE), cli_motivo_cancel, ""),
})
clientes = clientes[clientes["data_ativacao"] <= FIM_ANALISE]
clientes["status"] = np.where(clientes["data_cancelamento"].notna(), "Cancelado", "Ativo")

eventos_rede = pd.DataFrame([{
    "id_evento": e["id_evento"], "cidade": e["cidade"], "causa": e["causa"],
    "inicio": INICIO + pd.Timedelta(seconds=e["t_ini"]),
    "fim": INICIO + pd.Timedelta(seconds=e["t_fim"]),
    "duracao_h": round((e["t_fim"] - e["t_ini"]) / 3600, 1),
    "clientes_afetados": e.get("clientes_afetados", 0)} for e in eventos])

marcos = pd.DataFrame(MARCOS, columns=["data", "area", "descricao", "tipo"])
marcos["data"] = pd.to_datetime(marcos["data"])


# =============================================================================
# 13. MONITORIA E CALIBRAÇÃO
# =============================================================================
def avaliar(reais, monitor, erro=0.02):
    """Simula a nota de um avaliador. O leniente perdoa ~70% das falhas; o gabarito não erra."""
    notas = {}
    for it in ITENS:
        v = int(reais[it])
        if monitor != GABARITO:
            if rng.random() < erro:
                v = 1 - v
            if monitor == MONITOR_LENIENTE and v == 0 and rng.random() < 0.70:
                v = 1
        notas[it] = v
    notas["nota_final"] = sum(CHECKLIST[i] * notas[i] for i in ITENS)
    return notas


OBS = {"abertura": "Não fez a saudação padrão.", "identificacao": "Não validou o titular.",
       "sondagem": "Sondagem insuficiente.", "diagnostico_correto": "Diagnóstico remoto incompleto.",
       "procedimento_correto": "Não seguiu o procedimento.", "informacao_correta": "Informação incorreta ao cliente.",
       "empatia": "Faltou empatia.", "solucao_definitiva": "Não ofertou solução definitiva.",
       "encerramento": "Não fez o encerramento padrão."}

hum_idx = atendimentos.index[atendimentos["atendido_por"] == "Operador"]
atendimentos["mes"] = atendimentos["data_hora"].dt.strftime("%Y-%m")
critico = (atendimentos["transferido"] == "S") | (atendimentos["tma_seg"] > 900) | (atendimentos["retencao"] == "Não retido")
monit, amostra = [], []
for (agid, mes), g in atendimentos.loc[hum_idx, ["id_agente", "mes"]].groupby(["id_agente", "mes"]):
    crit = g.index[critico[g.index]]
    k_dir = min(3, len(crit))
    dirig = rng.choice(crit, k_dir, replace=False) if k_dir else np.array([], int)
    resto = g.index.difference(dirig)
    ale = rng.choice(resto, min(5, len(resto)), replace=False)
    amostra += [(i, "Direcionada") for i in dirig] + [(i, "Aleatória") for i in ale]
amostra.sort()
for k, (i, tipo) in enumerate(amostra):
    mon = MONITORES[int(rng.integers(0, 3))]
    notas = avaliar(qualidade_real.loc[i], mon)
    dm = atendimentos.at[i, "data_hora"].normalize() + pd.Timedelta(days=int(rng.integers(1, 5)))
    falhas = [OBS[it] for it in ITENS if notas[it] == 0]
    fb = rng.random() < 0.92
    monit.append({"id_monitoria": f"MO{k + 1:05d}", "id_atendimento": atendimentos.at[i, "id_atendimento"],
                  "data_monitoria": dm, "monitor": mon, "tipo_monitoria": tipo, **notas,
                  "qtd_itens_nao_conformes": len(falhas),
                  "observacao": " ".join(falhas) if falhas else "Atendimento dentro do padrão.",
                  "feedback_aplicado": "S" if fb else "N",
                  "data_feedback": dm + pd.Timedelta(days=int(rng.integers(0, 4))) if fb else pd.NaT,
                  "contestacao_operador": "S" if falhas and rng.random() < 0.06 else "N"})
monitorias = pd.DataFrame(monit)

# Calibração mensal: 8 contatos; cada monitor avalia duas vezes (rodadas 1 e 2,
# com 15 dias de intervalo) para medir repetibilidade e reprodutibilidade (MSA)
ja = set(i for i, _ in amostra)
calib = []
for mes, g in atendimentos.loc[hum_idx, ["mes"]].groupby("mes"):
    cand = [i for i in g.index if i not in ja]
    escolhidos = np.sort(rng.choice(cand, 8, replace=False))
    ult = pd.Timestamp(mes + "-01") + pd.offsets.MonthEnd(0)
    sessao = ult - pd.Timedelta(days=(ult.dayofweek - 4) % 7)
    for i in escolhidos:
        for av in MONITORES + [GABARITO]:
            for rodada in ([1, 2] if av != GABARITO else [1]):
                calib.append({"id_sessao": f"CAL-{mes}", "data_sessao": sessao, "rodada": rodada,
                              "id_atendimento": atendimentos.at[i, "id_atendimento"],
                              "avaliador": av, **avaliar(qualidade_real.loc[i], av)})
calibracao = pd.DataFrame(calib)

# =============================================================================
# 14. KPIs POR OPERADOR (semanal e mensal)
# =============================================================================
METAS = {"tma_seg": 600, "fcr_pct": 85.0, "csat_medio": 4.0, "nota_qualidade": 85.0,
         "absenteismo_pct": 5.0}
h = atendimentos.loc[
    atendimentos["atendido_por"] == "Operador",
    ["id_atendimento", "data_hora", "id_agente", "mes", "rechamada_7d", "transferido",
     "csat", "retencao", "os_relacionada", "habilidade", "tma_seg"],
].copy()
h["semana"] = h["data_hora"].dt.to_period("W-SUN").dt.start_time
ponto["mes"] = ponto["data"].dt.strftime("%Y-%m")
ponto["semana"] = ponto["data"].dt.to_period("W-SUN").dt.start_time
md = monitorias.merge(h[["id_atendimento", "id_agente", "mes", "semana"]], on="id_atendimento")


def kpis(per):
    a = h.assign(rech=h["rechamada_7d"] == "S", tr=h["transferido"] == "S",
                 csat=h["csat"].astype(float),
                 ret=np.where(h["retencao"] == "", np.nan, (h["retencao"] == "Retido").astype(float)),
                 os=(h["os_relacionada"] != "") & (h["habilidade"] == "Suporte técnico"))
    base = a.groupby(["id_agente", per]).agg(
        volume=("id_atendimento", "size"), tma_seg=("tma_seg", "mean"),
        pct_transferencia=("tr", "mean"), pct_rechamada_7d=("rech", "mean"),
        csat_medio=("csat", "mean"), csat_respostas=("csat", "count"),
        pct_retencao=("ret", "mean"), pct_os_abertas=("os", "mean"))
    p = ponto.assign(falta=ponto["presente"] == "N")
    pres = p.groupby(["id_agente", per]).agg(dias_escalados=("data", "size"),
                                            dias_trabalhados=("situacao", lambda s: (s == "Trabalhado").sum()),
                                            faltas=("falta", "sum"), aderencia_pct=("aderencia_pct", "mean"))
    q = md.groupby(["id_agente", per]).agg(monitorias=("id_monitoria", "size"),
                                           nota_qualidade=("nota_final", "mean"))
    r = pres.join(base, how="left").join(q, how="left").reset_index()
    for c in ["pct_transferencia", "pct_rechamada_7d", "pct_retencao", "pct_os_abertas"]:
        r[c] *= 100
    r["absenteismo_pct"] = r["faltas"] / r["dias_escalados"] * 100
    r["fcr_pct"] = 100 - r["pct_rechamada_7d"]
    r["volume_por_dia"] = r["volume"] / r["dias_trabalhados"].replace(0, np.nan)
    r[["volume", "monitorias", "csat_respostas"]] = r[["volume", "monitorias", "csat_respostas"]].fillna(0).astype(int)

    def meta(v, alvo, menor=False):
        ok = v <= alvo if menor else v >= alvo
        return np.where(v.isna(), "", np.where(ok, "S", "N"))
    r["meta_tma"] = meta(r["tma_seg"], METAS["tma_seg"], True)
    r["meta_fcr"] = meta(r["fcr_pct"], METAS["fcr_pct"])
    r["meta_csat"] = meta(r["csat_medio"], METAS["csat_medio"])
    r["meta_qualidade"] = meta(r["nota_qualidade"], METAS["nota_qualidade"])
    r["meta_absenteismo"] = meta(r["absenteismo_pct"], METAS["absenteismo_pct"], True)
    metas = ["meta_tma", "meta_fcr", "meta_csat", "meta_qualidade", "meta_absenteismo"]
    r["metas_atingidas"] = (r[metas] == "S").sum(axis=1)
    r = r.merge(agentes[["id_agente", "nome", "habilidade", "supervisor", "turno"]], on="id_agente")
    cols = ["id_agente", "nome", "habilidade", "supervisor", "turno", per, "dias_escalados",
            "dias_trabalhados", "absenteismo_pct", "aderencia_pct", "volume", "volume_por_dia",
            "tma_seg", "pct_transferencia", "pct_rechamada_7d", "fcr_pct", "csat_medio",
            "csat_respostas", "pct_retencao", "pct_os_abertas", "monitorias", "nota_qualidade"]
    r = r[cols + metas + ["metas_atingidas"]]
    num = r.select_dtypes("number").columns
    r[num] = r[num].round(2)
    return r.sort_values([per, "id_agente"], kind="stable").reset_index(drop=True)


kpi_semanal = kpis("semana").rename(columns={"semana": "semana_inicio"})
kpi_mensal = kpis("mes")
atendimentos = atendimentos.drop(columns="mes")
ponto = ponto.drop(columns=["mes", "semana"])
agentes_out = agentes.drop(columns="folga_semanal")
agentes_out["status"] = np.where(agentes_out["data_desligamento"].notna(), "Desligado", "Ativo")
agentes_out["site"] = SITE
hier["coordenador"] = coord_atend
equipe_qualidade = pd.DataFrame({"nome": MONITORES + [COORD_QUALIDADE],
                                 "funcao": ["Monitor(a) de qualidade"] * 3 + ["Coordenação de Qualidade (gabarito)"]})

# =============================================================================
# 15. DICIONÁRIO E GRAVAÇÃO
# =============================================================================
tabelas = {
    "clientes": clientes, "eventos_rede": eventos_rede, "hierarquia": hier,
    "agentes": agentes_out, "tecnicos": tecnicos, "equipe_qualidade": equipe_qualidade,
    "ponto_diario": ponto, "atendimentos": atendimentos, "ordens_servico": ordens_servico,
    "monitorias": monitorias, "calibracao": calibracao, "kpi_operador_semanal": kpi_semanal,
    "kpi_operador_mensal": kpi_mensal, "marcos_operacao": marcos,
}
DESC_TAB = {
    "clientes": "Base de clientes da Cajuí Fibra (ativos e cancelados no ano)",
    "eventos_rede": "Quedas massivas registradas pelo NOC",
    "hierarquia": "Supervisores por habilidade e turno",
    "agentes": "Operadores da central (inclui desligados e novatos)",
    "tecnicos": "Técnicos de campo (equipe própria e terceirizada)",
    "equipe_qualidade": "Monitores e coordenação de Qualidade",
    "ponto_diario": "Escala 6x1, presença, atrasos e aderência (WFM)",
    "atendimentos": "Um contato por linha: URA, assistente virtual ou operador",
    "ordens_servico": "Visitas técnicas: instalação, reparo e mudança de endereço",
    "monitorias": "8 avaliações por operador/mês (5 aleatórias + 3 direcionadas)",
    "calibracao": "Sessão mensal: 8 contatos, 3 monitores em 2 rodadas + gabarito",
    "kpi_operador_semanal": "Indicadores por operador e semana",
    "kpi_operador_mensal": "Indicadores por operador e mês, com metas",
    "marcos_operacao": "Mudanças e ações implantadas no ano (base para antes x depois)",
}
DESC_COL = {
    "rechamada_7d": "S = o mesmo cliente voltou em até 7 dias",
    "e_retorno": "S = este contato é retorno de outro nos 7 dias anteriores",
    "origem": "Espontâneo, Massiva, Rechamada ou Reincidência técnica",
    "entrada": "Porta de entrada: URA (voz) ou assistente virtual Caju (digital)",
    "atendido_por": "URA, Assistente virtual ou Operador",
    "tme_seg": "Tempo de espera na fila humana (s)", "tma_seg": "Conversa + hold + pós-atendimento (s)",
    "os_relacionada": "OS aberta neste contato ou OS que originou o retorno",
    "reincidencia_30d": "S = novo reparo do cliente até 30 dias após a visita",
    "dentro_sla": "S = executada dentro do prazo (reparo 48h, mudança 120h, instalação 168h)",
    "rodada": "1ª ou 2ª avaliação do mesmo contato pelo mesmo monitor",
    "nota_final": "Soma dos pesos dos itens conformes (0 a 100)",
    "fcr_pct": "100 - rechamada em 7 dias (%)", "csat": "Satisfação 1 a 5 (vazio = não respondeu)",
}
for it, p in CHECKLIST.items():
    DESC_COL[it] = f"Item do checklist (peso {p}): 1 = conforme, 0 = não conforme"
linhas = [("_aviso", "", "", "Empresa e dados 100% fictícios, gerados por src/gerar_dados.py (seed 42). LGPD.")]
for nt, df in tabelas.items():
    linhas.append((nt, "", "", DESC_TAB[nt]))
    for c in df.columns:
        tipo = ("data" if pd.api.types.is_datetime64_any_dtype(df[c]) else
                "número" if pd.api.types.is_numeric_dtype(df[c]) else "texto")
        linhas.append((nt, c, tipo, DESC_COL.get(c, "")))
tabelas["dicionario_dados"] = pd.DataFrame(linhas, columns=["tabela", "coluna", "tipo", "descricao"])


def texto_data(df):
    df = df.copy()
    for c in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[c]):
            v = df[c].dropna()
            com_hora = (v.dt.normalize() != v).any()
            df[c] = df[c].dt.strftime("%Y-%m-%d %H:%M:%S" if com_hora else "%Y-%m-%d")
    return df


for f in PASTA_DADOS.glob("*.csv"):
    f.unlink()
for nt, df in tabelas.items():
    texto_data(df).to_csv(PASTA_DADOS / f"{nt}.csv", index=False, encoding="utf-8")
db = PASTA_DADOS / "cx.db"
db.unlink(missing_ok=True)
with sqlite3.connect(db) as con:
    for nt, df in tabelas.items():
        texto_data(df).to_sql(nt, con, index=False)

# Planilha única (uma aba por tabela). Escrita linha a linha em modo de memória
# constante, porque a aba de atendimentos tem mais de 400 mil linhas.
import sys  # noqa: E402

import xlsxwriter  # noqa: E402

GERAR_EXCEL = "--sem-excel" not in sys.argv     # em PC mais lento: python src/gerar_dados.py --sem-excel
wb = xlsxwriter.Workbook(str(PASTA_DADOS / "base_cx_quality.xlsx"),
                         {"constant_memory": True, "nan_inf_to_errors": True})
f_cab = wb.add_format({"bold": True, "font_color": "#F1EEE8", "bg_color": "#302A24"})
f_data = wb.add_format({"num_format": "dd/mm/yyyy hh:mm"})
for nt in (["dicionario_dados"] + [t for t in tabelas if t != "dicionario_dados"]) if GERAR_EXCEL else []:
    df = tabelas[nt]
    ws = wb.add_worksheet(nt[:31])
    ws.freeze_panes(1, 0)
    for c, col in enumerate(df.columns):
        ws.set_column(c, c, min(max(len(col), 12) + 2, 50))
    ws.write_row(0, 0, list(df.columns), f_cab)
    eh_data = [pd.api.types.is_datetime64_any_dtype(df[c]) for c in df.columns]
    valores = df.astype(object).where(df.notna(), None).to_numpy()
    for r, linha in enumerate(valores, start=1):
        for c, v in enumerate(linha):
            if v is None:
                continue
            if eh_data[c]:
                ws.write_datetime(r, c, v.to_pydatetime(), f_data)
            else:
                ws.write(r, c, v.item() if hasattr(v, "item") else v)
wb.close()
if not GERAR_EXCEL:
    (PASTA_DADOS / "base_cx_quality.xlsx").unlink(missing_ok=True)

print("Cajuí Fibra - dados sintéticos gerados (seed %d)\n" % SEED)
for nt, df in tabelas.items():
    print(f"  {nt:<22} {len(df):>9,}")
print(f"\nPeríodo: {INICIO.date()} a {FIM_ANALISE.date()} | arquivos em {PASTA_DADOS}")
