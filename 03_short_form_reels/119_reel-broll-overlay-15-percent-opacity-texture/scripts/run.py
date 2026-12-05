#!/usr/bin/env python3
"""Skill 119 (reel-broll-overlay-15-percent-opacity-texture). Runs the shared engine: python3 scripts/run.py <video> [--set key=value ...] [--preview a-b] [--still t]"""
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
        sys.exit(subprocess.call([sys.executable, find_core(), 'info', '119']))
    sys.exit(subprocess.call([sys.executable, find_core(), 'run', '119'] + sys.argv[1:]))
