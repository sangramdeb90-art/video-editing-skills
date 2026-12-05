"""Video/audio I/O: encoding settings, frame readers/writers, the overlay compositor, cut rendering."""
import json, os, subprocess, sys
import numpy as np
from .common import run, probe, SkillError, tmp_path, need, VERBOSE

# Intermediate quality: visually lossless, so chained skills don't degrade the picture.
X264 = ['-c:v', 'libx264', '-preset', os.environ.get('VES_PRESET', 'medium'), '-crf', os.environ.get('VES_CRF', '17'),
        '-pix_fmt', 'yuv420p']
AAC = ['-c:a', 'aac', '-b:a', '320k', '-ar', '48000']


def enc_args(info, audio='copy'):
    a = []
    if info.get('has_audio'):
        a = ['-c:a', 'copy'] if audio == 'copy' else AAC
    return X264 + a + ['-movflags', '+faststart']


def ffmpeg_filter(video, out, vf=None, af=None, extra_in=(), filter_complex=None, maps=None, ss=None, t=None, audio='copy'):
    """One ffmpeg pass with a simple -vf/-af or a filter_complex."""
    need('ffmpeg')
    info = probe(video)
    cmd = ['ffmpeg', '-y']
    if ss is not None:
        cmd += ['-ss', f'{ss:.3f}']
    cmd += ['-i', video]
    if t is not None:
        cmd += ['-t', f'{t:.3f}']
    for e in extra_in:
        cmd += list(e) if isinstance(e, (list, tuple)) else ['-i', e]
    if filter_complex:
        fc_path = tmp_path(video, 'fc.txt')
        open(fc_path, 'w').write(filter_complex)
        cmd += ['-filter_complex_script', fc_path]
        for m in (maps or ['[v]', '0:a?']):
            cmd += ['-map', m]
    else:
        if vf:
            cmd += ['-vf', vf]
        if af:
            cmd += ['-af', af]
    audio_mode = audio if (af is None and not (maps and any(m.startswith('[a') for m in maps))) else 'enc'
    if not info.get('has_audio'):
        audio_mode = 'none'
    cmd += X264 + (['-c:a', 'copy'] if audio_mode == 'copy' else AAC if audio_mode == 'enc' else []) + ['-movflags', '+faststart', out]
    run(cmd)
    return out


def audio_only(video, out, af):
    """Change only the audio (video stream copied: seconds, even for long files)."""
    run(['ffmpeg', '-y', '-i', video, '-map', '0:v?', '-map', '0:a:0', '-c:v', 'copy', '-af', af] + AAC + ['-movflags', '+faststart', out])
    return out


# ---------------------------------------------------------------- frames in / out

