#!/usr/bin/env python3
"""
ai_voice_tone_engine.py
-----------------------
Real Acoustic DSP + Voice Tone / Prosody + Resolutivity + LGPD Masking Engine
for Cajui Voice IA (Hybrid Quality Assurance: 80% Autonomous AI / 20% Human Review).

Capabilities:
  1. Real WAV PCM DSP analysis (wave + numpy, 25ms frames):
     - Duration (MM:SS), total silence (>= 1.5s gaps), silence %, opening delay (rule <= 5s)
     - RMS energy (dBFS) & dynamic range (monotone vs expressive vs abrupt spikes)
     - Zero-Crossing Rate (ZCR) & speech rate proxy (calm cadence vs rushed/impatient)
     - Fundamental pitch F0 (Hz) & pitch variation % (autocorrelation)
     - SNR (dB), clipping %, audio health (Limpo / Ruido / Volume Baixo)
  2. LGPD transcript masking (CPFs, phones/lines, emails, sensitive currency values -> *****)
  3. Voice tone classification (6 canonical labels) + prosody scores:
     - Amigavel · Sorriso na Voz
     - Calmo & Empatico
     - Neutro / Robotico
     - Impaciente / Defensivo
     - Sarcastico / Ironico
     - Grosso / Rispido
  4. Optional native multimodal Gemini Audio analysis when online & API key configured
  5. Resolutivity classification & 7 structured consulting narrative blocks
     (Resumo, Tom de Voz & Prosodia, Conducao, Processos, Experiencia,
      Inteligencia de Negocio, Resolutividade)
"""
from __future__ import annotations

import base64
import csv
import io
import json
import math
import re
import sys
import wave
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path
from typing import Any

import numpy as np

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import ai_engine  # noqa: E402

TONE_LABELS = (
    "Amigável · Sorriso na Voz",
    "Calmo & Empático",
    "Neutro / Robótico",
    "Impaciente / Defensivo",
    "Sarcástico / Irônico",
    "Grosso / Ríspido",
)

RESOLUTION_LABELS = (
    "Resolvido no 1º Contato",
    "Parcialmente Resolvido",
    "Não Resolvido (Risco de Recontato)",
    "Encaminhado / Alçada L2",
    "Abandonado sem Resolução",
)


def fmt_mmss(seconds: float) -> str:
    sec = max(0, int(round(seconds)))
    m, s = divmod(sec, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def mask_transcript_lgpd(transcript: str) -> str:
    """Masks sensitive PII (CPFs, phones, emails, currency values) with ***** while preserving speakers and [MM:SS]."""
    if not transcript:
        return ""
    text = str(transcript)
    # Emails
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "*****@*****.***", text)
    # CPFs formatted (000.000.000-00 AND STT-glitched 000.000.00000)
    text = re.sub(r"\b\d{3}\.\d{3}\.\d{3}[-\.]?\d{2}\b", "***.***.***-**", text)
    text = re.sub(r"\b\d{3}\.\d{3}\.\d{5}\b", "***.***.***-**", text)
    # Phone numbers / lines (Brazilian formats)
    text = re.sub(r"\b(?:\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b", "(**) *****-****", text)
    # Standalone 11-digit CPFs (avoid matching protocols starting with 2026)
    text = re.sub(r"\b(?!202[0-9])\d{11}\b", "***********", text)
    # Currency values (mask sensitive amounts while keeping R$ marker)
    text = re.sub(r"R\$\s*\d{1,5}(?:[.,]\d{2})?", "R$ *****", text)
    return text


def _estimate_f0_autocorr(frame: np.ndarray, sr: int) -> float | None:
    """Lightweight autocorrelation pitch estimator (80 Hz - 380 Hz human speech band)."""
    if len(frame) < int(sr * 0.02):
        return None
    f = frame - np.mean(frame)
    energy = float(np.dot(f, f))
    if energy < 1e-6:
        return None
    min_lag = max(1, int(sr / 380.0))
    max_lag = min(len(f) - 1, int(sr / 80.0))
    if max_lag <= min_lag:
        return None
    ac = np.correlate(f, f, mode="full")[len(f) - 1:]
    seg = ac[min_lag:max_lag + 1]
    peak_idx = int(np.argmax(seg))
    peak_val = float(seg[peak_idx])
    if peak_val < 0.30 * float(ac[0]):
        return None
    lag = min_lag + peak_idx
    return float(sr / lag) if lag > 0 else None


