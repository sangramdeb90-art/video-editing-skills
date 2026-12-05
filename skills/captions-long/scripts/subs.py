#!/usr/bin/env python3
"""Captions for long videos from words.json: SRT/VTT files, or burned-in styled captions.

  python subs.py files <words.json> [--max-chars 42] [--lines 2]          -> .srt + .vtt next to words.json
  python subs.py burn  <video> <words.json> --style <clean|boxed|karaoke|bold-center>
                       [--hl "#FFD23F"] [--font "Poppins"] [--size 1.0] [--y 90] [--crf 18] [--out file.mp4]
  python subs.py still <video> <words.json> --style ... --at 61.5          -> check frame PNG (fast)

Burned captions use ffmpeg's libass, so a 20-minute 1080p video renders in about real time, no browser.
Fonts: any font installed on the computer (Poppins / Noto Sans Devanagari recommended for Hinglish).
"""
import argparse, json, os, re, subprocess

PUNCT_END = re.compile(r'[.!?।]$')
PUNCT_SOFT = re.compile(r'[,;:–-]$')


def lines_from_words(words, max_chars, max_dur=6.0, gap_break=0.6):
    """Group words into caption cues. Respects "br": true, sentence ends and long pauses."""
    cues, cur = [], []
    for i, w in enumerate(words):
        if cur:
            text = ' '.join(x['w'] for x in cur + [w])
            gap = w['s'] - cur[-1]['e']
            if len(text) > max_chars or w['e'] - cur[0]['s'] > max_dur or gap > gap_break:
                cues.append(cur); cur = []
        cur.append(w)
        if w.get('br') or PUNCT_END.search(w['w']) or (PUNCT_SOFT.search(w['w']) and len(' '.join(x['w'] for x in cur)) > max_chars * 0.6):
            cues.append(cur); cur = []
    if cur:
        cues.append(cur)
    return cues


def two_line(text, max_line):
    if len(text) <= max_line:
        return text
    words = text.split(' ')
    best, bi = 1e9, 1
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        score = abs(len(a) - len(b)) + (0 if len(a) <= max_line and len(b) <= max_line else 100)
        if score < best:
            best, bi = score, i
    return ' '.join(words[:bi]) + '\n' + ' '.join(words[bi:])


def t_srt(t):
    ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def t_ass(t):
    cs = int(round(t * 100)); return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def cue_times(cues):
    out = []
    for i, c in enumerate(cues):
        s = max(c[0]['s'] - 0.05, 0)
        e = c[-1]['e'] + 0.25
        if i + 1 < len(cues):
            e = min(e, cues[i + 1][0]['s'] - 0.02)  # never overlap the next cue
        out.append((s, max(e, s + 0.4)))
    return out


def write_files(words_path, max_chars, nlines):
    words = json.load(open(words_path))
    cues = lines_from_words(words, max_chars * nlines)
    times = cue_times(cues)
    base = os.path.splitext(words_path)[0].replace('.words', '')
    with open(base + '.srt', 'w') as f:
        for i, (c, (s, e)) in enumerate(zip(cues, times), 1):
            f.write(f"{i}\n{t_srt(s)} --> {t_srt(e)}\n{two_line(' '.join(w['w'] for w in c), max_chars)}\n\n")
    with open(base + '.vtt', 'w') as f:
        f.write('WEBVTT\n\n')
        for c, (s, e) in zip(cues, times):
            f.write(f"{t_srt(s).replace(',', '.')} --> {t_srt(e).replace(',', '.')}\n{two_line(' '.join(w['w'] for w in c), max_chars)}\n\n")
    print(f'{len(cues)} captions -> {base}.srt / .vtt')


def ass_color(hexc, alpha=0):
    h = hexc.lstrip('#'); return f'&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}'.upper()


def esc(s):
    return s.replace('\\', '\\\\').replace('{', '(').replace('}', ')')


