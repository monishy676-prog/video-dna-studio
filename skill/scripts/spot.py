"""Face spotlight: keep the speaker's face/skin bright while everything else goes darker. Usage: spot.py in.mp4 face.json out.mp4 [strength=1.0]
Run AFTER a dark look (power.py) and BEFORE effects.py. face.json should come from track_face.py (needs the 'gap' field).
Soft oval around face+neck (feathered); inside: gamma lift, outside: slight darkening. Fades out when no real face detection for >0.6 s (b-roll)."""
import json, subprocess, sys
import cv2, numpy as np
src, facef, dst = sys.argv[1:4]
k = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
cap = cv2.VideoCapture(src); W = int(cap.get(3)); H = int(cap.get(4)); fps = cap.get(5); cap.release()
face = json.load(open(facef))
ft = np.array([f["t"] for f in face]); G = {c: np.array([f[c] for f in face]) for c in ("x", "y", "w", "h", "gap")}
sw, sh = W // 4, H // 4; yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
i = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = i / fps; i += 1
    x, y, w, h, gap = (float(np.interp(t, ft, G[c])) for c in ("x", "y", "w", "h", "gap"))
    wt = min(max(1 - gap / 0.6, 0), 1)                                   # 1 when a face is detected, fades to 0 over 0.6 s
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    if wt > 0.02:
        cx, cy = (x + w / 2) / 4, (y + h * 0.75) / 4; rx, ry = w * 0.85 / 4, h * 1.45 / 4
        d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
        m = np.clip(1.25 - d, 0, 1); m = cv2.GaussianBlur(m, (0, 0), max(w / 10, 3)); m = cv2.resize(m, (W, H))[..., None] * wt
        gam = 1 - 0.30 * k * m                                           # <1 brightens (face), 1 elsewhere
        fr = fr ** gam
        fr = fr * (1 - 0.22 * k * (1 - m) * wt)                          # darken everything else
    enc.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("spot done", i, "frames")
