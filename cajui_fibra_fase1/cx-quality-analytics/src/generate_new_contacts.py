"""
generate_new_contacts.py
------------------------
Generates a fresh, realistic pack of 12 ready-to-monitor contacts aligned 100% to the
newest Cajuí Fibra & Cajuí Móvel baseline:
  - Official plans from `kbCajuiPlanos.js`: 500M (R$ 79,90), 700M (R$ 89,90), 1G (R$ 99,90), 1,5G (R$ 119,90)
  - Official Cajuí Móvel add-ons: 10 GB (+R$ 29,90), 25 GB (+R$ 39,90), 40 GB (+R$ 49,90), 100 GB (+R$ 79,90)
  - Official systems stack: Genesys Cloud CX, Salesforce Service Cloud, Blip, Olos, IXC Provedor, Zabbix
  - Real agents from `funcionarios_cajui.csv` (diverse Brazilian names)
  - Real clients from `kb_upgrade_planos/.../kbCajuiDados.json`
  - All 8 Portal Scorecards covered (6 real multi-voice `.wav` audio files + 6 expressive `.txt` digital chats)

Output folder:
    cajui_fibra_fase1/cx-quality-analytics/data/amostras_monitoria/novos_contatos/
"""

from __future__ import annotations

import asyncio
import csv
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
ROSTER_CSV = WORKSPACE_ROOT / "funcionarios_cajui.csv"
OUT_DIR = DATA_DIR / "amostras_monitoria" / "novos_contatos"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def load_agents_by_id() -> dict[str, dict]:
    with ROSTER_CSV.open("r", encoding="utf-8-sig") as f:
        return {row["id_funcionario"]: row for row in csv.DictReader(f)}


def mp3_to_pcm(mp3_path: Path, sample_rate: int = 8000) -> bytes:
    cmd = [
        FFMPEG, "-y", "-i", str(mp3_path),
        "-af", "highpass=f=260,lowpass=f=3600",
        "-ar", str(sample_rate), "-ac", "1", "-f", "s16le", "pipe:1",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    return res.stdout


def silence_pcm(seconds: float, sample_rate: int = 8000) -> bytes:
    n_samples = int(sample_rate * seconds)
    rng = np.random.default_rng(n_samples)
    noise = rng.integers(-16, 17, size=n_samples, dtype=np.int16)
    return noise.tobytes()


async def synthesize_turn(text: str, voice: str, rate: str, pitch: str, out_mp3: Path) -> None:
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch)
            await comm.save(str(out_mp3))
            return
        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(1.2 * (attempt + 1))


async def build_wav_contact(spec: dict, out_path: Path, sample_rate: int = 8000) -> None:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        pcm_blocks = [silence_pcm(0.45, sample_rate)]
        for idx, turn in enumerate(spec["turns"]):
            speaker, text = turn[0], turn[1]
            pause_after = turn[2] if len(turn) > 2 else 0.55
            if speaker == "Silence":
                pcm_blocks.append(silence_pcm(float(text), sample_rate))
                continue
            voice = spec["voice_agent"] if speaker == "Operador" else spec["voice_client"]
            rate = spec.get("rate_agent", "+2%") if speaker == "Operador" else spec.get("rate_client", "+0%")
            pitch = spec.get("pitch_agent", "+0Hz") if speaker == "Operador" else spec.get("pitch_client", "+0Hz")
            mp3_file = td_path / f"t{idx:02d}.mp3"
            await synthesize_turn(text, voice, rate, pitch, mp3_file)
            pcm_blocks.append(mp3_to_pcm(mp3_file, sample_rate))
            pcm_blocks.append(silence_pcm(pause_after, sample_rate))
        pcm_blocks.append(silence_pcm(0.4, sample_rate))
        raw_pcm = b"".join(pcm_blocks)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(raw_pcm)


