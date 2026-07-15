#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Poprawa jakosci audio (oczyszczenie mowy) - lokalnie, offline.

Odszumia, ogranicza pasmo do mowy i normalizuje glosnosc. Wynik zapisuje jako
    <nazwa>.oczyszczone.wav
ktory mozesz ODSLUCHAC i wgrac do dowolnego silnika (Whisper / Google / Azure).

UWAGA: przy bardzo zdegradowanym nagraniu oczyszczenie nie zawsze poprawia
skutecznosc automatu - oceniaj sluchem. Zawsze zachowaj tez oryginal.

Uzycie:
    python popraw_audio.py "nagranie.m4a"
    python popraw_audio.py "nagranie.m4a" --mocno     (mocniejsze oczyszczenie)
    python popraw_audio.py "nagranie.m4a" --lekko     (delikatne)
"""

import sys, os, argparse, subprocess

CHAINS = {
    "lekko":  "highpass=f=80,afftdn=nf=-20,lowpass=f=8000,dynaudnorm=f=250:g=10",
    "srednio":"highpass=f=100,afftdn=nf=-30,lowpass=f=7500,speechnorm=e=12.5:r=0.0003:l=1,loudnorm=I=-16:TP=-1.5:LRA=11",
    "mocno":  "highpass=f=110,afftdn=nf=-40,lowpass=f=7000,adeclip,speechnorm=e=25:r=0.0005:l=1,loudnorm=I=-14:TP=-1.5:LRA=11",
}


def pick_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk(); root.withdraw()
        p = filedialog.askopenfilename(
            title="Wybierz nagranie do oczyszczenia",
            filetypes=[("Pliki audio", "*.m4a *.mp3 *.wav *.ogg *.aac *.flac *.mp4"),
                       ("Wszystkie pliki", "*.*")])
        root.destroy(); return p
    except Exception:
        return ""


def main():
    ap = argparse.ArgumentParser(description="Oczyszczanie audio (offline).")
    ap.add_argument("input", nargs="?")
    ap.add_argument("--lekko", action="store_const", dest="level", const="lekko")
    ap.add_argument("--srednio", action="store_const", dest="level", const="srednio")
    ap.add_argument("--mocno", action="store_const", dest="level", const="mocno")
    ap.set_defaults(level="srednio")
    args = ap.parse_args()

    src = args.input or pick_file()
    if not src or not os.path.isfile(src):
        print(f"BLAD: nie znaleziono pliku: {src}")
        input("Nacisnij Enter, aby zamknac..."); return 1

    try:
        import imageio_ffmpeg
        ff = imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        print("BLAD: brak 'imageio-ffmpeg'. Zainstaluj: pip install imageio-ffmpeg")
        input("Nacisnij Enter, aby zamknac..."); return 1

    dst = os.path.splitext(src)[0] + ".oczyszczone.wav"
    chain = CHAINS[args.level]
    print("=" * 60)
    print(f"Plik:     {src}")
    print(f"Poziom:   {args.level}")
    print(f"Wynik:    {dst}")
    print("=" * 60)
    print("Przetwarzam...")
    try:
        subprocess.run([ff, "-y", "-i", src, "-af", chain, "-ar", "16000", "-ac", "1", dst],
                       check=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        print("BLAD ffmpeg:")
        print((e.stderr or b"").decode("utf-8", "ignore")[:1500])
        input("Nacisnij Enter, aby zamknac..."); return 1

    print(f"GOTOWE. Odsluchaj plik i porownaj z oryginalem:\n  {dst}")
    print("Mozesz go teraz wgrac do Whispera / Google / Azure, albo do edytora jako audio.")
    input("Nacisnij Enter, aby zamknac...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
