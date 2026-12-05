#!/usr/bin/env python3
"""Tighten pauses and cut dead air / retakes from a long video, in two steps.

  1. plan:    python trim.py plan <video> [--min-gap 0.7] [--keep-gap 0.3] [--noise -35] [--extra cuts_extra.json]
              -> <work>/cuts.json  (what is kept/removed, with totals) and <work>/words.trimmed.json
  2. render:  python trim.py render <video> [--crf 18] [--out file.mp4]
              -> <video-name>_trimmed.mp4

cuts_extra.json (optional, written by Claude from the transcript, for retakes / flubs / off-topic bits):
  {"remove": [[123.4, 131.0, "retake of intro"], [602.2, 610.5, "cough"]]}
Times are always in seconds of the ORIGINAL video.

The render encodes each kept piece separately (with 8 ms audio fades so cuts never click) and joins
them without re-encoding again. Pieces already rendered are reused, so a stopped render continues.
"""
import argparse, json, os, re, shutil, subprocess, sys


def work_dir(video):
    return os.path.splitext(video)[0] + '_work'


def duration(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                                check=True, capture_output=True, text=True).stdout.strip())


def detect_silence(audio, noise, min_len):
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', audio, '-af',
                        f'silencedetect=noise={noise}dB:d={min_len}', '-f', 'null', '-'],
                       capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', p.stderr)]
    ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', p.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def merge(iv):
    iv = sorted([list(x[:2]) for x in iv if x[1] - x[0] > 0.02])
    out = []
    for s, e in iv:
        if out and s <= out[-1][1] + 0.05:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def remap(t, removed):
    shift = 0.0
    for s, e in removed:
        if t >= e:
            shift += e - s
        elif t > s:
            return s - shift
    return t - shift


def plan(a):
    work = work_dir(a.video)
    os.makedirs(work, exist_ok=True)
    audio = os.path.join(work, 'audio.wav')
    if not os.path.exists(audio):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vn', '-ac', '1', '-ar', '16000', audio], check=True)
    total = duration(a.video)
    sil = detect_silence(audio, a.noise, a.min_gap)
    removed = []
    for s, e in sil:
        e = total if e is None else e
        lead = a.keep_gap / 2 if s > 0.05 else 0          # keep a little breath after speech
        tail = a.keep_gap / 2 if e < total - 0.05 else 0   # and before the next speech
        if (e - tail) - (s + lead) > 0.05:
            removed.append([s + lead, e - tail, 'pause'])
    extra = []
    if a.extra:
        extra = json.load(open(a.extra)).get('remove', [])
    reasons = {}
    for r in removed + extra:
        reasons[(round(r[0], 2))] = r[2] if len(r) > 2 else 'cut'
    removed_m = merge(removed + extra)
    keep, cur = [], 0.0
    for s, e in removed_m:
        if s > cur + 0.04:
            keep.append([round(cur, 3), round(s, 3)])
        cur = max(cur, e)
    if total > cur + 0.04:
        keep.append([round(cur, 3), round(total, 3)])
    kept = sum(e - s for s, e in keep)
    info = {'source': os.path.abspath(a.video), 'source_duration': round(total, 2), 'new_duration': round(kept, 2),
            'removed_seconds': round(total - kept, 2), 'pauses_cut': len(removed), 'extra_cuts': len(extra),
            'settings': {'min_gap': a.min_gap, 'keep_gap': a.keep_gap, 'noise_db': a.noise},
            'keep': keep, 'removed': [[round(s, 3), round(e, 3)] for s, e in removed_m]}
    json.dump(info, open(os.path.join(work, 'cuts.json'), 'w'), indent=1)
    wpath = os.path.join(work, 'words.json')
    if os.path.exists(wpath):
        words = json.load(open(wpath))
        out = []
        for w in words:
            mid = (w['s'] + w['e']) / 2
            if any(s <= mid < e for s, e in removed_m):
                continue  # the word was inside a removed retake
            n = dict(w); n['s'] = round(remap(w['s'], removed_m), 3); n['e'] = round(remap(w['e'], removed_m), 3)
            out.append(n)
        json.dump(out, open(os.path.join(work, 'words.trimmed.json'), 'w'), ensure_ascii=False, indent=0)
        print(f'Remapped {len(out)} words -> words.trimmed.json')
    m = lambda x: f'{int(x // 60)}:{x % 60:04.1f}'
    print(f'{m(total)} -> {m(kept)}  (removes {m(total - kept)}: {len(removed)} pauses, {len(extra)} extra cuts, {len(keep)} pieces kept)')
    print(f'Plan: {os.path.join(work, "cuts.json")}')


def render(a):
    work = work_dir(a.video)
    info = json.load(open(os.path.join(work, 'cuts.json')))
    pieces = os.path.abspath(os.path.join(work, 'pieces'))
    os.makedirs(pieces, exist_ok=True)
    out = a.out or os.path.splitext(a.video)[0] + '_trimmed.mp4'
    lst = os.path.join(pieces, 'list.txt')
    fade = 0.008
    with open(lst, 'w') as L:
        for i, (s, e) in enumerate(info['keep']):
            p = os.path.join(pieces, f'{i:04d}.mp4')
            L.write(f"file '{p}'\n")
            if os.path.exists(p):
                continue
            d = e - s
            af = f'afade=t=in:d={fade},afade=t=out:st={max(d - fade, 0):.3f}:d={fade},aresample=48000'
            cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-i', a.video, '-t', f'{d:.3f}',
                   '-map', '0:v:0', '-map', '0:a:0?', '-af', af,
                   '-c:v', 'libx264', '-preset', a.preset, '-crf', str(a.crf), '-pix_fmt', 'yuv420p',
                   '-c:a', 'aac', '-b:a', '256k', '-avoid_negative_ts', 'make_zero', p + '.part.mp4']
            subprocess.run(cmd, check=True)
            os.replace(p + '.part.mp4', p)
            print(f'\r  piece {i + 1}/{len(info["keep"])}', end='', flush=True)
    print('\nJoining...')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
                    '-movflags', '+faststart', out], check=True)
    print(f'Done: {out}  ({duration(out):.1f}s, planned {info["new_duration"]}s)')
    if not a.keep_pieces:
        shutil.rmtree(pieces)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan'); p.add_argument('video')
    p.add_argument('--min-gap', type=float, default=0.7, help='only pauses longer than this are touched (s)')
    p.add_argument('--keep-gap', type=float, default=0.3, help='how much pause is left at each cut (s)')
    p.add_argument('--noise', type=float, default=-35, help='silence threshold in dB (raise to -30 in noisy rooms)')
    p.add_argument('--extra', help='json with extra {"remove": [[s, e, why], ...]}')
    r = sub.add_parser('render'); r.add_argument('video')
    r.add_argument('--crf', type=int, default=18); r.add_argument('--preset', default='medium')
    r.add_argument('--out'); r.add_argument('--keep-pieces', action='store_true')
    a = ap.parse_args()
    plan(a) if a.cmd == 'plan' else render(a)


if __name__ == '__main__':
    main()
