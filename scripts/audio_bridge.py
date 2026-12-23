#!/usr/bin/env python3
"""Local preflight, authorized Audio Ear launch check, config template and local PCM evidence.
No API calls, no credential printing, and no host-config mutations. Python 3.11+.
"""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import wave
from array import array

REPO = 'git+https://github.com/VOfficial404/audio-ear-mcp'
KEYS = ('AUDIO_EAR_GEMINI_API_KEY', 'AUDIO_EAR_OPENAI_API_KEY', 'AUDIO_EAR_LOCAL_API_KEY')
PROVIDERS = {
    'gemini': ('AUDIO_EAR_GEMINI_API_KEY', 'AUDIO_EAR_GEMINI_MODEL'),
    'openai_compat': ('AUDIO_EAR_OPENAI_API_KEY', 'AUDIO_EAR_OPENAI_BASE_URL', 'AUDIO_EAR_OPENAI_MODEL'),
    'passthrough': (),
}

def emit(value):
    print(json.dumps(value, indent=2, ensure_ascii=False))

def exe(name):
    path = shutil.which(name)
    if not path:
        raise ValueError(f'{name} not found in PATH')
    return path

def repo(revision):
    if not re.fullmatch('[0-9a-fA-F]{40}', revision):
        raise ValueError('Provide a reviewed full 40-character Git commit SHA; placeholder not accepted.')
    return REPO + '@' + revision.lower()

def check(_):
    emit({'python': sys.version.split()[0], 'executables': {x: shutil.which(x) for x in ('uvx','uv','git','ffmpeg','ffprobe')}, 'credentials_present': {k: bool(os.environ.get(k)) for k in KEYS}, 'semantic_listening': 'not tested', 'network_used': False})

def config(a):
    path = Path(a.media_dir).expanduser().resolve(strict=True)
    if not path.is_dir() or path == Path(path.anchor) or path == Path.home().resolve():
        raise ValueError('Choose a specific authorized media directory, not root or home.')
    args = ['--from', repo(a.revision), 'audio-ear-mcp']
    env = {'AUDIO_EAR_PROVIDER': a.provider, 'AUDIO_EAR_ALLOWED_MEDIA_DIRS': str(path), 'AUDIO_EAR_BLOCK_PRIVATE_URLS': 'true'}
    if a.provider == 'passthrough' and not a.native_audio_confirmed:
        raise ValueError('Passthrough requires verified host native audio and MCP AudioContent support.')
    names = PROVIDERS[a.provider]
    if a.host == 'codex':
        print('[mcp_servers.audio-ear]')
        print('command = "uvx"')
        print('args = ' + json.dumps(args))
        if names:
            print('env_vars = ' + json.dumps(names))
        print('startup_timeout_sec = 120')
        print('[mcp_servers.audio-ear.env]')
        for k,v in env.items():
            print(f'{k} = {json.dumps(v, ensure_ascii=False)}')
    else:
        env.update({k: '${'+k+'}' for k in names})
        emit({'mcpServers': {'audio-ear': {'command':'uvx','args':args,'env':env}}})

