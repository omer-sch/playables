"""Bar-aligned seamless loop from a generated music track.
The file starts on a clean downbeat (no crossfade at the start), ends exactly N bars later on a
downbeat whose next bar sounds like the first bar, and the wrap only gets a 12 ms click guard.
usage: python3 loopcut.py src.mp3 out.mp3 [--max 34] [--lufs -14]
"""
import os, sys, subprocess, json, numpy as np, librosa, argparse
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--max', type=float, default=34); ap.add_argument('--min', type=float, default=18)
ap.add_argument('--lufs', type=float, default=-14); ap.add_argument('--tail', type=float, default=3.5); ap.add_argument('--shift', type=float, default=0.0)
a = ap.parse_args()
SR = 44100
y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.src, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, np.float32).copy()
dur = len(y) / SR
tempo, beats = librosa.beat.beat_track(y=y, sr=SR, units='samples', tightness=200)
tempo = float(np.atleast_1d(tempo)[0])
beat = np.median(np.diff(beats)); bar = 4 * beat
# downbeat phase: the beat (mod 4) with the strongest low-frequency onset
oenv = librosa.onset.onset_strength(y=y, sr=SR, fmax=300)
ot = librosa.frames_to_samples(np.arange(len(oenv)))
def strength(b): return oenv[min(len(oenv) - 1, np.searchsorted(ot, b))]
phase = max(range(4), key=lambda p: np.mean([strength(b) for b in beats[p::4]]))
downs = beats[phase::4]
# first downbeat after the intro settles (>= 0.3 s in, real energy)
rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; full = np.percentile(rms, 70)
def loud(s): return rms[min(len(rms) - 1, s // 512)]
starts = [d for d in downs if d > 0.3 * SR and loud(int(d)) > 0.5 * full][:int(os.environ.get("NSTART","3"))]
chroma = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=512); mf = librosa.feature.mfcc(y=y, sr=SR, n_mfcc=13, hop_length=512)
def feat(s, n):
    i, j = int(s // 512), int((s + n) // 512)
    return np.concatenate([chroma[:, i:j].mean(1), mf[:, i:j].mean(1) / 50])
best = None
for s0 in starts:
    f0 = feat(s0, bar)
    for d in downs:
        L = (d - s0) / SR
        if L < a.min or L > a.max or d / SR > dur - a.tail: continue
        sim = -np.linalg.norm(feat(d, bar) - f0) - 0.02 * abs(loud(int(d)) - loud(int(s0))) / (full + 1e-9)
        # bias toward whole multiples of 4 bars (phrases)
        nb = round((d - s0) / bar); sim += 0.15 if nb % 4 == 0 else 0
        if best is None or sim > best[0]: best = (sim, int(s0), int(d), nb)
sim, s0, e0, nb = best
sh = int(a.shift * SR); s0 += sh; e0 += sh  # cut just before the downbeat attack, not 10-15 ms into it
out = y[s0:e0].copy()
g = int(0.012 * SR); ramp = np.linspace(0, 1, g)
out[:g] *= ramp; out[-g:] *= ramp[::-1]
# loudness: integrated LUFS via ffmpeg ebur128 measure, gain to target, true-peak guard
tmp = a.out + '.wav'
import soundfile as sf
sf.write(tmp, out, SR)
m = subprocess.run(['ffmpeg', '-v', 'info', '-i', tmp, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float([l for l in m.splitlines() if l.strip().startswith('I:')][-1].split()[1])
gain = a.lufs - I
pk = 20 * np.log10(np.abs(out).max() + 1e-9)
gain = min(gain, -1.5 - pk)
tmp2 = tmp + '.n.wav'
# 3x the loop so the limiter/loudnorm has context across the wrap, then take the middle copy
sf.write(tmp2, np.concatenate([out, out, out]), SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp2, '-af', f'volume={a.lufs - I:.2f}dB,alimiter=limit=0.82:attack=5:release=80:level=false', '-ar', str(SR), tmp2 + '.l.wav'], check=True)
z, _ = sf.read(tmp2 + '.l.wav', dtype='float32'); n = len(out); mid = z[n:2*n]
sf.write(tmp, mid, SR); os.remove(tmp2); os.remove(tmp2 + '.l.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '44100', '-b:a', '64k', a.out], check=True)
os.remove(tmp)
print(json.dumps({k:(float(v) if isinstance(v,(np.floating,np.integer)) else v) for k,v in {'src': a.src, 'tempo': round(tempo, 1), 'bar_s': round(bar / SR, 3), 'start_s': round(s0 / SR, 3), 'end_s': round(e0 / SR, 3), 'bars': nb, 'len_s': round((e0 - s0) / SR, 2), 'sim': round(float(sim), 3), 'lufs_in': I, 'gain_db': round(gain, 2)}.items()}))
