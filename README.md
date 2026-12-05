# Video editing skills · 49 numbered skills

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
- **Hinglish Fitness Myth-Busting Reel**: `004, 006, 010, 015, 091, 094, 105, 107, 108, 124, 125, 139, 150`
- **High-Retention Instagram Reel**: `004, 006, 010, 015, 091, 094, 105, 107, 108, 122, 139, 150`
- **My Hinglish Fitness Reel (clean, voice untouched)**: `004, 006, 010, 091, 105, 108, 139, 030`
- **Car Review & Telemetry Reel**: `004, 006, 010, 021, 022, 027, 099, 115, 128, 139, 140, 015, 030`
- **Transformation / Photo Comparison Reel**: `123, 049, 113, 114, 101, 139, 015, 030`
- **YouTube Fitness / Car Deep-Dive (16:9)**: `003, 004, 006, 015, 021, 031, 032, 046, 051, 063, 070, 080, 084`
- **Long-Form Science-Backed YouTube**: `004, 005, 006, 009, 016, 031, 032, 063, 065, 069, 070, 071, 079, 084, 015, 029`
- **Long-Form Travel & Automotive Vlog**: `002, 008, 026, 022, 025, 028, 047, 052, 055, 086, 054, 017, 015, 029`
- **Podcast / Interview (2 people)**: `003, 009, 012, 004, 034, 082, 061, 015, 029`
- **Long Video -> Shorts**: `004, 006, 010, 027, 099, 107, 105, 015, 030`

