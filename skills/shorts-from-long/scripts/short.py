#!/usr/bin/env python3
"""Cut a vertical 9:16 short out of a long horizontal video, keeping the speaker's face in frame.

  python short.py <video> --start 312.4 --end 361.0 [--name rows-mistake] [--track auto|static|center|off]
                  [--x 0.5] [--words <work>/words.json] [--crf 18] [--no-crop]
  python short.py <video> --highlights <work>/highlights.json      (every highlight in the file)

--track auto    follow the face if it moves, otherwise a fixed crop on the face (default)
--track static  fixed crop centred on the average face position
--track center  fixed centre crop, no face detection
--x 0.3         fixed crop at this horizontal position (0 = left edge, 1 = right edge)
--no-crop       keep the original framing (just cut the clip, frame-exact)
Face detection uses OpenCV (installed into a .venv next to this script on first use).
Writes <video-name>_shorts/<name>.mp4 (1080x1920) and <name>.words.json (times start at 0) if --words given.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, '..', '.venv')


def need_cv2():
    try:
        import cv2  # noqa
        return
    except ImportError:
        pass
    py = os.path.join(VENV, 'Scripts' if os.name == 'nt' else 'bin', 'python.exe' if os.name == 'nt' else 'python')
    if os.path.abspath(sys.executable) == os.path.abspath(py):
        sys.exit('OpenCV failed to install; use --track center or --x')
    if not os.path.exists(py):
        print('Installing face detection (one time)...', flush=True)
        subprocess.run([sys.executable, '-m', 'venv', VENV], check=True)
        subprocess.run([py, '-m', 'pip', 'install', '-q', 'opencv-python-headless', 'numpy'], check=True)
    os.execv(py, [py] + sys.argv)


def probe(v):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,avg_frame_rate', '-of', 'json', v],
                                  check=True, capture_output=True, text=True).stdout)['streams'][0]
    n, d = o['avg_frame_rate'].split('/')
    return o['width'], o['height'], float(n) / float(d or 1)


def face_track(video, s, e, W, H, step=0.2):
    """Face centre x (0..1) every `step` s, using OpenCV's bundled Haar cascade on a small frame."""
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    sw = 480; sh = int(H * sw / W) // 2 * 2
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s), '-i', video, '-t', str(e - s), '-vf',
                          f'fps={1 / step},scale={sw}:{sh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    import numpy as np
    xs = []
    while True:
        buf = p.stdout.read(sw * sh)
        if len(buf) < sw * sh:
            break
        img = np.frombuffer(buf, np.uint8).reshape(sh, sw)
        f = det.detectMultiScale(img, 1.15, 5, minSize=(sh // 10, sh // 10))
        if len(f):
            x, y, w, h = max(f, key=lambda r: r[2] * r[3])
            xs.append((x + w / 2) / sw)
        else:
            xs.append(None)
    p.wait()
    return xs


def smooth(xs, fallback=0.5, win=7):
    vals = [x for x in xs if x is not None]
    if not vals:
        return [fallback] * len(xs)
    last, filled = vals[0], []
    for x in xs:
        last = x if x is not None else last
        filled.append(last)
    out = []
    for i in range(len(filled)):  # moving median, then ease towards it (camera-operator feel)
        w = sorted(filled[max(0, i - win // 2): i + win // 2 + 1]); out.append(w[len(w) // 2])
    eased, cur = [], out[0]
    for x in out:
        cur += (x - cur) * 0.25; eased.append(cur)
    return eased


def make(a, s, e, name):
    W, H, fps = probe(a.video)
    folder = os.path.splitext(a.video)[0] + '_shorts'
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(folder, name + '.mp4')
    cw = int(H * 9 / 16) // 2 * 2
    vf, cmdfile = None, None
    if a.no_crop:
        vf = 'null'
    elif cw >= W:
        vf = 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2'
    else:
        if a.x is not None:
            xs = [a.x]
        elif a.track == 'center':
            xs = [0.5]
        else:
            need_cv2()
            raw = face_track(a.video, s, e, W, H)
            xs = smooth(raw)
            found = sum(x is not None for x in raw)
            print(f'  face found in {found}/{len(raw)} samples')
            spread = (max(xs) - min(xs)) if xs else 0
            if a.track == 'static' or spread < 0.06 or not found:
                xs = [sorted(xs)[len(xs) // 2] if xs else 0.5]
        clamp = lambda x: int(min(max(x * W - cw / 2, 0), W - cw))
        if len(xs) == 1:
            vf = f'crop={cw}:{H}:{clamp(xs[0])}:0'
        else:  # moving crop driven by sendcmd, one update per sample
            cmdfile = os.path.join(folder, name + '.crop.cmd')
            with open(cmdfile, 'w') as f:
                for i, x in enumerate(xs):
                    f.write(f'{i * 0.2:.2f} crop x {clamp(x)};\n')
            vf = f"sendcmd=f='{cmdfile}',crop={cw}:{H}:{clamp(xs[0])}:0"
        vf += ',scale=1080:1920:flags=lanczos'
    subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-ss', f'{s:.3f}', '-i', a.video, '-t', f'{e - s:.3f}',
                    '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
    if cmdfile:
        os.remove(cmdfile)
    if a.words:
        ws = [dict(w, s=round(w['s'] - s, 3), e=round(w['e'] - s, 3)) for w in json.load(open(a.words)) if s - 0.05 <= w['s'] < e]
        json.dump(ws, open(os.path.join(folder, name + '.words.json'), 'w'), ensure_ascii=False, indent=0)
    print('Done:', out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--start', type=float); ap.add_argument('--end', type=float); ap.add_argument('--name')
    ap.add_argument('--highlights')
    ap.add_argument('--track', default='auto', choices=['auto', 'static', 'center'])
    ap.add_argument('--x', type=float); ap.add_argument('--words'); ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--no-crop', action='store_true')
    a = ap.parse_args()
    if a.highlights:
        for i, h in enumerate(json.load(open(a.highlights)), 1):
            make(a, h['s'], h['e'], h.get('name') or f'short{i:02d}')
    else:
        make(a, a.start, a.end, a.name or f'short_{int(a.start)}')


if __name__ == '__main__':
    main()
