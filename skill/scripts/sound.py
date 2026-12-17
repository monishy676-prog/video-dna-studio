"""Sound design, built from researched practice (see SKILL.md). Usage: sound.py video.mp4 events.json cuts.json out.mp4
- SFX are felt, not heard: at most about 8 sounds per 45 s, never two within 1 s, each 12-20 dB under the voice.
- WHOOSH only on the 3 cuts where the picture changes most; it STARTS about 0.25 s before the cut so its tail lands on the edit point.
- (Other jump cuts stay silent: the picture already carries them.)
- SHUTTER click on later place keywords as their text appears (animation->sound pairing: sudden flash = camera click; typing = key ticks; slide/blur = soft whoosh).
- ONE riser + soft hit for the first place keyword: the single 'main moment'.
- Music: our own beat, 18+ dB under the voice, ducked while speaking, faded in/out. Final mix -14 LUFS.
Needs ffmpeg + opencv. Sounds are synthesised by make_sfx.py (run once)."""
import json, os, subprocess, sys
import cv2, numpy as np

video, ev_f, cuts_f, out = sys.argv[1:5]
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
S = os.path.join(A, "sfx", "synth")
if not os.path.exists(os.path.join(S, "flash.wav")):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_sfx.py")], check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout)
ev = json.load(open(ev_f)); cuts = json.load(open(cuts_f)); keys = ev.get("arcs", [])

cap = cv2.VideoCapture(video); fps = cap.get(cv2.CAP_PROP_FPS)
def grab(t):
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(int(t * fps), 0)); ok, f = cap.read()
    return cv2.cvtColor(cv2.resize(f, (96, 54)), cv2.COLOR_BGR2GRAY).astype(np.float32) if ok else None
strength = []
for c in cuts:
    a, b = grab(c - 0.05), grab(c + 0.05)
    strength.append(float(np.abs(a - b).mean()) if a is not None and b is not None else 0.0)
big = set(np.argsort(strength)[-3:]) if cuts else set()

shots = []          # (file, start time, gain)
for i, c in enumerate(cuts):
    if i in big: shots.append(("whoosh", c - 0.25, 0.16))
for k, t in enumerate(keys):
    if k == 0:
        shots.append(("riser", t - 1.0, 0.20)); shots.append(("hit", t, 0.30))
    elif k <= 3:
        shots.append(("shutter", t, 0.20))     # text that appears suddenly = camera click (pairing from the text-animation reference)
if os.environ.get("VD_TYPING"):                      # optional: quiet typing ticks on caption key words, at most one per 2.5 s
    lastk = -9
    for t in ev.get("keys", []):
        if t - lastk >= 2.5: shots.append(("key", t, 0.10)); lastk = t
if ev.get("sfx"): shots = [tuple(x) for x in ev["sfx"]]     # the caption step already paired each sound with something on screen
shots = [s for s in shots if s[1] >= 0]
shots.sort(key=lambda s: s[1])
clean, last = [], -9                                  # never two sounds within 0.35 s of each other (flam = glitch)
for s in shots:
    if s[1] - last >= 0.35 or s[0] in ("hit",): clean.append(s); last = s[1]
shots = clean

bed = os.path.join(A, "music", "beat-dark.wav")
if not os.path.exists(bed):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_music.py"), bed], check=True)
level = 0.17
drop = ev.get("drop")                                  # music falls silent just before the main moment, as in the reference
hole = f",volume=0:enable='between(t,{drop - 0.7:.2f},{drop:.2f})'" if drop and drop > 1 else ""
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", bed, "-i", bed]
for f, _, _ in shots: cmd += ["-i", os.path.join(S, f + ".wav")]
fc = ["[0:a]asplit=2[vo][vsc]",
      "[1:a][2:a]acrossfade=d=3[bed]",
      f"[bed]atrim=0:{dur:.2f},afade=t=in:d=1.5,afade=t=out:st={dur - 2.5:.2f}:d=2.5,volume={level}{hole}[m]",
      "[m][vsc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=600[md]"]
mix = ["[vo]", "[md]"]
for k, (f, t, g) in enumerate(shots):
    ms = int(t * 1000); fc.append(f"[{k + 3}:a]volume={g},adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode: print(r.stderr[-800:]); sys.exit(1)
print(len(shots), "sound effects:", ", ".join(f"{f}@{t:.1f}" for f, t, _ in shots))