def build_ass(words, W, H, style, hl, font, size, y):
    vertical = H > W
    base = (H if not vertical else W) / 1080
    fs = int((54 if not vertical else 74) * base * size)
    max_chars = 40 if not vertical else 18
    if style == 'bold-center':
        fs = int(fs * 1.25); max_chars = 24 if not vertical else 14
    cues = lines_from_words(words, max_chars)
    times = cue_times(cues)
    white, black = ass_color('#FFFFFF'), ass_color('#000000')
    hlc = ass_color(hl)
    marginv = int(H * (100 - y) / 100)
    if style == 'boxed':
        st = f'Style: S,{font},{fs},{white},{white},{black},{ass_color("#000000", 0x60)},-1,0,0,0,100,100,0,0,3,{int(fs*0.25)},0,2,40,40,{marginv},1'
    elif style == 'bold-center':
        st = f'Style: S,{font},{fs},{white},{white},{black},{ass_color("#000000", 0x80)},-1,0,0,0,100,100,0,0,1,{max(3, fs // 12)},{max(2, fs // 18)},2,40,40,{marginv},1'
    else:  # clean, karaoke
        st = f'Style: S,{font},{fs},{white},{white},{black},{ass_color("#000000", 0x90)},-1,0,0,0,100,100,0,0,1,{max(2, fs // 16)},{max(1, fs // 30)},2,40,40,{marginv},1'
    out = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', 'WrapStyle: 0', '',
           '[V4+ Styles]',
           'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           st, '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    for c, (s, e) in zip(cues, times):
        if style == 'karaoke':
            # one event per spoken word: the word being said is in the highlight colour
            for j, w in enumerate(c):
                ws = max(w['s'] - 0.04, s) if j else s
                we = c[j + 1]['s'] - 0.04 if j + 1 < len(c) else e
                parts = [(f'{{\\c{hlc}}}' + esc(x['w']) + '{\\c&HFFFFFF&}') if k == j else esc(x['w']) for k, x in enumerate(c)]
                out.append(f'Dialogue: 0,{t_ass(ws)},{t_ass(max(we, ws + 0.05))},S,,0,0,0,,{" ".join(parts)}')
        elif style == 'bold-center':
            txt = ' '.join((f'{{\\c{hlc}}}' + esc(w['w'].upper()) + '{\\c&HFFFFFF&}') if w.get('k') else esc(w['w'].upper()) for w in c)
            out.append(f'Dialogue: 0,{t_ass(s)},{t_ass(e)},S,,0,0,0,,{{\\fad(60,0)\\t(0,90,\\fscx108\\fscy108)\\t(90,160,\\fscx100\\fscy100)}}{txt}')
        else:
            txt = ' '.join((f'{{\\c{hlc}}}' + esc(w['w']) + '{\\c&HFFFFFF&}') if w.get('k') else esc(w['w']) for w in c)
            txt = two_line(txt, max_chars + 20 if style != 'boxed' else 999).replace('\n', '\\N') if len(' '.join(w['w'] for w in c)) > max_chars else txt
            out.append(f'Dialogue: 0,{t_ass(s)},{t_ass(e)},S,,0,0,0,,{{\\fad(80,80)}}{txt}')
    return '\n'.join(out) + '\n'


def dims(video):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                        '-of', 'json', video], check=True, capture_output=True, text=True).stdout
    s = json.loads(o)['streams'][0]
    w, h = s['width'], s['height']
    rot = next((abs(int(d.get('rotation', 0))) for d in s.get('side_data_list', []) or []), 0)
    return (h, w) if rot in (90, 270) else (w, h)


def burn(a, still=None):
    W, H = dims(a.video)
    words = json.load(open(a.words))
    ass = build_ass(words, W, H, a.style, a.hl, a.font, a.size, a.y)
    ass_path = os.path.splitext(a.words)[0].replace('.words', '') + f'.{a.style}.ass'
    open(ass_path, 'w').write(ass)
    filt = "subtitles='" + ass_path.replace('\\', '/').replace(':', '\\:').replace("'", "\\'") + "'"
    if still is not None:
        png = os.path.splitext(a.video)[0] + f'_cap_{a.style}_{still:.1f}.png'
        # -copyts keeps the original timestamps after the fast seek, so the subtitle timing matches
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{still:.3f}', '-copyts', '-i', a.video,
                        '-vf', filt, '-frames:v', '1', png], check=True)
        print(png); return
    out = a.out or os.path.splitext(a.video)[0] + f'_captions.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', a.video, '-vf', filt, '-c:v', 'libx264', '-preset', 'medium',
                    '-crf', str(a.crf), '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', out], check=True)
    print(f'Done: {out}')


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('files'); f.add_argument('words'); f.add_argument('--max-chars', type=int, default=42); f.add_argument('--lines', type=int, default=2)
    for name in ('burn', 'still'):
        b = sub.add_parser(name); b.add_argument('video'); b.add_argument('words')
        b.add_argument('--style', default='clean', choices=['clean', 'boxed', 'karaoke', 'bold-center'])
        b.add_argument('--hl', default='#FFD23F'); b.add_argument('--font', default='Poppins')
        b.add_argument('--size', type=float, default=1.0); b.add_argument('--y', type=float, default=92, help='baseline height, %% from top')
        b.add_argument('--crf', type=int, default=18); b.add_argument('--out')
        if name == 'still':
            b.add_argument('--at', type=float, required=True)
    a = ap.parse_args()
    if a.cmd == 'files':
        write_files(a.words, a.max_chars, a.lines)
    else:
        burn(a, a.at if a.cmd == 'still' else None)


if __name__ == '__main__':
    main()
