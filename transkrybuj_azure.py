#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Transkrypcja przez Azure AI Speech - model MAI-Transcribe-1.5 (LLM Speech API).

MAI-Transcribe daje najlepsza jakosc tekstu, ale zwraca calosc jako jeden blok
bez znacznikow czasu. Dlatego ten skrypt DZIELI nagranie na krotkie kawalki
(w miejscach ciszy), transkrybuje kazdy osobno i stempluje go czasem poczatku.
Efekt: jakosc MAI + znaczniki czasu do importu w transkrypcja.html.

UWAGA: ten tryb WYSYLA nagranie do chmury Microsoft (Azure). Do pracy offline
uzyj 'transkrybuj.bat'. Zalecany region zasobu: North Europe (dane w UE).

Konfiguracja: plik 'azure_config.txt' (KEY=..., ENDPOINT=...).
Opcjonalne slowa kluczowe: 'slowa_kluczowe.txt'.

Uzycie:
    python transkrybuj_azure.py "nagranie.m4a"
    python transkrybuj_azure.py "nagranie.m4a" --chunk 60     (dluzsze kawalki)
    python transkrybuj_azure.py "nagranie.m4a" --no-chunk     (jeden blok, bez czasow)
    python transkrybuj_azure.py "nagranie.m4a" --style display
