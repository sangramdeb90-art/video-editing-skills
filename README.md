# Video editing skills · 175 numbered skills

Personal Claude skills for editing videos **from local files** (long 20-minute YouTube videos too big to upload, 9:16 Hinglish reels), plus Instagram carousels and photo editing. Every skill has a 3-digit number, so a whole edit is one line:

> "Edit this raw reel using skills 004, 006, 010, 015, 091, 094, 105, 107, 108, 124, 125, 139, 150."

Claude runs the skills in pipeline order (cuts -> audio -> colour -> camera -> B-roll -> graphics -> captions -> SFX -> loudness -> export), whatever order you type them in.

## How it works
- `_core/` is one shared engine (Python + ffmpeg): compositor, captions (libass + animated PIL layers), face/person tracking (OpenCV YuNet, MediaPipe), audio analysis, generated SFX, maths-built LUTs, Hinglish transliteration.
- Each skill folder `NNN_slug/` has a `SKILL.md` (what it does, when to use/skip, parameters) and `scripts/run.py`, which calls the engine with that skill's number.
- `SKILL_INDEX.json` maps `"001"`-`"175"` and every slug to its path, parameters, dependencies and triggers.
- Everything is non-destructive: outputs are written next to the input as `<video>_<id>.mp4`; analysis files go to `<video>_work/`.
- Carousel & image skills (151-172) take a photo, a folder of photos, a script `.txt`, or a video, and write slides/images next to it (`<name>_<id>_slides/`, `<folder>_<id>/`).
  Example: `python3 _core/ves.py run 151 tips.txt --set style=light` or `python3 _core/ves.py recipe 162,163,165,166,172 photo.jpg`.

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
- **Reel -> Instagram Carousel**: `152, 169, 161`
- **Tips Carousel from a Script**: `151, 169, 161`
- **Photo Post (enhance, grade, crop, export)**: `162, 163, 165, 166, 172`
- **YouTube Thumbnail from a Frame**: `162, 163, 168`
- **Format 1 · Mono Gold Depth (B&W + 3D text behind you)**: `004, 006, 010, 147, 173, 174, 091, 105, 139, 030`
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
| `050` | [broll-gym-exercise-biomechanics-hud](02_long_form_youtube/050_broll-gym-exercise-biomechanics-hud/SKILL.md) | long-form · B-roll | "Apply skill 050 with joint=knee" |
| `051` | [broll-automotive-telemetry-hud](02_long_form_youtube/051_broll-automotive-telemetry-hud/SKILL.md) | long-form · C-roll | "Apply skill 051 with stats=HP::320|Torque::420 Nm|0-100::4.8 s|Battery::77 kWh" |
| `052` | [broll-travel-map-route-animator](02_long_form_youtube/052_broll-travel-map-route-animator/SKILL.md) | long-form · C-roll | "Apply skill 052 with from_city=HYDERABAD" |
| `053` | [broll-camera-viewfinder-rec-overlay](02_long_form_youtube/053_broll-camera-viewfinder-rec-overlay/SKILL.md) | long-form · C-roll | "Apply skill 053 with start=0.0" |
| `054` | [broll-ambient-foley-bed-mixer](02_long_form_youtube/054_broll-ambient-foley-bed-mixer/SKILL.md) | long-form · audio | "Apply skill 054 with kind=gym" |
| `055` | [broll-timelapse-hyperlapse-stabilizer](02_long_form_youtube/055_broll-timelapse-hyperlapse-stabilizer/SKILL.md) | long-form · B-roll | "Apply skill 055 with speed=8.0" |
| `056` | [broll-product-showcase-spotlight](02_long_form_youtube/056_broll-product-showcase-spotlight/SKILL.md) | long-form · B-roll | "Apply skill 056 with x=0.5" |
| `057` | [broll-split-triptych-3-panel](02_long_form_youtube/057_broll-split-triptych-3-panel/SKILL.md) | long-form · B-roll | "Apply skill 057 with clips=" |
| `058` | [broll-film-strip-horizontal-scroll](02_long_form_youtube/058_broll-film-strip-horizontal-scroll/SKILL.md) | long-form · B-roll | "Apply skill 058 with clips=" |
| `059` | [broll-zoom-blur-transition](02_long_form_youtube/059_broll-zoom-blur-transition/SKILL.md) | long-form · B-roll | "Apply skill 059 with at=" |
| `060` | [broll-whip-pan-directional-blur](02_long_form_youtube/060_broll-whip-pan-directional-blur/SKILL.md) | long-form · B-roll | "Apply skill 060 with at=" |
| | **C-roll graphics, data & citations** | | |
| `061` | [croll-lower-third-clean-editorial](02_long_form_youtube/061_croll-lower-third-clean-editorial/SKILL.md) | long-form · C-roll | "Apply skill 061 with name=Sangram Deb" |
| `062` | [croll-lower-third-glassmorphism](02_long_form_youtube/062_croll-lower-third-glassmorphism/SKILL.md) | long-form · C-roll | "Apply skill 062 with name=Sangram Deb" |
| `063` | [croll-pubmed-study-citation-card](02_long_form_youtube/063_croll-pubmed-study-citation-card/SKILL.md) | long-form · C-roll | "Apply skill 063 with journal=J Strength Cond Res" |
| `064` | [croll-article-highlighter-zoom](02_long_form_youtube/064_croll-article-highlighter-zoom/SKILL.md) | long-form · C-roll | "Apply skill 064 with image=" |
| `065` | [croll-animated-bar-chart-comparison](02_long_form_youtube/065_croll-animated-bar-chart-comparison/SKILL.md) | long-form · C-roll | "Apply skill 065 with data=Chicken::31g|Paneer::18g|Eggs::13g|Dal::9g" |
| `066` | [croll-animated-line-growth-curve](02_long_form_youtube/066_croll-animated-line-growth-curve/SKILL.md) | long-form · C-roll | "Apply skill 066 with data=W1::82|W4::80|W8::77|W12::74 kg" |
| `067` | [croll-donut-macro-pie-chart](02_long_form_youtube/067_croll-donut-macro-pie-chart/SKILL.md) | long-form · C-roll | "Apply skill 067 with protein=40.0" |
| `068` | [croll-versus-spec-table](02_long_form_youtube/068_croll-versus-spec-table/SKILL.md) | long-form · C-roll | "Apply skill 068 with a=Whey" |
| `069` | [croll-bullet-checklist-reveal](02_long_form_youtube/069_croll-bullet-checklist-reveal/SKILL.md) | long-form · C-roll | "Apply skill 069 with items=Eat 1.6 g/kg protein|Train each muscle 2x/week|Sleep 7+ hours" |
| `070` | [croll-persistent-chapter-progress-bar](02_long_form_youtube/070_croll-persistent-chapter-progress-bar/SKILL.md) | long-form · C-roll | "Apply skill 070 with chapters=" |
| `071` | [croll-key-takeaway-summary-box](02_long_form_youtube/071_croll-key-takeaway-summary-box/SKILL.md) | long-form · C-roll | "Apply skill 071 with items=Protein timing matters less than total|Aim for 1.6 g/kg/day|Spread over 3-5 meals" |
| `072` | [croll-quote-callout-frame](02_long_form_youtube/072_croll-quote-callout-frame/SKILL.md) | long-form · C-roll | "Apply skill 072 with quote=Discipline is choosing between what you want now and what you want most." |
| `073` | [croll-hand-drawn-circle-arrow](02_long_form_youtube/073_croll-hand-drawn-circle-arrow/SKILL.md) | long-form · C-roll | "Apply skill 073 with target=0.5,0.5,0.2,0.15" |
| `074` | [croll-countdown-timer-overlay](02_long_form_youtube/074_croll-countdown-timer-overlay/SKILL.md) | long-form · C-roll | "Apply skill 074 with seconds=30" |
| `075` | [croll-subscribe-bell-reminder-sleek](02_long_form_youtube/075_croll-subscribe-bell-reminder-sleek/SKILL.md) | long-form · C-roll | "Apply skill 075 with at=" |
| `076` | [croll-social-handle-corner-bug](02_long_form_youtube/076_croll-social-handle-corner-bug/SKILL.md) | long-form · C-roll | "Apply skill 076 with handle=@yourhandle" |
| `077` | [croll-timeline-era-scrubber](02_long_form_youtube/077_croll-timeline-era-scrubber/SKILL.md) | long-form · C-roll | "Apply skill 077 with from_year=1990" |
| `078` | [croll-end-screen-outro-layout](02_long_form_youtube/078_croll-end-screen-outro-layout/SKILL.md) | long-form · C-roll | "Apply skill 078 with dur=20.0" |
| | **Long-form captions, titles & typography** | | |
| `079` | [caption-youtube-clean-srt-generator](02_long_form_youtube/079_caption-youtube-clean-srt-generator/SKILL.md) | long-form · graphics | "Apply skill 079 with max_chars=42" |
| `080` | [caption-youtube-burned-translucent-box](02_long_form_youtube/080_caption-youtube-burned-translucent-box/SKILL.md) | long-form · graphics | "Apply skill 080 with font=" |
| `081` | [caption-bilingual-hinglish-dual-stack](02_long_form_youtube/081_caption-bilingual-hinglish-dual-stack/SKILL.md) | long-form · graphics | "Apply skill 081 with font=" |
| `082` | [caption-speaker-color-coded](02_long_form_youtube/082_caption-speaker-color-coded/SKILL.md) | long-form · graphics | "Apply skill 082 with font=" |
| `083` | [caption-keyword-bold-accent](02_long_form_youtube/083_caption-keyword-bold-accent/SKILL.md) | long-form · graphics | "Apply skill 083 with font=" |
| `084` | [title-cinematic-full-screen-opener](02_long_form_youtube/084_title-cinematic-full-screen-opener/SKILL.md) | long-form · graphics | "Apply skill 084 with title=THE PROTEIN MYTH" |
| `085` | [title-kinetic-stomp-opener](02_long_form_youtube/085_title-kinetic-stomp-opener/SKILL.md) | long-form · graphics | "Apply skill 085 with text=NO MORE FAKE GAINS" |
| `086` | [title-location-time-stamp](02_long_form_youtube/086_title-location-time-stamp/SKILL.md) | long-form · graphics | "Apply skill 086 with text=HYDERABAD • 06:00 AM" |
| `087` | [title-chapter-corner-tag](02_long_form_youtube/087_title-chapter-corner-tag/SKILL.md) | long-form · graphics | "Apply skill 087 with chapters=" |
| `088` | [font-system-modern-editorial](02_long_form_youtube/088_font-system-modern-editorial/SKILL.md) | long-form · graphics | "Apply skill 088 with accent=" |
| `089` | [font-system-automotive-tech](02_long_form_youtube/089_font-system-automotive-tech/SKILL.md) | long-form · graphics | "Apply skill 089 with accent=" |
| `090` | [font-system-luxury-serif-contrast](02_long_form_youtube/090_font-system-luxury-serif-contrast/SKILL.md) | long-form · graphics | "Apply skill 090 with accent=" |
| | **3D & background-styled captions** | | |
| `091` | [caption-3d-extruded-pop](03_short_form_reels/091_caption-3d-extruded-pop/SKILL.md) | reel · captions | "Apply skill 091 with font=" |
| `092` | [caption-3d-perspective-tilt-track](03_short_form_reels/092_caption-3d-perspective-tilt-track/SKILL.md) | reel · captions | "Apply skill 092 with font=" |
| `093` | [caption-3d-metallic-gold-bevel](03_short_form_reels/093_caption-3d-metallic-gold-bevel/SKILL.md) | reel · captions | "Apply skill 093 with font=" |
| `094` | [caption-bg-jumping-pill-highlight](03_short_form_reels/094_caption-bg-jumping-pill-highlight/SKILL.md) | reel · captions | "Apply skill 094 with font=" |
| `095` | [caption-bg-frosted-glass-capsule](03_short_form_reels/095_caption-bg-frosted-glass-capsule/SKILL.md) | reel · captions | "Apply skill 095 with font=" |
| `096` | [caption-bg-neon-glow-aura](03_short_form_reels/096_caption-bg-neon-glow-aura/SKILL.md) | reel · captions | "Apply skill 096 with font=" |
| `097` | [caption-bg-brush-stroke-paint](03_short_form_reels/097_caption-bg-brush-stroke-paint/SKILL.md) | reel · captions | "Apply skill 097 with font=" |
| `098` | [caption-bg-tape-strip-label](03_short_form_reels/098_caption-bg-tape-strip-label/SKILL.md) | reel · captions | "Apply skill 098 with font=" |
| `099` | [caption-hormozi-high-contrast-punch](03_short_form_reels/099_caption-hormozi-high-contrast-punch/SKILL.md) | reel · captions | "Apply skill 099 with font=" |
| `100` | [caption-karaoke-smooth-color-wipe](03_short_form_reels/100_caption-karaoke-smooth-color-wipe/SKILL.md) | reel · captions | "Apply skill 100 with font=" |
| `101` | [caption-elastic-overshoot-bounce](03_short_form_reels/101_caption-elastic-overshoot-bounce/SKILL.md) | reel · captions | "Apply skill 101 with font=" |
| `102` | [caption-typewriter-snap-reveal](03_short_form_reels/102_caption-typewriter-snap-reveal/SKILL.md) | reel · captions | "Apply skill 102 with font=" |
| `103` | [caption-dual-font-serif-emphasis](03_short_form_reels/103_caption-dual-font-serif-emphasis/SKILL.md) | reel · captions | "Apply skill 103 with font=" |
| `104` | [caption-3d-emoji-pop-injector](03_short_form_reels/104_caption-3d-emoji-pop-injector/SKILL.md) | reel · captions | "Apply skill 104 with font=" |
| `105` | [caption-instagram-safe-zone-guard](03_short_form_reels/105_caption-instagram-safe-zone-guard/SKILL.md) | reel · captions | "Apply skill 105 with band=auto" |
| `106` | [caption-whisper-minimal-lowercase](03_short_form_reels/106_caption-whisper-minimal-lowercase/SKILL.md) | reel · captions | "Apply skill 106 with font=" |
| | **9:16 hooks & A-roll mechanics** | | |
| `107` | [reel-3sec-whip-zoom-hook](03_short_form_reels/107_reel-3sec-whip-zoom-hook/SKILL.md) | reel · hook | "Apply skill 107 with peak=1.3" |
| `108` | [reel-pattern-interrupt-4sec-engine](03_short_form_reels/108_reel-pattern-interrupt-4sec-engine/SKILL.md) | reel · hook | "Apply skill 108 with every=4.0" |
| `109` | [reel-seamless-infinite-loop](03_short_form_reels/109_reel-seamless-infinite-loop/SKILL.md) | reel · structure | "Apply skill 109 with blend=0.5" |
| `110` | [reel-split-screen-top-bottom-50-50](03_short_form_reels/110_reel-split-screen-top-bottom-50-50/SKILL.md) | reel · layout | "Apply skill 110 with with=" |
| `111` | [reel-split-screen-70-30-reaction](03_short_form_reels/111_reel-split-screen-70-30-reaction/SKILL.md) | reel · layout | "Apply skill 111 with with=" |
| `112` | [reel-green-screen-subject-cutout](03_short_form_reels/112_reel-green-screen-subject-cutout/SKILL.md) | reel · layout | "Apply skill 112 with bg=blur" |
| `113` | [reel-freeze-frame-white-outline-pop](03_short_form_reels/113_reel-freeze-frame-white-outline-pop/SKILL.md) | reel · motion | "Apply skill 113 with at=" |
| `114` | [reel-beat-drop-flash-frame](03_short_form_reels/114_reel-beat-drop-flash-frame/SKILL.md) | reel · motion | "Apply skill 114 with at=" |
| `115` | [reel-impact-camera-shake](03_short_form_reels/115_reel-impact-camera-shake/SKILL.md) | reel · motion | "Apply skill 115 with at=" |
| `116` | [reel-velocity-beat-sync-warp](03_short_form_reels/116_reel-velocity-beat-sync-warp/SKILL.md) | reel · motion | "Apply skill 116 with music=" |
| `117` | [reel-zoom-through-portal-transition](03_short_form_reels/117_reel-zoom-through-portal-transition/SKILL.md) | reel · transition | "Apply skill 117 with at=" |
| `118` | [reel-face-lock-center-stabilizer](03_short_form_reels/118_reel-face-lock-center-stabilizer/SKILL.md) | reel · A-roll | "Apply skill 118 with zoom=1.15" |
| `119` | [reel-broll-overlay-15-percent-opacity-texture](03_short_form_reels/119_reel-broll-overlay-15-percent-opacity-texture/SKILL.md) | reel · B-roll | "Apply skill 119 with texture=" |
| `120` | [reel-red-rec-border-urgency-frame](03_short_form_reels/120_reel-red-rec-border-urgency-frame/SKILL.md) | reel · graphics | "Apply skill 120 with start=0.0" |
| | **C-roll motion graphics & collages** | | |
| `121` | [motion-kinetic-typography-wall](03_short_form_reels/121_motion-kinetic-typography-wall/SKILL.md) | reel · motion | "Apply skill 121 with text=" |
| `122` | [motion-2-5d-photo-parallax-collage](03_short_form_reels/122_motion-2-5d-photo-parallax-collage/SKILL.md) | reel · motion | "Apply skill 122 with images=" |
| `123` | [motion-1990-vs-2026-split-collage](03_short_form_reels/123_motion-1990-vs-2026-split-collage/SKILL.md) | reel · motion | "Apply skill 123 with then=" |
| `124` | [motion-3d-card-flip-myth-fact](03_short_form_reels/124_motion-3d-card-flip-myth-fact/SKILL.md) | reel · motion | "Apply skill 124 with myth=Eating fat makes you fat" |
| `125` | [motion-red-cross-green-check-slam](03_short_form_reels/125_motion-red-cross-green-check-slam/SKILL.md) | reel · motion | "Apply skill 125 with items=" |
| `126` | [motion-ios-notification-dm-popup](03_short_form_reels/126_motion-ios-notification-dm-popup/SKILL.md) | reel · motion | "Apply skill 126 with app=MESSAGES" |
| `127` | [motion-comment-reply-sticker-pop](03_short_form_reels/127_motion-comment-reply-sticker-pop/SKILL.md) | reel · motion | "Apply skill 127 with user=fitfan_21" |
| `128` | [motion-odometer-stat-counter](03_short_form_reels/128_motion-odometer-stat-counter/SKILL.md) | reel · motion | "Apply skill 128 with value=1,00,000" |
| `129` | [motion-apple-watch-macro-rings](03_short_form_reels/129_motion-apple-watch-macro-rings/SKILL.md) | reel · motion | "Apply skill 129 with rings=Protein::82::#FA114F|Carbs::64::#A6FF00|Fats::45::#00F0FF" |
| `130` | [motion-paper-rip-collage-transition](03_short_form_reels/130_motion-paper-rip-collage-transition/SKILL.md) | reel · transition | "Apply skill 130 with at=" |
| `131` | [motion-spotlight-vignette-callout](03_short_form_reels/131_motion-spotlight-vignette-callout/SKILL.md) | reel · motion | "Apply skill 131 with start=" |
| `132` | [motion-rgb-glitch-chromatic-hit](03_short_form_reels/132_motion-rgb-glitch-chromatic-hit/SKILL.md) | reel · motion | "Apply skill 132 with at=" |
| `133` | [motion-floating-3d-product-card](03_short_form_reels/133_motion-floating-3d-product-card/SKILL.md) | reel · motion | "Apply skill 133 with image=" |
| `134` | [motion-animated-arrow-tracker](03_short_form_reels/134_motion-animated-arrow-tracker/SKILL.md) | reel · motion | "Apply skill 134 with target=face" |
| `135` | [motion-headline-newspaper-cutout](03_short_form_reels/135_motion-headline-newspaper-cutout/SKILL.md) | reel · motion | "Apply skill 135 with headline=Indians Eat Half The Protein They Need" |
| `136` | [motion-progress-bar-hook-timer](03_short_form_reels/136_motion-progress-bar-hook-timer/SKILL.md) | reel · motion | "Apply skill 136 with position=top" |
| `137` | [motion-fire-flame-streak-overlay](03_short_form_reels/137_motion-fire-flame-streak-overlay/SKILL.md) | reel · motion | "Apply skill 137 with start=" |
| `138` | [motion-glassmorphism-stat-pills](03_short_form_reels/138_motion-glassmorphism-stat-pills/SKILL.md) | reel · motion | "Apply skill 138 with items=Protein::32 g|Calories::410|Carbs::38 g|Fats::9 g" |
| | **Reel polish, SFX & fonts** | | |
| `139` | [reel-sfx-whoosh-pop-riser-auto](03_short_form_reels/139_reel-sfx-whoosh-pop-riser-auto/SKILL.md) | reel · sound | "Apply skill 139 with cuts=auto" |
| `140` | [reel-sfx-bass-boom-sub-drop](03_short_form_reels/140_reel-sfx-bass-boom-sub-drop/SKILL.md) | reel · sound | "Apply skill 140 with at=0.25" |
| `141` | [reel-sfx-camera-shutter-flash](03_short_form_reels/141_reel-sfx-camera-shutter-flash/SKILL.md) | reel · sound | "Apply skill 141 with at=" |
| `142` | [reel-music-tight-50ms-ducking](03_short_form_reels/142_reel-music-tight-50ms-ducking/SKILL.md) | reel · sound | "Apply skill 142 with music=" |
| `143` | [reel-optical-flow-motion-blur](03_short_form_reels/143_reel-optical-flow-motion-blur/SKILL.md) | reel · grade | "Apply skill 143 with mode=fast" |
| `144` | [reel-halation-cinematic-glow](03_short_form_reels/144_reel-halation-cinematic-glow/SKILL.md) | reel · grade | "Apply skill 144 with strength=0.45" |
| `145` | [reel-high-contrast-crush-grade](03_short_form_reels/145_reel-high-contrast-crush-grade/SKILL.md) | reel · grade | "Apply skill 145 with amount=1.0" |
| `146` | [reel-light-leak-film-burn](03_short_form_reels/146_reel-light-leak-film-burn/SKILL.md) | reel · grade | "Apply skill 146 with at=" |
| `147` | [reel-font-bold-viral-impact](03_short_form_reels/147_reel-font-bold-viral-impact/SKILL.md) | reel · graphics | "Apply skill 147 with accent=" |
| `148` | [reel-font-clean-tech-modern](03_short_form_reels/148_reel-font-clean-tech-modern/SKILL.md) | reel · graphics | "Apply skill 148 with accent=" |
| `149` | [reel-font-aesthetic-editorial](03_short_form_reels/149_reel-font-aesthetic-editorial/SKILL.md) | reel · graphics | "Apply skill 149 with accent=" |
| `150` | [reel-best-frame-thumbnail-cover](03_short_form_reels/150_reel-best-frame-thumbnail-cover/SKILL.md) | reel · export | "Apply skill 150 with title=" |
| | **Instagram carousels** | | |
| `151` | [carousel-text-slides-from-script](04_carousels_images/151_carousel-text-slides-from-script/SKILL.md) | carousel · carousel | "Apply skill 151 with style=dark" |
| `152` | [carousel-from-video-keyframes](04_carousels_images/152_carousel-from-video-keyframes/SKILL.md) | carousel · carousel | "Apply skill 152 with style=dark" |
| `153` | [carousel-seamless-panorama-split](04_carousels_images/153_carousel-seamless-panorama-split/SKILL.md) | carousel · carousel | "Apply skill 153 with slides=3" |
| `154` | [carousel-myth-vs-fact-slides](04_carousels_images/154_carousel-myth-vs-fact-slides/SKILL.md) | carousel · carousel | "Apply skill 154 with style=dark" |
| `155` | [carousel-stat-chart-slide](04_carousels_images/155_carousel-stat-chart-slide/SKILL.md) | carousel · carousel | "Apply skill 155 with style=dark" |
| `156` | [carousel-checklist-slide](04_carousels_images/156_carousel-checklist-slide/SKILL.md) | carousel · carousel | "Apply skill 156 with style=dark" |
| `157` | [carousel-quote-slide](04_carousels_images/157_carousel-quote-slide/SKILL.md) | carousel · carousel | "Apply skill 157 with style=light" |
| `158` | [carousel-before-after-slide](04_carousels_images/158_carousel-before-after-slide/SKILL.md) | carousel · carousel | "Apply skill 158 with style=dark" |
| `159` | [carousel-cover-hook-slide](04_carousels_images/159_carousel-cover-hook-slide/SKILL.md) | carousel · carousel | "Apply skill 159 with title=5 PROTEIN MYTHS" |
| `160` | [carousel-cta-save-share-slide](04_carousels_images/160_carousel-cta-save-share-slide/SKILL.md) | carousel · carousel | "Apply skill 160 with style=dark" |
| `161` | [carousel-pdf-zip-export](04_carousels_images/161_carousel-pdf-zip-export/SKILL.md) | carousel · export | "Apply skill 161 with pdf=True" |
| | **Photo & image editing** | | |
| `162` | [image-auto-enhance](04_carousels_images/162_image-auto-enhance/SKILL.md) | carousel · image | "Apply skill 162 with wb=0.6" |
| `163` | [image-portrait-skin-retouch](04_carousels_images/163_image-portrait-skin-retouch/SKILL.md) | carousel · image | "Apply skill 163 with strength=0.5" |
| `164` | [image-background-remove](04_carousels_images/164_image-background-remove/SKILL.md) | carousel · image | "Apply skill 164 with bg=none" |
| `165` | [image-color-grade-lut](04_carousels_images/165_image-color-grade-lut/SKILL.md) | carousel · image | "Apply skill 165 with look=teal_orange" |
| `166` | [image-smart-crop-resize](04_carousels_images/166_image-smart-crop-resize/SKILL.md) | carousel · image | "Apply skill 166 with aspect=4:5" |
| `167` | [image-text-overlay-poster](04_carousels_images/167_image-text-overlay-poster/SKILL.md) | carousel · image | "Apply skill 167 with headline=NO EXCUSES" |
| `168` | [image-youtube-thumbnail](04_carousels_images/168_image-youtube-thumbnail/SKILL.md) | carousel · image | "Apply skill 168 with text=PROTEIN MYTH" |
| `169` | [image-batch-watermark](04_carousels_images/169_image-batch-watermark/SKILL.md) | carousel · image | "Apply skill 169 with handle=@yourhandle" |
| `170` | [image-collage-grid](04_carousels_images/170_image-collage-grid/SKILL.md) | carousel · image | "Apply skill 170 with layout=auto" |
| `171` | [image-film-grain-halation](04_carousels_images/171_image-film-grain-halation/SKILL.md) | carousel · image | "Apply skill 171 with grain=14" |
| `172` | [image-batch-export-web](04_carousels_images/172_image-batch-export-web/SKILL.md) | carousel · export | "Apply skill 172 with platform=instagram" |
| | **Reel template looks (B&W, text behind presenter, explainer)** | | |
| `173` | [reel-black-white-mono-grade](03_short_form_reels/173_reel-black-white-mono-grade/SKILL.md) | reel · grade | "Apply skill 173 with contrast=1.25" |
| `174` | [reel-3d-text-behind-presenter](03_short_form_reels/174_reel-3d-text-behind-presenter/SKILL.md) | reel · motion | "Apply skill 174 with text=" |
| `175` | [reel-greenscreen-explainer-side-swap](03_short_form_reels/175_reel-greenscreen-explainer-side-swap/SKILL.md) | reel · layout | "Apply skill 175 with images=" |

## Notes and limits
- Sound effects are generated in code (no sample packs); drop your own `whoosh.wav`, `pop.wav`, etc. into a folder and pass `sfx_dir=` to use them instead.
- AI-heavy options (whisperX alignment, Demucs stems, pyannote diarization) install large packages on first use; the defaults work without them.
- Log-to-Rec.709 (021) uses a maths conversion unless you pass the camera maker's official `.cube` (recommended).
- Skill format and some ideas were inspired by the `effects` and `captions` skills by Vibha Ramprakash (@vibha.in.progress, MIT). No code, fonts or models from them are included.
