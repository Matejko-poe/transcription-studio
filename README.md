# Transcription Studio

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Live app](https://img.shields.io/badge/%E2%96%B6%20Live%20app-GitHub%20Pages-2563eb.svg)](https://matejko-poe.github.io/transcription-studio/)

> **🌐 Try it live (no install) → https://matejko-poe.github.io/transcription-studio/**

![Transcription Studio — audio player, timestamped editor, speaker labels and customizable shortcuts](docs/screenshot.png)

A lightweight, **browser-based transcription editor** for turning audio recordings
into **accurate, timestamped, speaker-labelled transcripts** — built for careful
manual work (e.g. legal / evidentiary transcription).

It is a single HTML file. **No install, no server, no account, fully offline** — the
audio never leaves your computer. The UI is available in **English and Polish**
(auto-detected from your system language, switchable at any time), with a
**dark / light theme** and **customizable keyboard shortcuts**.

> **Not legal advice.** A transcript produced with this tool is only as good as the
> person who checks it. Always verify against the audio. See [Disclaimer](#disclaimer).

*(Polska wersja poniżej — [przejdź do sekcji PL](#pl--transcription-studio).)*

---

## Features

- **Audio player + editor side by side** — rewind, forward, variable speed
  (0.5×–1.5×), auto-rewind on resume, all keyboard-driven so your hands stay on the
  text.
- **Volume boost** — amplify quiet recordings up to 400% (above normal), with a
  built-in limiter to avoid harsh clipping.
- **Automatic timestamps** — press `Enter` to start a new line stamped with the
  current audio time `[HH:MM:SS]`.
- **Speaker labels** — one-click, configurable buttons that begin a new utterance as
  `[HH:MM:SS] Speaker: …` (also `Alt`+`1..9`).
- **Live line highlighting** — the line matching the current playback time is
  highlighted; the editor can auto-follow the audio.
- **Jump to time** — `Ctrl+click` a line to seek the audio to its timestamp.
- **Customizable keyboard shortcuts** — rebind play/pause, rewind, forward, speed and
  timestamp to any key.
- **Dark / light mode** — follows your system preference, toggle any time.
- **Bilingual UI** — English / Polish, auto-selected from the browser/OS language.
- **Wide format support** — m4a, mp3, wav, flac, ogg, opus, aac, wma, aiff, amr, mp4,
  webm and more (whatever your browser can decode).
- **Autosave** to the browser (`localStorage`) and **export** to Word (.doc), plain
  text (.txt) or clipboard; **import** an existing `.txt` / `.json` transcript.

## Quick start

1. Open `index.html` in your browser (double-click; it is fully client-side).
2. Click **Load audio** and pick your file.
3. Start typing. `Enter` inserts the current timestamp; the speaker buttons on the
   left start a labelled utterance.
4. Export to **Word** or **text** when done.

Everything stays on your machine; text is autosaved locally. Use the controls in the
top-right to switch language and toggle the theme.

## Keyboard shortcuts (defaults — all rebindable)

| Key | Action |
|---|---|
| `Esc` | Play / pause (rewinds a couple of seconds on resume) |
| `F1` / `F2` | Rewind / forward |
| `F3` / `F4` | Slower / faster |
| `F8` | Insert a timestamp at the cursor |
| `Enter` | New line with an automatic timestamp |
| `Alt`+`1..9` | Start an utterance for the corresponding speaker |
| `Ctrl`+click | Jump the audio to the clicked line's timestamp |

Change any of the first group in the **Keyboard shortcuts** panel.

## Privacy

The editor runs entirely in your browser. The audio file is read locally and is
**never uploaded anywhere**; the transcript text is stored only in your browser's
local storage. Export regularly to keep your own copies.

## Disclaimer

This is a productivity tool, **not** a substitute for a certified transcriber or
legal advice. **Always verify the transcript against the recording**, assign speakers
yourself, and preserve the original audio unchanged.

## License

[MIT](LICENSE) © 2026 Matejko-poe

---
---

<a name="pl--transcription-studio"></a>
# Transcription Studio (PL)

> **🌐 Wypróbuj online (bez instalacji) → https://matejko-poe.github.io/transcription-studio/**

Lekki **edytor transkrypcji w przeglądarce** do zamiany nagrań audio na **dokładne,
opatrzone czasem i mówcami transkrypcje** — z myślą o starannej pracy ręcznej
(np. transkrypcja na potrzeby sądowe/dowodowe).

To pojedynczy plik HTML. **Bez instalacji, bez serwera, bez konta, w pełni offline** —
nagranie nie opuszcza komputera. Interfejs jest po **polsku i angielsku** (auto-wybór
wg języka systemu, przełączany w każdej chwili), z **trybem nocnym / dziennym** i
**konfigurowalnymi skrótami klawiszowymi**.

> **To nie porada prawna.** Zawsze weryfikuj transkrypcję ze słuchu.

## Najważniejsze funkcje

- **Odtwarzacz i edytor obok siebie** — cofanie, przewijanie, regulacja tempa
  (0.5×–1.5×), auto-cofanie po pauzie, sterowanie klawiaturą.
- **Wzmocnienie głośności** — podgłośnienie cichych nagrań do 400% (powyżej normy),
  z limiterem zapobiegającym zniekształceniom.
- **Automatyczne znaczniki czasu** — `Enter` zaczyna nową linię ze znacznikiem
  `[GG:MM:SS]`.
- **Etykiety mówców** — konfigurowalne przyciski (`Alt`+`1..9`).
- **Podświetlanie bieżącej linii** i auto-przewijanie w rytm nagrania.
- **Skok do czasu** — `Ctrl+klik` w linię przewija nagranie do jej znacznika.
- **Konfigurowalne skróty klawiszowe**, **tryb nocny / dzienny**, **dwujęzyczny UI**.
- **Szeroka obsługa formatów** — m4a, mp3, wav, flac, ogg, opus, aac, wma, aiff, amr,
  mp4, webm i inne.
- **Auto-zapis** w przeglądarce, **eksport** do Word (.doc) / tekstu, **import**
  istniejącej transkrypcji `.txt` / `.json`.

## Szybki start

1. Otwórz `index.html` w przeglądarce (dwuklik; działa w pełni po stronie klienta).
2. **Wczytaj nagranie** i wybierz plik.
3. Pisz — `Enter` wstawia znacznik czasu, przyciski po lewej dodają wypowiedź mówcy.
4. Na końcu **eksportuj** do Worda lub tekstu.

## Prywatność

Edytor działa w całości w przeglądarce. Plik audio jest czytany lokalnie i **nie jest
nigdzie wysyłany**; tekst zapisywany jest tylko w pamięci przeglądarki. Regularnie
eksportuj kopie.

## Zastrzeżenie

Narzędzie wspiera pracę, ale **nie zastępuje** certyfikowanego protokolanta ani porady
prawnej. **Zawsze weryfikuj transkrypcję ze słuchu**, sam przypisuj mówców i zachowaj
oryginał nagrania.

## Licencja

[MIT](LICENSE) © 2026 Matejko-poe
