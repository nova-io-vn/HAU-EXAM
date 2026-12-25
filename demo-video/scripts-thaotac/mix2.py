# Build the narrated hands-on video: speed up stretches without narration, then mix voice clips.
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
K = float(os.environ.get('SPEEDUP', '1.7'))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'demo2-vo.mp4')
os.chdir(HERE)
lines = open('frames2.ffconcat', encoding='utf8').read().split('\n')
frames = []; t = 0.0
for i, l in enumerate(lines):
    if l.startswith('file') and i + 1 < len(lines) and lines[i + 1].startswith('duration'):
        d = float(lines[i + 1].split()[1]); frames.append([l.split("'")[1], t, d]); t += d
last_file = frames[-1][0]
dur = json.load(open('vo2/durations.json', encoding='utf8'))
marks = json.load(open('vo2/marks.json', encoding='utf8'))
wins = sorted((m['at'] - 0.2, m['at'] + dur[m['key']] + 0.35) for m in marks)

def f(x):
    """New-timeline position of original time x (speed 1 inside narration, K elsewhere)."""
    acc, cur = 0.0, 0.0
    for a, b in wins:
        a = max(a, cur)
        if x <= a: return acc + (x - cur) / K
        acc += (a - cur) / K; cur = a
        if x <= b: return acc + (x - cur)
        acc += b - cur; cur = b
    return acc + (x - cur) / K

out = ['ffconcat version 1.0']
for file, t0, d in frames:
    nd = max(0.001, f(t0 + d) - f(t0))
    out += [f"file '{file}'", f'duration {nd:.4f}']
out.append(f"file '{last_file}'")
open('frames2-fast.ffconcat', 'w', encoding='utf8').write('\n'.join(out))
total = f(t)
print('original %.1fs -> %.1fs' % (t, total))

inputs = ['-f', 'concat', '-safe', '0', '-i', 'frames2-fast.ffconcat']
filt = []
for k, m in enumerate(marks):
    inputs += ['-i', f"vo2/{m['key']}.mp3"]
    ms = int(round(f(m['at']) * 1000))
    filt.append(f'[{k + 1}:a]adelay={ms}|{ms}[a{k}]')
filt.append(''.join(f'[a{k}]' for k in range(len(marks))) + f'amix=inputs={len(marks)}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad[aout]')
filt.append('[0:v]fps=30,scale=1920:1080:flags=lanczos,format=yuv420p[vout]')
open('vo2/filter.txt', 'w', encoding='utf8').write(';\n'.join(filt))
cmd = ['ffmpeg', '-y', *inputs, '-filter_complex_script', 'vo2/filter.txt', '-map', '[vout]', '-map', '[aout]',
       '-t', f'{total + 1.0:.2f}', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# overlap check
spans = sorted((f(m['at']), f(m['at']) + dur[m['key']], m['key']) for m in marks)
bad = [(a[2], b[2]) for a, b in zip(spans, spans[1:]) if b[0] < a[1] - 0.05]
print('overlaps:', bad); print('wrote', OUT)