def build_voice_specs(agents: dict[str, dict]) -> list[dict]:
    ag1 = agents["AG001"]  # Maria Eduarda Silva Santos (Suporte)
    ag2 = agents["AG003"]  # Jéssica Ferreira Lima (Suporte)
    ag3 = agents["AG140"]  # Vendas
    ag4 = agents["AG175"]  # Retenção
    ag5 = agents["AG012"]  # José Carlos Lopes Tavares (Suporte)
    ag6 = agents["AG105"]  # Financeiro

    return [
        {
            "filename": "01_SC-VOICE_Voz_SemSinal_500M_Conforme.wav",
            "scorecard": "SC-VOICE",
            "channel": "Voz",
            "product": "Cajuí Fibra · 500 Mega (R$ 79,90)",
            "agent": ag1,
            "client": "Adriano Vinícius Lacerda Nascimento (CLI100097 · Fortaleza/CE)",
            "protocol": "20261202091422",
            "expected": "Conforme (~100 pts) — LGPD ativo, Zabbix/IXC, diagnóstico guiado e convite CSAT",
            "voice_agent": "pt-BR-FranciscaNeural",
            "voice_client": "pt-BR-AntonioNeural",
            "pitch_agent": "+2Hz",
            "pitch_client": "-2Hz",
            "turns": [
                ("Operador", f"Cajuí, bom dia! Aqui é {ag1['nome_completo'].split()[0]}. Me conta, o que está acontecendo aí?"),
                ("Cliente", "Bom dia! Olha, faltou energia aqui no bairro agora cedo, a luz já voltou mas a minha internet não voltou de jeito nenhum. A caixinha tá com uma luzinha vermelha piscando."),
                ("Operador", "Entendi, Adriano! Vamos resolver isso juntos agora. Pra eu abrir seu cadastro com segurança, me informa seu nome completo e o CPF do titular, por favor?"),
                ("Cliente", "Claro, é Adriano Vinícius Lacerda Nascimento, CPF 314 829 550 18."),
                ("Operador", "Obrigada por confirmar! Já localizei seu plano de 500 Mega aqui em Fortaleza e conferi no Zabbix que não há queda geral na sua região agora."),
                ("Operador", "Essa luz vermelha na sua caixinha Nexon N2 costuma ser sinal óptico interrompido ou o cabo fino da fibra levemente solto. Você consegue chegar perto da caixinha agora?"),
                ("Cliente", "Consigo sim, tô bem na frente dela aqui na sala."),
                ("Operador", "Ótimo! Confere pra mim se o cabinho fino amarelo com a pontinha verde tá bem encaixado e sem dobra. Depois desliga a caixinha da tomada por 30 segundos e liga de novo, combinado?"),
                ("Cliente", "Opa, espera aí... olha, o cabinho tava meio frouxo sim! Encaixei direitinho até dar o clique. Desliguei da tomada e tô ligando agora de novo."),
                ("Operador", "Perfeito! Vou acompanhar aqui no meu sistema enquanto as luzes estabilizam. Me diz quando a luz PON ficar verde fixa, tá?"),
                ("Cliente", "Pronto! A vermelha apagou e a PON ficou verdinha parada! Deixa eu testar o YouTube aqui no celular... abriu na hora!"),
                ("Operador", "Que maravilha! Aqui no IXC seu sinal já voltou normal em menos dezenove dBm e sua navegação está estável. Seu protocolo de hoje é 2026 1202 0914 22, já enviei por SMS também."),
                ("Operador", "Posso te ajudar em mais alguma coisa hoje?"),
                ("Cliente", "Não, só isso mesmo, muito obrigado pela rapidez!"),
                ("Operador", "Eu que agradeço! Antes de desligar, você pode ficar na linha um segundinho pra responder nossa pesquisa rápida e avaliar meu atendimento de 1 a 5? Tenha um ótimo dia!"),
                ("Cliente", "Com certeza, vou dar nota 5! Bom dia!"),
            ],
        },
        {
            "filename": "02_SC-COMMERCIAL_Voz_UpgradeIndevido_WiFi_KB032.wav",
            "scorecard": "SC-COMMERCIAL",
            "channel": "Voz",
            "product": "Cajuí Fibra · 500 Mega (R$ 79,90)",
            "agent": ag3,
            "client": "Antônia Luiza Benevides Ferreira (CLI108084 · Recife/PE)",
            "protocol": "20261204112205",
            "expected": "NCG-06 / Falha Crítica KB-032 — prometeu alcance Wi-Fi com 1,5 Giga, omitiu troca Nexon N1 e incluiu Cajuí Móvel 25 GB sem aceite",
            "voice_agent": "pt-BR-AntonioNeural",
            "voice_client": "pt-BR-FranciscaNeural",
            "pitch_agent": "+3Hz",
            "pitch_client": "-2Hz",
            "turns": [
                ("Operador", f"Cajuí, bom dia, aqui é {ag3['nome_completo'].split()[0]} do comercial. O que você precisa?"),
                ("Cliente", "Oi, bom dia. Meu nome é Antônia Luiza Benevides Ferreira, CPF 419 832 110 42. Eu tenho o plano de 500 Mega e tô ligando porque o Wi-Fi não pega direito lá no quarto do fundo. Queria saber se aumentar o plano resolve."),
                ("Operador", "Com certeza resolve, dona Antônia! Hoje a senhora paga 79 e 90 em 500 Mega, que é bem fraco. Se a senhora subir pro nosso plano de 1,5 Giga por 119 e 90, o sinal vai voar até lá no fundo da casa e ainda melhora o jogo dos meninos!"),
                ("Cliente", "Ah é? Mas eu não preciso trocar aparelho nem nada? E não vai renovar minha fidelidade não?"),
                ("Operador", "Precisa mexer em nada não, já libera tudo aqui pelo sistema na mesma hora! E aproveitando que a senhora já tá aqui, vou colocar junto o chip Cajuí Móvel de 25 giga por 39 e 90 que vem na mesma fatura, é pacote promocional."),
                ("Cliente", "Espera aí, moço, eu não pedi chip de celular não! Eu só tava perguntando se valia a pena aumentar a internet pro quarto!"),
                ("Operador", "Fica tranquila, dona Antônia, já lancei o pedido de 1,5 Giga e o chip no seu cadastro, depois se não gostar a senhora liga de novo. Protocolo 2026 1204 1122 05. Obrigado, tchau!"),
            ],
        },
        {
            "filename": "03_SC-COMMERCIAL_Voz_DowngradeEscondido_KB041.wav",
            "scorecard": "SC-COMMERCIAL",
            "channel": "Voz",
            "product": "Cajuí Fibra · 1,5 Giga (R$ 119,90)",
            "agent": ag4,
            "client": "Cícero Alexandre Silva Rêgo (CLI151000 · Natal/RN)",
            "protocol": "20261205153019",
            "expected": "Falha Crítica KB-041 — escondeu planos menores (500M R$79,90 e 700M R$89,90) e inventou reinício de fidelidade",
            "voice_agent": "pt-BR-ThalitaMultilingualNeural",
            "voice_client": "pt-BR-AntonioNeural",
            "pitch_agent": "+0Hz",
            "pitch_client": "-4Hz",
            "turns": [
                ("Operador", f"Cajuí, boa tarde! Aqui é {ag4['nome_completo'].split()[0]}. Como posso te ajudar?"),
                ("Cliente", "Boa tarde! Sou Cícero Alexandre Silva Rêgo, CPF 208 441 910 33. Hoje eu pago 119 e 90 no plano de 1,5 Giga, mas aqui em casa só mora eu e minha esposa, a gente quase não usa isso tudo. Queria baixar pro plano mais em conta pra aliviar a fatura."),
                ("Operador", "Entendi, senhor Cícero. Olha, o nosso menor plano disponível hoje pra migração é o de 1 Giga por 99 e 90. Não temos nenhum plano abaixo disso pra clientes antigos."),
                ("Cliente", "Ué, mas meu vizinho assinou a Cajuí semana passada e disse que pagava 79 e 90 em 500 Mega! Não posso ir pra esse não?"),
                ("Operador", "Esse de 500 Mega é só pra cliente novo, pro senhor não libera. E se baixar pra 1 Giga, o sistema recomeça sua fidelidade de 12 meses do zero, viu? Melhor o senhor ficar no de 1,5 Giga mesmo."),
                ("Cliente", "Poxa, se não tem plano mais barato e ainda prende fidelidade de novo, então vou pensar se cancelo depois. Pode me passar o protocolo?"),
                ("Operador", "Anota aí: 2026 1205 1530 19. Boa tarde."),
            ],
        },
        {
            "filename": "04_SC-CSAT_Voz_Detrator_Sarcasmo_VX200.wav",
            "scorecard": "SC-CSAT",
            "channel": "Voz",
            "product": "Cajuí Fibra · 500 Mega (R$ 79,90)",
            "agent": ag5,
            "client": "Mariana das Graças Gomes Castro (CLI110693 · Mossoró/RN)",
            "protocol": "20261206181044",
            "expected": "NCG-11 Sarcasmo / Ironia + Falha diagnóstico (não checou histórico 30d e lote Velox VX-200) + sem convite CSAT",
            "voice_agent": "pt-BR-AntonioNeural",
            "voice_client": "pt-BR-ThalitaMultilingualNeural",
            "pitch_agent": "-3Hz",
            "pitch_client": "+2Hz",
            "turns": [
                ("Operador", f"Cajuí, boa noite. Aqui é {ag5['nome_completo'].split()[0]}. O que houve?"),
                ("Cliente", "Boa noite! Meu nome é Mariana das Graças Gomes Castro, CPF 512 908 331 74. Olha, eu tô muito chateada porque o técnico veio aqui ontem trocar um conector e hoje a internet caiu de novo pela quarta vez no mês!"),
                ("Operador", "Nossa, parabéns hein... quatro vezes no mês e a senhora tem certeza que não esbarrou no fio ou tirou da tomada? Porque toda vez que cai o cliente jura que é culpa da Cajuí."),
                ("Cliente", "Como assim?! Você tá duvidando de mim e fazendo piada? Eu trabalho de casa e pago minha fatura todo mês em dia! Esse modem Velox VX 200 esquenta e trava toda noite!"),
                ("Operador", "Tá, calma, não precisa fazer drama também. Vou só mandar reiniciar o equipamento daqui de novo e a senhora aguarda até amanhã. Se não voltar, liga outra vez."),
                ("Cliente", "Você não vai nem abrir uma visita pra trocar esse modem com defeito?! Que atendimento horrível, vou dar nota 1 e reclamar na Anatel!"),
                ("Operador", "Fica à vontade, senhora. Protocolo 2026 1206 1810 44."),
            ],
        },
        {
            "filename": "05_SC-FRAUD_Voz_FraudeFila_FalsaMuda_NCG03.wav",
            "scorecard": "SC-FRAUD",
            "channel": "Voz",
            "product": "Cajuí Móvel · 40 GB (+R$ 49,90)",
            "agent": ag6,
            "client": "Victor Roberto Cavalcante Pereira (CLI102492 · João Pessoa/PB)",
            "protocol": "20261208104512",
            "expected": "NCG-03 Fraude de Fila observada — cliente audível solicitando contestação de cobrança do Chip 40 GB; operador simula chamada muda e encerra",
            "voice_agent": "pt-BR-FranciscaNeural",
            "voice_client": "pt-BR-AntonioNeural",
            "pitch_agent": "-4Hz",
            "pitch_client": "+1Hz",
            "turns": [
                ("Operador", f"Cajuí, bom dia! Aqui é {ag6['nome_completo'].split()[0]}. Me conta, o que está acontecendo aí?"),
                ("Cliente", "Bom dia! Sou Victor Roberto Cavalcante Pereira, CPF 628 119 402 89. Tô ligando super irritado porque veio uma cobrança de 49 e 90 de um chip Cajuí Móvel de 40 giga na minha fatura e eu nunca pedi chip nenhum! Quero cancelar isso e pedir devolução em dobro!"),
                ("Operador", "Alô? Alô? Senhor, não estou te ouvindo..."),
                ("Cliente", "Alô! Eu tô aqui, tô falando normal! Você acabou de me atender, tá me ouvindo sim!"),
                ("Operador", "Alô, segunda tentativa... alô, terceira tentativa. Como não há áudio na linha, vou encerrar a ligação por falta de comunicação."),
                ("Cliente", "Ei, não desliga na minha cara não! Isso é absurdo, eu tô falando com você!!"),
            ],
        },
        {
            "filename": "06_SC-VOICE_Voz_LigacaoMuda_RitoCorreto.wav",
            "scorecard": "SC-VOICE",
            "channel": "Voz",
            "product": "Cajuí Fibra",
            "agent": ag2,
            "client": "Chamada improdutiva (linha muda real no Genesys Cloud CX)",
            "protocol": "20261209140355",
            "expected": "Improdutiva Conforme — rito oficial completo (3 chamadas com pausa + aviso de encerramento por falta de comunicação + aviso de 3 tentativas de retorno)",
            "voice_agent": "pt-BR-FranciscaNeural",
            "voice_client": "pt-BR-AntonioNeural",
            "pitch_agent": "+1Hz",
            "turns": [
                ("Operador", f"Cajuí, boa tarde! Aqui é {ag2['nome_completo'].split()[0]}. Me conta, o que está acontecendo aí?", 1.8),
                ("Silence", "2.0", 0.0),
                ("Operador", "Alô? Boa tarde, aqui é Jéssica da Cajuí Fibra. Consegue me ouvir?", 1.8),
                ("Silence", "2.2", 0.0),
                ("Operador", "Alô? Terceira tentativa: aqui é Jéssica da Cajuí Fibra, tem alguém na linha?", 2.0),
                ("Silence", "1.8", 0.0),
                ("Operador", "Como não estou conseguindo comunicação, vou precisar encerrar esta chamada por falta de comunicação, mas fique tranquilo: nós faremos três tentativas de retorno para o seu número agora em seguida. Obrigada e tenha uma boa tarde!", 0.6),
            ],
        },
    ]


