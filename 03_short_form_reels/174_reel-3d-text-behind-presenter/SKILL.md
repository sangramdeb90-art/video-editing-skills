---
name: 174-reel-3d-text-behind-presenter
description: "Skill 174: Huge 3D extruded words placed BEHIND the presenter (AI person segmentation keeps you in front of the text). Use when the user says skill 174, 'reel-3d-text-behind-presenter', or asks to text behind me, text behind presenter, words behind subject, 3d text background."
id: "174"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["text behind me", "text behind presenter", "words behind subject", "3d text background", "depth text"]
---

# 174 · Reel 3D Text Behind Presenter

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
Huge 3D extruded words placed BEHIND the presenter (AI person segmentation keeps you in front of the text). Lines alternate colours (default yellow / white), pop in on the voice and hold until the next word.

## When to use
Hooks and key words in motivational, gym and talking reels; the signature look of the reel-templates formats.

## When to skip
Shots where the presenter fills the whole frame (nothing left to show the text) or busy hair-flip motion.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_174.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `text` | `` | fixed words: "NO EXCUSES@0|DISCIP/LINE@word:discipline" (| = next card, / = line break, @ = start time). Empty = auto from the spoken words |
| `keywords` | `` | only these spoken words become background text (comma separated) |
| `start` | `0.0` | start |
| `end` | `` | end (default whole video) |
| `hold` | `1.2` | auto mode: min seconds per word |
| `colors` | `#FFD23F,#FFFFFF` | face colours, alternating per line |
| `font` | `` | font (default theme title font / anton) |
| `y` | `34` | text centre, % from the top |
| `width` | `0.94` | text width as a share of the frame |
| `depth` | `14` | 3D depth in px at 1080 wide |
| `dim` | `0.15` | darken the background behind the text 0-0.6 |
| `upper` | `True` | UPPERCASE |
| `edge` | `0.5` | mask edge softness 0-1 |

## Quick prompt usage
- By number: "Apply skill 174"
- With overrides: "Apply skill 174 with text="
- Example: "Apply skill 174 with text="STOP/SKIPPING@0|LEG DAY@word:leg""
- In a recipe: "Edit this video using skills 004, 015, 174" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Format 1 · Mono Gold Depth (B&W + 3D text behind you)

