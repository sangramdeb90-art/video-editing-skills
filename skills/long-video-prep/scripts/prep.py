#!/usr/bin/env python3
"""Get a long local video ready for editing without touching the original.

usage:
  python prep.py <video>                 probe + proxy + audio (all three)
  python prep.py <video> --probe         only print the facts about the file
  python prep.py <video> --no-proxy      skip the proxy (audio + probe only)
  python prep.py <video> --proxy-height 540

Writes next to the video, in <name>_work/:
  probe.json   duration, resolution, fps, codecs, HDR flag, rotation
  proxy.mp4    small, fast-seeking H.264 copy (same timeline as the original)
  audio.wav    16 kHz mono WAV for transcription / silence detection
Needs only ffmpeg + ffprobe. Safe to run again: finished files are skipped.
"""
import argparse, json, os, subprocess, sys


def run(cmd):
    print('  $ ' + ' '.join(cmd[:6]) + (' ...' if len(cmd) > 6 else ''), flush=True)
    subprocess.run(cmd, check=True)


def probe(src):
    out = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', src],
                         check=True, capture_output=True, text=True).stdout
    d = json.loads(out)
    v = next((s for s in d['streams'] if s['codec_type'] == 'video'), {})
    a = next((s for s in d['streams'] if s['codec_type'] == 'audio'), {})
    num, den = (v.get('avg_frame_rate') or '0/1').split('/')
    fps = round(float(num) / float(den), 3) if float(den) else 0
    rot = 0
    for sd in v.get('side_data_list', []) or []:
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    rot = rot or int((v.get('tags') or {}).get('rotate', 0))
    w, h = v.get('width', 0), v.get('height', 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    hdr = v.get('color_transfer') in ('smpte2084', 'arib-std-b67')
    return {
        'file': os.path.abspath(src),
        'duration': round(float(d['format'].get('duration', 0)), 3),
        'size_mb': round(int(d['format'].get('size', 0)) / 1e6, 1),
        'width': w, 'height': h, 'fps': fps, 'rotation': rot,
        'orientation': 'vertical' if h > w else 'horizontal',
        'video_codec': v.get('codec_name'), 'pix_fmt': v.get('pix_fmt'),
        'hdr': hdr, 'color_transfer': v.get('color_transfer'),
        'audio_codec': a.get('codec_name'), 'audio_rate': int(a.get('sample_rate', 0) or 0),
        'audio_channels': a.get('channels', 0),
        'bitrate_mbps': round(int(d['format'].get('bit_rate', 0) or 0) / 1e6, 1),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--probe', action='store_true')
    ap.add_argument('--no-proxy', action='store_true')
    ap.add_argument('--proxy-height', type=int, default=720)
    a = ap.parse_args()

    info = probe(a.video)
    work = os.path.splitext(a.video)[0] + '_work'
    os.makedirs(work, exist_ok=True)
    json.dump(info, open(os.path.join(work, 'probe.json'), 'w'), indent=2)
    for k, v in info.items():
        print(f'{k:>15}: {v}')
    if info['hdr']:
        print('\nNOTE: HDR footage. Proxies are tone-mapped to SDR; tell the user final renders need --sdr in export.py.')
    if a.probe:
        return

    wav = os.path.join(work, 'audio.wav')
    if not os.path.exists(wav):
        print('\nExtracting audio...')
        run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vn', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', wav])

    proxy = os.path.join(work, 'proxy.mp4')
    if not a.no_proxy and not os.path.exists(proxy):
        print('\nMaking proxy (keeps the same timeline, so times match the original)...')
        short = a.proxy_height
        # scale the short side to proxy-height, keep aspect, even dims
        vf = (f"scale='if(gt(iw,ih),-2,{short})':'if(gt(iw,ih),{short},-2)'")
        if info['hdr']:
            vf = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,' + vf
        tmp = proxy + '.part.mp4'
        run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', a.video, '-vf', vf, '-c:v', 'libx264', '-preset', 'veryfast',
             '-crf', '26', '-g', '30', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', tmp])
        os.replace(tmp, proxy)
    print(f'\nREADY  work folder: {work}')


if __name__ == '__main__':
    try:
        main()
    except FileNotFoundError:
        sys.exit('NEED_FFMPEG: install ffmpeg (Mac: brew install ffmpeg, Windows: winget install ffmpeg)')
