---
name: 130-motion-paper-rip-collage-transition
description: "Skill 130: Paper-rip transition: the outgoing frame tears down the middle along a jagged white paper edge and the halves fly apart, revealing the next shot. Use when the user says skill 130, 'motion-paper-rip-collage-transition', or asks to paper rip, tear transition, ripped paper."
id: "130"
category: reel
roll_type: transition
dependencies: ["ffmpeg"]
trigger_keywords: ["paper rip", "tear transition", "ripped paper"]
---

# 130 · Motion Paper Rip Collage Transition

**short-form reel (9:16)** · transition · pipeline stage 68 · output: video

## Purpose & visual effect
Paper-rip transition: the outgoing frame tears down the middle along a jagged white paper edge and the halves fly apart, revealing the next shot.

## When to use
Collage/scrapbook edits, "but then..." moments, outfit/scene changes.

## When to skip
Serious content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_130.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | cut times joined with | (default: detected cuts) |
| `dur` | `0.55` | transition length |
| `sfx` | `True` | rip sound (noise burst) |

## Quick prompt usage
- By number: "Apply skill 130"
- With overrides: "Apply skill 130 with at="
- Example: "Apply skill 130 with at=5.2"
- In a recipe: "Edit this video using skills 004, 015, 130" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

