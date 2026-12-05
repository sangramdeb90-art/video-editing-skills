# Video editing skills · {{COUNT}} numbered skills

Personal Claude skills for editing videos **from local files** (long 20-minute YouTube videos too big to upload, and 9:16 Hinglish reels). Every skill has a 3-digit number, so a whole edit is one line:

> "Edit this raw reel using skills 004, 006, 010, 015, 091, 094, 105, 107, 108, 124, 125, 139, 150."

Claude runs the skills in pipeline order (cuts -> audio -> colour -> camera -> B-roll -> graphics -> captions -> SFX -> loudness -> export), whatever order you type them in.

## How it works
- `_core/` is one shared engine (Python + ffmpeg): compositor, captions (libass + animated PIL layers), face/person tracking (OpenCV YuNet, MediaPipe), audio analysis, generated SFX, maths-built LUTs, Hinglish transliteration.
- Each skill folder `NNN_slug/` has a `SKILL.md` (what it does, when to use/skip, parameters) and `scripts/run.py`, which calls the engine with that skill's number.
- `SKILL_INDEX.json` maps `"001"`-`"150"` and every slug to its path, parameters, dependencies and triggers.
- Everything is non-destructive: outputs are written next to the input as `<video>_<id>.mp4`; analysis files go to `<video>_work/`.

## Run
```bash
python3 _core/ves.py run 091 reel.mp4 --set hl=#FFD700            # one skill, with an override
python3 _core/ves.py run 091 reel.mp4 --preview 3-9 --still 2     # quick check on 6 s + a PNG
python3 _core/ves.py recipe 004,006,010,091,105,139,015,030 reel.mp4 --set 091.hl=#FFD700
python3 _core/ves.py list reel        # all reel skills
python3 _core/ves.py info 124         # parameters of one skill
```

## Install
```bash
python3 install.py          # links every skill into ~/.claude/skills (Claude Code) and remembers where the repo is
```
Requirements: `ffmpeg`/`ffprobe` (with libass), Python 3.10+, `numpy`, `Pillow`. Installed automatically on first use when a skill needs them: `opencv-python-headless` (faces), `mediapipe` (person cut-outs, pose), `faster-whisper` (transcripts; optional `whisperx`, `demucs`). Fonts are Google Fonts (OFL), downloaded once into `~/.cache/video-editing-skills/fonts`.

## Recipes
{{RECIPES}}

## All skills
| # | Skill | Category · roll | Prompt example |
|---|---|---|---|
{{TABLE}}

## Notes and limits
- Sound effects are generated in code (no sample packs); drop your own `whoosh.wav`, `pop.wav`, etc. into a folder and pass `sfx_dir=` to use them instead.
- AI-heavy options (whisperX alignment, Demucs stems, pyannote diarization) install large packages on first use; the defaults work without them.
- Log-to-Rec.709 (021) uses a maths conversion unless you pass the camera maker's official `.cube` (recommended).
- Skill format and some ideas were inspired by the `effects` and `captions` skills by Vibha Ramprakash (@vibha.in.progress, MIT). No code, fonts or models from them are included.
