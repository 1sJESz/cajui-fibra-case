"""
gerar_audios_wav.py
-------------------
Gera gravações `.wav` reais (vozes neurais PT-BR e multilíngues EN/ES,
padrão PABX 8 kHz mono 16-bit PCM) a partir de `data/conversas_auditoria.csv`.

Em `--amostra 6`, gera 6 ligações completas cobrindo TODOS os cenários da Trilha v3:
    1. Produtiva KB Conforme (Nota 100) — cliente REAL da KB Salesforce + tom oficial + CSAT
    2. Produtiva KB com NCG-03 (Fraude de Fila observada — encerramento indevido como muda)
    3. Produtiva FORA da KB (Gap) — cliente REAL da KB Salesforce + atrito de backlog Scrum/LSS
    4. Improdutiva: Ligação Muda (3 chamadas + encerramento por falta de comunicação + 3 retornos)
    5. Improdutiva: Trote (encerramento por falta de comunicação no tom Cajuí)
    6. Outro Idioma (EN) — cliente falando em inglês + atendimento bilíngue com CSAT
"""

import argparse
import asyncio
import re
import subprocess
import tempfile
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"

VOZES_PT_F = ["pt-BR-FranciscaNeural"]
VOZES_PT_M = ["pt-BR-AntonioNeural"]
VOZES_EN_OP_F = ["en-US-EmmaMultilingualNeural"]
VOZES_EN_OP_M = ["en-US-BrianMultilingualNeural"]
VOZES_EN_CLI_F = ["en-US-AvaMultilingualNeural"]
VOZES_EN_CLI_M = ["en-US-AndrewMultilingualNeural"]

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
RE_TURNO = re.compile(r"^\[[^\]]+\]\s*(Operador|Cliente):\s*(.+)$")


def escolher_vozes(op_gen: str, cli_gen: str, idioma: str, seed_num: int) -> tuple[str, str]:
    idioma_u = (idioma or "PT-BR").upper()
    if idioma_u == "EN":
        v_op = VOZES_EN_OP_F[0] if op_gen == "F" else VOZES_EN_OP_M[0]
        v_cli = VOZES_EN_CLI_F[0] if cli_gen == "F" else VOZES_EN_CLI_M[0]
        return v_op, v_cli
    if idioma_u == "ES":
        v_op = VOZES_EN_OP_F[0] if op_gen == "F" else VOZES_EN_OP_M[0]
        v_cli = VOZES_EN_CLI_F[0] if cli_gen == "F" else VOZES_EN_CLI_M[0]
        return v_op, v_cli
    v_op = VOZES_PT_F[0] if op_gen == "F" else VOZES_PT_M[0]
    v_cli = VOZES_PT_F[0] if cli_gen == "F" else VOZES_PT_M[0]
    return v_op, v_cli


def mp3_para_pcm(mp3_path: Path, sample_rate: int = 8000) -> bytes:
    cmd = [
        FFMPEG, "-y", "-i", str(mp3_path),
        "-af", "highpass=f=280,lowpass=f=3500",
        "-ar", str(sample_rate), "-ac", "1", "-f", "s16le", "pipe:1",
    ]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    return res.stdout


def silencio_pcm(segundos: float, sample_rate: int = 8000) -> bytes:
    n_samples = int(sample_rate * segundos)
    rng_local = np.random.default_rng(n_samples)
    noise = rng_local.integers(-18, 19, size=n_samples, dtype=np.int16)
    return noise.tobytes()


async def sintetizar_turno(texto: str, voz: str, rate: str, pitch: str, out_mp3: Path):
    com = edge_tts.Communicate(texto, voice=voz, rate=rate, pitch=pitch)
    await com.save(str(out_mp3))


