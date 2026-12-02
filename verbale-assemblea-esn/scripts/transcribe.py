#!/usr/bin/env python3
"""Trascrive localmente l'audio di un'assemblea con faster-whisper.

Uso:
    python transcribe.py assemblea.m4a --out trascrizione.txt \
        --hint "ESN, Plenaria, Board, Mario Rossi, Anna Bianchi"

L'audio non lascia il computer. Al primo uso il modello viene scaricato da Hugging Face.
Codici di uscita: 0 ok, 2 faster-whisper non installato, 3 file non trovato, 4 errore in trascrizione.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time


def hms(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def inizio_registrazione(path: str, tz_name: str):
    """Ricava data e ora di inizio dal nome del file (es. Voce_261130_203931, 20261130_203931)."""
    base = os.path.basename(path)
    m = re.search(r"(\d{8}|\d{6})[_\- ]?(\d{6})", base)
    if m:
        d, t = m.groups()
        fmt = "%Y%m%d%H%M%S" if len(d) == 8 else "%y%m%d%H%M%S"
        try:
            return dt.datetime.strptime(d + t, fmt), "dal nome del file"
        except ValueError:
            pass
    return None, ""


def ora_metadati(path: str, tz_name: str):
    """Ora salvata nei metadati. Su alcuni telefoni (es. Samsung) è l'ora di FINE registrazione."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags=creation_time",
                              "-of", "json", path], capture_output=True, text=True, timeout=30).stdout
        ct = json.loads(out).get("format", {}).get("tags", {}).get("creation_time")
        if not ct:
            return None
        utc = dt.datetime.fromisoformat(ct.replace("Z", "+00:00"))
        try:
            from zoneinfo import ZoneInfo
            return utc.astimezone(ZoneInfo(tz_name)).replace(tzinfo=None)
        except Exception:  # noqa: BLE001
            return utc.replace(tzinfo=None)
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    p = argparse.ArgumentParser(description="Trascrizione locale con faster-whisper")
    p.add_argument("audio", help="file audio o video (m4a, mp3, wav, ogg, webm, mp4...)")
    p.add_argument("--out", help="file di testo di output (predefinito: <audio>.txt)")
    p.add_argument("--model", default="small",
                   help="tiny, base, small, medium, large-v3, large-v3-turbo (predefinito: small)")
    p.add_argument("--language", default="it")
    p.add_argument("--hint", default="",
                   help="nomi e termini ricorrenti separati da virgole, per migliorarne la grafia")
    p.add_argument("--device", default="auto", help="auto, cpu, cuda")
    p.add_argument("--compute-type", default="auto",
                   help="auto, int8 (CPU), float16 (GPU)...")
    p.add_argument("--no-timestamps", action="store_true", help="non scrivere [hh:mm:ss] a inizio riga")
    p.add_argument("--start", help="ora di inizio della registrazione (HH:MM o HH:MM:SS), se diversa da quella ricavata")
    p.add_argument("--tz", default="Europe/Rome", help="fuso orario per i metadati (predefinito Europe/Rome)")
    args = p.parse_args()

    if not os.path.isfile(args.audio):
        print(f"ERRORE: file non trovato: {args.audio}", file=sys.stderr)
        return 3

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("ERRORE: faster-whisper non è installato.\n"
              "Installa con:  pip install faster-whisper\n"
              "Se l'installazione non è possibile in questo ambiente, trascrivi l'audio con "
              "un'app Whisper sul computer o con Gemini (vedi references/trascrizione.md).",
              file=sys.stderr)
        return 2

    out = args.out or os.path.splitext(args.audio)[0] + ".txt"
    initial_prompt = None
    if args.hint.strip():
        initial_prompt = ("Verbale di un'assemblea dei soci di un'associazione studentesca. "
                          "Termini e nomi: " + args.hint.strip())

    start, fonte = inizio_registrazione(args.audio, args.tz)
    if args.start:
        try:
            h, mi, *se = (int(x) for x in args.start.split(":"))
            base_day = start.date() if start else dt.date.today()
            start = dt.datetime.combine(base_day, dt.time(h, mi, se[0] if se else 0))
            fonte = "indicata a mano"
        except ValueError:
            print(f"ATTENZIONE: --start non valido ({args.start}), lo ignoro.", file=sys.stderr)

    t0 = time.time()
    print(f"Carico il modello '{args.model}' (al primo uso viene scaricato)...", file=sys.stderr)
    try:
        model = WhisperModel(args.model, device=args.device, compute_type=args.compute_type)
        segments, info = model.transcribe(
            args.audio,
            language=args.language,
            initial_prompt=initial_prompt,
            vad_filter=True,                       # salta silenzi e rumore di fondo
            vad_parameters={"min_silence_duration_ms": 700},
            condition_on_previous_text=False,      # riduce le ripetizioni nelle registrazioni lunghe
        )
        total = info.duration or 0
        print(f"Durata audio: {hms(total)}. Trascrizione in corso...", file=sys.stderr)

        last_report = 0.0
        with open(out, "w", encoding="utf-8") as f:
            f.write(f"# Registrazione: {os.path.basename(args.audio)} (durata {hms(total)})\n")
            if start:
                f.write(f"# Inizio registrazione: {start.strftime('%d/%m/%Y %H:%M:%S')} ({fonte}, da verificare)\n")
                f.write("# Formato righe: [tempo dall'inizio | ora reale] testo\n\n")
            else:
                meta = ora_metadati(args.audio, args.tz)
                if meta and total:
                    f.write(f"# Ora nei metadati: {meta.strftime('%d/%m/%Y %H:%M:%S')}. A seconda del telefono è "
                            f"l'inizio oppure la fine della registrazione (in quel caso l'inizio sarebbe "
                            f"{(meta - dt.timedelta(seconds=total)).strftime('%H:%M:%S')}). "
                            "Verifica e rilancia con --start HH:MM per avere l'ora reale.\n\n")
                else:
                    f.write("# Inizio registrazione non ricavabile: usa --start HH:MM per avere l'ora reale\n\n")
            for seg in segments:
                text = seg.text.strip()
                if not text:
                    continue
                if args.no_timestamps:
                    line = text
                elif start:
                    ora = (start + dt.timedelta(seconds=seg.start)).strftime("%H:%M:%S")
                    line = f"[{hms(seg.start)} | {ora}] {text}"
                else:
                    line = f"[{hms(seg.start)}] {text}"
                f.write(line + "\n")
                f.flush()
                if total and seg.end - last_report >= 300:  # avanzamento ogni 5 minuti di audio
                    last_report = seg.end
                    print(f"  {hms(seg.end)} / {hms(total)} ({seg.end / total:.0%})", file=sys.stderr)
    except Exception as e:  # noqa: BLE001
        print(f"ERRORE durante la trascrizione: {e}", file=sys.stderr)
        return 4

    print(f"Fatto in {hms(time.time() - t0)}. Trascrizione salvata in: {out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
