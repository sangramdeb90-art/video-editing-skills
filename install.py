#!/usr/bin/env python3
"""Link every numbered skill into ~/.claude/skills (Claude Code) and remember where this repo lives.

  python3 install.py            # symlink (copy on Windows)
  python3 install.py --copy     # copy instead of symlink
  python3 install.py --only reel  (shared | long-form | reel)
"""
import json, os, shutil, sys

ROOT = os.path.dirname(os.path.realpath(__file__))
DEST = os.path.expanduser('~/.claude/skills')


def main():
    copy = '--copy' in sys.argv or os.name == 'nt'
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    idx = json.load(open(os.path.join(ROOT, 'SKILL_INDEX.json'), encoding='utf-8'))
    os.makedirs(DEST, exist_ok=True)
    n = 0
    items = [(e['path'], f"{e['id']}-{e['slug']}") for e in idx['by_id'].values() if not only or e['category'] == only]
    items.append(('_router', 'video-editing-skills'))
    for rel, name in items:
        src = os.path.join(ROOT, rel); dst = os.path.join(DEST, name)
        if os.path.islink(dst) or os.path.exists(dst):
            if os.path.islink(dst) or os.path.isfile(dst):
                os.remove(dst)
            else:
                shutil.rmtree(dst)
        if copy:
            shutil.copytree(src, dst)
        else:
            os.symlink(src, dst)
        n += 1
    open(os.path.expanduser('~/.video-editing-skills-home'), 'w').write(ROOT)
    print(f'Installed {n} skills into {DEST} ({"copied" if copy else "linked"}). Repo: {ROOT}')


if __name__ == '__main__':
    main()
