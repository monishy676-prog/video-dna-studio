"""Visual effects pass. Usage: effects.py video.mp4 face.json cuts.json events.json out.mp4
Run AFTER grade, BEFORE track_face/overlays (re-track the face on the output so captions stay off it).
 - punch-in jump cuts: every other segment starts 1.10x tighter, then pushes slowly (hides jump cuts, adds energy)
 - snap zoom (1.0->1.09, 0.28 s ease-out) with RGB split on key moments (events.arcs)
 - cut flash: brief brightness pop + radial blur-ish zoom on each cut
 - bloom: soft glow on highlights, gives the 'cinematic' sheen
Zoom is always about the face centre, so the face never leaves the frame. Orientation is never changed."""
import json, subprocess, sys
import cv2, numpy as np
src, facef, cutsf, evf, dst = sys.argv[1:6]
cap = cv2.VideoCapture(src); W = int(cap.get(3)); H = int(cap.get(4)); fps = cap.get(5); n = int(cap.get(7)); cap.release()
face = json.load(open(facef)); cuts = json.load(open(cutsf)); arcs = json.load(open(evf)).get("arcs", [])
ft = np.array([f["t"] for f in face]); fx = np.array([f["x"] + f["w"] / 2 for f in face]); fy = np.array([f["y"] + f["h"] / 2 for f in face])
bounds = [0.0] + list(cuts) + [1e9]

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def zoom_at(t):
    seg = max(i for i, b in enumerate(bounds) if b <= t); t0 = bounds[seg]; dur = min(bounds[seg + 1], n / fps) - t0
    base = 1.0 + (0.10 if seg % 2 else 0.0)                       # alternate punch-in on every other segment
    z = base + 0.04 * ((t - t0) / max(dur, .1))                    # slow push
    snap = 0.0
    for a in arcs:
        if 0 <= t - a < 0.5: snap = max(snap, 0.09 * (1 - ease((t - a) / 0.28)) if t - a < .28 else 0)
    return z + snap, snap
def flash_at(t):
    return max([0.35 * max(0, 1 - (t - c) / 0.10) for c in cuts if 0 <= t - c < 0.10] + [0])

dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
i = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = i / fps; i += 1
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    z, snap = zoom_at(t)
    cx = float(np.interp(t, ft, fx)); cy = float(np.interp(t, ft, fy))
    M = np.array([[z, 0, cx - z * cx], [0, z, cy - z * cy]], np.float32)
    out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if snap > 0.01:                                               # RGB split on the snap
        d = int(round(snap * 60))
        out[:, d:, 2] = out[:, :-d, 2] if d else out[:, :, 2]; out[:, :W - d, 0] = out[:, d:, 0] if d else out[:, :, 0]
    # bloom: blur bright areas and add back softly
    small = cv2.resize(out, (W // 4, H // 4)); lum = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    hl = cv2.bitwise_and(small, small, mask=(lum > 195).astype(np.uint8) * 255)
    glow = cv2.resize(cv2.GaussianBlur(hl, (0, 0), 14), (W, H))
    out = cv2.addWeighted(out, 1.0, glow, 0.30, 0)
    f = flash_at(t)
    if f > 0: out = cv2.addWeighted(out, 1 - f, np.full_like(out, 255), f, 0)
    enc.stdin.write(out.tobytes())
enc.stdin.close(); enc.wait(); print("effects done", i, "frames")
