"""Track the speaker's face. Usage: track_face.py video.mp4 out.json
Writes [{"t":sec,"x":,"y":,"w":,"h":}] in source pixels, smoothed, gaps filled. Needs opencv-python-headless."""
import json, sys
import cv2, numpy as np

cap = cv2.VideoCapture(sys.argv[1])
fps = cap.get(cv2.CAP_PROP_FPS) or 30
W, H = int(cap.get(3)), int(cap.get(4))
sc = 640 / W
casc = [cv2.CascadeClassifier(cv2.data.haarcascades + n) for n in
        ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml")]
step = 2
pts, i = [], 0
while True:
    ok, fr = cap.read()
    if not ok:
        break
    if i % step == 0:
        g = cv2.equalizeHist(cv2.cvtColor(cv2.resize(fr, None, fx=sc, fy=sc), cv2.COLOR_BGR2GRAY))
        best = None
        for c in casc:
            r = c.detectMultiScale(g, 1.1, 5, minSize=(60, 60))
            if len(r):
                best = max(r, key=lambda b: b[2] * b[3]); break
        pts.append((i / fps, None if best is None else [v / sc for v in best]))
    i += 1
t = np.array([p[0] for p in pts]); have = np.array([p[1] is not None for p in pts])
arr = np.array([p[1] if p[1] is not None else [0, 0, 0, 0] for p in pts], float)
if have.sum() < 3:
    arr = np.tile([W * .3, H * .15, W * .3, W * .3], (len(pts), 1))      # fallback: centre-ish
else:
    for k in range(4):
        arr[:, k] = np.interp(t, t[have], arr[have, k])
    ker = np.ones(7) / 7
    arr = np.stack([np.convolve(np.pad(arr[:, k], 3, mode="edge"), ker, "valid") for k in range(4)], 1)
gap = [float(np.min(np.abs(t[have] - a))) if have.any() else 99.0 for a in t]     # seconds to the nearest REAL detection (0 = detected here)
json.dump([{"t": float(a), "x": float(b[0]), "y": float(b[1]), "w": float(b[2]), "h": float(b[3]), "gap": g_} for a, b, g_ in zip(t, arr, gap)],
          open(sys.argv[2], "w"))
print(f"{have.mean()*100:.0f}% of sampled frames had a detected face; size {W}x{H}")
