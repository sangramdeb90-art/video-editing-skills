#!/usr/bin/env python3
"""Turn a chapters.json into YouTube chapter text, embedded MP4 chapters, or separate files.

chapters.json: [{"s": 0, "title": "Intro"}, {"s": 74.2, "title": "Why most people get rows wrong"}, ...]
(s in seconds of the video the chapters are for; the first chapter must start at 0)

  python chapters.py text  <chapters.json>                 -> prints the YouTube description block
  python chapters.py embed <video> <chapters.json>         -> <video-name>_chapters.mp4 (no re-encode)
  python chapters.py split <video> <chapters.json>         -> one file per chapter (no re-encode, cuts on keyframes)
"""
import argparse, json, os, re, subprocess


def ts(t):
    t = int(t)
    return f'{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}' if t >= 3600 else f'{t // 60}:{t % 60:02d}'


def dur(v):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v],
                                check=True, capture_output=True, text=True).stdout)


def check(ch):
    ch = sorted(ch, key=lambda c: c['s'])
    problems = []
    if ch[0]['s'] > 0.5:
        problems.append('first chapter must start at 0:00')
    for a, b in zip(ch, ch[1:]):
        if b['s'] - a['s'] < 10:
            problems.append(f'"{a["title"]}" is shorter than 10 s (YouTube ignores chapters then)')
    if len(ch) < 3:
        problems.append('YouTube needs at least 3 chapters')
    for p in problems:
        print('WARNING:', p)
    ch[0]['s'] = 0
    return ch


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['text', 'embed', 'split'])
    ap.add_argument('a'); ap.add_argument('b', nargs='?')
    x = ap.parse_args()
    if x.cmd == 'text':
        for c in check(json.load(open(x.a))):
            print(f"{ts(c['s'])} {c['title']}")
        return
    video, ch = x.a, check(json.load(open(x.b)))
    total = dur(video)
    if x.cmd == 'embed':
        meta = os.path.splitext(video)[0] + '_chapters.ffmeta'
        with open(meta, 'w') as f:
            f.write(';FFMETADATA1\n')
            for i, c in enumerate(ch):
                end = ch[i + 1]['s'] if i + 1 < len(ch) else total
                t = re.sub(r'([=;#\\\n])', r'\\\1', c['title'])
                f.write(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(c['s'] * 1000)}\nEND={int(end * 1000)}\ntitle={t}\n")
        out = os.path.splitext(video)[0] + '_chapters.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', meta, '-map', '0', '-map_metadata', '1',
                        '-map_chapters', '1', '-c', 'copy', out], check=True)
        print('Done:', out)
    else:
        folder = os.path.splitext(video)[0] + '_parts'
        os.makedirs(folder, exist_ok=True)
        for i, c in enumerate(ch):
            end = ch[i + 1]['s'] if i + 1 < len(ch) else total
            name = re.sub(r'[^\w\- ]+', '', c['title'], flags=re.U).strip()[:60] or f'part{i + 1}'
            out = os.path.join(folder, f'{i + 1:02d} {name}.mp4')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c['s']), '-i', video, '-t', str(end - c['s']),
                            '-c', 'copy', '-avoid_negative_ts', 'make_zero', out], check=True)
            print(out)


if __name__ == '__main__':
    main()
