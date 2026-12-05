---
name: video-editing-skills
description: Router for the 175 numbered video editing skills (001-175). Use when the user lists skill numbers ("edit this using skills 004, 006, 091"), names a recipe, or asks to edit a local video (long-form YouTube or 9:16 reel) without naming a skill.
---

# Numbered video editing skills: how to run them

The repo path is in `~/.video-editing-skills-home` (written by install.py). The engine is `<repo>/_core/ves.py`.

## When the user gives numbers
1. Read `<repo>/SKILL_INDEX.json` -> `by_id[NNN]` for each number (summary, parameters, needs_words). Open a skill's `SKILL.md` only when you need its rules.
2. If any skill has `needs_words: "required"` and there is no `<video>.words.json` / `<video>_work/words.json`, add `009` (English) or `009` + `010` (Hinglish Roman) / `011` (Devanagari).
3. Preview first on the busiest 6-8 s: `python3 <repo>/_core/ves.py recipe 004,091,139 "<video>" --preview 10-17 --still 3` and look at the PNG.
4. Full run: `python3 <repo>/_core/ves.py recipe <ids> "<video>" [--set 091.hl=#FFD700 --set 015.target=-11]`. The runner sorts skills into pipeline order and chains outputs; the final file name lists the ids.
5. Overrides the user types in words ("091 with gold pill #FFD700") become `--set 091.<param>=<value>`; check parameter names in the index.

## When the user names a reel format ("format 1", "make a reel in format 3")
The formats live in the separate repo github.com/sangramdeb90-art/reel-templates (path in `~/.reel-templates-home` once installed).
Read its `TEMPLATES.json` -> `formats["1"]` for the skill ids and `--set` overrides, look at that format's `preview.png`, then run it as a recipe.

## When the user gives no numbers
Pick from the recipes in README.md (fitness myth-busting reel, car review reel, long-form science video, travel vlog, podcast, long -> shorts) and say which numbers you used, so they can reuse them.

## House style for this user's Hinglish fitness reels
- Footage stays original (no grade/blur/vignette unless asked). Captions: 3D extruded (091), white with gold key word, Hindi in Devanagari or Roman per brief, English terms in English (010/011). Never cover a face; captions in the 72-82% safe band (105).
- Voice keeps its ORIGINAL level and dynamics: no compressor/denoise; 015 in natural mode only. SFX quiet (139 default -24 dB), no alert beeps; music only if asked, ducked (017/142).
- Caption timing must land on the voice: always from measured word timings, never evenly spread.
- Export 1080x1920 60 fps ~19 Mbps (030).

## Always
- Never modify the original; outputs go next to it. Long renders: tell the user roughly how long.
- After rendering, pull a few frames (`--still`) and check faces, text and edges before handing over. It drafts, the user approves.
