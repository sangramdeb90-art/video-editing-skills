---
name: 068-croll-versus-spec-table
description: "Skill 068: Animated two-column comparison table: rows reveal one by one with values for A and B and a green tick on the winner of each row. Use when the user says skill 068, 'croll-versus-spec-table', or asks to versus, comparison table, spec sheet, vs."
id: "068"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["versus", "comparison table", "spec sheet", "vs"]
---

# 068 · Croll Versus Spec Table

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Animated two-column comparison table: rows reveal one by one with values for A and B and a green tick on the winner of each row.

## When to use
Car vs car, supplement vs supplement, plan A vs plan B, phone comparisons.

## When to skip
More than 6 rows (split into two tables).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_068.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `a` | `Whey` | column A name |
| `b` | `Plant` | column B name |
| `rows` | `Protein/scoop::24g::21g::a|Digestion::Okay::Great::b|Price/kg::₹2,400::₹2,900::a` | label::A::B::winner(a|b|-) joined with | |
| `start` | `1.0` | start |
| `dur` | `7.0` | length |
| `title` | `` | optional title |

## Quick prompt usage
- By number: "Apply skill 068"
- With overrides: "Apply skill 068 with a=Whey"
- Example: "Apply skill 068 with a=Nexon b=XUV 3XO rows="Range::465km::456km::a""
- In a recipe: "Edit this video using skills 004, 015, 068" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

