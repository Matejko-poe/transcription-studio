#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatyczna transkrypcja nagrania (polski) - w 100% lokalnie (offline).

Silnik: faster-whisper (model Whisper OpenAI uruchamiany na Twoim komputerze).
Dzwiek NIE opuszcza komputera. Internet potrzebny tylko raz - do pobrania modelu.

Uzycie:
    python transkrybuj.py "nagranie.m4a"
    python transkrybuj.py "nagranie.m4a" --model large-v3
    python transkrybuj.py            (otworzy okno wyboru pliku)

Wynik zapisywany obok pliku audio:
    <nazwa>.transkrypcja.txt   - format: [GG:MM:SS] tekst   (do importu w narzedziu)
    <nazwa>.transkrypcja.json  - segmenty z czasem (start/end/tekst)
"""

import sys
import os
import json
import argparse


def fmt_time(seconds: float) -> str:
    if seconds is None or seconds < 0:
        seconds = 0
    seconds = int(seconds)
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def pick_file() -> str:
    """Okno wyboru pliku, gdy nie podano argumentu."""
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        path = filedialog.askopenfilename(
            title="Wybierz nagranie do transkrypcji",
            filetypes=[("Pliki audio", "*.m4a *.mp3 *.wav *.ogg *.aac *.flac *.mp4"),
                       ("Wszystkie pliki", "*.*")],
        )
        root.destroy()
        return path
    except Exception:
        return ""


def add_cuda_dll_dirs():
    """Windows: dodaj biblioteki CUDA (cuBLAS/cuDNN z pip) do sciezki DLL,
    aby ctranslate2 znalazl je i mogl uzyc GPU."""
    if os.name != "nt":
        return
    try:
        import site
        bases = [p for p in sys.path if p.lower().endswith("site-packages")]
        try:
            bases += site.getsitepackages()
        except Exception:
            pass
        seen = set()
        for base in bases:
            nvidia_dir = os.path.join(base, "nvidia")
            if not os.path.isdir(nvidia_dir):
                continue
            for name in os.listdir(nvidia_dir):
                bindir = os.path.join(nvidia_dir, name, "bin")
                if os.path.isdir(bindir) and bindir not in seen:
                    seen.add(bindir)
                    # add_dll_directory: dla zaleznosci ladowanych przez Pythona
                    try:
                        os.add_dll_directory(bindir)
                    except Exception:
                        pass
                    # PATH: ctranslate2 laduje cublas/cudnn przez LoadLibrary
                    # po nazwie - a to przeszukuje wlasnie PATH
                    os.environ["PATH"] = bindir + os.pathsep + os.environ.get("PATH", "")
    except Exception:
        pass


def enhance_audio(src, dst):
    """Oczyszczenie mowy: pasmo mowy + odszumianie + normalizacja glosnosci.
    Uzywa ffmpeg dolaczonego przez pakiet imageio-ffmpeg."""
    import subprocess, imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    chain = ("highpass=f=100,afftdn=nf=-30,lowpass=f=7500,"
             "speechnorm=e=12.5:r=0.0003:l=1,loudnorm=I=-16:TP=-1.5:LRA=11")
    subprocess.run([ff, "-y", "-i", src, "-af", chain, "-ar", "16000", "-ac", "1", dst],
                   check=True, capture_output=True)


def choose_device():
    """Wykryj GPU (CUDA); jesli brak - uzyj CPU."""
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() > 0:
            return "cuda", "float16"
    except Exception:
        pass
    return "cpu", "int8"


def main():
    parser = argparse.ArgumentParser(description="Transkrypcja polskiego nagrania (offline).")
    parser.add_argument("input", nargs="?", help="Sciezka do pliku audio (.m4a itp.)")
    parser.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "large-v3"),
                        help="Model Whisper: tiny/base/small/medium/large-v3 (domyslnie: large-v3)")
    parser.add_argument("--language", default="pl", help="Jezyk (domyslnie: pl)")
    parser.add_argument("--enhance", action="store_true",
                        help="Wstepne oczyszczenie audio (odszumianie + normalizacja) przed transkrypcja")
    parser.add_argument("--no-vad", dest="vad", action="store_false",
                        help="Wylacz filtr ciszy (VAD) - probuje odzyskac wiecej z cichych/zaszumionych fragmentow")
    parser.set_defaults(vad=True)
    args = parser.parse_args()

    input_path = args.input or pick_file()
    if not input_path:
        print("Nie wybrano pliku. Koniec.")
        input("Nacisnij Enter, aby zamknac...")
        return 1
    if not os.path.isfile(input_path):
        print(f"BLAD: nie znaleziono pliku: {input_path}")
        input("Nacisnij Enter, aby zamknac...")
        return 1

    add_cuda_dll_dirs()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("BLAD: brak biblioteki 'faster-whisper'.")
        print("Zainstaluj:  pip install faster-whisper")
        input("Nacisnij Enter, aby zamknac...")
        return 1

    device, compute_type = choose_device()
    print("=" * 60)
    print(f"Plik:    {input_path}")
    print(f"Model:   {args.model}   |  urzadzenie: {device} ({compute_type})")
    print(f"Jezyk:   {args.language}")
    print("=" * 60)
    print("Ladowanie modelu (przy pierwszym uruchomieniu model sie pobiera)...")

    model = WhisperModel(args.model, device=device, compute_type=compute_type)

    audio_path = input_path
    tmp_wav = None
    if args.enhance:
        import tempfile
        print("Oczyszczam audio (odszumianie + normalizacja)...")
        fd, tmp_wav = tempfile.mkstemp(suffix=".wav"); os.close(fd)
        try:
            enhance_audio(input_path, tmp_wav)
            audio_path = tmp_wav
        except Exception as e:
            print(f"Ostrzezenie: nie udalo sie oczyscic audio ({e}). Uzywam oryginalu.")

    print("Transkrypcja w toku... (to moze potrwac; dlugie nagrania = dluzej)")
    segments, info = model.transcribe(
        audio_path,
        language=args.language,
        beam_size=5,
        temperature=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
        condition_on_previous_text=False,      # kluczowe: kasuje zapetlenia na slabym audio
        compression_ratio_threshold=2.4,
        log_prob_threshold=-1.0,
        no_speech_threshold=0.6,
        vad_filter=args.vad,                   # filtr ciszy (mozna wylaczyc: --no-vad)
        vad_parameters=dict(min_silence_duration_ms=700),
    )
    print(f"Wykryty jezyk: {info.language} (pewnosc {info.language_probability:.0%})")

    stem = os.path.splitext(input_path)[0]
    txt_path = stem + ".transkrypcja.txt"
    json_path = stem + ".transkrypcja.json"

    seg_list = []
    with open(txt_path, "w", encoding="utf-8") as ftxt:
        for seg in segments:
            text = seg.text.strip()
            if not text:
                continue
            line = f"[{fmt_time(seg.start)}] {text}"
            print("  " + line)
            ftxt.write(line + "\n")
            seg_list.append({"start": seg.start, "end": seg.end, "text": text})

    if tmp_wav and os.path.isfile(tmp_wav):
        try: os.remove(tmp_wav)
        except OSError: pass

    with open(json_path, "w", encoding="utf-8") as fj:
        json.dump({"file": os.path.basename(input_path),
                   "language": info.language,
                   "model": args.model,
                   "segments": seg_list}, fj, ensure_ascii=False, indent=2)

    print("=" * 60)
    print(f"GOTOWE. Zapisano {len(seg_list)} segmentow.")
    print(f"  TXT:  {txt_path}")
    print(f"  JSON: {json_path}")
    print("=" * 60)
    print("Teraz otworz 'transkrypcja.html' i kliknij 'Importuj', aby wczytac wynik do poprawy.")
    input("Nacisnij Enter, aby zamknac...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
