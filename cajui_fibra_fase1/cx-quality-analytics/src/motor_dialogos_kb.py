"""
motor_dialogos_kb.py
--------------------
Motor de geração de atendimentos naturais e expressivos (Voz 0800, WhatsApp e Chat App)
conectado diretamente à árvore de decisão oficial da Base de Conhecimento (`kbCajuiDados.json`):
    - Percorre os nós reais (`nos`) de cada um dos 73 artigos da KB (inclusive saltos entre KBs);
    - Usa as falas oficiais por canal (`f` para Telefone/Chat, `w` para WhatsApp com pedido de foto);
    - Intercala ações explícitas nos sistemas da Cajuí (`[Sistema · IXC Provedor]`,
      `[Sistema · Painel NOC (Zabbix)]`, `[Sistema · Plataforma Cajuí Móvel]`,
      `[Sistema · Salesforce KB]`), permitindo ao monitor auditar exatamente o que o operador fez;
    - Gera respostas humanas realistas do cliente (envio de foto/comprovante no WhatsApp,
      ida até a caixinha, contagem de 30s, teste de site/vídeo, reações emocionais coerentes);
    - Gera timestamps orgânicos compatíveis com o TMA e canal (nunca espaçamento robótico igual);
    - Mantém coerência total em casos com falha operacional, Gap de KB ou NCG/Comitê.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

import pandas as pd

RAIZ_PROJETO = Path(__file__).resolve().parent.parent.parent.parent
KB_JSON_PATH = RAIZ_PROJETO / "kb_upgrade_planos" / "force-app" / "main" / "default" / "staticresources" / "kbCajuiDados.json"
ZIP_KB = RAIZ_PROJETO / "kb_upgrade_planos.zip"

_CACHE_KB_FULL: dict | None = None


def carregar_kb_completa() -> dict:
    global _CACHE_KB_FULL
    if _CACHE_KB_FULL is None:
        if KB_JSON_PATH.exists():
            raw = json.loads(KB_JSON_PATH.read_text(encoding="utf-8"))
        else:
            with zipfile.ZipFile(ZIP_KB) as z:
                raw = json.loads(z.read("force-app/main/default/staticresources/kbCajuiDados.json").decode("utf-8"))
        _CACHE_KB_FULL = {
            "kb_map": {k["id"]: k for k in raw.get("kb", [])},
            "sis": raw.get("sis", {}),
            "canais": raw.get("canais", {}),
        }
    return _CACHE_KB_FULL


def _reais(v: float) -> str:
    return f"R$ {v:.2f}".replace(".", ",")


def _saudacao(h: int) -> str:
    return "bom dia" if h < 12 else ("boa tarde" if h < 18 else "boa noite")


def _substituir_vars(txt: str, ctx: dict) -> str:
    if not txt:
        return ""
    mapa = {
        "{nome}": ctx["cli_p"],
        "[seu nome]": ctx["op"],
        "[nome]": ctx["cli_p"],
        "{prot}": ctx["prot"],
        "[número]": ctx["prot"],
        "{plano}": ctx["plano"],
        "{plano2}": "700 Mega" if ctx["plano"] == "500 Mega" else ("1 Giga" if ctx["plano"] == "700 Mega" else "1,5 Giga"),
        "{end}": ctx["endereco"],
        "[endereço]": ctx["endereco"],
        "{bairro}": ctx["bairro"],
        "{cidade}": ctx["cidade"],
        "{mod}": ctx["ont"],
        "{valor}": ctx["preco"],
        "[valor]": ctx["preco"],
        "{valor1}": ctx["preco"],
        "{valor2}": "R$ 89,90" if ctx["plano"] == "500 Mega" else ("R$ 99,90" if ctx["plano"] == "700 Mega" else "R$ 119,90"),
        "{cob}": "9,90",
        "{dobro}": "19,80",
        "{dif}": "10,00" if ctx["plano"] in ("500 Mega", "700 Mega") else "20,00",
        "{orig}": "Antivírus Cajuí",
        "{venc}": "10/12/2026",
        "[data]": ctx["data_retorno"],
        "[data ou hora]": f"{ctx['data_retorno']} às 14h",
        "[datas]": f"{ctx['data_retorno']} (manhã ou tarde)",
        "[dia]": ctx["data_retorno"],
        "[hora]": "14h",
        "[mês]": "novembro/2026",
        "[OS]": ctx["os_num"],
        "[dBm]": "-29,4 dBm",
        "[equipe]": "Suporte N2",
        "[área]": ctx["bairro"],
        "[código]": ctx["cod"],
        "[item]": "Antivírus Cajuí (R$ 9,90)",
        "[total]": ctx["preco"],
        "[novo total]": ctx["preco"],
        "[período]": "os dias sem sinal",
        "[tempo]": "48 horas",
        "[motivo]": "instabilidade na linha",
        "[benefício]": "desconto na fidelidade",
        "[documento]": ctx["cli_cpf"],
        "[dado novo]": "e-mail atualizado no cadastro",
        "[ação]": "registro completo no IXC",
        "[solução]": "ajuste concluído em sistema",
        "[fato]": "ocorrência registrada no histórico",
        "[origem]": "atendimento anterior",
        "[ponto]": "sala principal",
        "[distância]": "15 metros",
        "[etapa]": "análise técnica",
        "[situação]": "em tratamento prioritário",
        "[descrição]": "sinal fora do padrão e testes realizados",
        "[lista]": "os itens detalhados da fatura",
        "[o que foi feito]": "reinício orientado e validação de sinal",
        "[o que mudou ou não mudou]": "o sinal normalizou após o ajuste",
    }
    out = txt
    for k, v in mapa.items():
        if k in out:
            out = out.replace(k, v)
    return out


def _dividir_baloes(txt: str, canal: str) -> list[str]:
    partes = [p.strip() for p in re.split(r"\s+/\s+", txt) if p.strip()]
    if canal == "Voz" and len(partes) > 1:
        return [" ".join(partes)]
    return partes


def _abertura_cliente_por_kb(kb_id: str, kb_obj: dict, ctx: dict, canal: str, var_idx: int) -> list[str]:
    """Queixa natural e expressiva do cliente condizente com o artigo exato da KB."""
    bairro, cidade, plano, ont = ctx["bairro"], ctx["cidade"], ctx["plano"], ctx["ont"]
    eh_wpp = canal == "WhatsApp"
    saud = _saudacao(ctx["hora"])

    especificas = {
        "KB-010": [
            f"Oi {saud}, tô completamente sem internet aqui em casa no {bairro}, nada abre nem no celular nem na TV!",
            f"Ô {saud}, minha internet caiu do nada faz uns 20 minutos aqui em {cidade} e eu preciso trabalhar!",
        ],
        "KB-011": [
            f"Oi {saud}! A internet caiu aqui no {bairro} e minha vizinha acabou de falar no grupo que a dela também parou.",
            f"Alô {saud}, tô sem sinal aqui em {cidade} no {bairro}, parece que caiu na rua toda!",
        ],
        "KB-016": [
            f"Oi {saud}, a internet parou e a caixinha branca da fibra tá com uma luz vermelha piscando sem parar!",
            f"Tô sem internet aqui no {bairro} e tem uma luzinha vermelha acesa na caixinha {ont}.",
        ],
        "KB-017": [
            f"Oi {saud}, a internet não conecta e a luz PON da caixinha fica só piscando verde e não para firme.",
            f"Minha internet parou e a luz escrito PON aqui na {ont} tá piscando faz mais de meia hora.",
        ],
        "KB-018": [
            f"Oi {saud}, deu uma piscada na energia aqui no {bairro} e a caixinha da internet apagou tudo, não acende nenhuma luz!",
            f"Minha caixinha {ont} não liga de jeito nenhum, tá toda apagada na tomada.",
        ],
        "KB-019": [
            f"Oi {saud}! Minha internet cai e volta toda hora aqui no {bairro}, já derrubou duas reuniões minhas hoje!",
            f"Tô tendo queda direto na internet essa semana inteira, ela cai uns dois minutos e volta, impossível usar.",
        ],
        "KB-072": [
            f"Oi {saud}, as luzes da caixinha estão todas verdinhas normais, o celular conecta no Wi-Fi, mas nenhum site abre!",
            f"Tá mostrando conectado sem internet aqui em casa, mesmo com as luzes da {ont} todas acesas normais.",
        ],
        "KB-012": [
            f"Oi {saud}! Eu pago o plano de {plano}, mas à noite fica arrastando demais, vídeo trava tudo no {bairro}.",
            f"Minha internet tá muito lenta hoje, fui testar e não tá batendo nem metade dos {plano}.",
        ],
        "KB-013": [
            f"Oi {saud}, lá na sala o Wi-Fi voa, mas quando vou pro quarto dos fundos o sinal some quase todo!",
            f"Queria ver se tem jeito pro Wi-Fi pegar no quarto, porque perto da caixinha tá ótimo e no quarto cai.",
        ],
        "KB-015": [
            f"Oi {saud}, o técnico veio aqui semana passada, mexeu na caixinha {ont}, funcionou dois dias e voltou a cair tudo de novo!",
            f"Já é a segunda vez esse mês que dá defeito depois que o técnico veio aqui no {bairro}, tô bem cansado disso.",
        ],
        "KB-070": [
            f"Oi {saud}! Queria trocar a senha do meu Wi-Fi porque acho que tem vizinho usando minha rede.",
            f"Preciso mudar o nome e a senha do Wi-Fi da minha casa, pode me ajudar?",
        ],
        "KB-071": [
            f"Oi {saud}, aqui nos celulares a internet tá ótima, mas a Smart TV da sala não conecta no Wi-Fi de jeito nenhum.",
            f"Só o meu notebook do trabalho não entra no Wi-Fi, no resto da casa tá funcionando tudo certinho.",
        ],
        "KB-073": [
            f"Oi {saud}, a internet até abre site, mas quando entro em chamada de vídeo ou meu filho vai jogar, o ping dispara e trava.",
            f"Tô com muito travamento em reunião de vídeo no Zoom e Teams aqui em casa.",
        ],
        "KB-074": [
            f"Oi {saud}, o WhatsApp e o YouTube abrem normal, mas o aplicativo do banco e um site do trabalho não carregam de jeito nenhum.",
            f"Só um sistema específico que eu uso pra trabalhar não abre na minha internet da Cajuí.",
        ],
        "KB-020": [
            f"Oi {saud}, minha fatura vence essa semana e não chegou no meu e-mail, consegue me mandar a segunda via?",
            f"Preciso da segunda via da fatura desse mês com código PIX pra pagar agora.",
        ],
        "KB-021": [
            f"Oi {saud}! Eu já paguei minha fatura ontem pelo PIX e a internet continua bloqueada até agora!",
            f"Fiz o pagamento da fatura ontem à tarde, tô com o comprovante aqui e ainda não religaram meu sinal.",
        ],
        "KB-022": [
            f"Oi {saud}, minha internet foi suspensa porque atrasei a fatura, queria ver como desbloqueia ou paga hoje.",
            f"Minha internet bloqueou por atraso e eu consigo pagar amanhã, dá pra liberar em confiança?",
        ],
        "KB-023": [
            f"Oi {saud}, fiquei com duas faturas atrasadas porque apertei esse mês e queria negociar pra parcelar.",
            f"Quero ver as opções de parcelamento do valor em aberto pra colocar minha conta em dia.",
        ],
        "KB-024": [
            f"Oi {saud}! Veio uma cobrança de Chip Cajuí Móvel na minha fatura e eu nunca pedi chip nenhum!",
            f"Apareceu um valor de linha móvel no meu boleto, eu só contratei a fibra de {plano}!",
        ],
        "KB-025": [
            f"Oi {saud}! Minha fatura veio mais cara que os {ctx['preco']} combinados e tem um valor ali que eu não reconheço.",
            f"Tô olhando o boleto aqui e tem uma cobrança estranha de serviço extra que eu não contratei.",
        ],
        "KB-027": [
            f"Oi {saud}, eu pagava {ctx['preco']} certinho e esse mês a fatura veio bem mais alta, por quê?",
            f"Queria entender por que minha mensalidade aumentou esse mês sem eu mudar de plano.",
        ],
        "KB-028": [
            f"Oi {saud}, recebi um aviso de bloqueio no WhatsApp mas queria saber quantos dias tenho antes de cortar.",
            f"Como funciona esse prazo de redução de velocidade e bloqueio quando atrasa?",
        ],
        "KB-029": [
            f"Oi {saud}, acho que acabei pagando a fatura duas vezes sem querer — uma no boleto e outra no PIX!",
            f"Olhei o extrato do banco e descontou duas vezes a mensalidade da Cajuí esse mês.",
        ],
        "KB-049": [
            f"Oi {saud}, mudei a data que recebo meu salário e queria alterar o vencimento da fatura pro dia 15.",
            f"Consigo mudar o dia do vencimento do meu boleto aqui com você?",
        ],
        "KB-078": [
            f"Oi {saud}, tô com o Chip Cajuí Móvel no meu celular mas tá aparecendo 'Sem serviço' desde cedo, nem o 4G entra!",
            f"Ativei meu Chip Cajuí Móvel e ele fica sem sinal de internet móvel na rua.",
        ],
        "KB-085": [
            f"Oi {saud}, preciso de ajuda urgente! Acabei de perder meu celular com o Chip Cajuí Móvel e quero bloquear a linha agora!",
            f"Fui assaltado agora há pouco e levaram meu celular com o Chip Cajuí Móvel, precisa bloquear urgente!",
        ],
        "KB-031": [
            f"Oi {saud}, vi que a Cajuí agora tem Chip Cajuí Móvel e queria saber como funciona pra contratar junto da minha fibra.",
            f"Queria adicionar o Chip Cajuí Móvel no meu cadastro, quanto fica por mês?",
        ],
        "KB-030": [
            f"Oi {saud}! Quero contratar a internet da Cajuí aqui pro meu endereço no {bairro} em {cidade}.",
            f"Tô querendo colocar fibra da Cajuí em casa, tem cobertura na minha rua?",
        ],
        "KB-032": [
            f"Oi {saud}! Hoje tenho {plano}, mas aumentou bastante o uso aqui em casa e queria ver pra subir de velocidade.",
            f"Queria saber quanto fica pra fazer upgrade do meu plano de {plano} pra 700 Mega, 1 Giga ou 1,5 Giga.",
        ],
        "KB-041": [
            f"Oi {saud}, o orçamento apertou aqui em casa e queria ver se tem um plano mais em conta ou desconto pra eu continuar na Cajuí.",
            f"Tô pagando {ctx['preco']} e queria diminuir a mensalidade sem precisar cancelar.",
        ],
        "KB-043": [
            f"Oi {saud}, recebi uma mensagem que minha fidelidade tá acabando e queria ver como renovar mantendo o desconto.",
            f"Queria saber as condições pra renovar a fidelidade do meu plano de {plano}.",
        ],
        "KB-040": [
            f"Oi {saud}, quero solicitar o cancelamento do meu contrato de internet hoje, por favor.",
            f"Tô entrando em contato porque decidi cancelar minha assinatura da Cajuí.",
        ],
        "KB-044": [
            f"Oi {saud}, pedi pra cancelar e falaram de uma multa de fidelidade que eu não concordo porque o serviço deu problema!",
            f"Não concordo com essa multa de cancelamento que estão querendo cobrar no meu contrato.",
        ],
        "KB-042": [
            f"Oi {saud}, vou mudar de casa semana que vem aqui em {cidade} e quero transferir minha fibra pro endereço novo.",
            f"Preciso agendar mudança de endereço da minha internet pro bairro vizinho.",
        ],
        "KB-045": [
            f"Oi {saud}, vou viajar por dois meses e queria pausar minha internet temporariamente sem cancelar.",
            f"Tem como suspender temporariamente o plano durante minhas férias?",
        ],
        "KB-046": [
            f"Oi {saud}, preciso transferir a titularidade do contrato da internet pro nome da minha esposa.",
            f"Queria saber como faço pra trocar o titular da conta aqui na Cajuí.",
        ],
        "KB-035": [
            f"Oi {saud}, contratei a internet faz 4 dias pela internet e me arrependi, quero cancelar dentro dos 7 dias.",
            f"Quero exercer o direito de arrependimento porque instalei há menos de uma semana.",
        ],
        "KB-050": [
            f"Oi {saud}, já abri reclamação no Reclame Aqui porque ninguém resolveu meu caso na central!",
            f"Tô entrando em contato por causa da reclamação que registrei no consumidor.gov.br.",
        ],
        "KB-081": [
            f"Oi {saud}, tô reformando a sala e queria mudar a caixinha da fibra pra outra parede.",
            f"Preciso que um técnico venha mudar o ponto da caixinha de lugar aqui em casa.",
        ],
        "KB-086": [
            f"Oi {saud}, quais formas de pagamento vocês aceitam? Dá pra pagar com PIX ou cartão?",
            f"Queria saber se consigo colocar minha fatura no débito automático ou pagar no PIX.",
        ],
    }

    if kb_id in especificas:
        msg = especificas[kb_id][var_idx % len(especificas[kb_id])]
    else:
        titulo = kb_obj.get("titulo", "meu atendimento")
        msg = f"Oi {saud}, tô entrando em contato sobre: {titulo.lower()}."

    if eh_wpp:
        msg_limpa = re.sub(r"^(?:Oi|Ô|Alô)\s+(?:bom dia|boa tarde|boa noite)[,!.\s]*", "", msg, flags=re.IGNORECASE).strip()
        if msg_limpa:
            msg_limpa = msg_limpa[0].lower() + msg_limpa[1:]
        return [f"oi {saud} tudo bem?", msg_limpa or msg]
    return [msg]


def _resposta_cliente_no(kb_id: str, node: dict, escolha_label: str, canal: str, ctx: dict, var_idx: int) -> list[str]:
    """Gera fala natural e contextual do cliente respondendo à pergunta específica do nó da KB."""
    p = (node.get("p") or "").lower()
    lbl = (escolha_label or "").lower()
    eh_wpp = canal == "WhatsApp"
    ont = ctx["ont"]

    # Dobra no cabo de fibra (KB-016)
    if "dobra" in p or "amassado" in p:
        if "soltou" in p:
            if "sim" in lbl or "solt" in lbl:
                return ["Soltou facinho sim, desenrolei bem devagarinho sem puxar o cabo!"]
            return ["Tá bem preso atrás do armário, deixei quieto como você pediu pra não quebrar a fibra."]
        if "sim" in lbl or "dobr" in lbl or "solt" in lbl:
            return ["Peraí, olhei atrás do móvel e o fio tava meio dobrado perto da parede mesmo!"]
        return ["Acompanhei o fio todinho até a caixinha da parede, tá retinho, sem dobra nem amassado nenhum."]

    # Pedidos de foto / luzes da caixinha
    if "luzes" in p or "luz " in p or "cabinho" in p:
        if "vermelha" in lbl or "los" in lbl:
            if eh_wpp:
                return [
                    "perai que vou ali na sala tirar a foto",
                    "[Foto enviada: onts_luz_los_vermelha.jpg]",
                    "olha aí, essa luzinha escrito LOS tá vermelha piscando direto!",
                ]
            return ["Deixa eu chegar bem perto aqui da caixinha... ó, a de energia tá verde, mas tem uma luz vermelha piscando sem parar!"]
        if "pon" in p and ("parada" in lbl or "fixa" in lbl):
            return ["Opa! Esperei uns dois minutinhos aqui e a luz PON parou de piscar, ficou verdinha fixa!"]
        if "pon" in p and "piscando" in lbl:
            return ["Já desliguei, esperei e liguei de volta, mas a luz PON continua piscando verde sem firmar."]
        if "encaixado" in p:
            if eh_wpp:
                return [
                    "[Foto enviada: conector_fibra_ont.jpg]",
                    "dei uma conferida e empurrei de leve, tava meio frouxo atrás da caixinha!",
                ]
            return ["Olhei aqui atrás e o cabinho fino tava meio soltinho mesmo, empurrei de leve até encaixar direitinho."]
        if "todas" in lbl or "normal" in lbl or "verde" in lbl:
            if eh_wpp:
                return ["[Foto enviada: caixinha_luzes_verdes.jpg]", "estão todas verdinhas acesas normal, nenhuma vermelha."]
            return ["Tô olhando pra ela agora: Power verde, PON verde fixa, Wi-Fi verde... nenhuma luz vermelha."]
        if "apagada" in lbl or "nenhuma" in lbl:
            return ["Não tem nenhuma luz acesa nela, tá completamente morta."]

    if "apagou" in p:
        if "sim" in lbl or "apag" in lbl:
            return ["Desliguei os 30 segundos e liguei de novo... olha, apagou a luz vermelha e acendeu tudo verde!!"]
        return ["Fiz os 30 segundos certinho, liguei de volta, esperei uns 3 minutos mas a luz vermelha continuou piscando."]

    # Segurança elétrica / tomada
    if "cheiro de queimado" in p or "água" in p:
        if "tem" == lbl or "sim" in lbl:
            return ["Nossa, cheguei perto agora e tá com um cheirinho de queimado na fonte sim!"]
        return ["Não, tá sequinha e sem cheiro nenhum de queimado, só apagou mesmo."]
    if "tomada funciona" in p:
        if "funciona" in lbl:
            return ["Testei o carregador do meu celular nessa mesma tomada e funcionou normal, então a energia tá boa."]
        return ["Peraí, testei o ventilador na tomada e também não ligou, deve ter caído o disjuntor da sala!"]

    # Reinício 30s
    if "desligar e ligar" in p or "reinici" in p:
        if "voltou" in lbl or "subiu" in lbl or "sim" in lbl or "apareceu" in lbl or "parada" in lbl:
            if eh_wpp:
                return [
                    "beleza, tirei da tomada aqui... contando os 30 segundos",
                    "liguei de volta, esperei ela acender tudo...",
                    "opa!! voltou a funcionar aqui, já até chegou mensagem no celular!!",
                ]
            return ["Pronto, tirei da tomada, contei os trinta segundos e liguei de volta... deu uns dois minutinhos e olha, as luzes firmaram e voltou a carregar aqui no celular!"]
        if "não" in lbl or "continua" in lbl:
            if eh_wpp:
                return [
                    "tirei da tomada e esperei os 30s certinho",
                    "liguei de volta faz 3 minutos e continua do mesmo jeito, sem conectar",
                ]
            return ["Já fiz direitinho, contei os trinta segundos, esperei reiniciar tudo e infelizmente continuou do mesmo jeito."]

    # Wi-Fi no quarto / posição / 2.4 vs 5 GHz
    if "onde está a caixinha" in p or "armário" in p:
        return ["Ela fica dentro do rack fechado atrás da televisão lá na sala, bem no cantinho."]
    if "mudar o lugar" in p:
        return ["Coloquei ela em cima do rack agora, livre... deu uma melhoradinha, mas lá no fundo do quarto ainda cai um tracinho."]
    if "2.4" in p:
        if "ficou" in lbl or "sim" in lbl or "estável" in lbl:
            return ["Troquei aqui pro Wi-Fi sem o 5G e vim pro quarto testar — nossa, ficou cheio o sinal agora e o vídeo abriu direto!"]
        return ["Testei na 2.4 GHz lá no quarto, melhorou um pouco mas como tem duas paredes grossas ainda oscila."]

    # Chip Cajuí Móvel
    if "ativação foi pedida" in p:
        return ["Pedi a ativação ontem de manhã, então já passou de 24 horas faz tempo."]
    if "wi-fi desligado" in p:
        if "sim" in lbl or "abriu" in lbl or "foi" in lbl:
            return ["Desliguei o Wi-Fi aqui agora, abri o navegador no 4G e carregou na hora!"]
        return ["Desliguei o Wi-Fi e fica girando sem abrir nada no 4G."]
    if "aconteceu com o chip" in p:
        return ["Eu perdi o celular no ônibus hoje de manhã, tô morrendo de medo de acessarem meus bancos!"]
    if "titular confirmado" in p:
        return [f"Sou eu mesmo, o titular: {ctx['cli_full']}, CPF {ctx['cli_cpf']}, nascido em Fortaleza."]

    # Cobrança / Fatura / Pagamento
    if "qual valor" in p or "não reconhece" in p:
        return ["Tem um item aqui de R$ 29,90 de 'Serviço Adicional' nessa fatura de novembro que eu nunca autorizei!"]
    if "comprovante" in p or "pagou" in p:
        if eh_wpp:
            return [
                "paguei ontem às 16h pelo PIX do banco, perai que vou anexar",
                "[Comprovante enviado: comprovante_pix_cajui_nov26.pdf]",
                "consegue ver aí certinho?",
            ]
        return ["Paguei ontem por volta das quatro da tarde via PIX, o dinheiro já saiu da conta na hora!"]

    # Cancelamento / Motivo
    if "motivo" in p and kb_id in ("KB-040", "KB-041", "KB-044"):
        return ["Olha, eu até gosto do atendimento, mas esse mês o valor ficou pesado e também tive umas quedas à noite."]

    # Genérico contextual inteligente pela label escolhida
    if "não dá para testar" in lbl:
        return ["Agora eu tô no trabalho fora de casa, só chego hoje depois das 19h pra mexer na caixinha."]
    if any(w in lbl for w in ("sim", "está", "funciona", "voltou", "subiu", "existe", "aceita", "pagou")):
        return [f"Sim, conferi aqui e {lbl.lower()}."]
    if any(w in lbl for w in ("não", "continua", "sem ", "nunca")):
        return [f"Olhei aqui e {lbl.lower()}, continua igual."]
    return [f"Entendi! Sobre isso: {escolha_label}."]


def _escolher_ramo_no(node: dict, kb_id: str, ctx: dict, notas: dict, var_idx: int) -> tuple[str, str, str]:
    """Escolhe o próximo nó da árvore de decisão respeitando o contexto real (ONT VX-200, massiva, etc.)."""
    opcoes = node.get("o") or []
    if not opcoes:
        return "", "", ""

    sis_info = node.get("s")
    if sis_info:
        k = sis_info["k"]
        m = sis_info["m"]
        # Decisão coerente com dados reais do cliente
        val_key = next(iter(m.keys()))
        if k == "contrato":
            val_key = "bloqueado" if (kb_id in ("KB-021", "KB-022", "KB-028") and "bloqueado" in m) else ("ativo" if "ativo" in m else val_key)
        elif k == "queda":
            val_key = "sim" if (ctx["em_massiva"] == "S" or kb_id == "KB-011") and "sim" in m else ("nao" if "nao" in m else val_key)
        elif k == "os30":
            val_key = "sim" if (ctx["ont"] == "Velox VX-200" or kb_id == "KB-015") and "sim" in m else ("nao" if "nao" in m else val_key)
        elif k == "ont":
            if kb_id == "KB-016" and "los" in m:
                val_key = "los"
            elif kb_id == "KB-018" and "energia" in m:
                val_key = "energia"
            elif "online" in m:
                val_key = "online"
        elif k == "vx":
            val_key = "sim" if ctx["ont"] == "Velox VX-200" and "sim" in m else ("nao" if "nao" in m else val_key)
        elif k == "chipst":
            val_key = "sim" if "sim" in m else val_key
        elif k == "sessao":
            val_key = "nao" if (var_idx % 2 == 0 and "nao" in m) else ("sim" if "sim" in m else val_key)
        elif k == "itens":
            val_key = "extra" if "extra" in m else ("juros" if "juros" in m else val_key)
        elif k == "extra":
            val_key = "nao" if "nao" in m else val_key
        elif k == "juros":
            val_key = "nao" if (var_idx % 2 == 0 and "nao" in m) else ("sim" if "sim" in m else val_key)
        elif k == "regiao":
            val_key = "sim" if (ctx["cidade"] == "Mossoró" and "sim" in m) else ("nao" if "nao" in m else val_key)

        label_alvo = m.get(val_key, "")
        for lbl, dest in opcoes:
            if lbl == label_alvo:
                return lbl, dest, val_key
        return opcoes[0][0], opcoes[0][1], val_key

    # Nó de interação com o cliente: evita sair logo em "Não dá para testar agora" na maioria dos casos
    candidatas = [(lbl, dest) for lbl, dest in opcoes if dest != "nt"]
    if not candidatas:
        candidatas = opcoes
    if notas.get("solucao_definitiva", 1) == 1:
        # Prefere ramos que levam a resolução/OS concreta
        idx = var_idx % min(len(candidatas), 2)
    else:
        idx = (len(candidatas) - 1) if len(candidatas) > 1 else 0
    return candidatas[idx][0], candidatas[idx][1], ""


def _gerar_timestamps(turnos: list[tuple[str, str]], dt: pd.Timestamp, tma_seg: int, canal: str) -> str:
    """Distribui timestamps orgânicos (irregulares, realistas) respeitando o canal e o TMA real."""
    eh_voz = canal == "Voz"
    n = max(len(turnos), 1)
    alvo = max(tma_seg, 90 if n > 8 else 35)

    pesos = []
    for quem, txt in turnos:
        if quem == "Sistema":
            pesos.append(0.35)
        elif "30 segundos" in txt.lower() or "reinici" in txt.lower() or "foto enviada" in txt.lower():
            pesos.append(2.8)
        elif quem == "Operador" and len(txt) > 95:
            pesos.append(1.5)
        elif quem == "Cliente" and len(txt) < 35:
            pesos.append(0.55)
        else:
            pesos.append(1.0)

    soma_p = sum(pesos) or 1.0
    acum = 0.0
    linhas = []
    for i, ((quem, txt), p) in enumerate(zip(turnos, pesos)):
        t_cur = int(round((acum / soma_p) * alvo))
        acum += p
        if eh_voz:
            ts = f"[{t_cur // 60:02d}:{t_cur % 60:02d}]"
        else:
            ts = f"[{(dt + pd.Timedelta(seconds=t_cur)).strftime('%H:%M')}]"
        linhas.append(f"{ts} {quem}: {txt}")
    return "\n".join(linhas)


def gerar_transcricao_natural_kb(
    op_nome: str, canal: str, dt: pd.Timestamp, cli_sf: dict, kb_id: str,
    motivo: str, submotivo: str, prot: str, tma_seg: int, coberto_kb: bool,
    tema: str, gap_info: dict | None, notas: dict, pediu_csat: int,
    ncg_code: str, em_massiva: str, palitagem_sf: str, var_idx: int,
) -> tuple[str, str, str, str]:
    """
    Gera atendimento completo, expressivo e natural (Voz, WhatsApp ou App) usando
    a árvore oficial da KB (`kbCajuiDados.json`) + ações explícitas de sistema.
    """
    kb_data = carregar_kb_completa()
    kb_map, sis_map, canais_map = kb_data["kb_map"], kb_data["sis"], kb_data["canais"]
    eh_voz = canal == "Voz"
    eh_wpp = canal == "WhatsApp"
    eh_app = canal == "App"

    op = op_nome.split()[0] if op_nome else "Atendente"
    saud = _saudacao(dt.hour)
    data_ret = (dt + pd.Timedelta(days=1)).strftime("%d/%m/%Y")
    endereco = f"Rua das Palmeiras, {120 + (var_idx % 850)}, {cli_sf['bairro']}, {cli_sf['cidade']}/{cli_sf['uf']}"
    ctx = {
        "op": op,
        "hora": dt.hour,
        "cli_p": cli_sf["p"],
        "cli_full": cli_sf["nome"],
        "cli_cpf": cli_sf["cpf"],
        "cod": cli_sf["cod"],
        "cidade": cli_sf["cidade"],
        "bairro": cli_sf["bairro"],
        "endereco": endereco,
        "plano": cli_sf["plano"],
        "preco": _reais(cli_sf["vplano"]),
        "ont": cli_sf["mod"],
        "prot": prot,
        "os_num": f"OS-202611-{1000 + (var_idx % 8999)}",
        "data_retorno": data_ret,
        "em_massiva": em_massiva,
        "obg": "obrigado" if cli_sf["gen"] == "M" else "obrigada",
    }

    humor_ent = (
        "Irritado"
        if (motivo in ("Sem conexão", "Cancelamento", "Pagamento não reconhecido") or not coberto_kb or kb_id in ("KB-015", "KB-024", "KB-085"))
        else ("Ansioso" if motivo in ("Lentidão", "Desbloqueio em confiança") else "Neutro")
    )
    turnos: list[tuple[str, str]] = []

    # =========================================================================
    # 1) CENÁRIOS DE COMITÊ DISCIPLINAR / NCG (REALISTAS, COM CONTEXTO DE SISTEMA)
    # =========================================================================
    if ncg_code == "NCG-03":
        turnos = [
            ("Sistema", f"[Genesys Cloud CX] Chamada 0800 recebida · Protocolo {prot} · Áudio cliente ativo (-14 dBFS)"),
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi {op}, aqui é {ctx['cli_p']}, CPF {ctx['cli_cpf']}. Tô ligando porque quero cancelar minha internet e contestar uma cobrança que veio errada."),
            ("Sistema", f"[IXC Provedor] Cadastro localizado: {ctx['cod']} · {ctx['cli_full']} · {ctx['plano']} ({ctx['cidade']})"),
            ("Operador", "Alô? Alô? Não tô ouvindo ninguém..."),
            ("Cliente", "Alô! Eu tô aqui, tô te ouvindo perfeitamente! Alô?!"),
            ("Operador", "Alô, segunda tentativa... alô, terceira tentativa. Como não estou conseguindo comunicação, vou encerrar por falta de comunicação."),
            ("Cliente", "Ei, não desliga não, eu tô falando com você!!"),
            ("Sistema", "[Genesys Cloud CX / Salesforce Service Cloud] Chamada encerrada pelo operador · Tabulação registrada: \"Ligação muda\" (divergente do áudio)"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 95), canal), "Evasivo / Desvio de Fila", humor_ent, "Irritado"

    if ncg_code == "NCG-01":
        turnos = [
            ("Sistema", f"[Genesys Cloud CX] Chamada 0800 recebida · Protocolo {prot}"),
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Minha internet caiu pela terceira vez essa semana aqui em {ctx['cidade']}, isso é um absurdo!"),
            ("Sistema", f"[IXC Provedor] Contrato {ctx['cod']} aberto · Histórico aponta 2 OS nos últimos 30 dias"),
            ("Operador", "Tá, calma aí que eu vou olhar..."),
            ("Cliente", "Não vou ter calma nada, eu trabalho em home office, pago em dia todo mês e fico na mão!"),
            ("Cliente", "Alô? Alô?! Ele desligou na minha cara!"),
            ("Sistema", "[Genesys Cloud CX] Evento BYE originado pelo ramal do operador · Sem tentativa de retorno registrada"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 85), canal), "Impaciente / Ríspido", humor_ent, "Irritado"

    if ncg_code == "NCG-02":
        turnos = [
            ("Sistema", f"[Genesys Cloud CX] Chamada 0800 recebida · Protocolo {prot}"),
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"),
            ("Cliente", f"Oi, sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Quero resolver um erro na minha fatura do plano {ctx['plano']}."),
            ("Operador", "Só um instante na linha, não desliga."),
            ("Sistema", "[Genesys Cloud CX] Chamada colocada em mudo/espera por 364 segundos sem retorno ao cliente"),
            ("Cliente", "Alô? Já tem quatro minutos que ninguém fala nada... alô, tem alguém aí?"),
            ("Cliente", "Olha, seis minutos no mudo e ninguém voltou. Vou desligar e abrir reclamação na Anatel!"),
            ("Sistema", "[Genesys Cloud CX] Desconexão originada pelo cliente após abandono em espera"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 410), canal), "Evasivo / Desinteressado", humor_ent, "Frustrado"

    if ncg_code == "NCG-11":
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?" if eh_voz else f"Oi! Aqui é {op}, da Cajuí. Me conta o que está acontecendo."),
            ("Cliente", f"Oi, sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Minha internet tá parada e eu já tentei mexer aqui na caixinha {ctx['ont']}."),
            ("Sistema", f"[IXC Provedor] Cadastro {ctx['cod']} aberto · Sem consulta ao Painel NOC"),
            ("Operador", "Nossa, parabéns hein... você já conferiu pelo menos se o aparelho tá ligado na tomada? Porque sem energia realmente não faz milagre."),
            ("Cliente", "Você tá sendo irônico comigo? Eu tô pedindo suporte técnico, não piada!"),
            ("Operador", "Tô só perguntando o básico, né. Se não quiser ajuda, pode cancelar logo ué."),
            ("Cliente", "Quero o protocolo dessa conversa agora porque vou registrar reclamação contra esse atendimento!"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 180), canal), "Sarcástico / Irônico", humor_ent, "Irritado"

    if ncg_code == "NCG-12":
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. O que houve?"),
            ("Cliente", f"Sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Já é a segunda vez que ligo hoje e ninguém resolve essa porcaria de sinal aqui no {ctx['bairro']}!"),
            ("Sistema", f"[IXC Provedor] Contrato {ctx['cod']} localizado · Histórico com protocolo anterior há 3h"),
            ("Operador", "Olha aqui, não vem gritar comigo não, que eu não sou obrigado a aguentar desaforo de cliente chato! Se vira aí e liga pra outra operadora!"),
            ("Cliente", "Como é que é?! Quero falar com seu supervisor agora e quero a gravação dessa ligação!"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 140), canal), "Hostil / Agressivo", humor_ent, "Irritado"

    if ncg_code == "NCG-08":
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?" if eh_voz else f"Oi! Aqui é {op}, da Cajuí. Como posso te ajudar?"),
            ("Cliente", f"Oi, quero alterar o e-mail de cadastro e pegar a segunda via da fatura de {ctx['cli_p']}."),
            ("Sistema", f"[IXC Provedor] Cadastro {ctx['cod']} aberto pelo número de origem — SEM validação ativa do titular"),
            ("Operador", f"Deixa eu confirmar rapidinho: o nome é {ctx['cli_full']}, CPF {ctx['cli_cpf']}, mora no {ctx['bairro']}, correto?"),
            ("Cliente", "É... sim, correto."),
            ("Sistema", "[IXC Provedor] Dados cadastrais expostos verbalmente e alteração salva sem confirmação ativa (risco LGPD)"),
            ("Operador", f"Pronto, já alterei o e-mail e mandei a fatura do contrato pra você. Protocolo {prot}."),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 190), canal), "Calmo / Formal", "Neutro", "Satisfeito"

    if ncg_code == "NCG-09":
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?" if eh_voz else f"Oi! Aqui é {op}, da Cajuí. Me conta o que precisa."),
            ("Cliente", f"Oi {op}, sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Quero solicitar o cancelamento do meu contrato da Cajuí hoje."),
            ("Sistema", f"[IXC Provedor] Contrato {ctx['cod']} ({ctx['plano']}) consultado · 1 fatura em aberto ({ctx['preco']})"),
            ("Operador", "Entendi, mas olhei aqui no seu financeiro e tem uma fatura em aberto. O sistema não deixa cancelar com débito; você precisa pagar primeiro e só depois ligar em outro dia pra cancelar."),
            ("Cliente", "Espera aí, isso é contra a regra da Anatel! Vocês não podem me impedir de cancelar por causa de uma fatura em aberto!"),
            ("Operador", "Aqui é a regra, só cancelo quando estiver tudo quitado."),
            ("Cliente", "Pode anotar meu protocolo que eu vou abrir reclamação na Anatel hoje mesmo."),
            ("Sistema", "[Salesforce KB] Cancelamento não efetivado · Nenhuma oferta de cancelamento imediato registrada"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 240), canal), "Impaciente / Ríspido", humor_ent, "Irritado"

    if ncg_code == "NCG-06":
        turnos = [
            ("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?" if eh_voz else f"Oi! Aqui é {op}, da Cajuí. Em que posso ajudar?"),
            ("Cliente", f"Oi, sou {ctx['cli_full']}, CPF {ctx['cli_cpf']}. Queria só a segunda via da minha fatura de {ctx['preco']} porque não chegou no e-mail."),
            ("Sistema", f"[IXC Provedor] 2ª via enviada · Operador adicionou serviço 'Chip Cajuí Móvel' + upgrade '1 Giga' SEM solicitação"),
            ("Operador", "Já enviei a fatura e aproveitei pra incluir também o Chip Cajuí Móvel e subir seu plano pra 1 Giga, tá? Chega na próxima fatura."),
            ("Cliente", "Espera aí, eu não pedi chip nenhum nem plano maior! Cancela isso agora!"),
            ("Operador", "Fica tranquilo, é brinde do sistema, depois você testa. Tchau!"),
            ("Sistema", "[Plataforma Cajuí Móvel / IXC] Pedido comercial salvo sem aceite gravado ou confirmação escrita"),
        ]
        return _gerar_timestamps(turnos, dt, max(tma_seg, 210), canal), "Evasivo / Comercial Indevido", "Neutro", "Confuso"

    # =========================================================================
    # 2) ABERTURA + QUEIXA REALISTA (RESPEITANDO CANAL VOZ / WHATSAPP / APP)
    # =========================================================================
    kb_obj = kb_map.get(kb_id, {})
    if eh_voz:
        turnos.append(("Sistema", f"[Genesys Cloud CX] Chamada 0800 atendida em 9s · Protocolo {prot}"))
        if notas["abertura"] == 1:
            turnos.append(("Operador", f"Cajuí, {saud}! Aqui é {op}. Me conta: o que está acontecendo aí?"))
        else:
            turnos.append(("Operador", f"Alô, {saud}, pode falar o que precisa."))
    elif eh_wpp:
        turnos.append(("Sistema", f"[Blip · WhatsApp] Conversa transferida do Assistente Caju para fila humana · Protocolo {prot}"))
        if notas["abertura"] == 1:
            for m in _abertura_cliente_por_kb(kb_id, kb_obj, ctx, canal, var_idx) if coberto_kb else [f"oi {saud} tudo bem?", gap_info["fala_cliente_chat"]]:
                turnos.append(("Cliente", m))
            turnos.append(("Operador", f"Oi! Aqui é {op}, da Cajuí."))
            turnos.append(("Operador", "Já li sua mensagem aqui e vou te ajudar com isso agora!"))
        else:
            turnos.append(("Cliente", _abertura_cliente_por_kb(kb_id, kb_obj, ctx, canal, var_idx)[-1] if coberto_kb else gap_info["fala_cliente_chat"]))
            turnos.append(("Operador", "Oi, manda logo o CPF."))
    else:  # App (Chat)
        turnos.append(("Sistema", f"[Blip · Chat App Cajuí] Sessão iniciada · Cliente autenticado no app · Protocolo {prot}"))
        if notas["abertura"] == 1:
            turnos.append(("Operador", f"Oi, {ctx['cli_p']}! Sou {op}, da Cajuí."))
            turnos.append(("Operador", "Me conta o que está acontecendo que eu já tô com sua tela aberta aqui."))
        else:
            turnos.append(("Operador", "Oi, qual o problema?"))

    # Queixa inicial para Voz e App (no WhatsApp o cliente já abriu antes!)
    if not eh_wpp:
        if not coberto_kb and gap_info is not None:
            q_txt = gap_info["fala_cliente_voz"] if eh_voz else gap_info["fala_cliente_chat"]
            turnos.append(("Cliente", f"Oi {op}, aqui é {ctx['cli_p']}, de {ctx['cidade']}. {q_txt}"))
        else:
            for m in _abertura_cliente_por_kb(kb_id, kb_obj, ctx, canal, var_idx):
                turnos.append(("Cliente", m))

    # =========================================================================
    # 3) CONFIRMAÇÃO ATIVA DE IDENTIDADE (KB-001 / LGPD)
    # =========================================================================
    if notas["identificacao"] == 1:
        if eh_wpp:
            turnos.append(("Operador", "Pra eu abrir seu cadastro com segurança, me confirma seu nome completo e o CPF, por favor?"))
            turnos.append(("Cliente", f"{ctx['cli_full']}"))
            turnos.append(("Cliente", f"CPF {ctx['cli_cpf']}"))
        else:
            turnos.append(("Operador", "Pra eu localizar certinho seu cadastro com segurança, me confirma seu nome completo e o CPF, por favor?"))
            turnos.append(("Cliente", f"Claro, é {ctx['cli_full']}, CPF {ctx['cli_cpf']}."))
        turnos.append(("Sistema", f"[IXC Provedor] Cadastro validado (confirmação ativa): {ctx['cod']} · {ctx['plano']} ({ctx['preco']}) · ONT {ctx['ont']} · {ctx['bairro']}, {ctx['cidade']}"))
    else:
        turnos.append(("Operador", "Já puxei pelo número aqui mesmo, não precisa passar CPF não."))
        turnos.append(("Sistema", f"[IXC Provedor] Cadastro {ctx['cod']} aberto SEM validação ativa de titularidade"))

    # =========================================================================
    # 4) FLUXO FORA DA KB (GAP REALISTA PARA SCRUM / LSS)
    # =========================================================================
    if not coberto_kb and gap_info is not None:
        if notas["sondagem"] == 1:
            turnos.append(("Operador", "Entendi bem o que você precisa. Você já chegou a abrir algum protocolo sobre isso antes ou é a primeira vez?"))
            turnos.append(("Cliente", "Já tentei semana passada pelo chat e ninguém soube me dizer como funciona, preciso resolver isso hoje."))
        else:
            turnos.append(("Operador", "Tá, nem precisa olhar nada aí não, deixa eu ver aqui."))

        turnos.append(("Sistema", f"[Salesforce KB] Busca realizada: \"{gap_info['titulo']}\" → 0 artigos publicados (Gap {gap_info['kb_id']})"))
        if eh_wpp:
            turnos.append(("Operador", "Me dá uns 3 minutinhos que tô consultando o procedimento certinho aqui e já te chamo."))
            turnos.append(("Cliente", "beleza, fico aguardando aqui"))
        elif eh_voz:
            turnos.append(("Operador", "Só um segundinho na linha enquanto eu confirmo a regra exata aqui na nossa base pra não te passar nada errado..."))
            turnos.append(("Cliente", "Tá bom, eu espero."))

        turnos.append(("Operador", gap_info["fala_busca_operador"]))
        turnos.append(("Cliente", "Poxa, complicado isso... eu sou cliente há tempo e vocês não têm um fluxo pronto pra resolver?"))

        if notas["empatia"] == 1:
            turnos.append(("Operador", f"Te entendo totalmente, {ctx['cli_p']}, realmente é chato ficar sem resposta na hora. Vou fazer o máximo pra destravar isso certinho pra você."))
            tom = "Empático / Resoluto"
        else:
            turnos.append(("Operador", "Olha, eu só trabalho aqui, o sistema é assim mesmo e não tem o que eu fazer."))
            tom = "Impaciente / Ríspido"

        if notas["procedimento_correto"] == 1:
            turnos.append(("Sistema", f"[IXC Provedor + Salesforce KB] Chamado escalonado ao N2 ({gap_info['setor']}) + Sugestão de Melhoria de KB registrada ({gap_info['kb_id']})"))
            turnos.append(("Operador", "Já anotei todo o seu histórico certinho e abri o encaminhamento direto pro setor especialista — assim você não precisa repetir nada. O retorno vem em até 1 dia útil."))
        else:
            turnos.append(("Sistema", "[IXC Provedor] Transferência cega sem histórico e sem registro de Melhoria de KB"))
            turnos.append(("Operador", "Vou ter que transferir você pra outra fila porque aqui não consigo mexer, aguarda."))

        if notas["informacao_correta"] == 0:
            turnos.append(("Operador", "Pode ficar tranquilo que hoje em até duas horas garantido tá tudo liberado."))

        if notas["solucao_definitiva"] == 1:
            turnos.append(("Operador", "Deixei tudo registrado no seu protocolo e o time especialista te chama no WhatsApp. Ficou alguma dúvida?"))
            turnos.append(("Cliente", "Tudo bem, fico no aguardo do retorno deles então."))
            humor_sai = "Indiferente" if notas["empatia"] == 1 else "Frustrado"
        else:
            turnos.append(("Operador", "Aguarda até amanhã e se continuar ruim você liga de novo pra abrir outro chamado, tá?"))
            turnos.append(("Cliente", "Tá bom então, que desgaste..."))
            humor_sai = "Frustrado"

    # =========================================================================
    # 5) FLUXO REAL PERCORRENDO A ÁRVORE DE DECISÃO DA KB (`kbCajuiDados.json`)
    # =========================================================================
    else:
        tom = "Empático / Resoluto" if notas["empatia"] == 1 else "Impaciente / Ríspido"
        if notas["empatia"] == 0:
            turnos.append(("Operador", "Olha, eu só trabalho aqui, o sistema é assim mesmo e não tem o que eu fazer."))

        # Caso com falha real de diagnóstico (coerente — pula testes!)
        if notas["diagnostico_correto"] == 0:
            if notas["sondagem"] == 0:
                turnos.append(("Operador", "Tá, nem precisa olhar nada aí não, deixa comigo."))
            turnos.append(("Sistema", f"[IXC Provedor] Operador consultou apenas status resumido — pulou diagnóstico de {kb_id} ({kb_obj.get('titulo', motivo)})"))
            if tema == "intermitente":
                turnos.append(("Operador", "Olhei aqui e agora tá online, então tá tudo certinho, não precisa olhar histórico."))
            else:
                turnos.append(("Operador", "Vou abrir logo uma visita técnica pra ir alguém olhar aí amanhã, nem precisa testar nada no sistema não."))
            turnos.append(("Cliente", "Mas você nem testou o sinal ou a caixinha daqui comigo? Vai vir técnico à toa se for configuração!"))
            if notas["procedimento_correto"] == 0:
                turnos.append(("Operador", "Vou ter que transferir você pra outra fila porque aqui não consigo mexer, aguarda."))
            if notas["informacao_correta"] == 0:
                turnos.append(("Operador", "E olha, subindo pra 1 Giga por setenta e nove e noventa o Wi-Fi chega forte em todos os quartos!"))
            if notas["solucao_definitiva"] == 0:
                turnos.append(("Operador", "Aguarda até amanhã e se continuar ruim você liga de novo pra abrir outro chamado, tá?"))
                turnos.append(("Cliente", "Tá bom então..."))
                humor_sai = "Frustrado"
            else:
                turnos.append(("Operador", "Deixei a visita anotada no sistema, você acompanha pelo WhatsApp."))
                turnos.append(("Cliente", "Tá certo, espero que resolva."))
                humor_sai = "Indiferente"
        else:
            # CAMINHADA REAL NA ÁRVORE DA KB (nó `a` -> nós intermediários -> nó terminal `r`)
            cur_kb_id = kb_id if kb_id in kb_map else "KB-010"
            cur_kb = kb_map[cur_kb_id]
            cur_node_id = "a"
            passos_feitos = 0
            visitados = set()
            terminal_node = None

            while cur_node_id and passos_feitos < 7:
                chave_v = (cur_kb_id, cur_node_id)
                if chave_v in visitados:
                    break
                visitados.add(chave_v)
                node = cur_kb.get("nos", {}).get(cur_node_id)
                if not node:
                    break

                # Se for nó terminal (`r` preenchido)
                if node.get("r"):
                    terminal_node = node
                    # Ações reais executadas no sistema
                    acoes = node.get("a") or []
                    if acoes:
                        resumo_acoes = _substituir_vars(" | ".join(acoes[:3]), ctx)
                        turnos.append(("Sistema", f"[IXC Provedor / Operação] {resumo_acoes}"))

                    # Fala terminal da KB
                    raw_f = node.get("w") if (eh_wpp and node.get("w")) else node.get("f", "")
                    if raw_f:
                        for b in _dividir_baloes(_substituir_vars(raw_f, ctx), canal):
                            turnos.append(("Operador", b))
                    if node.get("z"):
                        turnos.append(("Operador", f"Prazo oficial combinado: {_substituir_vars(node['z'], ctx)}"))

                    # Se houver encadeamento ("seg": "KB-014") para abrir visita técnica
                    if node.get("seg") and node["seg"] in kb_map and cur_kb_id != node["seg"]:
                        cur_kb_id = node["seg"]
                        cur_kb = kb_map[cur_kb_id]
                        cur_node_id = "a"
                        passos_feitos += 1
                        continue
                    break

                # Nó intermediário (consulta de sistema OU interação com cliente)
                raw_f = node.get("w") if (eh_wpp and node.get("w")) else node.get("f", "")
                if eh_app and "/" in raw_f and node.get("q") == "cli":
                    # No Chat do App, a KB recomenda passos curtos/numerados
                    partes = _dividir_baloes(_substituir_vars(raw_f, ctx), "WhatsApp")
                    for idx_p, b in enumerate(partes, 1):
                        turnos.append(("Operador", f"{idx_p}. {b}" if len(partes) > 1 else b))
                elif raw_f:
                    for b in _dividir_baloes(_substituir_vars(raw_f, ctx), canal):
                        turnos.append(("Operador", b))

                escolha_lbl, prox, sis_val_key = _escolher_ramo_no(node, cur_kb_id, ctx, notas, var_idx + passos_feitos)

                # Log explícito da consulta no sistema quando q == "sis"
                if node.get("s"):
                    sk = node["s"]["k"]
                    s_obj = sis_map.get(sk, {})
                    s_tela = s_obj.get("s", "IXC Provedor")
                    s_nome = s_obj.get("n", sk)
                    s_leitura = _substituir_vars(s_obj.get("v", {}).get(sis_val_key, escolha_lbl), ctx)
                    turnos.append(("Sistema", f"[{s_tela}] {s_nome}: {s_leitura}"))
                    # Se o cliente está no telefone durante várias checagens, dá um breve retorno humano
                    if eh_voz and passos_feitos == 1:
                        turnos.append(("Cliente", "Tá bom, fico aqui na linha aguardando você olhar."))
                elif node.get("q") == "cli":
                    for resp_cli in _resposta_cliente_no(cur_kb_id, node, escolha_lbl, canal, ctx, var_idx + passos_feitos):
                        turnos.append(("Cliente", resp_cli))

                # Próximo nó (pode pular para outra KB!)
                if prox.startswith("KB-") and prox in kb_map:
                    cur_kb_id = prox
                    cur_kb = kb_map[cur_kb_id]
                    cur_node_id = "a"
                else:
                    cur_node_id = prox
                passos_feitos += 1

            # Reforço de procedimento / informação incorreta se sorteada na matriz de erro
            if notas["procedimento_correto"] == 0:
                turnos.append(("Operador", "Vou ter que transferir você pra outra fila porque aqui não consigo mexer, aguarda."))
            if notas["informacao_correta"] == 0:
                turnos.append(("Operador", "Ah, e subindo pra 1 Giga por setenta e nove e noventa o Wi-Fi chega forte em todos os quartos!"))

            # Confirmação final contextualizada (teste de navegação SOMENTE quando resolveu sinal/internet/chip!)
            eh_suporte_resolvido = (cur_kb.get("g") in ("net", "wifi", "chip")) and ((terminal_node or {}).get("r") == "res")
            ja_pediu_video = any("abre um vídeo" in t.lower() or "abre um site" in t.lower() for q, t in turnos[-4:] if q == "Operador")

            if notas["solucao_definitiva"] == 1:
                if eh_suporte_resolvido:
                    if not ja_pediu_video:
                        if eh_wpp:
                            turnos.append(("Operador", "Consegue abrir um vídeo ou um site aí rapidinho só pra gente encerrar com certeza que ficou 100%?"))
                        elif eh_app:
                            turnos.append(("Operador", "Conseguiu testar a navegação aí no aparelho? Tudo certo para eu encerrar o chat?"))
                        else:
                            turnos.append(("Operador", "Faz um teste rapidinho abrindo um vídeo ou um site aí enquanto eu fico na linha, só pra eu encerrar com certeza?"))
                    if eh_wpp:
                        turnos.append(("Cliente", "perai testando agora..."))
                        turnos.append(("Cliente", "abriu o YouTube e o banco lisinho!! tudo certinho agora"))
                    elif eh_app:
                        turnos.append(("Cliente", "Testei sim, abriu tudo direitinho! Pode encerrar."))
                    else:
                        turnos.append(("Cliente", "Tô abrindo aqui agora... olha, carregou na hora! Ficou perfeito agora, viu."))
                elif cur_kb.get("g") in ("cob", "pag"):
                    if eh_wpp:
                        turnos.append(("Cliente", "prefiro o desconto na próxima fatura mesmo! ficou tudo bem explicado"))
                    else:
                        turnos.append(("Cliente", "Prefiro o desconto direto na próxima fatura mesmo, obrigado por conferir tudo direitinho!"))
                elif (terminal_node or {}).get("r") in ("os", "info") or cur_kb_id == "KB-014":
                    turnos.append(("Operador", f"Deixei a ordem de serviço {ctx['os_num']} certinha com todas as anotações dos testes que fizemos, e você recebe a confirmação da visita no WhatsApp na véspera. Ficou alguma dúvida?"))
                    turnos.append(("Cliente", "Ficou super claro! Vou ficar de olho no WhatsApp pra confirmar a visita do técnico."))
                else:
                    turnos.append(("Operador", "Deixei tudo registrado certinho no seu protocolo com o prazo combinado. Ficou alguma dúvida que eu ainda possa esclarecer?"))
                    turnos.append(("Cliente", "Tudo certinho agora, ficou bem claro!"))
                humor_sai = "Satisfeito" if notas["empatia"] == 1 else "Indiferente"
            else:
                turnos.append(("Operador", "Aguarda até amanhã e se continuar ruim você liga de novo pra abrir outro chamado, tá?"))
                turnos.append(("Cliente", "Poxa, tá bom então... espero que não dê mais dor de cabeça."))
                humor_sai = "Frustrado"

            # Registro explícito de palitagem no Salesforce KB
            tab_oficial = (terminal_node or {}).get("tab") or "Atendimento concluído"
            if palitagem_sf == "Correta":
                turnos.append(("Sistema", f"[Salesforce KB] Registro salvo · Protocolo {prot} · Tabulação: \"{tab_oficial}\" ({cur_kb_id})"))
            elif palitagem_sf == "Incorreta":
                turnos.append(("Sistema", f"[Salesforce KB] Tabulação divergente registrada: \"Orientação geral\" (esperado: \"{tab_oficial}\")"))
            else:
                turnos.append(("Sistema", "[Salesforce KB] Alerta: atendimento encerrado sem palitagem registrada (Ausente)"))

    # =========================================================================
    # 6) ENCERRAMENTO + CONVITE EXPLÍCITO AO CSAT (1 A 5)
    # =========================================================================
    if notas["encerramento"] == 1:
        if eh_voz:
            csat_msg = (
                " Antes de desligar, vai tocar uma pesquisa rápida de 1 a 5 pra você avaliar o meu atendimento — se puder responder, ajuda demais!"
                if pediu_csat == 1
                else ""
            )
            turnos.append(("Operador", f"Resolvido, então! Seu protocolo é {prot}.{csat_msg} Obrigado pela paciência, {ctx['cli_p']}. Precisando, é só chamar."))
            turnos.append(("Cliente", f"Muito {ctx['obg']}, {op}! Bom trabalho pra você, tchau."))
        elif eh_wpp:
            turnos.append(("Operador", f"Prontinho, {ctx['cli_p']}! Seu protocolo é {prot}."))
            if pediu_csat == 1:
                turnos.append(("Operador", "Vai aparecer uma pesquisa rápida de 1 a 5 aqui no chat pra você avaliar meu atendimento — se puder responder, eu agradeço muito!"))
            turnos.append(("Operador", "Precisando, é só mandar mensagem."))
            turnos.append(("Cliente", f"valeu demais {op}, muito {ctx['obg']}!!"))
        else:  # App
            turnos.append(("Operador", f"Tudo certo, {ctx['cli_p']}! O seu protocolo é {prot} e deixei o resumo aqui na conversa."))
            if pediu_csat == 1:
                turnos.append(("Operador", "Ao fechar o chat vai aparecer uma pesquisa rápida de 1 a 5 para avaliar meu atendimento — se puder responder, ajuda muito!"))
            turnos.append(("Operador", "Precisando, é só chamar por aqui."))
            turnos.append(("Cliente", f"Show, {ctx['obg']}!"))
    else:
        turnos.append(("Operador", "Então tá certo, tchau!"))

    return _gerar_timestamps(turnos, dt, tma_seg, canal), tom, humor_ent, humor_sai