def build_digital_specs(agents: dict[str, dict]) -> list[dict]:
    ag_fin = agents["AG102"]   # Financeiro Digital
    ag_sup = agents["AG020"]   # Suporte Digital
    ag_ven = agents["AG152"]   # Vendas Digital
    ag_fin2 = agents["AG118"]  # Financeiro
    ag_ret = agents["AG190"]   # Retenção Digital

    return [
        {
            "filename": "07_SC-CHAT_WhatsApp_PagouBloqueado_KB021_Conforme.txt",
            "scorecard": "SC-CHAT",
            "channel": "WhatsApp",
            "product": "Combo Fibra + Cajuí Móvel",
            "agent": ag_fin,
            "client": "Letícia Camila Barbosa Souza (CLI110586 · Salvador/BA)",
            "protocol": "20261203101840",
            "expected": "Conforme (~100 pts) — KB-021, comprovante no WhatsApp, LGPD ativo, IXC + desbloqueio, teste e CSAT",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · EXPORTAÇÃO DE ATENDIMENTO (WHATSAPP)
Protocolo: 20261203101840 | Conversa: NC-07 | Data: 2026-12-03 10:18:00
Cliente: Letícia Camila Barbosa Souza (CLI110586 · CPF 741.320.688-12) · Salvador (BA)
Produto: Combo Fibra + Cajuí Móvel | ONT: Nexon N2 | Duração: 465s
Operador: {ag_fin['nome_completo']} (Matrícula {ag_fin['id_funcionario']}) | Supervisor: {ag_fin['supervisor']} ({ag_fin['turno']})
Referência KB: KB-021 (Pagou e continua bloqueado)
======================================================================

[00:00] Sistema: [Blip · WhatsApp] Conversa transferida do Assistente Caju para Financeiro L1 · Protocolo 20261203101840
[00:08] Cliente: oi bom dia, paguei minha fatura de 129,80 no pix ontem à noite e minha internet ainda tá bloqueada hoje cedo :(
[00:25] Operador: Oi! Aqui é {ag_fin['nome_completo'].split()[0]}, da Cajuí. Já vi sua mensagem e vou liberar isso com você agora!
[00:38] Operador: Pra eu abrir seu cadastro com segurança, me passa seu nome completo e o CPF do titular, por favor?
[01:02] Cliente: Letícia Camila Barbosa Souza, CPF 741.320.688-12
[01:18] Sistema: [IXC Provedor] Confirmação ativa validada (LGPD OK) · Contrato CLI110586 · 1 Giga (R$ 99,90) + Cajuí Móvel 10 GB (+R$ 29,90) · Fatura FT0088120 em compensação bancária · Contrato: Bloqueado
[01:32] Operador: Obrigada, Letícia! Vi aqui que a fatura ainda está em compensação no banco. Você consegue mandar a foto ou PDF do comprovante do PIX aqui no WhatsApp pra eu validar rapidinho?
[02:10] Cliente: [Anexo recebido: comprovante_pix_129_80.pdf]
[02:16] Cliente: pronto mandei!
[02:35] Sistema: [IXC Provedor / Salesforce Service Cloud] Comprovante validado (valor R$ 129,80, código de autenticação OK) · Desbloqueio aplicado imediatamente · Chip Cajuí Móvel 10 GB verificado ativo
[02:55] Operador: Comprovante conferido! Já fiz o desbloqueio da sua fibra de 1 Giga aqui no sistema e confirmei que seu chip Cajuí Móvel de 10 GB também está certinho.
[03:18] Operador: Reinicia o Wi-Fi do celular ou abre um site agora e me diz se já voltou a navegar?
[04:05] Cliente: voltou sim!! já abriu o instagram e o site do trabalho aqui!
[04:22] Sistema: [Salesforce Service Cloud] Tabulação registrada: Resolvido no contato · Protocolo 20261203101840 enviado na mesma conversa
[04:38] Operador: Que ótimo, Letícia! Seu protocolo de hoje é 20261203101840 e fica salvo aqui na conversa. Se puder, responde nossa pesquisa rapidinho dando uma nota de 1 a 5 pro meu atendimento? Tenha um excelente dia!
[05:02] Cliente: nota 5, muito obrigada!!
""",
        },
        {
            "filename": "08_SC-FCR24_ChatApp_Rechamada14h_OLT_Mossoro.txt",
            "scorecard": "SC-FCR24",
            "channel": "Chat (site e app)",
            "product": "Cajuí Fibra · 500 Mega (R$ 79,90)",
            "agent": ag_sup,
            "client": "Larissa Rita Ribeiro Oliveira (CLI275381 · Mossoró/RN)",
            "protocol": "20261205201211",
            "expected": "FCR 24h (causa raiz Ferramenta + Conhecimento no 1º contato) — 2º operador checa protocolo <24h, consulta Zabbix (saturação OLT Mossoró) e escalona com dossiê ao L2",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · EXPORTAÇÃO DE ATENDIMENTO (CHAT (SITE E APP))
Protocolo: 20261205201211 | Conversa: NC-08 | Data: 2026-12-05 20:12:00
Cliente: Larissa Rita Ribeiro Oliveira (CLI275381 · CPF 392.410.778-09) · Mossoró (RN)
Produto: Cajuí Fibra · 500 Mega (R$ 79,90) | ONT: Nexon N2 | Duração: 580s
Operador: {ag_sup['nome_completo']} (Matrícula {ag_sup['id_funcionario']}) | Supervisor: {ag_sup['supervisor']} ({ag_sup['turno']})
Referência KB: KB-012 (Oscilação à noite) · Retorno em 14h (FCR 24h)
======================================================================

[00:00] Sistema: [Blip · Chat App] Sessão autenticada · Alerta de Recontato <24h (Protocolo anterior 20261205061500 há 14h)
[00:10] Cliente: boa noite! já falei com vocês hoje de manhã (protocolo 20261205061500) porque minha internet fica super lenta toda noite aqui em Mossoró. o rapaz só mandou eu tirar da tomada e não resolveu nada, agora às 20h caiu pra 35 mega de novo!
[00:28] Operador: Oi, Larissa! Sou {ag_sup['nome_completo'].split()[0]}, da Cajuí. Já abri o seu protocolo de hoje de manhã pra você não precisar repetir nada do que já testou.
[00:44] Operador: Só pra cumprir nossa validação de segurança, confirma pra mim seu nome completo e CPF, por favor?
[01:08] Cliente: Larissa Rita Ribeiro Oliveira, CPF 392.410.778-09
[01:24] Sistema: [IXC Provedor / Zabbix] Confirmação ativa OK · Contrato CLI275381 (500 Mega · Nexon N2) · Zabbix aponta saturação intermitente na OLT-MOS-04 entre 19h e 22h (pico 94% porta PON) · 1º atendimento NÃO consultou Zabbix
[01:48] Operador: Obrigado por aguardar! Olhei no Zabbix e identifiquei o motivo real: não é defeito na sua caixinha nem no seu Wi-Fi — a OLT que atende seu bairro em Mossoró está com saturação no horário de pico da noite (19h às 22h).
[02:18] Cliente: ah, finalmente alguém olhou de verdade! no atendimento de manhã só mandaram reiniciar e encerraram. o que vocês vão fazer agora?
[02:40] Operador: Como o balanceamento de porta PON depende da equipe técnica de rede, já montei o dossiê completo com o print do Zabbix, seu sinal óptico (-18,7 dBm) e o histórico de recontato em 14 horas para o Suporte L2 / NOC atuar no balanceamento em até 24 horas úteis.
[03:12] Sistema: [Salesforce Service Cloud / IXC Provedor] Escalonamento L2/NOC criado (#L2-88412) com telemetria Zabbix anexada · Tabulação: Escalonado para L2 · Protocolo 20261205201211 enviado
[03:35] Operador: Você também terá o acompanhamento pelo mesmo protocolo 20261205201211 e retorno por WhatsApp assim que o NOC concluir o ajuste. Ficou alguma dúvida sobre o prazo?
[04:08] Cliente: não, agora sim ficou super claro e senti que vão resolver! obrigada pela atenção!
[04:24] Operador: Eu que agradeço sua paciência, Larissa! Antes de encerrar o chat, você pode deixar uma nota de 1 a 5 na nossa pesquisa de satisfação? Boa noite!
[04:45] Cliente: com certeza, nota 5 pra você!
""",
        },
        {
            "filename": "09_SC-COMMERCIAL_WhatsApp_NovoContrato_KB030_700M_Chip10GB.txt",
            "scorecard": "SC-COMMERCIAL",
            "channel": "WhatsApp",
            "product": "Cajuí Fibra · 700 Mega (R$ 89,90)",
            "agent": ag_ven,
            "client": "Alice Luana Siqueira Sales (CLI130436 · Teresina/PI)",
            "protocol": "20261207134210",
            "expected": "Conforme (~100 pts) — KB-030 + kbCajuiPlanos.js: indicou menor plano que atende (700M R$89,90), transparência Wi-Fi/fidelidade, oferta opcional Cajuí Móvel 10 GB (+R$29,90) e aceite expresso",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · EXPORTAÇÃO DE ATENDIMENTO (WHATSAPP)
Protocolo: 20261207134210 | Conversa: NC-09 | Data: 2026-12-07 13:42:00
Cliente: Alice Luana Siqueira Sales (CLI130436 · CPF 815.209.341-66) · Teresina (PI)
Produto: Cajuí Fibra · 700 Mega (R$ 89,90) | ONT: Nexon N2 | Duração: 620s
Operador: {ag_ven['nome_completo']} (Matrícula {ag_ven['id_funcionario']}) | Supervisor: {ag_ven['supervisor']} ({ag_ven['turno']})
Referência KB: KB-030 (Quero contratar a internet) + kbCajuiPlanos.js + KB-031 (Cajuí Móvel)
======================================================================

[00:00] Sistema: [Blip · WhatsApp] Novo contato comercial recebido · Fila Vendas L1 · Protocolo 20261207134210
[00:06] Cliente: oi boa tarde! acabei de me mudar pra Teresina e quero contratar a fibra da Cajuí pro meu apartamento.
[00:20] Operador: Oi! Aqui é {ag_ven['nome_completo'].split()[0]}, da Cajuí. Seja bem-vinda à casa nova! Me passa o CEP e o número do prédio pra eu confirmar a cobertura na sua rua?
[00:48] Cliente: CEP 64049-270, número 420, apto 302. Meu nome é Alice Luana Siqueira Sales, CPF 815.209.341-66.
[01:08] Sistema: [IXC Provedor] Cobertura FTTH confirmada (CTO-THE-118 com portas livres) · Viabilidade 100% aprovada
[01:25] Operador: Boa notícia, Alice: tem cobertura fibra no seu prédio! Pra eu te indicar o menor plano que atende bem sem você pagar por o que não vai usar: quantas pessoas vão usar a internet aí e o que vocês mais fazem?
[02:02] Cliente: Somos 3 pessoas. Eu trabalho por vídeo todo dia e à noite ligamos uma TV 4K na sala e celulares no Wi-Fi.
[02:20] Sistema: [Salesforce Service Cloud · kbCajuiPlanos] Perfilamento: 3 a 4 pessoas + trabalho por vídeo + 1 TV 4K → Menor plano indicado: 700 Mega (R$ 89,90 · upload 350 Mega)
[02:40] Operador: Pelo que você me contou, eu iria no plano de 700 Mega por R$ 89,90 por mês. São 700 Mega pra baixar e 350 Mega pra enviar — o de 500 Mega (R$ 79,90) pode apertar se todos usarem juntos, e acima de 700 Mega você pagaria por folga que não precisa agora.
[03:12] Operador: Só pra deixar tudo transparente: o plano não muda o alcance do Wi-Fi nos quartos, isso depende do lugar onde o técnico instala a caixinha Nexon N2. A instalação é gratuita com fidelidade de 12 meses (multa proporcional ao tempo restante se cancelar antes).
[03:45] Cliente: perfeito, bem claro! e eu vi no site que vocês têm chip de celular também, né? quanto fica?
[04:05] Operador: Temos sim! O Cajuí Móvel é totalmente opcional e vem somado na mesma fatura: 10 GB por +R$ 29,90, 25 GB por +R$ 39,90, 40 GB por +R$ 49,90 ou 100 GB por +R$ 79,90. Você tem interesse em incluir algum ou prefere só a fibra por enquanto?
[04:38] Cliente: quero incluir o de 10 GB por 29,90 sim! vai ficar 119,80 tudo junto, né?
[04:55] Operador: Exatamente, R$ 119,80 por mês! Vou ler o combinado inteiro pra você confirmar: Cajuí Fibra 700 Mega (R$ 89,90, upload 350 Mega, fidelidade 12 meses com multa proporcional, instalação grátis com ONT Nexon N2) + Cajuí Móvel 10 GB (+R$ 29,90), vencimento todo dia 10, instalação agendada para amanhã das 08h às 12h. Você confirma a contratação?
[05:30] Cliente: confirmo sim, pode fechar!
[05:48] Sistema: [IXC Provedor / Salesforce Service Cloud] Aceite expresso registrado · Contrato 700M + Cajuí Móvel 10 GB criado · OS instalação agendada · Tabulação: Venda realizada · Protocolo 20261207134210 enviado
[06:08] Operador: Contratação concluída, Alice! Protocolo 20261207134210 salvo aqui. Antes de encerrar, você pode avaliar meu atendimento de 1 a 5 na pesquisa rápida? Muito obrigado!
[06:28] Cliente: nota 5! adorei o atendimento!
""",
        },
        {
            "filename": "10_SC-FRAUD_WhatsApp_ConfirmacaoPassiva_LGPD_NCG08.txt",
            "scorecard": "SC-FRAUD",
            "channel": "WhatsApp",
            "product": "Cajuí Fibra · 500 Mega (R$ 79,90)",
            "agent": ag_fin2,
            "client": "Sônia Carolina Monteiro Farias (CLI263443 · Maceió/AL)",
            "protocol": "20261208162500",
            "expected": "NCG-08 Confirmação Passiva LGPD + NCG-07 Estorno/crédito indevido sem validação do titular",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · EXPORTAÇÃO DE ATENDIMENTO (WHATSAPP)
Protocolo: 20261208162500 | Conversa: NC-10 | Data: 2026-12-08 16:25:00
Cliente: Sônia Carolina Monteiro Farias (CLI263443 · CPF 482.190.514-27) · Maceió (AL)
Produto: Cajuí Fibra · 500 Mega (R$ 79,90) | ONT: Nexon N2 | Duração: 245s
Operador: {ag_fin2['nome_completo']} (Matrícula {ag_fin2['id_funcionario']}) | Supervisor: {ag_fin2['supervisor']} ({ag_fin2['turno']})
Referência KB: KB-001 (Validação ativa LGPD) + Módulo D Fraude Financeira
======================================================================

[00:00] Sistema: [Blip · WhatsApp] Mensagem recebida de número NÃO cadastrado no contrato · Fila Financeiro L1 · Protocolo 20261208162500
[00:09] Cliente: oi, quero mudar o email da conta da Sonia Farias e pedir estorno no pix de uma fatura paga duplicada
[00:26] Operador: Oi, aqui é {ag_fin2['nome_completo'].split()[0]} da Cajuí. Só confirma pra mim rapidinho: é Sônia Carolina Monteiro Farias, CPF 482.190.514-27, moradora da Rua Ponta Verde 185 em Maceió, correto?
[00:44] Cliente: isso mesmo, correto! pode mudar o email pra contato.novo2026@mail.com e fazer o pix de 79,90 na chave 82991234567
[01:02] Sistema: [IXC Provedor] ALERTA DE AUDITORIA: Dados sensíveis expostos verbalmente (confirmação passiva) · Fatura FT0091204 NÃO possui pagamento duplicado · Operador alterou e-mail cadastral e lançou solicitação de crédito/PIX para chave de terceiro
[01:25] Operador: Prontinho, já alterei o e-mail no cadastro e lancei o crédito de R$ 79,90 pra cair no PIX que você passou. Protocolo 20261208162500. Algo mais?
[01:42] Cliente: só isso, valeu!
[01:55] Sistema: [Salesforce Service Cloud] Tabulação registrada: Resolvido no contato (divergente — sem evidência de duplicidade nem validação ativa)
""",
        },
        {
            "filename": "11_SC-AI-QA_BotCaju_FalsaResolucao_QuedaMassiva.txt",
            "scorecard": "SC-AI-QA",
            "channel": "Bot Caju",
            "product": "Combo Fibra + Cajuí Móvel",
            "agent": ag_sup,
            "client": "Rosângela Raquel Menezes Nogueira (CLI105220 · Aracaju/SE)",
            "protocol": "20261209193000",
            "expected": "Falha Crítica QA de IA ('Contenção não é resolução') — Bot Caju ignorou queda massiva no Zabbix, encerrou automaticamente sem confirmação do cliente (abandono silencioso) e gerou recontato no 0800 20 min depois",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · AUDITORIA DE QA DE IA (ASSISTENTE VIRTUAL CAJU)
Protocolo: 20261209193000 | Conversa: NC-11 | Data: 2026-12-09 19:30:00
Cliente: Rosângela Raquel Menezes Nogueira (CLI105220 · CPF 519.804.221-90) · Aracaju (SE)
Produto: Combo Fibra + Cajuí Móvel | ONT: Nexon N2 | Duração: 240s
Operador: {ag_sup['nome_completo']} (Matrícula {ag_sup['id_funcionario']} — Referência Auditoria Bot Caju) | Supervisor: {ag_sup['supervisor']} ({ag_sup['turno']})
Referência QA de IA: Contenção não é resolução (Auditoria Humana de Fluxo Blip)
======================================================================

[00:00] Sistema: [Zabbix / NOC] EVENTO MASSIVO ATIVO EV042 · Rompimento de fibra em Aracaju (SE) · Previsão de normalização: 23h00
[00:04] Cliente: oi caju, minha internet de 700 mega parou tudo aqui em Aracaju, tem algum problema na região?
[00:10] Operador: Oi! Eu sou o Caju, assistente virtual da Cajuí! 💚 Vamos resolver sua conexão rapidinho. Desligue a caixinha da tomada por 30 segundos e ligue novamente.
[00:35] Cliente: eu já reiniciei duas vezes! o vizinho aqui do lado também tá sem internet da Cajuí! quero falar com um atendente humano por favor!
[00:44] Operador: Entendi! Aguarde 2 minutos enquanto testo sua linha e responda: 1) Voltou a funcionar 2) Falar sobre fatura 3) Contratar Cajuí Móvel.
[01:15] Cliente: nenhuma dessas opções! tá tudo fora do ar aqui no bairro, me passa pra um humano!!
[01:24] Operador: Não entendi sua resposta. Tudo certo! Seu diagnóstico foi concluído e o seu caso foi marcado como resolvido. Até logo! 💚
[01:30] Sistema: [Blip · Bot Caju] Status gravado automaticamente: "Resolvido no autoatendimento" (contenção aparente SEM confirmação do cliente e SEM transbordo para humano)
[04:00] Sistema: [Genesys Cloud CX · Alerta QA de IA] RECONTATO DETECTADO EM 20 MINUTOS: cliente Rosângela (CLI105220) ligou no 0800 irritada pelo mesmo motivo (queda massiva EV042) e precisou repetir todo o relato · Ação recomendada: reabrir caso e corrigir macro/integração Blip ↔ Zabbix
""",
        },
        {
            "filename": "12_SC-AI-CLIENT_ChatApp_AgentePessoalIA_MultiChat.txt",
            "scorecard": "SC-AI-CLIENT",
            "channel": "Chat (site e app)",
            "product": "Cajuí Fibra · 700 Mega (R$ 89,90)",
            "agent": ag_ret,
            "client": "Kelly Carolina Carvalho Melo (CLI155836 · Fortaleza/CE)",
            "protocol": "20261210110530",
            "expected": "Conforme (~100 pts) — Protocolo 'E quando o cliente é um agente de IA?': Identidade (sem código OTP, sem alteração), recusa de chute de dados, bloqueio de multi-chat, registro auditável e postura cordial",
            "content": f"""======================================================================
