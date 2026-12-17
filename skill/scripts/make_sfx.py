"""Synthesise the small, clean sound-effect set (no licences, identical on every laptop). Usage: make_sfx.py [outdir]
Sounds: whoosh, tick, pop, riser, hit, shutter (camera click for text that flashes in), key (typing tick)."""
import os, sys, wave
import numpy as np
SR = 48000
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sfx", "synth")
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(7)
def t(sec): return np.arange(int(SR * sec)) / SR
def lp(x, fc):                      # one-pole low-pass
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
def sweep_noise(sec, f0, f1, q=0.9):
    """band-limited noise whose centre frequency glides f0 -> f1 (state-variable filter)"""
    n = rng.standard_normal(int(SR * sec)); f = np.geomspace(f0, f1, len(n)); low = band = 0.0; y = np.zeros_like(n)
    for i in range(len(n)):
        g = 2 * np.sin(np.pi * f[i] / SR); low += g * band; high = n[i] - low - q * band; band += g * high; y[i] = band
    return y / (np.abs(y).max() + 1e-9)
def save(name, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak
    st = np.stack([x, np.roll(x, 40)], 1)                      # tiny Haas offset for width
    with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())

# whoosh: 0.32 s, band-pass sweep 350 -> 3800 Hz, swell then fade, peak at ~60 %
tt = t(0.32); env = np.sin(np.pi * np.clip(tt / 0.32, 0, 1) ** 0.75) ** 2
save("whoosh", sweep_noise(0.32, 350, 3800) * env)
# tick: 18 ms band-limited click for jump cuts
tt = t(0.05); click = rng.standard_normal(len(tt)) * np.exp(-tt * 260); click = click - lp(click, 1500)
save("tick", click * 1.0, 0.6)
# pop: soft rounded blip 700 -> 1100 Hz, 90 ms
tt = t(0.14); f = 700 + 400 * np.clip(tt / 0.06, 0, 1); ph = 2 * np.pi * np.cumsum(f) / SR
save("pop", np.sin(ph) * np.exp(-tt * 38) * np.minimum(tt / 0.004, 1) + 0.25 * np.sin(2 * ph) * np.exp(-tt * 70), 0.6)
# riser: 1.0 s, filtered noise rising 300 -> 5000 Hz + rising sine, exponential swell, cut at the peak
tt = t(1.0); env = (tt / 1.0) ** 2.2
sine = np.sin(2 * np.pi * np.cumsum(np.geomspace(180, 1400, len(tt))) / SR)
save("riser", (sweep_noise(1.0, 300, 5000, 0.8) * 0.9 + sine * 0.35) * env)
# hit: soft low impact 0.7 s: pitch-dropping sine + short low noise thump
tt = t(0.7); f = 38 + 70 * np.exp(-tt * 18); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5.5)
thump = lp(rng.standard_normal(len(tt)), 220) * np.exp(-tt * 28) * 1.4
save("hit", body + thump, 0.8)
# shutter: camera 'ka-chk' = two band-limited clicks 38 ms apart (paired with text that flashes in, as in the reference)
tt = t(0.22); x = np.zeros(len(tt))
for off, amp in ((0.0, 1.0), (0.038, 0.7)):
    i0 = int(off * SR); n = len(tt) - i0; seg = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 120)
    seg = seg - lp(seg, 1800); seg = lp(seg, 7000); x[i0:] += seg * amp
x += np.sin(2 * np.pi * 150 * tt) * np.exp(-tt * 60) * 0.5
save("shutter", x, 0.7)
# key: keyboard tick (typing sound), 25 ms
tt = t(0.05); k = rng.standard_normal(len(tt)) * np.exp(-tt * 190); k = lp(k - lp(k, 900), 5000) + np.sin(2 * np.pi * 240 * tt) * np.exp(-tt * 110) * 0.5
save("key", k, 0.6)
# accent palette: rapid clicks, mech (ratchet) clicks, big flash
def clicks(times, hp, decay):
    x = np.zeros(int(SR * (times[-1] + 0.08)))
    for off in times:
        n = int(SR * 0.05); c = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * decay); c = lp(c - lp(c, hp), 8000)
        i = int(off * SR); x[i:i + n] += c[:len(x) - i]
    return x
save("rapid", clicks([0.0, 0.09, 0.17], 2000, 200), 0.6)
save("mech", clicks([i * 0.055 for i in range(8)], 1200, 260), 0.55)
tt = t(0.9); tail = sweep_noise(0.9, 6000, 900) * np.exp(-tt * 4.5) * np.minimum(tt / 0.01, 1)
x = tail.copy(); c = clicks([0.0, 0.04], 1800, 120); x[:len(c)] += c / (np.abs(c).max() + 1e-9)
x += np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 7)
save("flash", x, 0.75)
print("synth sfx written to", out)
