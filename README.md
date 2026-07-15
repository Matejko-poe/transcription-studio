# Transcription Studio

A lightweight toolkit for turning audio recordings into **accurate, timestamped,
speaker-labelled transcripts** — built for careful manual work (e.g. legal /
evidentiary transcription) with optional AI assistance.

It combines a **browser-based transcription editor** (offline, no install) with
optional **local** and **cloud** speech-to-text engines and an **audio cleanup**
step. The editor UI is available in **English and Polish** (auto-detected from your
system language, switchable at any time).

> **Not legal advice.** Automatic output is always a *draft*. Verify every line
> against the audio before relying on it. See [Disclaimer](#disclaimer).

*(Polska wersja README poniżej — [przejdź do sekcji PL](#pl--transcription-studio).)*

---

## Features

- **Timestamped editor** (`index.html`) — plays audio next to a text area; press
  `Enter` to start a new line stamped with the current audio time `[HH:MM:SS]`.
- **Speaker labels** — one-click buttons (configurable) that begin a new utterance
  as `[HH:MM:SS] Speaker: …`.
- **Live line highlighting** — during playback the line matching the current time
  is highlighted; the editor can auto-follow the audio.
- **Jump to time** — `Ctrl+click` a line to seek the audio to its timestamp.
- **Playback aids** — rewind / forward, variable speed (0.5×–1.5×), auto-rewind on
  resume, all keyboard-driven so your hands stay on the text.
- **Autosave** to the browser (`localStorage`), plus export to **Word (.doc)**,
  **plain text (.txt)** and clipboard.
- **Bilingual UI** — English / Polish, auto-selected from the browser/OS language.
- **Optional AI drafts**, imported straight into the editor:
  - **Local Whisper** (`transkrybuj.py`) — fully offline, GPU-accelerated.
  - **Azure MAI-Transcribe-1.5** (`transkrybuj_azure.py`) — highest accuracy on
    difficult audio, runs in the cloud.
- **Audio cleanup** (`popraw_audio.py`) — denoise + normalize speech for clearer
  listening and better recognition.

## Components

| File | What it does | Runs |
|---|---|---|
| `index.html` | The transcription editor (player + timestamps + speakers) | Any modern browser, offline |
| `transkrybuj.py` / `transkrybuj.bat` | Local Whisper draft (offline) | Windows launcher + Python |
| `transkrybuj_azure.py` / `transkrybuj_azure.bat` | Azure MAI-Transcribe draft (cloud) | Windows launcher + Python |
| `popraw_audio.py` / `popraw_audio.bat` | Audio denoise / normalize | Windows launcher + Python |
| `azure_config.example.txt` | Template for your Azure key/endpoint | — |
| `slowa_kluczowe.example.txt` | Optional keyword list (name biasing) | — |

The `.bat` launchers are Windows-specific; the Python scripts themselves are
cross-platform.

## Requirements

- A modern browser (Chrome or Edge recommended) for the editor — **no install**.
- For the optional AI / audio tools: **Python 3.10–3.12** (3.11 recommended;
  3.13/3.14 may lack ML wheels). On Windows, install from
  [python.org](https://www.python.org/downloads/) and tick *"Add Python to PATH"*.
- The Windows `.bat` launchers create a local virtual environment and install
  dependencies on first run (internet required once).

## Quick start — the editor

1. Open `index.html` in your browser (double-click, or host it — it is fully
   client-side).
2. Click **Load audio** and pick your file (`.m4a`, `.mp3`, `.wav`, …).
3. Start typing. `Enter` inserts the current timestamp; the speaker buttons on the
   left start a labelled utterance.
4. Export to **Word** or **text** when done.

Your audio never leaves the browser; text is autosaved locally. Use the language
selector in the top-right to switch English / Polish.

## Optional — local automatic draft (Whisper, offline)

Fully offline, so the recording never leaves your computer. GPU (NVIDIA/CUDA) is
used automatically when available.

```text
# Drag your audio file onto transkrybuj.bat, or run:
transkrybuj.bat "recording.m4a"

# Options:
transkrybuj.bat "recording.m4a" --model medium   # faster, less accurate
transkrybuj.bat "recording.m4a" --enhance         # denoise before transcribing
transkrybuj.bat "recording.m4a" --no-vad          # try to recover quiet/noisy parts
```

It writes `recording.transkrypcja.txt` (and `.json`). In the editor, click
**Import** and select that file.

## Optional — cloud automatic draft (Azure MAI-Transcribe-1.5)

Highest accuracy for difficult / noisy audio, but the recording **is uploaded to
Microsoft Azure**. To keep data in the EU, create your Azure Speech resource in the
**North Europe** region.

1. Copy `azure_config.example.txt` → `azure_config.txt` and paste your **KEY** and
   **ENDPOINT** (from the Azure portal → your Speech resource → *Keys and Endpoint*).
2. (Optional) copy `slowa_kluczowe.example.txt` → `slowa_kluczowe.txt` and add names
   / terms to bias recognition.
3. Run:

```text
transkrybuj_azure.bat "recording.m4a"
```

Because MAI-Transcribe returns one block without timestamps, the script splits the
audio into ~45 s chunks and stamps each — giving MAI's accuracy **with** timestamps.
Import the resulting `.txt` into the editor as above.

## Optional — audio cleanup

```text
popraw_audio.bat "recording.m4a"            # medium cleanup (default)
popraw_audio.bat "recording.m4a" --lekko    # light
popraw_audio.bat "recording.m4a" --mocno    # strong
```

Produces `recording.oczyszczone.wav` for clearer listening. Note: on very degraded
audio, denoising does not always help recognition — judge by ear and always keep the
original.

## Privacy

- **Editor & local Whisper**: everything stays on your machine. Nothing is uploaded.
- **Azure MAI**: the audio is sent to Microsoft's cloud. Use the **North Europe**
  region for EU data residency; Microsoft does not use the data to train models.
- Your Azure key lives only in `azure_config.txt`, which is **git-ignored** and must
  never be committed or shared.

## Keyboard shortcuts (editor)

| Key | Action |
|---|---|
| `Esc` | Play / pause (rewinds a couple of seconds on resume) |
| `F1` / `F2` | Rewind / forward |
| `F3` / `F4` | Slower / faster |
| `F8` | Insert a timestamp at the cursor |
| `Enter` | New line with an automatic timestamp |
| `Alt`+`1..9` | Start an utterance for the corresponding speaker |
| `Ctrl`+click | Jump the audio to the clicked line's timestamp |

## Disclaimer

This project is a productivity tool, **not** a substitute for a certified
transcriber or legal advice. Automatic transcription can mis-hear words, invent
text on noisy passages, pick up background audio (TV, other voices), and does not
reliably identify who is speaking. **Always verify the transcript against the
recording**, assign speakers yourself, and preserve the original audio unchanged.

## License

[MIT](LICENSE) © 2026 Matejko-poe

---
---

<a name="pl--transcription-studio"></a>
# Transcription Studio (PL)

Lekki zestaw narzędzi do zamiany nagrań audio na **dokładne, opatrzone czasem i
mówcami transkrypcje** — z myślą o starannej pracy ręcznej (np. transkrypcja na
potrzeby sądowe/dowodowe) ze wsparciem AI.

Łączy **edytor transkrypcji w przeglądarce** (offline, bez instalacji) z opcjonalnymi
silnikami rozpoznawania mowy (**lokalnym** i **chmurowym**) oraz krokiem
**oczyszczania audio**. Interfejs jest po **polsku i angielsku** (auto-wybór wg
języka systemu, przełączany w każdej chwili).

> **To nie porada prawna.** Wynik automatu to zawsze *szkic*. Zweryfikuj każdą linię
> ze słuchu, zanim się na niej oprzesz.

## Najważniejsze funkcje

- **Edytor ze znacznikami czasu** (`index.html`) — odtwarzacz obok pola tekstowego;
  `Enter` zaczyna nową linię ze znacznikiem `[GG:MM:SS]`.
- **Etykiety mówców** — konfigurowalne przyciski rozpoczynające wypowiedź
  `[GG:MM:SS] Mówca: …`.
- **Podświetlanie bieżącej linii** i auto-przewijanie w rytm nagrania.
- **Skok do czasu** — `Ctrl+klik` w linię przewija nagranie do jej znacznika.
- **Sterowanie klawiaturą**, regulacja tempa, auto-cofanie po pauzie, auto-zapis,
  eksport do **Word (.doc)** i **.txt**.
- **Opcjonalne szkice AI**: **lokalny Whisper** (offline) oraz
  **Azure MAI-Transcribe-1.5** (chmura, najwyższa jakość na trudnym audio).
- **Oczyszczanie audio** (odszumianie + normalizacja).

## Wymagania

- Nowoczesna przeglądarka (Chrome/Edge) do edytora — **bez instalacji**.
- Do narzędzi AI/audio: **Python 3.10–3.12** (zalecany 3.11). Na Windows z
  [python.org](https://www.python.org/downloads/), zaznacz *„Add Python to PATH"*.
- Launchery `.bat` przy pierwszym uruchomieniu tworzą środowisko i instalują
  zależności (jednorazowo potrzebny internet).

## Szybki start — edytor

1. Otwórz `index.html` w przeglądarce (dwuklik; działa w pełni po stronie klienta).
2. **Wczytaj nagranie** i wybierz plik.
3. Pisz — `Enter` wstawia znacznik czasu, przyciski po lewej dodają wypowiedź mówcy.
4. Na końcu **eksportuj** do Worda lub tekstu.

Nagranie nie opuszcza przeglądarki; tekst zapisuje się lokalnie. Język zmienisz
selektorem w prawym górnym rogu.

## Szkic automatyczny — lokalny Whisper (offline)

```text
transkrybuj.bat "nagranie.m4a"
transkrybuj.bat "nagranie.m4a" --model medium   # szybciej, mniej dokładnie
transkrybuj.bat "nagranie.m4a" --enhance         # oczyszczenie przed transkrypcją
```

Tworzy `nagranie.transkrypcja.txt` — w edytorze kliknij **Importuj**.

## Szkic automatyczny — Azure MAI-Transcribe (chmura)

Najwyższa jakość na trudnym nagraniu, ale plik jest **wysyłany do Azure**. Aby dane
zostały w UE, utwórz zasób w regionie **North Europe**.

1. Skopiuj `azure_config.example.txt` → `azure_config.txt` i wklej **KEY** oraz
   **ENDPOINT** (portal Azure → zasób Speech → *Keys and Endpoint*).
2. (Opcjonalnie) `slowa_kluczowe.example.txt` → `slowa_kluczowe.txt` z nazwiskami/terminami.
3. Uruchom: `transkrybuj_azure.bat "nagranie.m4a"`.

Skrypt dzieli nagranie na ~45 s kawałki i stempluje je czasem — jakość MAI **ze**
znacznikami czasu.

## Prywatność

- **Edytor i lokalny Whisper**: wszystko zostaje na Twoim komputerze.
- **Azure MAI**: audio trafia do chmury Microsoftu — użyj regionu **North Europe**.
- Klucz Azure jest tylko w `azure_config.txt`, który jest **wykluczony z gita** i nie
  może być udostępniany.

## Zastrzeżenie

Narzędzie wspiera pracę, ale **nie zastępuje** certyfikowanego protokolanta ani
porady prawnej. Automat potrafi się przesłyszeć, „dokleić" tekst na szumie, złapać
tło (TV, inne głosy) i nie rozpoznaje wiarygodnie, kto mówi. **Zawsze weryfikuj
transkrypcję ze słuchu**, sam przypisuj mówców i zachowaj oryginał nagrania.

## Licencja

[MIT](LICENSE) © 2026 Matejko-poe