def read_frames(video, start=0.0, dur=None, size=None, fps=None, pix='rgb24'):
    """Yield (t, HxWx3 uint8) frames of [start, start+dur] at the video's own rate (or `fps`)."""
    info = probe(video)
    w, h = size or (info['w'], info['h'])
    vf = []
    if size:
        vf.append(f'scale={w}:{h}')
    if fps:
        vf.append(f'fps={fps}')
    rate = fps or info['fps']
    cmd = ['ffmpeg', '-hide_banner', '-nostdin', '-v', 'error', '-ss', f'{start:.3f}', '-i', video]
    if dur is not None:
        cmd += ['-t', f'{dur:.3f}']
    if vf:
        cmd += ['-vf', ','.join(vf)]
    ch = 3 if pix == 'rgb24' else 1 if pix == 'gray' else 4
    cmd += ['-f', 'rawvideo', '-pix_fmt', pix, '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    n, fsz = 0, w * h * ch
    try:
        while True:
            buf = p.stdout.read(fsz)
            if len(buf) < fsz:
                break
            yield start + n / rate, np.frombuffer(buf, np.uint8).reshape(h, w, ch) if ch > 1 else np.frombuffer(buf, np.uint8).reshape(h, w)
            n += 1
    finally:
        p.stdout.close()
        if p.poll() is None:
            p.terminate()  # reader stopped early: not an error
        p.wait(); p.stderr.close()


def frame_at(video, t, size=None):
    for _, f in read_frames(video, max(t, 0), 0.2, size=size):
        return f
    raise SkillError(f'No frame at {t}s')


class FrameWriter:
    """Pipe RGB or RGBA frames into a file. RGBA -> qtrle .mov (keeps alpha), RGB -> high-quality H.264."""

    def __init__(self, path, w, h, fps, alpha=False):
        self.path, self.alpha = path, alpha
        pix = 'rgba' if alpha else 'rgb24'
        codec = ['-c:v', 'qtrle'] if alpha else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p']
        self.p = subprocess.Popen(['ffmpeg', '-hide_banner', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', pix,
                                   '-s', f'{w}x{h}', '-r', f'{fps}', '-i', '-'] + codec + [path], stdin=subprocess.PIPE)
        self.n = 0

    def write(self, img):
        if hasattr(img, 'tobytes') and not isinstance(img, np.ndarray):
            img = np.asarray(img)
        self.p.stdin.write(np.ascontiguousarray(img).tobytes()); self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()
        if self.p.returncode:
            raise SkillError(f'Writing {self.path} failed')
        return self.path


# ---------------------------------------------------------------- compositor

class Layer:
    """An animated RGBA overlay between start and end (seconds on the video timeline).

    draw(t_local, dur) -> PIL RGBA image of the full frame size (or None for an empty frame).
    glass: list of (x, y, w, h, radius) rectangles of the video to blur under the layer (frosted glass), or a
           function t_local -> such a list (re-evaluated per frame; heavier).
    """

    def __init__(self, start, end, draw, glass=None, blur=24, name='layer', opaque=False, region=None, fps=None):
        self.start, self.end, self.draw, self.glass, self.blur, self.name, self.opaque = start, end, draw, glass, blur, name, opaque
        self.region = region  # (x, y, w, h): draw() returns an image of size (w, h) placed at (x, y) -> much faster
        self.fps = fps        # render at a lower rate for slow-changing graphics (bars, bugs, tags)


def render_layer(layer, W, H, fps, path):
    from PIL import Image
    if layer.region:
        W, H = int(layer.region[2]) // 2 * 2, int(layer.region[3]) // 2 * 2
    fps = layer.fps or fps
    dur = max(layer.end - layer.start, 1 / fps)
    n = max(1, int(round(dur * fps)))
    fw = FrameWriter(path, W, H, fps, alpha=not layer.opaque)
    blank = Image.new('RGBA' if not layer.opaque else 'RGB', (W, H), (0, 0, 0, 0) if not layer.opaque else (0, 0, 0))
    for i in range(n):
        img = layer.draw(i / fps, dur)
        if img is None:
            img = blank
        if layer.opaque and img.mode != 'RGB':
            img = img.convert('RGB')
        elif not layer.opaque and img.mode != 'RGBA':
            img = img.convert('RGBA')
        if img.size != (W, H):
            raise SkillError(f'{layer.name}: frame is {img.size}, expected {(W, H)}')
        fw.write(img)
    return fw.close()


def rounded_mask(w, h, r, path):
    from PIL import Image, ImageDraw
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    m.save(path)
    return path


def composite(video, layers, out, pre_vf=None, af=None, out_size=None):
    """Burn layers onto the video in one ffmpeg pass. Each layer is rendered once to a small alpha .mov."""
    info = probe(video)
    W, H, fps = info['w'], info['h'], info['fps']
    if pre_vf and out_size:
        W, H = out_size
    inputs, fc, cur = [], [], '[0:v]'
    if pre_vf:
        fc.append(f'[0:v]{pre_vf}[pre]'); cur = '[pre]'
    for i, L in enumerate(layers):
        mov = tmp_path(video, f'L{i:02d}_{L.name}.mov')
        render_layer(L, W, H, fps, mov)
        ox, oy = (int(L.region[0]), int(L.region[1])) if L.region else (0, 0)
        inputs.append(mov)
        idx = len(inputs)
        glass = L.glass if not callable(L.glass) else None
        for j, (gx, gy, gw, gh, gr) in enumerate(glass or []):
            gx, gy, gw, gh = int(gx), int(gy), int(gw) // 2 * 2, int(gh) // 2 * 2
            mpath = rounded_mask(gw, gh, int(gr), tmp_path(video, f'L{i:02d}_mask{j}.png'))
            inputs.append(('-loop', '1', '-framerate', str(fps), '-t', f"{info['duration'] + 1:.3f}", '-i', mpath)); midx = len(inputs)
            fc.append(f'{cur}split[g{i}_{j}a][g{i}_{j}b]')
            fc.append(f'[g{i}_{j}b]crop={gw}:{gh}:{gx}:{gy},boxblur={max(1, min(int(L.blur), gw // 4 - 1, gh // 4 - 1))}:2,eq=brightness=0.03:saturation=1.15,format=rgba[g{i}_{j}c]')
            fc.append(f'[{midx}:v]format=gray,setpts=PTS-STARTPTS[g{i}_{j}m]')
            fc.append(f'[g{i}_{j}c][g{i}_{j}m]alphamerge[g{i}_{j}d]')
            fc.append(f"[g{i}_{j}a][g{i}_{j}d]overlay={gx}:{gy}:shortest=0:eof_action=repeat:enable='between(t,{L.start:.3f},{L.end:.3f})'[g{i}_{j}o]")
            cur = f'[g{i}_{j}o]'
        fc.append(f'[{idx}:v]setpts=PTS-STARTPTS+{L.start:.4f}/TB[l{i}]')
        fc.append(f"{cur}[l{i}]overlay={ox}:{oy}:eof_action=pass:format=auto:enable='between(t,{L.start:.3f},{L.end:.3f})'[o{i}]")
        cur = f'[o{i}]'
    if not layers and not pre_vf:
        fc.append('[0:v]null[v]')
    else:
        fc.append(f'{cur}format=yuv420p[v]')
    maps = ['[v]']
    if info.get('has_audio'):
        if af:
            fc.append(f'[0:a]{af}[a]'); maps.append('[a]')
        else:
            maps.append('0:a')
    extra = [x if isinstance(x, tuple) else ('-i', x) for x in inputs]
    return ffmpeg_filter(video, out, filter_complex=';\n'.join(fc), extra_in=extra, maps=maps,
                         audio='enc' if af else 'copy')


def process_window(video, start, end, fn, out, name='fx', size=None):
    """Run fn(frame_rgb, t, t_local, dur) -> new RGB frame (numpy or PIL) for every frame in [start, end],
    then lay the result over the original (outside the window the video is untouched)."""
    info = probe(video)
    start, end = max(0.0, start), min(end, info['duration'])
    if end <= start:
        raise SkillError('Empty time window')
    W, H, fps = info['w'], info['h'], info['fps']
    mov = tmp_path(video, f'W_{name}.mp4')
    fw = FrameWriter(mov, W, H, fps, alpha=False)
    dur = end - start
    for t, fr in read_frames(video, start, dur):
        r = fn(fr, t, t - start, dur)
        if not isinstance(r, np.ndarray):
            r = np.asarray(r.convert('RGB'))
        fw.write(r)
    fw.close()
    fc = (f'[1:v]setpts=PTS-STARTPTS+{start:.4f}/TB[w];'
          f"[0:v][w]overlay=0:0:eof_action=pass:enable='between(t,{start:.4f},{end - 0.5 / fps:.4f})',format=yuv420p[v]")
    return ffmpeg_filter(video, out, filter_complex=fc, extra_in=[mov], maps=['[v]', '0:a?'])


# ---------------------------------------------------------------- cutting / joining

def render_keep(video, keep, out, fade=0.008, resume=True):
    """Render only the `keep` segments [[s,e],...] of the video, joined, with tiny audio fades (no clicks).
    Each piece is encoded once; the join is a stream copy. Resumable."""
    info = probe(video)
    pieces = tmp_path(video, 'pieces_' + os.path.basename(out).replace('.', '_'))
    os.makedirs(pieces, exist_ok=True)
    lst = os.path.join(pieces, 'list.txt')
    with open(lst, 'w') as L:
        for i, (s, e) in enumerate(keep):
            p = os.path.abspath(os.path.join(pieces, f'{i:05d}.mp4'))
            L.write(f"file '{p}'\n")
            if resume and os.path.exists(p):
                continue
            d = e - s
            cmd = ['ffmpeg', '-y', '-ss', f'{s:.3f}', '-i', video, '-t', f'{d:.3f}', '-map', '0:v:0']
            if info.get('has_audio'):
                cmd += ['-map', '0:a:0', '-af', f'afade=t=in:d={fade},afade=t=out:st={max(d - fade, 0):.3f}:d={fade},aresample=48000'] + AAC
            cmd += X264 + ['-r', f'{info["fps"]}', '-avoid_negative_ts', 'make_zero', p + '.part.mp4']
            run(cmd)
            os.replace(p + '.part.mp4', p)
            if not VERBOSE:
                print(f'\r  piece {i + 1}/{len(keep)}', end='', file=sys.stderr, flush=True)
    print('', file=sys.stderr)
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out])
    import shutil; shutil.rmtree(pieces, ignore_errors=True)
    return out


