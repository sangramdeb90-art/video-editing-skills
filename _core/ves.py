#!/usr/bin/env python3
"""ves: run any numbered video editing skill (001-175) or a recipe of them.

  python _core/ves.py list [shared|long-form|reel]
  python _core/ves.py info 091
  python _core/ves.py run 091 <video> [--set key=value ...] [--words words.json] [--out file.mp4] [--preview 10-16] [--still 12.5]
  python _core/ves.py recipe 004,006,010,015,091,105,030 <video> [--set 091.hl=#FFD700 ...]

--preview a-b  run on a short piece of the video only (fast check)
--still t      also save a PNG of the result at time t (seconds of the preview/output)
Outputs are written next to the input: <video>_<id>.mp4 (recipes chain them: <video>_004_006_..._030.mp4)
"""
import argparse, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from ves.common import SkillError, save_words, remap_words, run as sh, probe  # noqa: E402
from ves import registry  # noqa: E402


def parse_sets(items):
    out = {}
    for it in items or []:
        if '=' not in it:
            raise SkillError(f'--set needs key=value, got "{it}"')
        k, v = it.split('=', 1)
        out[k.strip()] = v.strip()
    return out


def make_preview(video, rng, words=None):
    from ves.common import load_words, tmp_path
    from ves.media import subclip
    a, b = [float(x) for x in rng.split('-')]
    out = tmp_path(video, f'preview_{a:g}_{b:g}.mp4')
    subclip(video, a, b, out)
    ws = load_words(video, words)
    if ws:
        save_words(remap_words(ws, [[a, b]]), os.path.splitext(out)[0] + '.words.json')
    return out


def run_one(key, video, sets, out=None, words=None, quiet=False):
    s = registry.get(key)
    params = registry.coerce(s.params, sets)
    c = registry.Ctx(s, video, params, out=out, words=words)
    t0 = time.time()
    if not quiet:
        print(f'[{s.id}] {s.name} ...', file=sys.stderr, flush=True)
    res = s.fn(c, params)
    if not quiet:
        print(f'[{s.id}] done in {time.time() - t0:.1f}s -> {res}', file=sys.stderr)
    # carry word timings forward when the skill didn't change the timeline
    if res and isinstance(res, str) and res.endswith(('.mp4', '.mov')) and c.words_path and os.path.exists(c.words_path):
        nxt = os.path.splitext(res)[0] + '.words.json'
        if not os.path.exists(nxt) and s.stage not in (30, 31, 32, 35):
            try:
                if abs(probe(res)['duration'] - c.info.get('duration', 0)) < 0.25:
                    import shutil; shutil.copy(c.words_path, nxt)
            except Exception:
                pass
    return res


def still(video, t, out=None):
    out = out or os.path.splitext(video)[0] + f'_still_{t:g}.png'
    sh(['ffmpeg', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', out])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    l = sub.add_parser('list'); l.add_argument('category', nargs='?')
    i = sub.add_parser('info'); i.add_argument('skill')
    for name in ('run', 'recipe'):
        r = sub.add_parser(name)
        r.add_argument('skill' if name == 'run' else 'skills'); r.add_argument('video')
        r.add_argument('--set', action='append', default=[]); r.add_argument('--out'); r.add_argument('--words')
        r.add_argument('--preview'); r.add_argument('--still', type=float); r.add_argument('--keep', action='store_true',
                                                                                          help='recipe: keep intermediate files')
    a = ap.parse_args()
    reg = registry.load_all()
    try:
        if a.cmd == 'list':
            for k in sorted(reg):
                s = reg[k]
                if not a.category or s.category == a.category:
                    print(f'{s.id}  {s.slug:<48} {s.category:<9} {s.roll}')
            return
        if a.cmd == 'info':
            s = registry.get(a.skill)
            print(f'{s.id} {s.slug} ({s.category}, {s.roll})\n\n{s.purpose}\n\nUse: {s.use}\nSkip: {s.skip}\n\nParameters:')
            for k, (d, h) in s.params.items():
                print(f'  {k} = {d!r}  {h}')
            return
        video = os.path.abspath(a.video)
        if not os.path.exists(video):
            raise SkillError(f'File not found: {video}')
        if a.preview:
            video = make_preview(video, a.preview, a.words)
            print(f'preview clip: {video}', file=sys.stderr)
        if a.cmd == 'run':
            res = run_one(a.skill, video, parse_sets(a.set), a.out, a.words)
        else:
            ids = [registry.get(x.strip()) for x in a.skills.split(',') if x.strip()]
            ids = sorted(ids, key=lambda s: (s.stage, s.id))
            print('order: ' + ' -> '.join(s.id for s in ids), file=sys.stderr)
            sets = parse_sets(a.set)
            cur, made = video, []
            base = os.path.splitext(video)[0]
            tag = ''
            for s in ids:
                own = {k.split('.', 1)[1]: v for k, v in sets.items() if k.startswith(s.id + '.')}
                own.update({k: v for k, v in sets.items() if '.' not in k and k in s.params})
                tag += '_' + s.id
                out = base + tag + '.mp4'
                r = run_one(s.id, cur, own, out=out, words=a.words if cur == video else None)
                if isinstance(r, str) and os.path.exists(r) and ((r.endswith(('.mp4', '.mov')) and s.output == 'video') or
                                                                   (r.lower().endswith(('.png', '.jpg', '.jpeg')) and s.output == 'image')):
                    if cur != video:
                        made.append(cur)
                    cur = r
            if not a.keep:
                for f in made:
                    for x in (f, os.path.splitext(f)[0] + '.words.json'):
                        if os.path.exists(x):
                            os.remove(x)
            res = cur
        print(res)
        if a.still is not None and isinstance(res, str) and res.endswith(('.mp4', '.mov')):
            print(still(res, a.still))
    except SkillError as e:
        print(f'ERROR: {e}', file=sys.stderr); sys.exit(2)


if __name__ == '__main__':
    main()
