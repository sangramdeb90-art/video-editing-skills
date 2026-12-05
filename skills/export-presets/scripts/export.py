#!/usr/bin/env python3
"""Final encode with tested presets.

  python export.py <video> --preset <name> [--sdr] [--out file.mp4]
  python export.py --list

Presets
  youtube-1080   1920x1080 (or 1080x1920 if vertical), source fps, H.264 CRF 18, AAC 320k
  youtube-4k     3840x2160, H.264 CRF 20 (H.265 with --hevc, half the size)
  reel           1080x1920, 60 fps, H.264 ~19 Mbps (30 s reel stays under ~70 MB), AAC 320k
  whatsapp       720p, H.264 ~2.5 Mbps, small enough to send
  archive        same resolution, H.265 CRF 20, AAC 256k (master copy at a third of the size)
  review         540p fast draft for checking the cut on a phone
--sdr tone-maps HDR (iPhone Dolby Vision / HLG) to normal SDR so it doesn't look washed out.
"""
import argparse, json, os, subprocess, sys

PRESETS = {
    'youtube-1080': dict(short=1080, crf=18, preset='slow', ab='320k'),
    'youtube-4k':   dict(short=2160, crf=20, preset='slow', ab='320k'),
    'reel':         dict(short=1080, fps=60, bitrate='19M', preset='slow', ab='320k', vertical=True),
    'whatsapp':     dict(short=720, bitrate='2500k', preset='medium', ab='128k'),
    'archive':      dict(short=None, crf=20, preset='medium', ab='256k', hevc=True),
    'review':       dict(short=540, crf=28, preset='veryfast', ab='96k'),
}


def info(v):
    o = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,color_transfer', '-of', 'json', v],
                                  check=True, capture_output=True, text=True).stdout)['streams'][0]
    return o['width'], o['height'], o.get('color_transfer') in ('smpte2084', 'arib-std-b67')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video', nargs='?'); ap.add_argument('--preset', default='youtube-1080', choices=PRESETS)
    ap.add_argument('--sdr', action='store_true'); ap.add_argument('--hevc', action='store_true')
    ap.add_argument('--out'); ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list or not a.video:
        print(__doc__); return
    p = PRESETS[a.preset]
    W, H, hdr = info(a.video)
    vf = []
    if hdr and a.sdr:
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv')
    elif hdr:
        print('NOTE: source is HDR. Add --sdr unless the user wants an HDR upload.')
    if p.get('vertical') and W > H:
        sys.exit('This preset is for vertical video; make a vertical cut first (shorts-from-long).')
    if p['short']:
        s = p['short']
        vf.append(f"scale='if(gt(iw,ih),-2,{s})':'if(gt(iw,ih),{s},-2)':flags=lanczos")
    if p.get('fps'):
        vf.append(f"fps={p['fps']}")
    vf.append('format=yuv420p')
    hevc = p.get('hevc') or a.hevc
    v = ['-c:v', 'libx265' if hevc else 'libx264', '-preset', p['preset']]
    if hevc:
        v += ['-tag:v', 'hvc1']
    v += ['-b:v', p['bitrate'], '-maxrate', p['bitrate'], '-bufsize', '2M' if 'k' in p['bitrate'] else '38M'] if 'bitrate' in p else ['-crf', str(p['crf'])]
    out = a.out or os.path.splitext(a.video)[0] + f'_{a.preset}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', a.video, '-map', '0:v:0', '-map', '0:a:0?', '-vf', ','.join(vf),
                    *v, '-c:a', 'aac', '-b:a', p['ab'], '-ar', '48000', '-movflags', '+faststart', out], check=True)
    mb = os.path.getsize(out) / 1e6
    print(f'Done: {out} ({mb:.0f} MB)')


if __name__ == '__main__':
    main()
