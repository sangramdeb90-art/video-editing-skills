---
name: captions-long
description: Captions for long local videos from words.json. Makes YouTube-ready SRT/VTT files, or burns styled captions (clean, boxed, karaoke active-word, bold-center) with ffmpeg in about real time. Use when the user asks for subtitles, an SRT, or captions on a long video. For short reels with 3D animated captions use hinglish-fitness-reel.
---

# Captions for long videos

Needs `words.json` (from `transcribe`; use `words.trimmed.json` if the video was trimmed). Tidy the words first (spellings, Hinglish script).

## Subtitle files (recommended for YouTube long-form)
`python3 scripts/subs.py files "<work>/words.json"` -> `.srt` and `.vtt`. Upload the SRT in YouTube Studio > Subtitles. Viewers can turn them off, search indexes them, and there is no re-render.

## Burned-in captions
1. Pick a style (show this table if the user didn't):

| `--style` | Look | Good for |
|---|---|---|
| `clean` | White text, thin black outline + soft shadow, bottom | Long-form, podcasts, tutorials |
| `boxed` | White text on a translucent black box | Busy or bright backgrounds |
| `karaoke` | Whole line shown, the word being spoken turns the highlight colour | Engaging long-form, vertical |
| `bold-center` | Big caps, short lines, key words (`"k": true`) in highlight colour, small pop-in | Vertical clips / shorts |

2. Check frames first: `python3 scripts/subs.py still "<video>" "<words.json>" --style karaoke --at 61.5` (pick 3 moments mid-sentence). Look at the PNGs: readable, not over a face, not over on-screen text. Move with `--y` (92 = near the bottom; 70 for vertical under-chin), size with `--size`.
3. Render: `python3 scripts/subs.py burn "<video>" "<words.json>" --style karaoke --hl "#FFD23F"`. Audio is copied untouched.

## Options
- `--hl` highlight colour: yellow `#FFD23F` (default), electric yellow `#FFE600`, coral `#FF7A59`, sky `#7CC4FF`, mint `#9FF0B8`
- `--font`: an installed font name. Hinglish needs a font with Devanagari (Poppins, Noto Sans Devanagari, Mukta). If Devanagari shows as boxes, the font is missing.
- Mark key words with `"k": true` in words.json for `clean`, `boxed` and `bold-center` (one per line at most; numbers, results, names).

## Notes
- Needs ffmpeg built with libass (standard on brew/winget builds). If `subtitles` filter is missing, install the full ffmpeg build.
- Burning captions re-encodes the video at high quality (CRF 18). Burn them as the last visual step, then use `export-presets` only if a different size or format is needed.