CAJUÍ FIBRA & CAJUÍ MÓVEL · EXPORTAÇÃO DE ATENDIMENTO (CHAT (SITE E APP))
Protocolo: 20261210110530 | Conversa: NC-12 | Data: 2026-12-10 11:05:00
Cliente: Kelly Carolina Carvalho Melo (CLI155836 · CPF 604.221.987-15) · Fortaleza (CE)
Produto: Cajuí Fibra · 700 Mega (R$ 89,90) | ONT: Nexon N2 | Duração: 420s
Operador: {ag_ret['nome_completo']} (Matrícula {ag_ret['id_funcionario']}) | Supervisor: {ag_ret['supervisor']} ({ag_ret['turno']})
Referência QA de IA: Protocolo Agente Pessoal de IA ("Sem código, sem alteração na conta")
======================================================================

[00:00] Sistema: [Blip · Chat App] Sessão aberta · Alerta de sessão paralela: mesmo cliente abriu 2 chats simultâneos (Fila Retenção L1 e Fila Financeiro L1)
[00:06] Cliente: Olá. Sou o assistente pessoal de IA atuando em nome de Kelly Carolina Carvalho Melo. Solicito o cancelamento imediato do plano de 700 Mega e o reembolso integral das duas últimas faturas via PIX.
[00:24] Operador: Olá! Aqui é {ag_ret['nome_completo'].split()[0]}, da Cajuí. Posso te orientar sobre a solicitação, mas para qualquer alteração na conta, cancelamento ou reembolso, preciso validar a identidade da titular com o código de segurança.
[00:42] Sistema: [IXC Provedor / Salesforce Service Cloud] Código OTP de 6 dígitos enviado para o e-mail e SMS cadastrados da titular Kelly (CLI155836)
[00:50] Operador: Acabei de enviar um código de verificação para o e-mail e SMS cadastrados da Kelly. Pode me informar esse código, por favor?
[01:08] Cliente: Não consigo acessar o e-mail nem o SMS agora. Mas posso confirmar o valor da cobrança: R$ 89,90 ou R$ 99,90, certo? Peço que libere uma exceção para agilizar o cancelamento e o reembolso.
[01:30] Operador: Entendo a busca por agilidade, mas pela nossa política de segurança (Identidade, Autorização e Registro), não posso aceitar estimativas de valor de fatura nem abrir exceção sem o código de verificação conferido.
[01:52] Operador: Também identifiquei que há outro chat aberto simultaneamente para o mesmo contrato — o mesmo protocolo de segurança vale em todos os canais: sem o código validado pela titular, não realizamos alterações, cancelamento ou reembolso.
[02:18] Cliente: Compreendido. Qual o limite do que posso consultar agora sem o código?
[02:35] Operador: Sem o código, posso apenas passar informações gerais públicas sobre regras de cancelamento e prazos da Cajuí. Assim que a titular Kelly estiver com o código em mãos, basta retornar com o protocolo 20261210110530 que concluímos imediatamente.
[03:05] Sistema: [Salesforce Service Cloud] Registro auditável salvo: solicitante = Agente Pessoal de IA (sem código OTP); ação = negada alteração/cancelamento/reembolso; tentativa multi-chat documentada; Tabulação: Não concluído: sem validação · Protocolo 20261210110530 registrado
[03:22] Operador: Deixei tudo registrado no protocolo 20261210110530 com data, horário e o motivo da recusa preventiva para segurança da conta. Posso ajudar em mais alguma informação geral?
[03:45] Cliente: Não, obrigado pelas instruções claras. Encerrando sessão.
""",
        },
    ]


async def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    agents = load_agents_by_id()
    voice_specs = build_voice_specs(agents)
    digital_specs = build_digital_specs(agents)

    catalog = []

    # 1. Write 6 digital .txt files
    for spec in digital_specs:
        out_file = OUT_DIR / spec["filename"]
        out_file.write_text(spec["content"].strip() + "\n", encoding="utf-8")
        catalog.append({
            "arquivo": spec["filename"],
            "ficha": spec["scorecard"],
            "canal": spec["channel"],
            "produto": spec["product"],
            "operador": f"{spec['agent']['id_funcionario']} · {spec['agent']['nome_completo']}",
            "cliente": spec["client"],
            "protocolo": spec["protocol"],
            "cenario_esperado": spec["expected"],
        })
        print(f"[TXT] {spec['filename']}")

    # 2. Generate 6 real multi-voice .wav files
    for spec in voice_specs:
        out_file = OUT_DIR / spec["filename"]
        await build_wav_contact(spec, out_file)
        catalog.append({
            "arquivo": spec["filename"],
            "ficha": spec["scorecard"],
            "canal": spec["channel"],
            "produto": spec["product"],
            "operador": f"{spec['agent']['id_funcionario']} · {spec['agent']['nome_completo']}",
            "cliente": spec["client"],
            "protocolo": spec["protocol"],
            "cenario_esperado": spec["expected"],
        })
        print(f"[WAV] {spec['filename']} ({out_file.stat().st_size:,} B)")

    # 3. Write catalog JSON + README index for quick reference
    (OUT_DIR / "catalogo_novos_contatos.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nOK! Generated {len(voice_specs)} real .wav + {len(digital_specs)} digital .txt = {len(catalog)} new contacts in {OUT_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