## All skills
| # | Skill | Category · roll | Prompt example |
|---|---|---|---|
| | **Ingestion, sync & cleanup** | | |
| `001` | [proxy-generator-prores](01_shared_foundations/001_proxy-generator-prores/SKILL.md) | shared · A-roll | "Apply skill 001 with height=720" |
| `002` | [frame-rate-normalizer](01_shared_foundations/002_frame-rate-normalizer/SKILL.md) | shared · A-roll | "Apply skill 002 with fps=30" |
| `003` | [multicam-audio-timecode-sync](01_shared_foundations/003_multicam-audio-timecode-sync/SKILL.md) | shared · A-roll | "Apply skill 003 with clips=" |
| `004` | [breath-and-silence-trimmer](01_shared_foundations/004_breath-and-silence-trimmer/SKILL.md) | shared · audio | "Apply skill 004 with min_gap=0.5" |
| `005` | [filler-word-remover](01_shared_foundations/005_filler-word-remover/SKILL.md) | shared · audio | "Apply skill 005 with extra=" |
| `006` | [retake-duplicate-line-detector](01_shared_foundations/006_retake-duplicate-line-detector/SKILL.md) | shared · audio | "Apply skill 006 with similarity=0.6" |
| `007` | [scene-cut-detector](01_shared_foundations/007_scene-cut-detector/SKILL.md) | shared · A-roll | "Apply skill 007 with threshold=0.32" |
| `008` | [dead-frame-blur-filter](01_shared_foundations/008_dead-frame-blur-filter/SKILL.md) | shared · A-roll | "Apply skill 008 with blur=0.18" |
| | **Transcription & language** | | |
| `009` | [whisperx-word-timestamps](01_shared_foundations/009_whisperx-word-timestamps/SKILL.md) | shared · audio | "Apply skill 009 with lang=auto" |
| `010` | [hinglish-transliterator-sync](01_shared_foundations/010_hinglish-transliterator-sync/SKILL.md) | shared · audio | "Apply skill 010 with model=medium" |
| `011` | [hindi-devanagari-caption-sync](01_shared_foundations/011_hindi-devanagari-caption-sync/SKILL.md) | shared · audio | "Apply skill 011 with model=medium" |
| `012` | [speaker-diarization-splitter](01_shared_foundations/012_speaker-diarization-splitter/SKILL.md) | shared · audio | "Apply skill 012 with speakers=2" |
| `013` | [transcript-profanity-censor-bleep](01_shared_foundations/013_transcript-profanity-censor-bleep/SKILL.md) | shared · audio | "Apply skill 013 with mode=bleep" |
| | **Audio mastering & sound design** | | |
| `014` | [audio-stem-vocal-isolator](01_shared_foundations/014_audio-stem-vocal-isolator/SKILL.md) | shared · audio | "Apply skill 014 with mode=ffmpeg" |
| `015` | [loudness-normalizer-lufs](01_shared_foundations/015_loudness-normalizer-lufs/SKILL.md) | shared · audio | "Apply skill 015 with target=0.0" |
| `016` | [voice-eq-warmth-presence](01_shared_foundations/016_voice-eq-warmth-presence/SKILL.md) | shared · audio | "Apply skill 016 with warmth_db=2.0" |
| `017` | [audio-ducking-auto-sidechain](01_shared_foundations/017_audio-ducking-auto-sidechain/SKILL.md) | shared · audio | "Apply skill 017 with music=" |
| `018` | [j-cut-audio-lead-builder](01_shared_foundations/018_j-cut-audio-lead-builder/SKILL.md) | shared · audio | "Apply skill 018 with lead=0.4" |
| `019` | [l-cut-audio-trail-builder](01_shared_foundations/019_l-cut-audio-trail-builder/SKILL.md) | shared · audio | "Apply skill 019 with trail=0.6" |
| `020` | [room-reverb-remover](01_shared_foundations/020_room-reverb-remover/SKILL.md) | shared · audio | "Apply skill 020 with amount=0.6" |
| | **Colour grading & mastering** | | |
| `021` | [log-to-rec709-converter](01_shared_foundations/021_log-to-rec709-converter/SKILL.md) | shared · color | "Apply skill 021 with profile=slog3" |
| `022` | [cinematic-teal-orange-lut](01_shared_foundations/022_cinematic-teal-orange-lut/SKILL.md) | shared · color | "Apply skill 022 with amount=0.8" |
| `023` | [moody-dark-gym-contrast-grade](01_shared_foundations/023_moody-dark-gym-contrast-grade/SKILL.md) | shared · color | "Apply skill 023 with amount=0.85" |
| `024` | [skin-tone-protector-qualifier](01_shared_foundations/024_skin-tone-protector-qualifier/SKILL.md) | shared · color | "Apply skill 024 with lut=teal-orange" |
| `025` | [film-grain-35mm-halation](01_shared_foundations/025_film-grain-35mm-halation/SKILL.md) | shared · color | "Apply skill 025 with grain=7" |
| `026` | [auto-white-balance-matcher](01_shared_foundations/026_auto-white-balance-matcher/SKILL.md) | shared · color | "Apply skill 026 with ref=" |
| | **Smart framing & export** | | |
| `027` | [face-tracking-smart-reframe](01_shared_foundations/027_face-tracking-smart-reframe/SKILL.md) | shared · A-roll | "Apply skill 027 with aspect=9:16" |
| `028` | [horizon-leveler-stabilizer](01_shared_foundations/028_horizon-leveler-stabilizer/SKILL.md) | shared · B-roll | "Apply skill 028 with stabilize=True" |
| `029` | [youtube-4k-master-export](01_shared_foundations/029_youtube-4k-master-export/SKILL.md) | shared · A-roll | "Apply skill 029 with codec=hevc" |
| `030` | [social-1080p-60fps-export](01_shared_foundations/030_social-1080p-60fps-export/SKILL.md) | shared · A-roll | "Apply skill 030 with fps=60" |
| | **A-roll pacing & camera movement** | | |
| `031` | [aroll-jump-cut-punch-in](02_long_form_youtube/031_aroll-jump-cut-punch-in/SKILL.md) | long-form · A-roll | "Apply skill 031 with zoom=1.12" |
| `032` | [aroll-slow-ken-burns-push](02_long_form_youtube/032_aroll-slow-ken-burns-push/SKILL.md) | long-form · A-roll | "Apply skill 032 with zoom=1.07" |
| `033` | [aroll-slow-ken-burns-pull](02_long_form_youtube/033_aroll-slow-ken-burns-pull/SKILL.md) | long-form · A-roll | "Apply skill 033 with zoom=1.07" |
| `034` | [aroll-multicam-wide-tight-switcher](02_long_form_youtube/034_aroll-multicam-wide-tight-switcher/SKILL.md) | long-form · A-roll | "Apply skill 034 with tight=" |
| `035` | [aroll-split-screen-50-50](02_long_form_youtube/035_aroll-split-screen-50-50/SKILL.md) | long-form · A-roll | "Apply skill 035 with with=" |
| `036` | [aroll-split-screen-60-40-asymmetric](02_long_form_youtube/036_aroll-split-screen-60-40-asymmetric/SKILL.md) | long-form · A-roll | "Apply skill 036 with with=" |
| `037` | [aroll-talking-head-vignette-focus](02_long_form_youtube/037_aroll-talking-head-vignette-focus/SKILL.md) | long-form · A-roll | "Apply skill 037 with strength=0.35" |
| `038` | [aroll-background-depth-blur](02_long_form_youtube/038_aroll-background-depth-blur/SKILL.md) | long-form · A-roll | "Apply skill 038 with blur=14" |
| `039` | [aroll-anamorphic-cinematic-bars](02_long_form_youtube/039_aroll-anamorphic-cinematic-bars/SKILL.md) | long-form · A-roll | "Apply skill 039 with start=0.0" |
| `040` | [aroll-chapter-intro-bumper](02_long_form_youtube/040_aroll-chapter-intro-bumper/SKILL.md) | long-form · C-roll | "Apply skill 040 with chapters=" |
| `041` | [aroll-recap-flashback-monochrome](02_long_form_youtube/041_aroll-recap-flashback-monochrome/SKILL.md) | long-form · A-roll | "Apply skill 041 with start=" |
| `042` | [aroll-picture-in-picture-circle](02_long_form_youtube/042_aroll-picture-in-picture-circle/SKILL.md) | long-form · A-roll | "Apply skill 042 with host=" |
| `043` | [aroll-picture-in-picture-rounded-rect](02_long_form_youtube/043_aroll-picture-in-picture-rounded-rect/SKILL.md) | long-form · A-roll | "Apply skill 043 with host=" |
| `044` | [aroll-emphasis-freeze-zoom](02_long_form_youtube/044_aroll-emphasis-freeze-zoom/SKILL.md) | long-form · A-roll | "Apply skill 044 with at=" |
| `045` | [aroll-smooth-cross-dissolve-pacing](02_long_form_youtube/045_aroll-smooth-cross-dissolve-pacing/SKILL.md) | long-form · A-roll | "Apply skill 045 with frames=6" |
| | **B-roll visuals & overlays** | | |
| `046` | [broll-semantic-keyword-matcher](02_long_form_youtube/046_broll-semantic-keyword-matcher/SKILL.md) | long-form · B-roll | "Apply skill 046 with folder=" |
| `047` | [broll-speed-ramp-optical-flow](02_long_form_youtube/047_broll-speed-ramp-optical-flow/SKILL.md) | long-form · B-roll | "Apply skill 047 with low=0.4" |
| `048` | [broll-3-clip-rhythm-montage](02_long_form_youtube/048_broll-3-clip-rhythm-montage/SKILL.md) | long-form · B-roll | "Apply skill 048 with clips=" |
| `049` | [broll-before-after-wipe-slider](02_long_form_youtube/049_broll-before-after-wipe-slider/SKILL.md) | long-form · B-roll | "Apply skill 049 with after=" |

## Notes and limits
- Sound effects are generated in code (no sample packs); drop your own `whoosh.wav`, `pop.wav`, etc. into a folder and pass `sfx_dir=` to use them instead.
- AI-heavy options (whisperX alignment, Demucs stems, pyannote diarization) install large packages on first use; the defaults work without them.
- Log-to-Rec.709 (021) uses a maths conversion unless you pass the camera maker's official `.cube` (recommended).
- Skill format and some ideas were inspired by the `effects` and `captions` skills by Vibha Ramprakash (@vibha.in.progress, MIT). No code, fonts or models from them are included.