def concat_copy(files, out):
    """Join clips that share codec settings (same encoder, size, fps) with a stream copy."""
    lst = out + '.list.txt'
    with open(lst, 'w') as L:
        for f in files:
            L.write(f"file '{os.path.abspath(f)}'\n")
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out])
    os.remove(lst)
    return out


def keep_from_removed(removed, total, min_piece=0.04):
    removed = merge_ranges(removed)
    keep, cur = [], 0.0
    for s, e in removed:
        if s > cur + min_piece:
            keep.append([round(cur, 3), round(s, 3)])
        cur = max(cur, e)
    if total > cur + min_piece:
        keep.append([round(cur, 3), round(total, 3)])
    return keep


def merge_ranges(iv, join=0.05):
    iv = sorted([[float(x[0]), float(x[1])] for x in iv if float(x[1]) - float(x[0]) > 0.01])
    out = []
    for s, e in iv:
        if out and s <= out[-1][1] + join:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def concat_files(files, out, reencode=True):
    """Join clips (different sources) into one, normalising size/fps/audio."""
    info = probe(files[0])
    W, H, fps = info['w'], info['h'], info['fps']
    cmd = ['ffmpeg', '-y']
    for f in files:
        cmd += ['-i', f]
    fc = []
    for i, f in enumerate(files):
        fc.append(f'[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={fps},format=yuv420p[v{i}]')
        if probe(f).get('has_audio'):
            fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]')
        else:
            fc.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{probe(f)["duration"]:.3f}[a{i}]')
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(files))) + f'concat=n={len(files)}:v=1:a=1[v][a]')
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]'] + X264 + AAC + ['-movflags', '+faststart', out]
    run(cmd)
    return out


def subclip(video, s, e, out):
    run(['ffmpeg', '-y', '-ss', f'{s:.3f}', '-i', video, '-t', f'{e - s:.3f}'] + X264 + (AAC if probe(video).get('has_audio') else []) + [out])
    return out


def extract_wav(video, out=None, rate=16000, mono=True):
    out = out or tmp_path(video, f'audio_{rate}.wav')
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(video):
        run(['ffmpeg', '-y', '-i', video, '-vn', '-ac', '1' if mono else '2', '-ar', str(rate), '-c:a', 'pcm_s16le', out])
    return out


def load_audio(path, rate=16000):
    """Mono float32 samples via ffmpeg (any format)."""
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(rate),
                        '-f', 'f32le', '-'], capture_output=True)
    if p.returncode:
        raise SkillError(f'Could not read audio from {path}')
    return np.frombuffer(p.stdout, np.float32)
