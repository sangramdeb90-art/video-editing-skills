---
name: 063-croll-pubmed-study-citation-card
description: "Skill 063: Animated research citation: a paper card slides in with journal, year, authors, title, and the key finding highlighted with a marker sweep, so claims are visibly backed by science. Use when the user says skill 063, 'croll-pubmed-study-citation-card', or asks to cite study, research card, pubmed, show the study."
id: "063"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["cite study", "research card", "pubmed", "show the study"]
---

# 063 · Croll Pubmed Study Citation Card

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Animated research citation: a paper card slides in with journal, year, authors, title, and the key finding highlighted with a marker sweep, so claims are visibly backed by science.

## When to use
Science-backed fitness/nutrition videos whenever you cite a study.

## When to skip
Never invent citations: only use studies the user provides.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_063.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `journal` | `J Strength Cond Res` | journal |
| `year` | `2023` | year |
| `authors` | `Smith et al.` | authors |
| `title` | `Effects of protein timing on muscle hypertrophy` | paper title |
| `finding` | `No significant difference when daily protein is matched` | key finding (highlighted) |
| `start` | `1.0` | start (s/word) |
| `dur` | `6.0` | length (s) |
| `side` | `right` | left or right |

## Quick prompt usage
- By number: "Apply skill 063"
- With overrides: "Apply skill 063 with journal=J Strength Cond Res"
- Example: "Apply skill 063 with journal=Nutrients year=2022 start=word:study"
- In a recipe: "Edit this video using skills 004, 015, 063" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube

