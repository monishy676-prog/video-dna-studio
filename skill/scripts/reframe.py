"""16:9 -> 9:16 reframe that follows the face. Usage: reframe.py in.mp4 face.json out.mp4 [zoom=1.0]
Eye line at the upper third of the frame, face centred, edges left clear for the app UI.
Crop window follows the face smoothly (x and y), then is scaled to 1080x1920. Needs opencv + numpy."""
import json, subprocess, sys
import cv2, numpy as np

src, facef, dst = sys.argv[1:4]
zoom = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
cap = cv2.VideoCapture(src); W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
face = json.load(open(facef)); ft = np.array([f["t"] for f in face])
cx = np.interp(np.arange(n) / fps, ft, [f["x"] + f["w"] / 2 for f in face])
ey = np.interp(np.arange(n) / fps, ft, [f["y"] + f["h"] * 0.38 for f in face])        # approx eye line
def smooth(a, k):                                  # heavy smoothing so the "camera" glides instead of jittering
    p = np.pad(a, k, mode="edge"); return np.convolve(p, np.ones(2 * k + 1) / (2 * k + 1), "valid")
cx, ey = smooth(cx, 20), smooth(ey, 20)
ch = H / zoom; cw = ch * 9 / 16
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", f"{fps}", "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], stdin=subprocess.PIPE)
i = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    x0 = min(max(cx[min(i, n - 1)] - cw / 2, 0), W - cw)
    y0 = min(max(ey[min(i, n - 1)] - ch * 0.36, 0), H - ch)      # eyes at 36% of the frame height
    crop = fr[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    enc.stdin.write(cv2.resize(crop, (1080, 1920), interpolation=cv2.INTER_CUBIC).tobytes()); i += 1
enc.stdin.close(); enc.wait(); print(i, "frames reframed")