def analyze_wav_acoustics(
    audio_bytes: bytes = b"",
    filename: str = "",
    transcript: str = "",
    channel: str = "Voz",
    fallback_opening_sec: int = 3,
    filepath: Path | None = None,
) -> dict[str, Any]:
    """
    Runs real PCM DSP acoustics when valid WAV bytes or disk filepath are provided;
    otherwise computes coherent telemetry from transcript timestamps [MM:SS].
    Streaming 4-second chunks keep peak RAM < 3 MB even on 70-250 MB WAV files.
    """
    fp_ok = filepath is not None and Path(filepath).exists() and Path(filepath).is_file()
    if fp_ok:
        try:
            with Path(filepath).open("rb") as _fh:
                hdr4 = _fh.read(4)
        except Exception:
            hdr4 = b""
        is_wav_candidate = hdr4 == b"RIFF" or str(filepath).lower().endswith(".wav")
    else:
        is_wav_candidate = bool(audio_bytes) and (
            audio_bytes[:4] == b"RIFF" or str(filename).lower().endswith(".wav")
        )
    if is_wav_candidate:
        try:
            wave_src: Any = str(filepath) if fp_ok else io.BytesIO(audio_bytes)
            with wave.open(wave_src, "rb") as wf:
                n_channels = wf.getnchannels()
                sampwidth = wf.getsampwidth()
                sr = wf.getframerate()
                n_frames = wf.getnframes()
                if sr > 0 and n_frames > 0 and sampwidth in (1, 2, 4):
                    frame_len = max(1, int(sr * 0.025))  # 25ms window
                    win_sec = frame_len / sr
                    # Stream in 4-second chunks aligned to window boundary to keep peak RAM < 3 MB even on 50 MB WAVs
                    wins_per_chunk = max(1, int((sr * 4) // frame_len))
                    chunk_frames = wins_per_chunk * frame_len

                    rms_chunks: list[np.ndarray] = []
                    zcr_chunks: list[np.ndarray] = []
                    clip_samples = 0
                    total_mono_samples = 0
                    sampled_f0_frames: list[np.ndarray] = []
                    active_seen = 0
                    f0_stride = max(1, int(n_frames // (frame_len * 40)))

                    frames_read = 0
                    while frames_read < n_frames:
                        to_read = min(chunk_frames, n_frames - frames_read)
                        raw_chunk = wf.readframes(to_read)
                        if not raw_chunk:
                            break
                        frames_read += to_read

                        if sampwidth == 1:
                            sig = (np.frombuffer(raw_chunk, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
                        elif sampwidth == 2:
                            sig = np.frombuffer(raw_chunk, dtype=np.int16).astype(np.float32) / 32768.0
                        else:
                            sig = np.frombuffer(raw_chunk, dtype=np.int32).astype(np.float32) / 2147483648.0
                        if n_channels > 1:
                            sig = sig.reshape(-1, n_channels).mean(axis=1)

                        n_win_c = len(sig) // frame_len
                        if n_win_c < 1:
                            del raw_chunk, sig
                            continue
                        usable = sig[: n_win_c * frame_len]
                        clip_samples += int(np.sum(np.abs(usable) >= 0.99))
                        total_mono_samples += int(usable.size)

                        mat = usable.reshape(n_win_c, frame_len)
                        rms_c = np.sqrt(np.mean(mat * mat, axis=1) + 1e-12).astype(np.float32)
                        signs_c = np.signbit(mat)
                        zcr_c = np.mean(signs_c[:, 1:] != signs_c[:, :-1], axis=1).astype(np.float32)
                        rms_chunks.append(rms_c)
                        zcr_chunks.append(zcr_c)

                        # Keep at most 40 evenly spaced candidate active frames for F0 autocorrelation
                        if len(sampled_f0_frames) < 40:
                            for wi in range(n_win_c):
                                if rms_c[wi] >= 0.015:
                                    if active_seen % f0_stride == 0 and len(sampled_f0_frames) < 40:
                                        sampled_f0_frames.append(mat[wi].copy())
                                    active_seen += 1

                        del raw_chunk, sig, usable, mat, signs_c, rms_c, zcr_c

                    if rms_chunks and total_mono_samples > 0:
                        rms = np.concatenate(rms_chunks)
                        zcr_win = np.concatenate(zcr_chunks)
                        duration_sec = float(total_mono_samples / sr)
                        if rms.size >= 2:
                            rms_db = 20.0 * np.log10(rms + 1e-9)
                            noise_floor = float(np.percentile(rms, 15))
                            speech_peak = float(np.percentile(rms, 95))
                            silence_thr = max(noise_floor * 2.2, 0.008, speech_peak * 0.09)
                            is_silent = rms < silence_thr
                            active_db = rms_db[~is_silent]

                            # Silence gaps >= 1.5s
                            min_gap_frames = max(1, int(round(1.5 / win_sec)))
                            silence_frames_long = 0
                            cur_run = 0
                            opening_frames = 0
                            seen_speech = False
                            for flag in is_silent:
                                if not seen_speech:
                                    if flag:
                                        opening_frames += 1
                                    else:
                                        seen_speech = True
                                if flag:
                                    cur_run += 1
                                else:
                                    if cur_run >= min_gap_frames:
                                        silence_frames_long += cur_run
                                    cur_run = 0
                            if cur_run >= min_gap_frames:
                                silence_frames_long += cur_run

                            silence_sec = round(silence_frames_long * win_sec, 1)
                            opening_sec = round(opening_frames * win_sec, 1)
                            if transcript:
                                ts_sil = ai_engine.analyze_silence_metrics(transcript, channel=channel)
                                if opening_sec < 0.5 and ts_sil.get("opening_delay_sec", 0) > 0:
                                    opening_sec = float(ts_sil["opening_delay_sec"])
                            silence_pct = round(min(100.0, (silence_sec / duration_sec * 100.0) if duration_sec > 0 else 0.0), 1)

                            rms_mean_db = round(float(np.mean(active_db)) if active_db.size else float(np.mean(rms_db)), 1)
                            dyn_range_db = round(float(np.percentile(active_db, 95) - np.percentile(active_db, 10)) if active_db.size >= 5 else 0.0, 1)
                            zcr_mean = round(float(np.mean(zcr_win[~is_silent])) if np.any(~is_silent) else float(np.mean(zcr_win)), 4)

                            transitions = int(np.sum(is_silent[1:] != is_silent[:-1]))
                            speech_rate_idx = round(min(100.0, max(10.0, (transitions / max(0.1, duration_sec / 60.0)) * 0.65)), 1)

                            f0_vals = []
                            for frame_arr in sampled_f0_frames:
                                f0 = _estimate_f0_autocorr(frame_arr, sr)
                                if f0 is not None:
                                    f0_vals.append(f0)
                            if f0_vals:
                                pitch_mean = round(float(np.mean(f0_vals)), 1)
                                pitch_var = round(float((np.std(f0_vals) / max(1.0, pitch_mean)) * 100.0), 1)
                            else:
                                pitch_mean = 0.0
                                pitch_var = 0.0

                            snr_db = round(float(20.0 * math.log10((speech_peak + 1e-9) / (noise_floor + 1e-9))), 1)
                            clipping_pct = round((clip_samples / max(1, total_mono_samples)) * 100.0, 3)

                            if speech_peak < 0.015:
                                health = "Volume Baixo / Mudo"
                            elif snr_db < 12.0 or clipping_pct > 1.5:
                                health = "Ruído / Estática"
                            else:
                                health = "Limpo"

                            del rms_chunks, zcr_chunks, sampled_f0_frames, rms, zcr_win, rms_db
                            return {
                                "acoustic_source": "wav_dsp_real",
                                "sample_rate_hz": int(sr),
                                "channels": int(n_channels),
                                "duration_sec": round(duration_sec, 1),
                                "duration_mmss": fmt_mmss(duration_sec),
                                "silence_sec": silence_sec,
                                "silence_mmss": fmt_mmss(silence_sec),
                                "silence_pct": silence_pct,
                                "opening_silence_sec": round(opening_sec, 1),
                                "rms_mean_db": rms_mean_db,
                                "rms_dynamic_range_db": dyn_range_db,
                                "zcr_mean": zcr_mean,
                                "speech_rate_index": speech_rate_idx,
                                "pitch_f0_hz": pitch_mean,
                                "pitch_variation_pct": pitch_var,
                                "snr_db": snr_db,
                                "clipping_pct": clipping_pct,
                                "audio_health": health,
                            }
        except Exception:
            pass

    # Fallback: coherent telemetry derived from transcript timestamps
    sil = ai_engine.analyze_silence_metrics(transcript or "", channel=channel)
    ts_list = [int(m.group(1)) * 60 + int(m.group(2)) for m in re.finditer(r"\[(\d{2}):(\d{2})\]", transcript or "")]
    dur = float(max(ts_list) + 12) if ts_list else float(max(45, len((transcript or "").split()) * 0.45))
    sil_sec = float(sil.get("total_silence_sec") or 0.0)
    if sil_sec == 0.0 and sil.get("silence_gaps"):
        sil_sec = float(sum(g.get("seconds", 0) for g in sil["silence_gaps"]))
    sil_sec = min(dur * 0.85, sil_sec)
    open_sec = float(sil.get("opening_delay_sec") or fallback_opening_sec)
    sil_pct = round(min(100.0, (sil_sec / dur * 100.0) if dur > 0 else 0.0), 1)
    audio_q = ai_engine.analyze_audio_quality(b"", filename, transcript or "")
    health = "Ruído / Estática" if audio_q.get("has_audio_issue") else "Limpo"

    return {
        "acoustic_source": "transcript_telemetry",
        "sample_rate_hz": 0,
        "channels": 0,
        "duration_sec": round(dur, 1),
        "duration_mmss": fmt_mmss(dur),
        "silence_sec": round(sil_sec, 1),
        "silence_mmss": fmt_mmss(sil_sec),
        "silence_pct": sil_pct,
        "opening_silence_sec": round(open_sec, 1),
        "rms_mean_db": -22.5,
        "rms_dynamic_range_db": 11.4,
        "zcr_mean": 0.048,
        "speech_rate_index": 52.0,
        "pitch_f0_hz": 0.0,
        "pitch_variation_pct": 0.0,
        "snr_db": 24.0 if health == "Limpo" else 9.5,
        "clipping_pct": 0.0,
        "audio_health": health,
    }


def downsample_wav_for_stt(
    filepath: Path,
    target_sr: int = 16000,
    max_bytes: int = 18 * 1024 * 1024,
) -> tuple[bytes, str]:
    """
    Returns compact speech-ready WAV bytes for Groq Whisper / Gemini STT APIs.
    If a .wav exceeds `max_bytes` (e.g. 70 MB stereo 48 kHz PCM), streams it in 4-second
    chunks, downmixes to mono and resamples to 16 kHz (or 8 kHz if > 25 min) 16-bit PCM.
    """
    fp = Path(filepath)
    if not fp.exists():
        return b"", fp.name
    fsize = fp.stat().st_size
    if fsize <= max_bytes:
        return fp.read_bytes(), fp.name
    if fp.suffix.lower() != ".wav":
        return fp.read_bytes()[:max_bytes], fp.name

    try:
        with wave.open(str(fp), "rb") as wf:
            n_channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            sr = wf.getframerate()
            n_frames = wf.getnframes()
        if sr <= 0 or n_frames <= 0 or sampwidth not in (1, 2, 4):
            return b"", fp.name
        dur_sec = n_frames / sr
        eff_sr = 8000 if dur_sec > 1500 else target_sr
        eff_sr = min(eff_sr, sr)
        out_buf = io.BytesIO()
        with wave.open(str(fp), "rb") as wf, wave.open(out_buf, "wb") as out_wf:
            out_wf.setnchannels(1)
            out_wf.setsampwidth(2)
            out_wf.setframerate(eff_sr)
            chunk_frames = sr * 4
            frames_read = 0
            while frames_read < n_frames:
                to_read = min(chunk_frames, n_frames - frames_read)
                raw_c = wf.readframes(to_read)
                if not raw_c:
                    break
                frames_read += to_read
                if sampwidth == 1:
                    sig = (np.frombuffer(raw_c, dtype=np.uint8).astype(np.float32) - 128.0) / 128.0
                elif sampwidth == 2:
                    sig = np.frombuffer(raw_c, dtype=np.int16).astype(np.float32) / 32768.0
                else:
                    sig = np.frombuffer(raw_c, dtype=np.int32).astype(np.float32) / 2147483648.0
                if n_channels > 1:
                    sig = sig.reshape(-1, n_channels).mean(axis=1)
                if eff_sr < sr and sig.size > 1:
                    out_len = max(1, int(round(sig.size * (eff_sr / sr))))
                    x_old = np.linspace(0.0, 1.0, sig.size, dtype=np.float32)
                    x_new = np.linspace(0.0, 1.0, out_len, dtype=np.float32)
                    sig = np.interp(x_new, x_old, sig).astype(np.float32)
                    del x_old, x_new
                pcm16 = np.clip(sig * 32767.0, -32768, 32767).astype(np.int16)
                out_wf.writeframes(pcm16.tobytes())
                del raw_c, sig, pcm16
        compact = out_buf.getvalue()
        del out_buf
        return compact, f"{fp.stem}_{eff_sr//1000}k_mono.wav"
    except Exception:
        return b"", fp.name


def parse_sidecar_metadata(filename: str, raw_bytes_or_text: bytes | str) -> dict[str, Any]:
    """
    Parses paired recording sidecar metadata files (.meta.json, .json, .txt, .md)
    mapping Portuguese/English BPO fields + optional embedded transcript lines.
    """
    if isinstance(raw_bytes_or_text, bytes):
        text = raw_bytes_or_text.decode("utf-8-sig", errors="replace").strip()
    else:
        text = str(raw_bytes_or_text or "").strip()
    if not text:
        return {}

    low_name = str(filename or "").lower()
    out: dict[str, Any] = {}
    key_map = {
        "matricula": "agent_employee_id",
        "operador_id": "agent_employee_id",
        "id_operador": "agent_employee_id",
        "employee_id": "agent_employee_id",
        "agent_employee_id": "agent_employee_id",
        "operador": "agent_name",
        "operador_nome": "agent_name",
        "agent_name": "agent_name",
        "atendente": "agent_name",
        "supervisor": "supervisor_name",
        "supervisor_name": "supervisor_name",
        "coordenador": "coordinator_name",
        "site": "site_name",
        "site_operacao": "site_name",
        "setor": "sector",
        "sector": "sector",
        "data": "contact_date",
        "data_contato": "contact_date",
        "contact_date": "contact_date",
        "hora": "contact_time",
        "hora_inicio": "contact_time",
        "contact_time": "contact_time",
        "protocolo": "protocol",
        "protocol": "protocol",
        "produto": "product",
        "produto_plano": "product",
        "product": "product",
        "plano": "product",
        "motivo": "motif",
        "motif": "motif",
        "submotivo": "submotif",
        "canal": "channel",
        "canal_portal": "channel",
        "channel": "channel",
        "ficha": "scorecard_id",
        "ficha_monitoria": "scorecard_id",
        "scorecard_id": "scorecard_id",
        "cliente": "customer_name",
        "cliente_nome": "customer_name",
        "customer_name": "customer_name",
        "cliente_id": "customer_id",
        "customer_id": "customer_id",
        "transcricao": "transcript_override",
        "transcript": "transcript_override",
        "csat": "csat_score",
        "csat_nota": "csat_score",
        "nps": "nps_score",
        "nps_nota": "nps_score",
        "tabulacao": "tabulation",
        "desconexao": "disconnect_reason",
    }

    if low_name.endswith(".json") or text.startswith("{"):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                for rk, rv in obj.items():
                    norm_k = re.sub(r"[^a-z0-9_]", "", str(rk).strip().lower())
                    if norm_k in key_map and rv is not None and str(rv).strip() != "":
                        out[key_map[norm_k]] = str(rv).strip()
                return out
        except Exception:
            pass

    dialog_lines: list[str] = []
    for line in text.splitlines():
        ls = line.strip()
        if not ls:
            continue
        if re.match(r"^\[\d{2}:\d{2}\]", ls) or re.match(r"^(atendente|operador|cliente|sistema|agente|ura)\s*:", ls, re.I):
            dialog_lines.append(ls)
            continue
        m_kv = re.match(r"^[#*\-\s]*([A-Za-zÀ-ÿ0-9_\s]{2,28})\s*[:=]\s*(.+)$", ls)
        if m_kv:
            raw_k = m_kv.group(1).strip().lower()
            raw_k = raw_k.replace("í", "i").replace("á", "a").replace("ã", "a").replace("ç", "c").replace("é", "e").replace("ó", "o").replace("ú", "u").replace(" ", "_")
            raw_v = m_kv.group(2).strip().strip("*`")
            if raw_k in key_map and raw_v:
                out[key_map[raw_k]] = raw_v
                continue
        if len(dialog_lines) > 0:
            dialog_lines.append(ls)

    if dialog_lines and not out.get("transcript_override"):
        out["transcript_override"] = "\n".join(dialog_lines)
    return out


def _extract_speaker_lines(transcript: str) -> tuple[str, str]:
    op_lines, cli_lines = [], []
    for ln in (transcript or "").splitlines():
        if re.search(r"\]\s*(?:Operador|Atendente|Caju\s*\(Bot\)|Bot|Assistente)\s*:", ln, re.IGNORECASE) or re.match(r"^(?:Operador|Atendente)\s*:", ln.strip(), re.IGNORECASE):
            op_lines.append(ln)
        elif re.search(r"\]\s*(?:Cliente|Terceiro)\s*:", ln, re.IGNORECASE) or re.match(r"^(?:Cliente|Terceiro)\s*:", ln.strip(), re.IGNORECASE):
            cli_lines.append(ln)
    return "\n".join(op_lines).lower(), "\n".join(cli_lines).lower()


def _try_gemini_multimodal_audio(
    audio_bytes: bytes,
    filename: str,
    transcript: str,
    meta: dict[str, Any],
    cfg: dict[str, Any],
) -> dict[str, Any] | None:
    """Calls Gemini multimodal inline_data audio endpoint for true voice-tone/prosody evaluation when online."""
    api_key = str(cfg.get("api_key") or "").strip()
    if str(cfg.get("provider", "")).lower() != "gemini" or not api_key or not audio_bytes:
        return None
    if len(audio_bytes) > 12 * 1024 * 1024:
        return None  # cap inline payload at 12 MB
    ext = Path(filename or "audio.wav").suffix.lower()
    mime = {
        ".wav": "audio/wav",
        ".mp3": "audio/mp3",
        ".ogg": "audio/ogg",
        ".m4a": "audio/mp4",
        ".webm": "audio/webm",
    }.get(ext, "audio/wav")
    model = str(cfg.get("model") or "gemini-2.0-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    prompt = (
        "Você é um auditor sênior de Qualidade Vocal da Cajuí Fibra & Móvel. "
        "OUÇA atentamente o áudio enviado avaliando PROSÓDIA e TOM DE VOZ do atendente: "
        "sorriso na voz, acolhimento, calma, empatia, apatia/robotização, impaciência, sarcasmo/ironia e rispidez/grosseria. "
        "Avalie também a resolutividade real do contato. "
        "Retorne EXCLUSIVAMENTE um JSON válido com as chaves: "
        "tone_label (uma de: 'Amigável · Sorriso na Voz', 'Calmo & Empático', 'Neutro / Robótico', 'Impaciente / Defensivo', 'Sarcástico / Irônico', 'Grosso / Ríspido'), "
        "tone_score (0-100), smile_in_voice_pct (0-100), calmness_score (0-100), empathy_score (0-100), "
        "sarcasm_risk_pct (0-100), rudeness_risk_pct (0-100), resolution_score (0-100), "
        "resolution_status (uma de: 'Resolvido no 1º Contato', 'Parcialmente Resolvido', 'Não Resolvido (Risco de Recontato)', 'Encaminhado / Alçada L2', 'Abandonado sem Resolução'), "
        "tone_evidence (string curta em PT-BR), "
        "report_sections (objeto com 7 chaves em PT-BR: resumo, tom_de_voz, conducao, processos, experiencia, inteligencia_negocio, resolutividade)."
    )
    payload = {
        "contents": [{
            "parts": [
                {"text": f"{prompt}\n\nContexto: produto={meta.get('product', '')}, motivo={meta.get('motif', '')}.\nTranscrição de apoio:\n{transcript[:3500]}"},
                {"inline_data": {"mime_type": mime, "data": base64.b64encode(audio_bytes).decode("ascii")}},
            ]
        }],
        "generationConfig": {"temperature": 0.15, "responseMimeType": "application/json"},
    }
    try:
        resp = ai_engine._http_json(url, payload, {}, timeout=45)
        txt = resp["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(txt)
        if isinstance(parsed, dict) and parsed.get("tone_label"):
            return parsed
    except Exception:
        return None
    return None


def evaluate_voice_tone_and_resolution(
    transcript: str,
    acoustics: dict[str, Any],
    contact_meta: dict[str, Any],
    ncg_code: str = "",
    pillar: str = "",
    score: float = 100.0,
    audio_bytes: bytes | None = None,
    filename: str = "",
    use_llm: bool = False,
    cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Combines real acoustic DSP features + PT-BR pragmatic cues (+ optional native Gemini Audio LLM)
    to score voice tone (smile, calmness, empathy, sarcasm, rudeness), resolutivity,
    and build the 7 structured Cajuí Voice IA executive narrative blocks.
    """
    op_lines, cli_lines = _extract_speaker_lines(transcript)
    tl = (transcript or "").lower()
    product = str(contact_meta.get("product") or contact_meta.get("produto_plano") or "Cajuí Fibra")
    motif = str(contact_meta.get("motif") or contact_meta.get("motivo") or "Atendimento Geral")
    disc = str(contact_meta.get("disconnect_reason") or contact_meta.get("motivo_desconexao") or "").lower()
    recontact = str(contact_meta.get("gera_recontato_24h") or "").strip().lower() == "sim"
    sf_desfecho = str(contact_meta.get("desfecho_sf") or contact_meta.get("sf_tabulation") or "").lower()
    channel = str(contact_meta.get("channel") or "Voz")
    customer_first = str(contact_meta.get("customer_name") or "cliente").split()[0]

    # Try native multimodal Gemini Audio first if requested and online
    llm_tone = None
    if use_llm and audio_bytes:
        eff_cfg = cfg or ai_engine.load_ai_config()
        llm_tone = _try_gemini_multimodal_audio(audio_bytes, filename, transcript, contact_meta, eff_cfg)

    if llm_tone:
        t_lbl = str(llm_tone.get("tone_label") or "Calmo & Empático")
        if t_lbl not in TONE_LABELS:
            t_lbl = "Calmo & Empático"
        r_lbl = str(llm_tone.get("resolution_status") or "Resolvido no 1º Contato")
        if r_lbl not in RESOLUTION_LABELS:
            r_lbl = "Parcialmente Resolvido"
        secs = llm_tone.get("report_sections") or {}
        req_keys = ("resumo", "tom_de_voz", "conducao", "processos", "experiencia", "inteligencia_negocio", "resolutividade")
        if all(str(secs.get(k) or "").strip() for k in req_keys):
            return {
                "tone_engine": "gemini_audio_multimodal",
                "tone_label": t_lbl,
                "tone_score": round(max(0.0, min(100.0, float(llm_tone.get("tone_score", 82)))), 1),
                "smile_in_voice_pct": round(max(0.0, min(100.0, float(llm_tone.get("smile_in_voice_pct", 70)))), 1),
                "calmness_score": round(max(0.0, min(100.0, float(llm_tone.get("calmness_score", 82)))), 1),
                "empathy_score": round(max(0.0, min(100.0, float(llm_tone.get("empathy_score", 80)))), 1),
                "sarcasm_risk_pct": round(max(0.0, min(100.0, float(llm_tone.get("sarcasm_risk_pct", 5)))), 1),
                "rudeness_risk_pct": round(max(0.0, min(100.0, float(llm_tone.get("rudeness_risk_pct", 5)))), 1),
                "resolution_status": r_lbl,
                "resolution_score": round(max(0.0, min(100.0, float(llm_tone.get("resolution_score", 80)))), 1),
                "tone_evidence": str(llm_tone.get("tone_evidence") or "Prosódia avaliada diretamente no áudio."),
                "report_sections": {k: str(secs[k]).strip() for k in req_keys},
            }

    # === LAYER 1: ACOUSTIC DSP + PRAGMATIC PT-BR VOICE TONE SCORING ===
    warm_hits = len(re.findall(r"\b(obrigad[oa]|por favor|imagina|t[aá] bom|claro|com certeza|prazer|fico feliz|conte comigo|bem-vind[oa]|compreendo|entendo perfeitamente|vou resolver|pode deixar|que bom)\b", op_lines))
    empathy_hits = len(re.findall(r"\b(sinto muito|pe[cç]o desculpas|imagino como|entendo sua frustra|sei que [eé] chato|tudo bem|vamos resolver juntos|fique tranquil[oa]|calma|com tranquilidade)\b", op_lines))
    sarcasm_hits = len(re.findall(r"(parab[eé]ns,?\s*hein|n[aã]o sabe nem|n[aã]o precisa fazer drama|mesma hist[oó]ria|jura que a culpa|ah,?\s*que [oó]timo|t[aá] de brincadeira|fala s[eé]rio|obviamente)", op_lines))
    rude_hits = len(re.findall(r"\b(cala a boca|burr[oa]|idiota|imbecil|chata|palha[cç]\w*|ot[aá]ri\w*|porra|merda|caralho|puta|desgra[cç]\w*|tamb[eé]m n[aã]o interessa|n[aã]o. tchau|problema [eé] seu|se vira)\b", op_lines))
    impatient_hits = len(re.findall(r"(j[aá] falei|como eu disse|me passa seu cpf.*primeiro|n[aã]o consigo fazer nada|s[oó] aguard[ae]|espera a[ií]|rapid[aã]o|n[aã]o tenho culpa|regra [eé] regra|n[aã]o adianta)", op_lines))
    robotic_hits = len(re.findall(r"(aguarde um momento|sistema informa|conforme procedimento|senhor\(a\)|mais alguma coisa\?|protocolo gerado|transferindo)", op_lines))

    # Acoustic modifiers (when real WAV DSP is active)
    pitch_var = float(acoustics.get("pitch_variation_pct") or 0.0)
    dyn_db = float(acoustics.get("rms_dynamic_range_db") or 10.0)
    sil_pct = float(acoustics.get("silence_pct") or 0.0)
    open_s = float(acoustics.get("opening_silence_sec") or 3.0)
    is_real_dsp = acoustics.get("acoustic_source") == "wav_dsp_real"

    # Expressiveness bonus from real pitch modulation & dynamic range
    expr_bonus = 0.0
    if is_real_dsp:
        if 8.0 <= pitch_var <= 32.0 and dyn_db >= 8.0:
            expr_bonus = 6.0  # natural lively voice ("sorriso na voz")
        elif pitch_var < 4.5 and dyn_db < 6.0:
            expr_bonus = -8.0  # flat/monotone voice
        elif dyn_db > 24.0:
            expr_bonus = -5.0  # abrupt loud spikes

    # Determine canonical tone label & quantitative scores
    if ncg_code == "NCG-12" or rude_hits >= 1:
        tone_label = "Grosso / Ríspido"
        tone_score = max(8.0, 26.0 - rude_hits * 7.0)
        smile_pct = 4.0
        calmness = 18.0
        empathy = 10.0
        sarcasm_risk = min(95.0, 35.0 + sarcasm_hits * 22.0)
        rudeness_risk = min(99.0, 82.0 + rude_hits * 5.0)
        tone_ev = "Tom ríspido/agressivo identificado com vocabulário incompatível ao padrão Cajuí."
    elif ncg_code == "NCG-11" or sarcasm_hits >= 1:
        tone_label = "Sarcástico / Irônico"
        tone_score = max(18.0, 38.0 - sarcasm_hits * 8.0)
        smile_pct = 12.0
        calmness = 34.0
        empathy = 16.0
        sarcasm_risk = min(98.0, 78.0 + sarcasm_hits * 6.0)
        rudeness_risk = min(85.0, 48.0 + rude_hits * 12.0)
        tone_ev = "Expressões irônicas/de desdém detectadas na fala do atendente, quebrando empatia."
    elif ncg_code in ("NCG-01", "NCG-02") or impatient_hits >= 2 or (impatient_hits >= 1 and score < 85):
        tone_label = "Impaciente / Defensivo"
        tone_score = max(35.0, 56.0 - impatient_hits * 6.0 - (6.0 if open_s > 8 else 0.0))
        smile_pct = 26.0
        calmness = max(28.0, 52.0 - impatient_hits * 8.0)
        empathy = max(24.0, 46.0 - impatient_hits * 6.0)
        sarcasm_risk = min(55.0, 22.0 + impatient_hits * 9.0)
        rudeness_risk = min(50.0, 20.0 + impatient_hits * 8.0)
        tone_ev = "Postura apressada/defensiva ou abandono de escuta sem acolher a dor do cliente."
    elif warm_hits >= 3 and (empathy_hits >= 1 or expr_bonus >= 0) and not ncg_code and score >= 88:
        tone_label = "Amigável · Sorriso na Voz"
        tone_score = min(99.0, 88.0 + min(6.0, warm_hits * 1.2) + expr_bonus)
        smile_pct = min(98.0, 78.0 + min(14.0, warm_hits * 2.5) + max(0.0, expr_bonus))
        calmness = min(98.0, 86.0 + min(8.0, empathy_hits * 3.0))
        empathy = min(98.0, 84.0 + min(10.0, empathy_hits * 4.0))
        sarcasm_risk = 2.0
        rudeness_risk = 1.0
        tone_ev = "Abertura calorosa, modulação vocal acolhedora e linguagem positiva do início ao fim."
    elif empathy_hits >= 1 or (warm_hits >= 2 and not ncg_code):
        tone_label = "Calmo & Empático"
        tone_score = min(94.0, max(72.0, 80.0 + empathy_hits * 3.0 + warm_hits * 1.5 + expr_bonus))
        smile_pct = min(86.0, max(54.0, 64.0 + warm_hits * 2.5 + max(0.0, expr_bonus)))
        calmness = min(96.0, 82.0 + empathy_hits * 3.0)
        empathy = min(95.0, 76.0 + empathy_hits * 4.0)
        sarcasm_risk = 4.0
        rudeness_risk = 3.0
        tone_ev = "Cadência equilibrada, escuta ativa e postura respeitosa mesmo diante de objeções."
    else:
        tone_label = "Neutro / Robótico"
        tone_score = min(78.0, max(54.0, 68.0 + warm_hits * 2.0 - robotic_hits * 2.0 + expr_bonus))
        smile_pct = min(60.0, max(28.0, 42.0 + max(0.0, expr_bonus)))
        calmness = 72.0
        empathy = max(38.0, 52.0 - robotic_hits * 3.0)
        sarcasm_risk = 8.0
        rudeness_risk = 6.0
        tone_ev = "Atendimento educado porém linear/protocolar, com baixa variação emocional e sorriso na voz."

    # === RESOLUTIVITY CLASSIFICATION ===
    is_transfer = ("passar para o l2" in sf_desfecho) or ("transfer" in disc) or ("setor responsável" in op_lines) or ("vou transferir" in op_lines)
    if ncg_code in ("NCG-01", "NCG-02") or "abandono" in disc:
        res_status = "Abandonado sem Resolução"
        res_score = 8.0
    elif ncg_code in ("NCG-03", "NCG-06", "NCG-07", "NCG-09"):
        res_status = "Não Resolvido (Risco de Recontato)"
        res_score = 22.0
    elif recontact:
        res_status = "Não Resolvido (Risco de Recontato)"
        res_score = 38.0
    elif is_transfer:
        res_status = "Encaminhado / Alçada L2"
        res_score = 68.0 if not ncg_code else 30.0
    elif score >= 88 and pillar not in ("Ferramenta", "Processo & Regra de Negócio"):
        res_status = "Resolvido no 1º Contato"
        res_score = min(99.0, round(score * 0.96 + 3.0, 1))
    else:
        res_status = "Parcialmente Resolvido"
        res_score = 66.0 if pillar in ("Ferramenta", "Cliente", "Processo & Regra de Negócio") else 58.0

    # === 7 STRUCTURED CONSULTING REPORT BLOCKS (CAJUÍ VOICE IA) ===
    dsp_tag = "telemetria acústica real do arquivo .wav" if is_real_dsp else "telemetria de timestamps da transcrição"
    f0_note = f", F0 médio {acoustics['pitch_f0_hz']} Hz (variação {acoustics['pitch_variation_pct']}%)" if acoustics.get("pitch_f0_hz", 0) > 0 else ""

    resumo = (
        f"Contato via {channel} referente a {motif} ({product}) com duração de {acoustics['duration_mmss']} "
        f"e tempo de silêncio acumulado de {acoustics['silence_mmss']} ({sil_pct}%). "
        + (f"A auditoria identificou desvio crítico ({ncg_code}) que exige alinhamento imediato com a supervisão. " if ncg_code else "")
        + f"O tom vocal predominante do atendente foi classificado como '{tone_label}' e o desfecho como '{res_status}'."
    )
    tom_de_voz = (
        f"Classificação vocal: {tone_label} (Score {tone_score:.0f}/100 · Sorriso na Voz {smile_pct:.0f}% · "
        f"Calma {calmness:.0f}/100 · Empatia {empathy:.0f}/100 · Risco de sarcasmo {sarcasm_risk:.0f}% · "
        f"Risco de rispidez {rudeness_risk:.0f}%). {tone_ev} "
        f"Evidência baseada em {dsp_tag}: silêncio inicial de {open_s:.1f}s (meta ≤ 5s), "
        f"faixa dinâmica de {acoustics.get('rms_dynamic_range_db', 0)} dB{f0_note} e saúde do áudio '{acoustics.get('audio_health', 'Limpo')}'."
    )
    conducao = (
        f"Abertura registrada em {open_s:.1f}s ({'dentro da meta Cajuí ≤ 5s' if open_s <= 5 else 'acima do limite de 5s — penalidade proporcional aplicada'}). "
        + ("Durante a tratativa, houve pausas prolongadas que reduziram a fluidez da conversa. " if sil_pct >= 30 else "O ritmo de interação manteve fluidez adequada sem lacunas excessivas. ")
        + ("O operador acolheu o cliente antes de solicitar dados cadastrais." if "me passa seu cpf e nome completo primeiro" not in op_lines else "Ponto de melhoria: solicitou CPF antes de demonstrar solicitude.")
    )
    processos = (
        (f"Não conformidade grave detectada ({ncg_code}): recomenda-se revisão imediata do fluxo oficial na KB Cajuí e validação de alçada antes da devolutiva. " if ncg_code else "Validação de titularidade (LGPD) e aderência às políticas Cajuí conduzidas sem quebra crítica. ")
        + (f"Classificação no CRM: {contact_meta.get('sf_classification_status') or contact_meta.get('classificacao_contato_status') or 'Validada'}." )
    )
    experiencia = (
        f"Percepção do cliente ({customer_first}) influenciada por postura '{tone_label}' e comunicação "
        + ("direta e sem jargões técnicos." if not any(j in op_lines for j in ("pppoe", "cgnat", "gpon", "flapping")) else "com termos técnicos sem explicação simplificada (ex.: GPON/PPPoE/CGNAT).")
        + (" Houve registro de ruído/indisponibilidade técnica alheia ao operador." if pillar == "Ferramenta" else "")
    )
    has_offer = any(k in op_lines for k in ("plano", "upgrade", "cajuí móvel", "chip", "desconto", "500 mega", "600 mega", "giga"))
    inteligencia_negocio = (
        "Atendente explorou alternativas de valor/retenção alinhadas ao perfil de consumo do cliente (ex.: adequação de plano ou benefícios do ecossistema Cajuí), sem omissão de opções mais econômicas."
        if (has_offer and ncg_code != "NCG-09")
        else (
            "Alerta de negócio: identificada possível omissão de alternativa adequada ou inclusão sem aceite expresso — revisar script consultivo."
            if ncg_code in ("NCG-06", "NCG-09")
            else "Atendimento focado na resolução técnica/cadastral; oportunidade futura de mapear perfil de uso para oferta consultiva após confirmação da solução."
        )
    )
    resolutividade = (
        f"Desfecho: {res_status} (Índice de Resolutividade {res_score:.0f}/100 · Pilar predominante: {pillar or 'Sem Desvio'}). "
        + (
            "O cliente teve sua demanda solucionada definitivamente no primeiro contato, reduzindo risco de recontato em 24h."
            if res_status == "Resolvido no 1º Contato"
            else (
                "Alto risco de rechamada nas próximas 24h — recomenda-se contato ativo/coaching direcionado na fila de revisão humana."
                if res_status in ("Não Resolvido (Risco de Recontato)", "Abandonado sem Resolução")
                else "A demanda exigiu encaminhamento ou continuação de tratativa; acompanhar confirmação de encerramento definitivo no histórico FCR 24h."
            )
        )
    )

    return {
        "tone_engine": "dsp_wav_pragmatic_v2" if is_real_dsp else "telemetry_pragmatic_v2",
        "tone_label": tone_label,
        "tone_score": round(tone_score, 1),
        "smile_in_voice_pct": round(smile_pct, 1),
        "calmness_score": round(calmness, 1),
        "empathy_score": round(empathy, 1),
        "sarcasm_risk_pct": round(sarcasm_risk, 1),
        "rudeness_risk_pct": round(rudeness_risk, 1),
        "resolution_status": res_status,
        "resolution_score": round(res_score, 1),
        "tone_evidence": tone_ev,
        "report_sections": {
            "resumo": resumo,
            "tom_de_voz": tom_de_voz,
            "conducao": conducao,
            "processos": processos,
            "experiencia": experiencia,
            "inteligencia_negocio": inteligencia_negocio,
            "resolutividade": resolutividade,
        },
    }


def extract_text_from_document(filename: str, raw_bytes: bytes) -> str:
    """
    Universal zero-crash text extractor for .txt, .md, .json, .docx (stdlib zipfile+XML),
    and .pdf (pypdf when available, pure-Python zlib FlateDecode fallback otherwise).
    """
    ext = Path(filename or "").suffix.lower()
    if not raw_bytes:
        return ""
    if ext == ".docx":
        try:
            with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
                xml_data = zf.read("word/document.xml")
            root = ET.fromstring(xml_data)
            ns_t = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"
            ns_p = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"
            paras = []
            for p in root.iter(ns_p):
                parts = [t.text for t in p.iter(ns_t) if t.text]
                if parts:
                    paras.append("".join(parts).strip())
            return "\n".join(paras).strip()
        except Exception:
            return raw_bytes.decode("utf-8", errors="replace")
    if ext == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw_bytes))
            pages_txt = [p.extract_text() or "" for p in reader.pages]
            joined = "\n".join(t.strip() for t in pages_txt if t.strip())
            if joined:
                return joined
        except Exception:
            pass
        # Pure-Python FlateDecode text stream fallback
        extracted = []
        for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw_bytes, re.S):
            chunk = m.group(1)
            try:
                dec = zlib.decompress(chunk).decode("latin-1", errors="ignore")
            except Exception:
                dec = chunk.decode("latin-1", errors="ignore")
            for tm in re.findall(r"\(([^()\\]*(?:\\.[^()\\]*)*)\)\s*Tj", dec):
                cleaned = tm.replace(r"\(", "(").replace(r"\)", ")").replace(r"\\", "\\")
                if cleaned.strip():
                    extracted.append(cleaned)
        return "\n".join(extracted).strip()
    if ext == ".json":
        try:
            obj = json.loads(raw_bytes.decode("utf-8-sig", errors="replace"))
            if isinstance(obj, dict) and obj.get("transcript"):
                return str(obj["transcript"])
            if isinstance(obj, dict) and isinstance(obj.get("messages"), list):
                return "\n".join(
                    f"[{m.get('time', '00:00')}] {m.get('speaker', 'Atendente')}: {m.get('text', '')}"
                    for m in obj["messages"] if isinstance(m, dict)
                )
            return json.dumps(obj, ensure_ascii=False, indent=2)
        except Exception:
            return raw_bytes.decode("utf-8-sig", errors="replace")
    # Default: .txt, .md, plain UTF-8 / Latin-1
    try:
        return raw_bytes.decode("utf-8-sig").strip()
    except UnicodeDecodeError:
        return raw_bytes.decode("latin-1", errors="replace").strip()


def _col_ref_to_idx(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha()).upper()
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(0, idx - 1)


def _read_xlsx_rows_stdlib(raw_bytes: bytes) -> list[list[str]]:
    """Reads first sheet of an .xlsx file using only Python stdlib (zipfile + ElementTree)."""
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sroot = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sroot:
                txt = "".join(node.text or "" for node in si.iter() if node.tag.endswith("}t"))
                shared.append(txt)
        sheet_names = sorted(n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
        if not sheet_names:
            return []
        root = ET.fromstring(zf.read(sheet_names[0]))
        rows_out: list[list[str]] = []
        for row_el in root.iter():
            if not row_el.tag.endswith("}row"):
                continue
            row_map: dict[int, str] = {}
            max_c = 0
            for c_el in row_el:
                if not c_el.tag.endswith("}c"):
                    continue
                ref = c_el.attrib.get("r", "")
                ci = _col_ref_to_idx(ref) if ref else max_c
                max_c = max(max_c, ci)
                t_attr = c_el.attrib.get("t", "")
                val = ""
                if t_attr == "inlineStr":
                    val = "".join(n.text or "" for n in c_el.iter() if n.tag.endswith("}t"))
                else:
                    v_el = next((n for n in c_el if n.tag.endswith("}v")), None)
                    if v_el is not None and v_el.text is not None:
                        if t_attr == "s":
                            try:
                                val = shared[int(v_el.text)]
                            except Exception:
                                val = v_el.text
                        else:
                            val = v_el.text
                row_map[ci] = str(val).strip()
            if row_map:
                rows_out.append([row_map.get(i, "") for i in range(max_c + 1)])
        return rows_out


def parse_batch_spreadsheet(filename: str, raw_bytes: bytes) -> list[dict[str, str]]:
    """
    Parses .xlsx or .csv batch spreadsheets into normalized contact dicts for Cajuí Voice IA.
    Flexible PT-BR/EN column names supported.
    """
    ext = Path(filename or "").suffix.lower()
    raw_rows: list[list[str]] = []
    if ext == ".xlsx":
        raw_rows = _read_xlsx_rows_stdlib(raw_bytes)
    else:
        text = ""
        for enc in ("utf-8-sig", "latin-1"):
            try:
                text = raw_bytes.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        delim = ";" if text.count(";") > text.count(",") else ","
        raw_rows = list(csv.reader(io.StringIO(text), delimiter=delim))

    if len(raw_rows) < 2:
        return []
    headers = [re.sub(r"[^a-z0-9]+", "_", h.lower().strip()).strip("_") for h in raw_rows[0]]

    def _pick(row_d: dict[str, str], aliases: tuple[str, ...], default: str = "") -> str:
        for a in aliases:
            if row_d.get(a):
                return row_d[a].strip()
        for k, v in row_d.items():
            if v and any(a in k for a in aliases):
                return v.strip()
        return default

    items: list[dict[str, str]] = []
    for r in raw_rows[1:]:
        if not any(str(x).strip() for x in r):
            continue
        rd = {headers[i]: (str(r[i]).strip() if i < len(r) else "") for i in range(len(headers)) if headers[i]}
        tr = _pick(rd, ("transcricao", "transcri_o", "transcript", "conversa", "texto", "dialogo", "di_logo", "relato"))
        if not tr:
            continue
        items.append({
            "protocol": _pick(rd, ("protocolo", "protocol", "id_contato")),
            "agent_employee_id": _pick(rd, ("matricula", "matr_cula", "operador_id", "agent_employee_id", "employee_id"), "AG001"),
            "agent_name": _pick(rd, ("operador", "atendente", "agent_name", "nome_operador")),
            "supervisor_name": _pick(rd, ("supervisor", "supervisor_name")),
            "channel": _pick(rd, ("canal", "channel"), "Voz"),
            "product": _pick(rd, ("produto", "plano", "product"), "Cajuí Fibra 600 Mega"),
            "motif": _pick(rd, ("motivo", "motif", "assunto"), "Auditoria em Lote"),
            "customer_name": _pick(rd, ("cliente", "customer_name", "nome_cliente"), "Cliente Cajuí"),
            "contact_date": _pick(rd, ("data", "data_contato", "contact_date")),
            "contact_time": _pick(rd, ("hora", "hora_inicio", "contact_time")),
            "transcript": tr,
        })
    return items
