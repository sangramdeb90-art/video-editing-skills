---
name: 071-croll-key-takeaway-summary-box
description: "Skill 071: Frosted-glass 'Key takeaways' card at the end of a chapter: title + 2-4 bullets fading in one after another. Use when the user says skill 071, 'croll-key-takeaway-summary-box', or asks to summary card, key takeaways, recap box."
id: "071"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["summary card", "key takeaways", "recap box"]
---

# 071 · Croll Key Takeaway Summary Box

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Frosted-glass "Key takeaways" card at the end of a chapter: title + 2-4 bullets fading in one after another.

## When to use
End of each chapter / the outro of educational videos.

## When to skip
Mid-sentence; keep it on screen at least 1 s per bullet.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_071.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `items` | `Protein timing matters less than total|Aim for 1.6 g/kg/day|Spread over 3-5 meals` | bullets with | |
| `title` | `KEY TAKEAWAYS` | title |
| `start` | `` | start (default: 8 s before the end) |
| `dur` | `7.0` | length |

## Quick prompt usage
- By number: "Apply skill 071"
- With overrides: "Apply skill 071 with items=Protein timing matters less than total|Aim for 1.6 g/kg/day|Spread over 3-5 meals"
- Example: "Apply skill 071 with start=word:recap"
- In a recipe: "Edit this video using skills 004, 015, 071" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

