"""Synthesized Jingle Bells (public domain, J. L. Pierpont 1857) loop: glockenspiel melody, soft bass, sleigh-bell shaker."""
import numpy as np, wave, sys
SR = 44100; BPM = 118; B = 60 / BPM
N = {'C4':261.63,'D4':293.66,'E4':329.63,'F4':349.23,'G4':392.0,'A4':440.0,'B4':493.88,'C5':523.25,'D5':587.33,'E5':659.25,'F5':698.46,'G5':783.99,'C3':130.81,'F3':174.61,'G3':196.0,'A3':220.0,'G2':98.0,'C2':65.41,'F2':87.31}
m = [('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4),
     ('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('E5',1),('D5',1),('D5',1),('E5',1),('D5',2),('G5',2),
     ('E5',1),('E5',1),('E5',2),('E5',1),('E5',1),('E5',2),('E5',1),('G5',1),('C5',1.5),('D5',.5),('E5',4),
     ('F5',1),('F5',1),('F5',1.5),('F5',.5),('F5',1),('E5',1),('E5',1),('E5',.5),('E5',.5),('G5',1),('G5',1),('F5',1),('D5',1),('C5',4)]
bass = ['C3','C3','C3','C3','F3','C3','G3','G3','C3','C3','C3','C3','F3','C3','G3','C3']  # one per bar
beats = sum(d for _, d in m); T = int(beats * B * SR)
out = np.zeros(T)
def bell(f, dur):
    n = int(min(dur, 1.6) * SR) + int(.9 * SR); t = np.arange(n) / SR
    s = (np.sin(2*np.pi*f*t) + .42*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6) + .2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*11) + .12*np.sin(2*np.pi*f*2*t))
    return s * np.exp(-t*3.2) * np.minimum(1, t*400)
def add(sig, start, g):
    s = int(start * SR); e = min(T, s + len(sig)); out[s:e] += sig[:e - s] * g
    if s + len(sig) > T: out[:s + len(sig) - T] += sig[e - s:] * g   # wrap the tail -> seamless loop
pos = 0
for n, d in m: add(bell(N[n], d * B), pos * B, .32); pos += d
for i, n in enumerate(bass):
    t = np.arange(int(4 * B * SR)) / SR; f = N[n]
    s = (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*2*t)) * np.exp(-t*1.1) * np.minimum(1, t*60)
    add(s, i * 4 * B, .22)
rng = np.random.default_rng(7)
for k in range(int(beats * 2)):   # eighth-note sleigh shaker, accent on beats
    t = np.arange(int(.12 * SR)) / SR
    nz = rng.standard_normal(len(t)); nz = np.diff(np.concatenate([[0], nz]))  # brighter
    jing = sum(np.sin(2*np.pi*f*t + rng.uniform(0, 6)) for f in (5200, 6800, 8300, 9900)) * .25
    s = (nz * .5 + jing) * np.exp(-t * 38)
    add(s, k * B / 2, .05 if k % 2 else .085)
out = np.tanh(out * 1.1); out /= np.max(np.abs(out)) * 1.12
pcm = (np.stack([out, out], 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('seconds', T / SR)