"""

import sys, os, json, argparse, tempfile, io, wave

API_VERSION = "2025-10-15"
MODEL = "mai-transcribe-1.5"
RATE = 16000


def fmt_time(seconds: float) -> str:
    if seconds is None or seconds < 0:
        seconds = 0
    seconds = int(seconds)
    return f"{seconds//3600:02d}:{(seconds%3600)//60:02d}:{seconds%60:02d}"


def pick_file() -> str:
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk(); root.withdraw()
        p = filedialog.askopenfilename(
            title="Wybierz nagranie do transkrypcji (Azure)",
            filetypes=[("Pliki audio", "*.m4a *.mp3 *.wav *.ogg *.aac *.flac *.mp4"),
                       ("Wszystkie pliki", "*.*")])
        root.destroy(); return p
    except Exception:
        return ""


def load_config():
    key = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    endpoint = os.environ.get("AZURE_SPEECH_ENDPOINT", "").strip()
    cfg = os.path.join(os.path.dirname(os.path.abspath(__file__)), "azure_config.txt")
    if (not key or not endpoint) and os.path.isfile(cfg):
        with open(cfg, "r", encoding="utf-8-sig") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1); k = k.strip().upper(); v = v.strip()
                if k == "KEY" and not key: key = v
                elif k == "ENDPOINT" and not endpoint: endpoint = v
    return key, endpoint.rstrip("/")


def load_phrases():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "slowa_kluczowe.txt")
    if not os.path.isfile(p):
        return []
    out = []
    with open(p, "r", encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out[:2000]


def to_wav(src: str, dst: str, rate: int = RATE):
    """Konwersja dowolnego audio -> WAV mono PCM 16 kHz."""
    import av
    in_c = av.open(src)
    in_s = in_c.streams.audio[0]
    out_c = av.open(dst, mode="w")
    out_s = out_c.add_stream("pcm_s16le", rate=rate, layout="mono")
    resampler = av.AudioResampler(format="s16", layout="mono", rate=rate)
    for frame in in_c.decode(in_s):
        frame.pts = None
        for rf in resampler.resample(frame):
            for pkt in out_s.encode(rf):
                out_c.mux(pkt)
    for pkt in out_s.encode(None):
        out_c.mux(pkt)
    out_c.close(); in_c.close()


def read_wav_mono(path):
    import numpy as np
    w = wave.open(path, "rb")
    rate = w.getframerate()
    ch = w.getnchannels()
    raw = w.readframes(w.getnframes())
    w.close()
    samples = np.frombuffer(raw, dtype="<i2")
    if ch > 1:                       # awaryjnie: usredniamy do mono
        samples = samples.reshape(-1, ch).mean(axis=1).astype("<i2")
    return samples, rate


def find_boundaries(samples, rate, target_s=45, search_s=8, min_s=10):
    """Granice kawalkow ~target_s, ciete w najcichszym punkcie w oknie +-search_s."""
    import numpy as np
    n = len(samples)
    fr = int(0.02 * rate)                      # ramka 20 ms
    nf = n // fr
    if nf == 0:
        return [0, n]
    energy = np.abs(samples[:nf*fr].reshape(nf, fr).astype(np.int32)).mean(axis=1)
    bounds = [0]
    pos = 0
    tgt = int(target_s * rate); sr = int(search_s * rate); mn = int(min_s * rate)
    while pos + tgt < n:
        center = pos + tgt
        lo = max(pos + mn, center - sr)
        hi = min(n, center + sr)
        f_lo, f_hi = lo // fr, min(nf, hi // fr)
        cut = center if f_hi <= f_lo else (f_lo + int(np.argmin(energy[f_lo:f_hi]))) * fr
        bounds.append(cut); pos = cut
    bounds.append(n)
    return bounds


def wav_bytes(samples, rate):
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
    w.writeframes(samples.astype("<i2").tobytes())
    w.close()
    return buf.getvalue()


def transcribe_bytes(httpx, url, key, data_bytes, definition):
    files = {"audio": ("chunk.wav", data_bytes, "audio/wav")}
    data = {"definition": json.dumps(definition)}
    headers = {"Ocp-Apim-Subscription-Key": key}
    r = httpx.post(url, headers=headers, files=files, data=data, timeout=300)
    if r.status_code != 200:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
    j = r.json()
    cp = j.get("combinedPhrases") or []
    if cp:
        return (cp[0].get("text") or "").strip()
    ph = j.get("phrases") or []
    return " ".join((p.get("text") or "").strip() for p in ph).strip()


def main():
    ap = argparse.ArgumentParser(description="Transkrypcja przez Azure MAI-Transcribe-1.5.")
    ap.add_argument("input", nargs="?")
    ap.add_argument("--language", default="pl")
    ap.add_argument("--style", default="verbatim", choices=["verbatim", "display"])
    ap.add_argument("--chunk", type=int, default=45, help="Dlugosc kawalka w sekundach (domyslnie 45)")
    ap.add_argument("--no-chunk", dest="chunking", action="store_false",
                    help="Wyslij calosc jako jeden blok (najlepszy tekst, ale bez znacznikow czasu)")
    ap.set_defaults(chunking=True)
    args = ap.parse_args()

    src = args.input or pick_file()
    if not src or not os.path.isfile(src):
        print(f"BLAD: nie znaleziono pliku: {src}")
        input("Nacisnij Enter, aby zamknac..."); return 1

    key, endpoint = load_config()
    if not key or not endpoint:
        print("BLAD: brak konfiguracji Azure w 'azure_config.txt' (KEY=..., ENDPOINT=...).")
        input("Nacisnij Enter, aby zamknac..."); return 1

    try:
        import httpx, numpy  # noqa
    except ImportError as e:
        print(f"BLAD: brak biblioteki ({e}). Zainstaluj: pip install httpx numpy")
        input("Nacisnij Enter, aby zamknac..."); return 1

    definition = {
        "locales": [args.language],
        "enhancedMode": {"enabled": True, "model": MODEL, "transcribeStyle": args.style},
    }
    phrases = load_phrases()
    if phrases:
        definition["phraseList"] = {"phrases": phrases}

    url = f"{endpoint}/speechtotext/transcriptions:transcribe?api-version={API_VERSION}"
    print("=" * 60)
    print(f"Plik:   {src}")
    print(f"Model:  {MODEL} | styl: {args.style} | jezyk: {args.language}")
    print(f"Tryb:   {'kawalki po ' + str(args.chunk) + ' s (ze znacznikami czasu)' if args.chunking else 'jeden blok (bez czasow)'}")
    if phrases: print(f"Slowa kluczowe: {len(phrases)}")
    print("=" * 60)

    stem = os.path.splitext(src)[0]
    txt_path = stem + ".transkrypcja.txt"
    json_path = stem + ".transkrypcja.json"
    seg_list = []

    # zawsze najpierw WAV mono 16k (potrzebne do dzielenia)
    tmp_wav = None
    fd, tmp_wav = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    print("Przygotowuje audio...")
    to_wav(src, tmp_wav)

    try:
        if not args.chunking:
            with open(tmp_wav, "rb") as f:
                text = transcribe_bytes(httpx, url, key, f.read(), definition)
            if text:
                seg_list.append({"start": 0, "end": 0, "text": text})
        else:
            samples, rate = read_wav_mono(tmp_wav)
            bounds = find_boundaries(samples, rate, target_s=args.chunk)
            total = len(bounds) - 1
            print(f"Podzielono na {total} kawalkow. Wysylam do Azure...")
            for i in range(total):
                a, b = bounds[i], bounds[i+1]
                start = a / rate
                try:
                    text = transcribe_bytes(httpx, url, key, wav_bytes(samples[a:b], rate), definition)
                except Exception as e:
                    print(f"  [{fmt_time(start)}] BLAD kawalka {i+1}/{total}: {e}")
                    continue
                if text:
                    print(f"  ({i+1}/{total}) [{fmt_time(start)}] {text[:60]}")
                    seg_list.append({"start": start, "end": b / rate, "text": text})
    finally:
        if tmp_wav and os.path.isfile(tmp_wav):
            try: os.remove(tmp_wav)
            except OSError: pass

    with open(txt_path, "w", encoding="utf-8") as ftxt:
        for s in seg_list:
            ftxt.write(f"[{fmt_time(s['start'])}] {s['text']}\n")
    with open(json_path, "w", encoding="utf-8") as fj:
        json.dump({"file": os.path.basename(src), "engine": MODEL,
                   "language": args.language, "segments": seg_list},
                  fj, ensure_ascii=False, indent=2)

    print("=" * 60)
    print(f"GOTOWE. Zapisano {len(seg_list)} segmentow.")
    print(f"  TXT:  {txt_path}")
    print(f"  JSON: {json_path}")
    print("=" * 60)
    print("Otworz 'transkrypcja.html' i kliknij 'Importuj'.")
    input("Nacisnij Enter, aby zamknac...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
