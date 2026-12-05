# Video editing skills

My own Claude skills for editing videos **from local files** on my computer, built around long talking videos (~20 min, too big to upload) and Hinglish fitness reels. Each folder in `skills/` is one skill: a `SKILL.md` (instructions Claude follows) plus `scripts/`.

| Skill | What it does |
|---|---|
| [`long-video-prep`](skills/long-video-prep) | Probe a long video, make a proxy and a 16 kHz audio track. Start here. |
| [`transcribe`](skills/transcribe) | Word-timed transcript (English / Hindi / Hinglish), resumable. |
| [`silence-trim`](skills/silence-trim) | Tighten pauses, cut dead air and retakes, remap word times. |
| [`chapters`](skills/chapters) | Chapters, titles, description, highlight picks; embed or split chapters. |
| [`captions-long`](skills/captions-long) | SRT/VTT, or burned-in captions (clean, boxed, karaoke, bold-center) via ffmpeg. |
| [`loudness`](skills/loudness) | Voice to -14 LUFS without squashing it. |
| [`shorts-from-long`](skills/shorts-from-long) | 9:16 shorts from a long video with face-following crop. |
| [`export-presets`](skills/export-presets) | YouTube 1080p/4K, reel, WhatsApp, archive, review; HDR to SDR. |
| [`hinglish-fitness-reel`](skills/hinglish-fitness-reel) | My reel editing style guide. |

## Long video, start to finish
```
long-video-prep -> transcribe -> silence-trim -> chapters -> captions-long -> loudness -> export-presets
                                                       \-> shorts-from-long -> captions-long / hinglish-fitness-reel -> export-presets --preset reel
```
Every step writes next to the original video (in `<video-name>_work/`) and never changes the original.

## Requirements
- `ffmpeg` + `ffprobe` (with libass for burned captions). Mac: `brew install ffmpeg`; Windows: `winget install ffmpeg`.
- Python 3.10+. `transcribe` installs faster-whisper and `shorts-from-long` installs OpenCV into a `.venv` inside their own folder on first use.

## Install the skills
- **Claude Code:** copy or symlink the folders into `~/.claude/skills/` (e.g. `ln -s "$PWD/skills/transcribe" ~/.claude/skills/transcribe`).
- **Claude app:** zip a skill folder and upload it under Settings > Capabilities > Skills.

## Credits
Written from scratch. The skill format and some workflow ideas were inspired by the `effects` and `captions` skills by Vibha Ramprakash (@vibha.in.progress, MIT); no code, fonts or models from them are included.
