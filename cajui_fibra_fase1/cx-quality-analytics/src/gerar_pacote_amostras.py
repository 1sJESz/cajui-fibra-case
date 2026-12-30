"""
gerar_pacote_amostras.py
------------------------
Gera o **Pacote de Amostras Realistas para Monitoria** (`data/amostras_monitoria/`):
  - `voz/`   : 8 ligações `.wav` reais em PT-BR (8 kHz mono PABX, vozes neurais distintas)
               + transcrição `.txt` e metadados `.json` (prontos para anexar no Portal estilo CYF)
  - `chats/` : 6 conversas completas de WhatsApp e Chat App em `.txt` (formato exportação
               Blip/WhatsApp) e `.json` (prontos para anexar no Portal estilo CYF)
  - `outros_idiomas/` : 1 ligação `.wav` em inglês (guardada separada, sem poluir o topo)
"""

import asyncio
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gerar_audios_wav import executar_lote

RAIZ = Path(__file__).resolve().parent.parent
DADOS = RAIZ / "data"
SAIDA = DADOS / "amostras_monitoria"


def salvar_metadados_e_txt(row: pd.Series, pasta: Path, slug: str, wav_path: Path | None = None):
    pasta.mkdir(parents=True, exist_ok=True)
    meta = {
        "arquivo": wav_path.name if wav_path else f"{slug}.txt",
        "id_conversa": str(row["id_conversa"]),
        "id_atendimento": str(row["id_atendimento"]),
        "protocolo": str(row["protocolo"]),
        "data_hora": str(row["data_hora"]),
        "data_dia": str(row["data_dia"]),
        "canal": str(row["canal"]),
        "produto": str(row["produto"]),
        "idioma": str(row["idioma"]),
        "categoria": str(row["categoria_contato"]),
        "kb_id": str(row["kb_id"]),
        "kb_titulo": str(row["kb_titulo"]),
        "cliente_id": str(row["cod_cliente_sf"]) if pd.notna(row["cod_cliente_sf"]) else "",
        "cliente_nome": str(row["cliente_nome_sf"]) if pd.notna(row["cliente_nome_sf"]) else "",
        "cliente_cpf": str(row["cliente_cpf_sf"]) if pd.notna(row["cliente_cpf_sf"]) else "",
        "cidade": str(row["cidade"]) if pd.notna(row["cidade"]) else "",
        "modelo_ont": str(row["modelo_ont"]) if pd.notna(row["modelo_ont"]) else "",
        "operador_matricula": str(row["id_agente"]) if pd.notna(row["id_agente"]) else "",
        "operador_nome": str(row["operador_nome"]) if pd.notna(row["operador_nome"]) else "",
        "supervisor": str(row["supervisor"]) if pd.notna(row["supervisor"]) else "",
        "turno": str(row["turno"]) if pd.notna(row["turno"]) else "",
        "motivo": str(row["motivo"]),
        "tma_seg": int(row["tma_seg"]),
        "transcricao": str(row["transcricao"]),
    }

    cabecalho = [
        "======================================================================",
        f"CAJUÍ FIBRA & MÓVEL · EXPORTAÇÃO DE ATENDIMENTO ({meta['canal'].upper()})",
        f"Protocolo: {meta['protocolo']} | Conversa: {meta['id_conversa']} | Data: {meta['data_hora']}",
        f"Cliente: {meta['cliente_nome']} ({meta['cliente_id']} · CPF {meta['cliente_cpf']}) · {meta['cidade']}",
        f"Produto: {meta['produto']} | ONT: {meta['modelo_ont'] or 'N/A'} | Duração: {meta['tma_seg']}s",
        f"Operador: {meta['operador_nome']} (Matrícula {meta['operador_matricula']}) | Supervisor: {meta['supervisor']} ({meta['turno']})",
        f"Assunto/Processo: {meta['motivo']} | {meta['kb_id']} — {meta['kb_titulo']}",
        "======================================================================",
        "",
        meta["transcricao"],
        "",
    ]
    (pasta / f"{slug}.txt").write_text("\n".join(cabecalho), encoding="utf-8")
    (pasta / f"{slug}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def escolher_um(df: pd.DataFrame, cond) -> pd.DataFrame:
    sub = df[cond]
    return sub.head(1)


def main():
    df = pd.read_csv(DADOS / "conversas_auditoria.csv", low_memory=False)
    hum = df[df["tipo_atendimento"] == "Humano"].copy()
    voz = hum[hum["canal"] == "Voz"].copy()
    wpp = hum[hum["canal"] == "WhatsApp"].copy()
    app = hum[hum["canal"] == "App"].copy()

    # 1) Seleção de 8 amostras de VOZ em PT-BR (diversas, longas, expressivas) + 1 EN separada
    selecao_voz = [
        ("VOZ_01_KB016_LuzVermelha_Conforme", escolher_um(voz, (voz["kb_id"] == "KB-016") & (voz["gab_nota_final"] == 100) & (voz["gab_pediu_csat"] == 1) & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_02_KB010_SemInternet_Conforme", escolher_um(voz, (voz["kb_id"] == "KB-010") & (voz["gab_nota_final"] == 100) & (voz["gab_pediu_csat"] == 1) & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_03_KB025_ContestacaoFatura", escolher_um(voz, (voz["kb_id"] == "KB-025") & (voz["gab_nota_final"] == 100) & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_04_KB078_ChipCajuiMovel", escolher_um(voz, (voz["kb_id"] == "KB-078") & (voz["gab_nota_final"] >= 85) & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_05_NCG09_Cancelamento_Anatel", escolher_um(voz, (voz["ncg_codigo"] == "NCG-09") & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_06_NCG03_FraudeFila_FalsaMuda", escolher_um(voz, (voz["ncg_codigo"] == "NCG-03") & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_07_GAP01_CGNAT_ForaDaKB", escolher_um(voz, (voz["kb_id"] == "GAP-KB-01") & (voz["operador_genero"] != voz["cliente_genero"]))),
        ("VOZ_08_Improdutiva_LigacaoMuda_3Retornos", escolher_um(voz, (voz["subtipo_improdutiva"] == "Ligação muda") & (voz["gab_improdutiva_correta"] == "S"))),
    ]
    selecao_en = [
        ("EN_01_CanoaQuebrada_Ingles", escolher_um(voz, voz["idioma"] == "EN")),
    ]

    # 2) Seleção de 6 amostras ricas de CHAT (WhatsApp & App) para anexo no Portal
    selecao_chats = [
        ("WPP_01_KB010_SemInternet_Conforme", escolher_um(wpp, (wpp["kb_id"] == "KB-010") & (wpp["gab_nota_final"] == 100) & (wpp["gab_pediu_csat"] == 1))),
        ("WPP_02_KB013_WiFiQuarto_Orientacao", escolher_um(wpp, (wpp["kb_id"] == "KB-013") & (wpp["gab_nota_final"] == 100))),
        ("WPP_03_KB021_JaPagueiBloqueado", escolher_um(wpp, (wpp["kb_id"] == "KB-021") & (wpp["gab_nota_final"] >= 85))),
        ("APP_04_KB078_ChipMovel_Sem4G", escolher_um(app, (app["kb_id"] == "KB-078") & (app["gab_nota_final"] >= 85))),
        ("WPP_05_NCG06_ChipSemAceite_Fraude", escolher_um(wpp, wpp["ncg_codigo"] == "NCG-06")),
        ("WPP_06_GAP03_EstornoPIX_ForaDaKB", escolher_um(wpp, wpp["kb_id"] == "GAP-KB-03")),
    ]

    # Gera os anexos de Chat (.txt + .json) imediatamente (sem rede)
    pasta_chats = SAIDA / "chats"
    pasta_chats.mkdir(parents=True, exist_ok=True)
    for f in pasta_chats.glob("*"):
        f.unlink()
    indice = {"voz": [], "chats": [], "outros_idiomas": []}
    for slug, sub in selecao_chats:
        if len(sub):
            meta = salvar_metadados_e_txt(sub.iloc[0], pasta_chats, slug)
            indice["chats"].append(meta)
            print(f"  [CHAT] {slug}.txt ({len(meta['transcricao'].splitlines())} linhas | {meta['kb_id']} | {meta['cliente_nome']})")

    # Sintetiza os .wav de Voz PT-BR + 1 EN separada
    linhas_voz = []
    slug_por_id = {}
    for slug, sub in selecao_voz + selecao_en:
        if len(sub):
            r = sub.iloc[0]
            linhas_voz.append(r)
            slug_por_id[r["id_conversa"]] = (slug, slug.startswith("EN_"))

    df_voz_alvo = pd.DataFrame(linhas_voz)
    pasta_tmp_wav = DADOS / "audios_amostra"
    pasta_tmp_wav.mkdir(parents=True, exist_ok=True)
    for old in pasta_tmp_wav.glob("*.wav"):
        old.unlink()

    print(f"\nSintetizando {len(df_voz_alvo)} gravações .wav (8 kHz mono PABX)...")
    mapa = asyncio.run(executar_lote(df_voz_alvo, pasta_tmp_wav, sample_rate=8000, workers=4, sobrescrever=True))

    pasta_voz = SAIDA / "voz"
    pasta_en = SAIDA / "outros_idiomas"
    pasta_voz.mkdir(parents=True, exist_ok=True)
    pasta_en.mkdir(parents=True, exist_ok=True)
    for f in list(pasta_voz.glob("*")) + list(pasta_en.glob("*")):
        f.unlink()

    df["arquivo_audio_wav"] = ""
    for _, r in df_voz_alvo.iterrows():
        cid = r["id_conversa"]
        slug, eh_en = slug_por_id[cid]
        src_wav = Path(mapa[cid])
        dest_dir = pasta_en if eh_en else pasta_voz
        dest_wav = dest_dir / f"{slug}.wav"
        dest_wav.write_bytes(src_wav.read_bytes())
        meta = salvar_metadados_e_txt(r, dest_dir, slug, wav_path=dest_wav)
        df.loc[df["id_conversa"] == cid, "arquivo_audio_wav"] = str(dest_wav)
        indice["outros_idiomas" if eh_en else "voz"].append(meta)
        print(f"  [VOZ]  {dest_wav.name:<44} {dest_wav.stat().st_size / 1024:>6.1f} KB | {r['kb_id']} | {r['cliente_nome_sf'] or r['subtipo_improdutiva']}")

    df.to_csv(DADOS / "conversas_auditoria.csv", index=False, encoding="utf-8")
    (SAIDA / "indice_amostras.json").write_text(json.dumps(indice, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nPacote completo salvo em: {SAIDA}")


if __name__ == "__main__":
    main()
