"""Original dark bass beat (80 BPM, no licence needed).
Usage: make_music.py [out.wav] [seconds]"""
import os, sys, wave
import numpy as np
SR = 48000; BPM = 80; B = 60 / BPM
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "music", "beat-dark.wav")
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 120
N = int(SR * secs); mix = np.zeros(N); rng = np.random.default_rng(11)
def t(s): return np.arange(int(SR * s)) / SR
def add(at, x, g):
    i = int(at * SR); n = min(len(x), N - i)
    if n > 0: mix[i:i + n] += x[:n] * g
def smooth(x, k): return np.convolve(x, np.ones(k) / k, "same")
tt = t(0.45); kick = np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 9)
tt = t(0.25); clap = smooth(rng.standard_normal(len(tt)), 6) * np.exp(-tt * 22); clap -= smooth(clap, 60)
tt = t(0.06); hat = rng.standard_normal(len(tt)) * np.exp(-tt * 110); hat -= smooth(hat, 4)
def sub(f, s):                                   # 808-like bass note with soft attack and tail
    tt = t(s); x = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
    return np.tanh(1.6 * x) * np.minimum(tt / 0.02, 1) * np.exp(-tt * 1.1) * np.minimum((s - tt) / 0.08, 1)
def pad(freqs, s):
    tt = t(s); x = sum(np.sin(2 * np.pi * f * tt) + np.sin(2 * np.pi * f * 1.004 * tt) for f in freqs)
    return x / (2 * len(freqs)) * np.minimum(tt / 0.8, 1) * np.minimum((s - tt) / 0.8, 1)
roots = [55.0, 55.0, 43.65, 49.0]                # A  A  F  G
chords = [[220, 261.6, 329.6], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]
bar = 0
while bar * 4 * B < secs:
    s = bar * 4 * B; r = roots[bar % 4]
    add(s, pad(chords[bar % 4], 4 * B), 0.16)
    add(s, sub(r, 2.4 * B), 0.55); add(s + 2.5 * B, sub(r, 1.4 * B), 0.45)
    for beat in (0, 1.75, 2.5): add(s + beat * B, kick, 0.75)
    for beat in (1, 3): add(s + beat * B, clap, 0.22)
    for e in range(8): add(s + e * B / 2, hat, 0.09 if e % 2 else 0.05)
    bar += 1
mix = mix / np.abs(mix).max() * 0.85
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
print("music written", out)