async def gerar_um_wav(row: dict, pasta_saida: Path, sample_rate: int, sem: asyncio.Semaphore, sobrescrever: bool = False) -> tuple[str, str]:
    id_conv = row["id_conversa"]
    destino = pasta_saida / f"{id_conv}.wav"
    if not sobrescrever and destino.exists() and destino.stat().st_size > 1000:
        return id_conv, str(destino)

    seed_num = int(re.sub(r"\D", "", id_conv) or "1")
    idioma = str(row.get("idioma", "PT-BR"))
    v_op, v_cli = escolher_vozes(
        str(row.get("operador_genero", "F")),
        str(row.get("cliente_genero", "M")),
        idioma,
        seed_num,
    )
    rate_op = ["+2%", "+5%", "+0%"][seed_num % 3]
    rate_cli = ["-3%", "+0%", "+3%"][(seed_num // 2) % 3]
    pitch_op = "+4Hz" if v_op == v_cli else "+0Hz"
    pitch_cli = "-5Hz" if v_op == v_cli else "+0Hz"
    eh_muda = str(row.get("subtipo_improdutiva", "")) == "Ligação muda"

    turnos = []
    for linha in str(row["transcricao"]).splitlines():
        m = RE_TURNO.match(linha.strip())
        if m:
            turnos.append((m.group(1), m.group(2).strip()))

    async with sem:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            blocos_pcm = [silencio_pcm(0.4, sample_rate)]
            for i, (quem, fala) in enumerate(turnos):
                mp3_f = td_path / f"t{i:02d}.mp3"
                voz = v_op if quem == "Operador" else v_cli
                rate = rate_op if quem == "Operador" else rate_cli
                pitch = pitch_op if quem == "Operador" else pitch_cli
                for tent in range(3):
                    try:
                        await sintetizar_turno(fala, voz, rate, pitch, mp3_f)
                        break
                    except Exception:
                        if tent == 2:
                            raise
                        await asyncio.sleep(1.5 * (tent + 1))
                blocos_pcm.append(mp3_para_pcm(mp3_f, sample_rate))
                if eh_muda:
                    pausa = 3.0  # silêncio realista de ligação muda entre as 3 tentativas
                elif any(w in fala.lower() for w in ("minutinho", "segundinho", "instante", "mudo", "moment")):
                    pausa = 1.6
                else:
                    pausa = 0.45
                blocos_pcm.append(silencio_pcm(pausa, sample_rate))

            with wave.open(str(destino), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(b"".join(blocos_pcm))

    return id_conv, str(destino)


async def executar_lote(df_alvo: pd.DataFrame, pasta_saida: Path, sample_rate: int, workers: int, sobrescrever: bool = False):
    pasta_saida.mkdir(parents=True, exist_ok=True)
    sem = asyncio.Semaphore(workers)
    tasks = [gerar_um_wav(r.to_dict(), pasta_saida, sample_rate, sem, sobrescrever) for _, r in df_alvo.iterrows()]
    prontos = []
    total = len(tasks)
    for coro in asyncio.as_completed(tasks):
        cid, caminho = await coro
        prontos.append((cid, caminho))
        if len(prontos) % 20 == 0 or len(prontos) == total:
            print(f"  Progresso WAV: {len(prontos)}/{total} concluídos", flush=True)
    return dict(prontos)


def main():
    parser = argparse.ArgumentParser(description="Gerador de gravações .wav reais (PT-BR / EN / ES) - Cajuí Fibra")
    parser.add_argument("--amostra", type=int, default=None, help="Gera 6 amostras cobrindo todos os cenários da Trilha v3")
    parser.add_argument("--dia", type=str, default=None, help="Gera 100% das ligações de Voz de um dia (ex.: 2026-11-18)")
    parser.add_argument("--limite", type=int, default=None)
    parser.add_argument("--sample-rate", type=int, default=8000, choices=[8000, 16000])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--saida", type=str, default=None)
    parser.add_argument("--sobrescrever", action="store_true")
    args = parser.parse_args()

    df = pd.read_csv(DADOS / "conversas_auditoria.csv", low_memory=False)
    voz = df[(df["grupo_canal"] == "Voz") & (df["tipo_atendimento"] == "Humano")].copy()

    if args.amostra:
        pasta_saida = Path(args.saida) if args.saida else (DADOS / "audios_amostra")
        if args.sobrescrever and pasta_saida.exists():
            for old in pasta_saida.glob("*.wav"):
                old.unlink()
        c1 = voz[
            (voz["categoria_contato"] == "Produtivo (KB)")
            & (voz["idioma"] == "PT-BR")
            & (voz["gab_nota_final"] == 100)
            & (voz["gab_pediu_csat"] == 1)
            & (voz["operador_genero"] != voz["cliente_genero"])
        ].head(1)
        c2 = voz[
            (voz["ncg_codigo"] == "NCG-03")
            & (voz["operador_genero"] != voz["cliente_genero"])
        ].head(1)
        c3 = voz[
            (voz["categoria_contato"] == "Produtivo (Fora da KB - Gap)")
            & (voz["operador_genero"] != voz["cliente_genero"])
        ].head(1)
        c4 = voz[
            (voz["categoria_contato"] == "Improdutivo")
            & (voz["subtipo_improdutiva"] == "Ligação muda")
            & (voz["gab_improdutiva_correta"] == "S")
        ].head(1)
        c5 = voz[
            (voz["categoria_contato"] == "Improdutivo")
            & (voz["subtipo_improdutiva"] == "Trote")
            & (voz["gab_improdutiva_correta"] == "S")
        ].head(1)
        c6 = voz[voz["idioma"] == "EN"].head(1)
        alvo = pd.concat([c1, c2, c3, c4, c5, c6], ignore_index=True).drop_duplicates(subset=["id_conversa"]).head(args.amostra)
    elif args.dia:
        pasta_saida = Path(args.saida) if args.saida else (DADOS / f"audios_voz_{args.dia}")
        alvo = voz[voz["data_dia"] == args.dia].copy()
        if args.limite:
            alvo = alvo.head(args.limite)
    else:
        pasta_saida = Path(args.saida) if args.saida else (DADOS / "audios_voz")
        alvo = voz.head(args.limite or 50).copy()

    print(f"Gerando {len(alvo)} arquivos .wav ({args.sample_rate} Hz mono) em: {pasta_saida}")
    mapa = asyncio.run(executar_lote(alvo, pasta_saida, args.sample_rate, args.workers, args.sobrescrever))

    df["arquivo_audio_wav"] = df["arquivo_audio_wav"].astype("object").fillna("")
    if args.amostra and args.sobrescrever:
        df["arquivo_audio_wav"] = ""
    for cid, path_wav in mapa.items():
        df.loc[df["id_conversa"] == cid, "arquivo_audio_wav"] = path_wav
    df.to_csv(DADOS / "conversas_auditoria.csv", index=False, encoding="utf-8")

    print("\nArquivos .wav gerados (Trilha v3 — clientes reais da KB Salesforce):")
    for _, r in alvo.iterrows():
        p = Path(mapa[r["id_conversa"]])
        tag = r["ncg_codigo"] if pd.notna(r["ncg_codigo"]) and str(r["ncg_codigo"]) else r["kb_id"]
        cli_txt = f"{r['cod_cliente_sf']} | {r['cliente_nome_sf']} (CPF {r['cliente_cpf_sf']})" if pd.notna(r["cod_cliente_sf"]) and str(r["cod_cliente_sf"]) else f"Improdutiva: {r['subtipo_improdutiva']}"
        print(f"  {p.name:<14} {p.stat().st_size / 1024:>6.1f} KB | {r['idioma']:<5} | {r['categoria_contato']:<28} | {str(tag):<10} | {cli_txt}")


if __name__ == "__main__":
    main()
