---
name: 135-motion-headline-newspaper-cutout
description: "Skill 135: A newspaper clipping (masthead, date, bold serif headline, column text, torn edges) slaps onto the screen slightly rotated. Use when the user says skill 135, 'motion-headline-newspaper-cutout', or asks to newspaper, headline, news clipping."
id: "135"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["newspaper", "headline", "news clipping"]
---

# 135 · Motion Headline Newspaper Cutout

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
A newspaper clipping (masthead, date, bold serif headline, column text, torn edges) slaps onto the screen slightly rotated.

## When to use
News reactions, "studies say", shocking stats, storytelling.

## When to skip
Real outlets' names/logos (keep it generic).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_135.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `headline` | `Indians Eat Half The Protein They Need` | headline |
| `paper` | `THE DAILY GAINS` | masthead name (keep it fictional) |
| `date` | `` | date line |
| `start` | `0.5` | start (s/word) |
| `dur` | `3.5` | length |
| `y` | `0.3` | centre height |

## Quick prompt usage
- By number: "Apply skill 135"
- With overrides: "Apply skill 135 with headline=Indians Eat Half The Protein They Need"
- Example: "Apply skill 135 with headline="Gym Memberships Up 300%""
- In a recipe: "Edit this video using skills 004, 015, 135" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

