#!/usr/bin/env python3
"""Regenerate every skill folder (SKILL.md + scripts/run.py), SKILL_INDEX.json and the README table from the registry.

  python _core/gen.py           (run from anywhere; writes into the repo)
"""
import json, os, sys, textwrap

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '_core'))
from ves import registry  # noqa: E402
from recipes import RECIPES, GROUPS  # noqa: E402

RUN_PY = '''#!/usr/bin/env python3
"""Skill {id} ({slug}). Runs the shared engine: python3 scripts/run.py <video> [--set key=value ...] [--preview a-b] [--still t]"""
import os, subprocess, sys


def find_core():
    here = os.path.dirname(os.path.realpath(__file__))
    d = here
    for _ in range(6):
        cand = os.path.join(d, '_core', 'ves.py')
        if os.path.exists(cand):
            return cand
        d = os.path.dirname(d)
    home = os.environ.get('VES_HOME')
    marker = os.path.expanduser('~/.video-editing-skills-home')
    if not home and os.path.exists(marker):
        home = open(marker).read().strip()
    if home and os.path.exists(os.path.join(home, '_core', 'ves.py')):
        return os.path.join(home, '_core', 'ves.py')
    sys.exit('Cannot find the video-editing-skills repo (_core/ves.py). Run install.py from the repo, or set VES_HOME.')


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(subprocess.call([sys.executable, find_core(), 'info', '{id}']))
    sys.exit(subprocess.call([sys.executable, find_core(), 'run', '{id}'] + sys.argv[1:]))
'''

ROLL_WORD = {'A-roll': 'A-roll (the speaker)', 'B-roll': 'B-roll (cutaways)', 'C-roll': 'C-roll (graphics/data)', 'audio': 'audio',
             'graphics': 'graphics', 'color': 'colour', 'carousel': 'carousel slides', 'image': 'photo editing'}
CAT_WORD = {'shared': 'shared foundation', 'long-form': 'long-form YouTube (16:9)', 'reel': 'short-form reel (9:16)', 'carousel': 'carousel & image (photos/slides)'}


def related(s):
    out = []
    for name, ids in RECIPES.items():
        if s.id in ids:
            out.append(name)
    return out


def yaml_list(xs):
    return '[' + ', '.join(json.dumps(x) for x in xs) + ']'


def skill_md(s):
    desc = (f'Skill {s.id}: {s.purpose.split(". ")[0].rstrip(".")}. Use when the user says skill {s.id}, "{s.slug}", '
            f'or asks to {", ".join(s.triggers[:4])}.').replace('"', "'")
    params = '\n'.join(f'| `{k}` | `{d}` | {h} |' for k, (d, h) in s.params.items()) or '| (none) | | |'
    ex_over = s.example or f'Apply skill {s.id}'
    words = {'required': 'Needs word timings: run skill 009 (or 010/011) first.',
             'optional': 'Uses word timings when present (from 009/010/011); works without them.'}.get(s.words, 'Does not need a transcript.')
    first_param = next(iter(s.params.items()), None)
    override = f'"Apply skill {s.id} with {first_param[0]}={first_param[1][0]}"' if first_param else f'"Apply skill {s.id}"'
    rec = related(s)
    return f'''---
name: {s.id}-{s.slug}
description: "{desc}"
id: "{s.id}"
category: {s.category}
roll_type: {s.roll}
dependencies: {yaml_list(s.deps)}
trigger_keywords: {yaml_list(s.triggers)}
---

# {s.id} · {s.name}

**{CAT_WORD[s.category]}** · {ROLL_WORD.get(s.roll, s.roll)} · pipeline stage {s.stage} · output: {s.output}

## Purpose & visual effect
{s.purpose}

## When to use
{s.use}

## When to skip
{s.skip}

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_{s.id}.mp4` next to the input (reports/data go in `<video>_work/`). {words}
{('Inputs: ' + s.inputs) if s.inputs else ''}

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
{params}

## Quick prompt usage
- By number: "Apply skill {s.id}"
- With overrides: {override}
- Example: "{ex_over}"
- In a recipe: "Edit this video using skills {', '.join(sorted(set(['004', s.id, '015'])))}" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
{('- Part of recipes: ' + ', '.join(rec)) if rec else ''}
{('## Notes' + chr(10) + s.notes) if s.notes else ''}
'''.replace('\n\n\n', '\n\n')


def main():
    reg = registry.load_all()
    index = {'_how': 'Look up any skill by "001"-"172" or by slug. Run: python3 _core/ves.py run <id> <video> [--set k=v]',
             'by_id': {}, 'by_slug': {}}
    for k in sorted(reg):
        s = reg[k]
        d = os.path.join(ROOT, s.folder)
        os.makedirs(os.path.join(d, 'scripts'), exist_ok=True)
        open(os.path.join(d, 'SKILL.md'), 'w', encoding='utf-8').write(skill_md(s))
        rp = os.path.join(d, 'scripts', 'run.py')
        open(rp, 'w').write(RUN_PY.replace('{id}', s.id).replace('{slug}', s.slug))
        os.chmod(rp, 0o755)
        e = {'id': s.id, 'slug': s.slug, 'name': s.name, 'category': s.category, 'roll_type': s.roll, 'stage': s.stage,
             'path': s.folder, 'skill_md': s.folder + '/SKILL.md', 'run': f'python3 {s.folder}/scripts/run.py <video>',
             'parameters': {p: {'default': v[0], 'help': v[1]} for p, v in s.params.items()},
             'dependencies': s.deps, 'needs_words': s.words, 'output': s.output, 'trigger_keywords': s.triggers,
             'summary': s.purpose.split('. ')[0]}
        index['by_id'][s.id] = e
        index['by_slug'][s.slug] = s.id
    index['recipes'] = RECIPES
    json.dump(index, open(os.path.join(ROOT, 'SKILL_INDEX.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    write_readme(reg)
    print(f'{len(reg)} skills generated')


def write_readme(reg):
    rows = []
    cur = None
    for k in sorted(reg):
        s = reg[k]
        g = next((g for g, (a, b) in GROUPS.items() if a <= int(s.id) <= b), '')
        if g != cur:
            rows.append(f'| | **{g}** | | |'); cur = g
        ex = f'"Apply skill {s.id}"'
        if s.params:
            p, (d, _) = next(iter(s.params.items()))
            ex = f'"Apply skill {s.id} with {p}={d}"'
        rows.append(f'| `{s.id}` | [{s.slug}]({s.folder}/SKILL.md) | {s.category} · {s.roll} | {ex} |')
    rec = '\n'.join(f'- **{n}**: `{", ".join(ids)}`' for n, ids in RECIPES.items())
    tpl = open(os.path.join(ROOT, '_core', 'README.template.md'), encoding='utf-8').read()
    out = tpl.replace('{{COUNT}}', str(len(reg))).replace('{{TABLE}}', '\n'.join(rows)).replace('{{RECIPES}}', rec)
    open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write(out)


if __name__ == '__main__':
    main()