def install_check(a):
    if not a.approved:
        raise ValueError('Third-party code execution requires explicit user approval.')
    # Launch check is separate from MCP registration and actual model listening.
    cmd = [exe('uvx'),'--from',repo(a.revision),'audio-ear-mcp','--help']
    # Avoid exposing provider credentials to a dependency smoke test.
    env = {k:v for k,v in os.environ.items() if not k.startswith('AUDIO_EAR_') and not any(t in k.upper() for t in ('KEY','TOKEN','SECRET','PASSWORD','COOKIE'))}
    result = subprocess.run(cmd, env=env, timeout=180, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    emit({'cli_exit_code': result.returncode,'registered': False,'semantic_listening': 'not tested'})
    if result.returncode: raise SystemExit(result.returncode)

def probe(path):
    proc = subprocess.run([exe('ffprobe'),'-v','error','-show_streams','-show_format','-of','json',str(path)],capture_output=True,text=True,check=True,timeout=60)
    return json.loads(proc.stdout)

def extract(a):
    source = Path(a.source).expanduser().resolve(strict=True)
    if not source.is_file(): raise ValueError('Source must be an existing local file.')
    if a.start is not None and (not math.isfinite(a.start) or a.start < 0): raise ValueError('Invalid start.')
    start = a.start or 0.0
    if a.end is not None and (not math.isfinite(a.end) or a.end <= start): raise ValueError('End must be greater than start.')
    meta = probe(source)
    audio = [s for s in meta['streams'] if s.get('codec_type')=='audio']
    if not audio: raise ValueError('No audio stream detected; semantic listening unavailable.')
    if a.stream < 0 or a.stream >= len(audio): raise ValueError('Audio stream ordinal out of range.')
    stream = audio[a.stream]
    out = Path(a.output).expanduser().resolve(); out.mkdir(parents=True,exist_ok=False)
    target = out/'audio.wav'
    cmd=[exe('ffmpeg'),'-nostdin','-v','error','-n','-i',str(source)]
    if start: cmd += ['-ss',str(start)]
    if a.end is not None: cmd += ['-t',str(a.end-start)]
    # Preserve rate, channel layout and unnormalized amplitude. Standard 16-bit PCM is widely supported.
    cmd += ['-map',f'0:{stream["index"]}','-vn','-sn','-dn','-c:a','pcm_s16le',str(target)]
    subprocess.run(cmd,check=True,timeout=300)
    decoded = probe(target)
    duration=float(decoded.get('format',{}).get('duration',0))
    if not duration>0: raise ValueError('Extracted audio is empty.')
    manifest={'source':str(source),'audio_path':str(target),'source_audio_stream':{k:stream.get(k) for k in ('index','codec_name','sample_rate','channels','channel_layout','start_time','duration')},'source_video_streams':[{'index':v.get('index'),'start_time':v.get('start_time')} for v in meta['streams'] if v.get('codec_type')=='video'],'source_format_start_time':meta.get('format',{}).get('start_time'),'requested_start_sec':start,'requested_end_sec':a.end,'extracted_duration_sec':duration,'timeline_note':'WAV time is relative to extracted audio; verify original stream offsets and trim alignment before matching video frames.','processing':'FFmpeg PCM s16le; no forced resampling, mixing or normalization; quantization to 16-bit PCM.','semantic_listening':'not performed'}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');emit(manifest)

def measure(a):
    p=Path(a.source).expanduser().resolve(strict=True)
    n=ss=peak=clipped=0
    with wave.open(str(p),'rb') as w:
        if w.getsampwidth()!=2: raise ValueError('Expected extracted 16-bit PCM WAV.')
        rate,channels,frames=w.getframerate(),w.getnchannels(),w.getnframes()
        while True:
            raw=w.readframes(65536)
            if not raw: break
            samples=array('h');samples.frombytes(raw)
            if sys.byteorder!='little': samples.byteswap()
            for x in samples:
                peak=max(peak,abs(x));ss+=x*x;n+=1;clipped+=int(x in (-32768,32767))
    if not n: raise ValueError('No samples.')
    def db(v):return round(20*math.log10(v/32768),3) if v else None
    emit({'duration_sec':frames/rate,'channels':channels,'sample_rate_hz':rate,'sample_peak_dbfs':db(peak),'sample_rms_dbfs':db(math.sqrt(ss/n)),'full_scale_sample_count':clipped,'sample_count':n,'note':'Null dBFS means zero amplitude. Full-scale samples are not proof of clipping. Not LUFS, true peak, perceptual quality, or semantic listening.'})

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='task',required=True)
    c=sub.add_parser('check');c.set_defaults(fn=check)
    c=sub.add_parser('config');c.add_argument('--host',choices=['codex','json'],required=True);c.add_argument('--provider',choices=PROVIDERS,required=True);c.add_argument('--media-dir',required=True);c.add_argument('--revision',required=True);c.add_argument('--native-audio-confirmed',action='store_true');c.set_defaults(fn=config)
    c=sub.add_parser('install-check');c.add_argument('--revision',required=True);c.add_argument('--approved',action='store_true');c.set_defaults(fn=install_check)
    c=sub.add_parser('extract');c.add_argument('source');c.add_argument('--output',required=True);c.add_argument('--stream',type=int,default=0);c.add_argument('--start',type=float);c.add_argument('--end',type=float);c.set_defaults(fn=extract)
    c=sub.add_parser('measure');c.add_argument('source');c.set_defaults(fn=measure)
    a=p.parse_args()
    try:a.fn(a)
    except (ValueError,OSError,subprocess.SubprocessError) as e:
        print(f'Audio bridge failed: {type(e).__name__}: {e}',file=sys.stderr);raise SystemExit(1)
if __name__=='__main__':main()
