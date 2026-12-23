#!/usr/bin/env python3
"""Local visual evidence helper. No audio extraction, uploads, or automatic downloads."""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(args, timeout=180):
    return subprocess.run(args, capture_output=True, text=True, errors='replace', timeout=timeout, check=True)


def require(name):
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f'{name} not on PATH; install via an approved host/package manager and retry.')
    return path


def check():
    return {'python': sys.executable, 'ffmpeg': shutil.which('ffmpeg'),
            'ffprobe': shutil.which('ffprobe'), 'claude': shutil.which('claude'),
            'codex': shutil.which('codex'), 'audio_analysis': 'disabled',
            'vision_model_access': 'must be verified by the agent reading extracted images'}


def install(host, approved):
    if not approved:
        raise RuntimeError('Installation requires explicit user authorization; re-run with --approved only after authorization.')
    cli = require(host)
    commands = [[cli, 'plugin', 'marketplace', 'add', 'bradautomates/claude-video'],
                [cli, 'plugin', 'install' if host == 'claude' else 'add', 'watch@claude-video']]
    # Inspect existing installation first in the agent. Use only one installation route.
    # Do not retry with broader permissions or modify unrelated settings.
    for command in commands:
        print('Executing:', ' '.join(command), flush=True)
        subprocess.run(command, check=True, timeout=180)
    print('Installer exited successfully. Verify Watch is loaded and working in a new session if required.')


def extract(args):
    src = Path(args.video).expanduser().resolve(strict=True)
    if not src.is_file():
        raise ValueError('A local regular video file is required.')
    ffmpeg, ffprobe = require('ffmpeg'), require('ffprobe')
    meta = json.loads(run([ffprobe, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(src)]).stdout)
    stream = next((s for s in meta.get('streams', []) if s.get('codec_type') == 'video' and not s.get('disposition', {}).get('attached_pic')), None)
    if stream is None:
        raise ValueError('No playable video stream found.')
    duration = float(stream.get('duration') or meta['format']['duration'])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError('Could not establish a finite video duration.')
    start, end = args.start, min(args.end if args.end is not None else duration, duration)
    if not (0 <= start < end) or not all(map(math.isfinite, [start, end, args.interval])) or args.interval <= 0:
        raise ValueError('Require finite 0 <= start < end and interval > 0.')
    if not 2 <= args.max_frames <= 200 or not 128 <= args.width <= 1920:
        raise ValueError('Use 2–200 frames and width 128–1920.')
    # Uniform scan, capped by increasing spacing. Focused scans are separate invocations.
    interval = max(args.interval, (end-start) / (args.max_frames-1))
    out = Path(args.output).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=False)  # never overwrite prior evidence
    # FFmpeg normalizes input timestamps unless copyts is requested. showinfo records selected decoded frame PTS.
    vf = (f"select='gte(t,{start:.9f})*lt(t,{end:.9f})*"
          f"(isnan(prev_selected_t)+gte(t-prev_selected_t,{interval:.9f}))',"
          f"scale='min({args.width},iw)':-2,showinfo")
    cmd = [ffmpeg, '-hide_banner', '-nostdin', '-loglevel', 'info', '-i', str(src),
           '-map', f"0:{stream['index']}", '-an', '-sn', '-dn', '-vf', vf,
           '-vsync', 'vfr', '-frames:v', str(args.max_frames), '-q:v', '2', str(out/'frame_%04d.jpg')]
    p = run(cmd, timeout=600)
    times = [float(t) for t in re.findall(r'\bn:\s*\d+\s+pts:\s*-?\d+\s+pts_time:\s*(-?[\d.eE+\-]+)', p.stderr)]
    frames = sorted(out.glob('frame_*.jpg'))
    if not frames or len(times) != len(frames):
        raise RuntimeError(f'Extraction evidence incomplete: {len(frames)} images, {len(times)} timestamps. Do not infer timestamps from filenames.')
    manifest = {'source': str(src), 'duration_s': duration, 'width': stream.get('width'), 'height': stream.get('height'),
                'average_frame_rate': stream.get('avg_frame_rate'), 'requested_range_s': [start,end],
                'requested_interval_s': args.interval, 'effective_min_spacing_s': interval,
                'timestamp_basis': 'FFmpeg decoded frame pts_time in normalized input timeline; check unusual stream offsets against source playback',
                'method': 'uniform sampled decoded frames; not exhaustive playback', 'audio_analysis': 'disabled',
                'frames': [{'file': f.name, 'timestamp_s': t} for f,t in zip(frames,times)]}
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'manifest': str(out/'manifest.json'), 'frames': len(frames), 'first_s': times[0], 'last_s': times[-1], 'audio_analysis':'disabled'}, indent=2))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    sub.add_parser('check')
    i = sub.add_parser('install-watch', help='authorized native CLI installation; check existing Watch first')
    i.add_argument('--host', choices=['claude','codex'], required=True)
    i.add_argument('--approved', action='store_true')
    e = sub.add_parser('extract')
    e.add_argument('video'); e.add_argument('--output', required=True)
    e.add_argument('--start', type=float, default=0); e.add_argument('--end', type=float)
    e.add_argument('--interval', type=float, default=0.5); e.add_argument('--max-frames',type=int,default=120)
    e.add_argument('--width', type=int, default=960)
    a = p.parse_args()
    try:
        if a.command == 'check': print(json.dumps(check(), indent=2))
        elif a.command == 'install-watch': install(a.host, a.approved)
        else: extract(a)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, KeyError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr); sys.exit(1)

if __name__ == '__main__': main()
