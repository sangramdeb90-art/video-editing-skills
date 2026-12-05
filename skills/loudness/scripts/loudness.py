#!/usr/bin/env python3
"""Measure and fix the voice level of a video without squashing it.

  python loudness.py measure <video>
  python loudness.py fix <video> [--target -14] [--mode natural|even] [--rumble] [--out file.mp4]

natural (default): one fixed gain to reach the target + a gentle peak limiter. Keeps the speaker's own
                   dynamics (no compressor, no denoise). Best for talking videos.
even:              two-pass ffmpeg loudnorm. Evens out loud and quiet parts (use when the speaker moves
                   away from the mic, or for multi-speaker podcasts).
--rumble           adds an 70 Hz high-pass to remove AC/traffic/handling rumble.
The video stream is copied, so this takes seconds even for a 20-minute file.
"""
import argparse, json, os, re, subprocess


def measure(src, af_pre=''):
    af = (af_pre + ',' if af_pre else '') + 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json'
    p = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', src, '-vn', '-af', af, '-f', 'null', '-'],
                       capture_output=True, text=True)
    j = json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr, re.S).group(0))
    return {k: float(v) for k, v in j.items() if k.startswith('input_') or k == 'target_offset'}


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    m = sub.add_parser('measure'); m.add_argument('video')
    f = sub.add_parser('fix'); f.add_argument('video')
    f.add_argument('--target', type=float, default=-14, help='LUFS: -14 YouTube/Instagram, -16 podcasts')
    f.add_argument('--mode', default='natural', choices=['natural', 'even'])
    f.add_argument('--rumble', action='store_true'); f.add_argument('--out')
    a = ap.parse_args()

    if a.cmd == 'measure':
        r = measure(a.video)
        print(f"Loudness {r['input_i']:.1f} LUFS, peak {r['input_tp']:.1f} dBTP, range {r['input_lra']:.1f} LU")
        print('Targets: YouTube/Instagram about -14 LUFS, podcast -16. Peaks should stay under -1 dBTP.')
        return

    pre = 'highpass=f=70' if a.rumble else ''
    r = measure(a.video, pre)
    if a.mode == 'natural':
        gain = a.target - r['input_i']
        chain = [pre] if pre else []
        chain += [f'volume={gain:.2f}dB', 'alimiter=limit=0.89:attack=5:release=50:level=disabled']
        desc = f'gain {gain:+.1f} dB + peak limiter'
    else:
        chain = [pre] if pre else []
        chain.append(f"loudnorm=I={a.target}:TP=-1:LRA=11:measured_I={r['input_i']}:measured_TP={r['input_tp']}:"
                     f"measured_LRA={r['input_lra']}:measured_thresh={r['input_thresh']}:offset={r['target_offset']}:linear=true")
        desc = 'two-pass loudnorm'
    out = a.out or os.path.splitext(a.video)[0] + '_level.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-stats', '-y', '-i', a.video, '-map', '0:v?', '-map', '0:a:0',
                    '-c:v', 'copy', '-af', ','.join(chain) + ',aresample=48000', '-c:a', 'aac', '-b:a', '320k',
                    '-movflags', '+faststart', out], check=True)
    after = measure(out)
    print(f"{r['input_i']:.1f} -> {after['input_i']:.1f} LUFS ({desc}), peak {after['input_tp']:.1f} dBTP\nDone: {out}")


if __name__ == '__main__':
    main()
