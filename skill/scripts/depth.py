"""'depth' look: words appear one by one in a single line at face height and pass
BEHIND the head (person cutout), split left/right so the face is never covered. Alternate cuts punch in. Optional title box.
Usage: depth.py graded.mp4 transcript.json face.json cuts.json out.mp4 [title]   (title: "Which one are|you?" - after | is script)"""
import json, os, subprocess, sys
import cv2, numpy as np
import mediapipe as mp
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common

video, tr, facef, cutsf, out = sys.argv[1:6]
title = sys.argv[6] if len(sys.argv) > 6 else ""
W, H, rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                             "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")[:3]
W, H = int(W), int(H); n, d = map(int, rate.split("/")); FPS = n / d
VERT = H > W; U = min(W, H) / 1080.0
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common
FONT = common.font("segoeuib.ttf", int(56 * U))
M, SPACE = int(40 * U), int(34 * U)                      # side margin, wide word spacing as in the reference
face = json.load(open(facef)); ft = np.array([f["t"] for f in face]); cuts = json.load(open(cutsf))
ZOOM = 1.10

def face_at(a, b):
    sel = [f for f in face if a - .2 <= f["t"] <= b + .2] or [face[int(np.argmin(np.abs(ft - a)))]]
    return [float(np.median([f[k] for f in sel])) for k in "xywh"]

def zoom_at(t):                                          # every other segment is punched in about the face
    if sum(1 for c in cuts if c <= t) % 2 == 0: return np.float32([[1, 0, 0], [0, 1, 0]])
    x, y, w, h = face_at(t, t); cx, cy = x + w / 2, y + h / 2
    return np.float32([[ZOOM, 0, (1 - ZOOM) * cx], [0, ZOOM, (1 - ZOOM) * cy]])

def sprite(txt, font, fill, shadow=True):
    l, t, r, b = font.getbbox(txt); pad = int(12 * U)
    im = Image.new("RGBA", (r - l + 2 * pad, int(font.size * 1.5) + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if shadow: dr.text((pad - l + 2 * U, pad + 3 * U), txt, font=font, fill=(0, 0, 0, 110))
    dr.text((pad - l, pad), txt, font=font, fill=fill)
    return np.asarray(im).astype(np.float32), pad

raw = [(w["w"].strip(), w["s"], w["e"]) for s in json.load(open(tr, encoding="utf-8")) for w in s["words"]]
words = common.clean_words([(t.strip(",."), s, e) for t, s, e in raw if common.norm(t)])
groups, cur = [], []
for k, w in enumerate(words):
    cur.append(w); nxt = words[k + 1] if k + 1 < len(words) else None
    width = sum(FONT.getlength(x[0]) for x in cur) + SPACE * len(cur)
    if nxt is None or len(cur) >= (5 if VERT else 6) or nxt[1] - w[2] > 0.4 or width + FONT.getlength(nxt[0]) > (W * (0.62 if VERT else 0.55)) \
            or any(w[2] - 0.05 <= c <= nxt[1] + 0.05 for c in cuts):
        groups.append(cur); cur = []

def line_w(ws): return sum(FONT.getlength(w[0]) for w in ws) + SPACE * (len(ws) - 1) if ws else 0

def layout(g, t0, t1):
    """Return [(word, x)], y. Around the head if it fits, else just above it, else on the chest."""
    seen = [f for f in face if t0 - .2 <= f["t"] <= t1 + .2 and f.get("gap", 0) <= 0.6]
    if len(seen) < 2:                                    # no face in this shot: one centred line, slightly below the middle
        x = max(M, (W - line_w(g)) / 2); placed = []
        for w in g: placed.append((w, x)); x += FONT.getlength(w[0]) + SPACE
        return placed, H * (0.60 if VERT else 0.72)
    fx, fy, fw, fh = face_at(t0, t1)
    z = zoom_at(t0); fx, fy = z[0, 0] * fx + z[0, 2], z[1, 1] * fy + z[1, 2]; fw *= z[0, 0]; fh *= z[0, 0]
    pad = fw * 0.12; lr, rl = fx - pad, fx + fw + pad
    best = None
    for k in range(len(g) + 1):                          # k words left of the head, the rest right of it
        lw, rw = line_w(g[:k]), line_w(g[k:])
        if lw <= lr - M and rw <= W - M - rl:
            score = abs(lw - rw)
            if best is None or score < best[0]: best = (score, k, lw, rw)
    y = fy + fh * 0.52 - FONT.size * 0.6
    if best:
        _, k, lw, rw = best; placed = []
        x = lr - lw
        if lw: x = max(M, min(x, (M + lr - lw) / 2 + (lr - lw - M) * 0.25))
        for w in g[:k]: placed.append((w, x)); x += FONT.getlength(w[0]) + SPACE
        x = rl + max(0, (W - M - rl - rw) * 0.25)
        for w in g[k:]: placed.append((w, x)); x += FONT.getlength(w[0]) + SPACE
        return placed, y
    y = fy - fh * 0.42 - FONT.size * 0.6                 # hair level: the head hides only the bottom of the letters
    if y < H * 0.10: y = min(fy + fh * 1.45, H * 0.74)
    x = max(M, (W - line_w(g)) / 2); placed = []
    for w in g: placed.append((w, x)); x += FONT.getlength(w[0]) + SPACE
    return placed, y

# one white flash on the middle punch-in cut
flash_at = cuts[len(cuts) // 2] if cuts else None
merged = []                                              # never leave one word on its own if it can join a neighbour
for g in groups:
    if merged and (len(g) == 1 or len(merged[-1]) == 1) and g[0][1] - merged[-1][-1][2] < 0.6 and len(merged[-1]) + len(g) <= 6 \
            and line_w(merged[-1] + g) < W * (0.66 if VERT else 0.55):
        merged[-1] = merged[-1] + g
    else: merged.append(g)
groups = merged
phrases = []
for i, g in enumerate(groups):
    t0, t1 = g[0][1], g[-1][2] + 0.25
    if i + 1 < len(groups): t1 = min(t1, groups[i + 1][0][1])
    placed, y = layout(g, t0, t1)
    phrases.append((t0, t1, [(w[1], x, y, sprite(w[0], FONT, (250, 248, 242, 255))) for w, x in placed]))

def title_sprite():
    a, _, b = title.partition("|")
    f1 = common.font("segoeuib.ttf", int(64 * U)); f2 = common.font("Gabriola.ttf", int(100 * U))
    gap = int(16 * U) if b else 0; w1 = f1.getlength(a); w2 = f2.getlength(b) if b else 0; p = int(28 * U)
    im = Image.new("RGBA", (int(w1 + w2 + gap + 2 * p), int(150 * U)), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rectangle([0, int(30 * U), im.width, int(122 * U)], fill=(240, 178, 58, 255))
    dr.text((p, int(76 * U)), a, font=f1, fill=(22, 16, 8, 255), anchor="lm")
    if b: dr.text((p + w1 + gap, int(70 * U)), b, font=f2, fill=(22, 16, 8, 255), anchor="lm")
    if im.width > W - 2 * M: im = im.resize((W - 2 * M, int(im.height * (W - 2 * M) / im.width)), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)
TITLE = title_sprite() if title else None

def blend(frame, spr, x, y, alpha):
    x, y = int(x), int(y); h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4] / 255.0 * alpha
    frame[y0:y1, x0:x1] = (frame[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a).astype(np.uint8)

TY = H * (0.10 if VERT else 0.04)                        # hook title ALWAYS on top, drawn over everything 
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0 if VERT else 1)
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", video, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", rate, "-i", "-",
                        "-i", video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", out],
                       stdin=subprocess.PIPE)
prev, fi = None, 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    t = fi / FPS
    frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    z = zoom_at(t)
    frame = cv2.warpAffine(frame, z, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if any(abs(t - c) < 0.6 / FPS for c in cuts): prev = None
    active = [p for p in phrases if p[0] <= t < p[1]]
    if active:
        small = cv2.resize(frame, (W // 2, H // 2))
        m = seg.process(small).segmentation_mask
        m = m if prev is None else 0.7 * m + 0.3 * prev
        prev = m
        m = np.clip((cv2.resize(m, (W, H)) - 0.3) / 0.45, 0, 1)[..., None]
        text = frame.copy()
        for t0, t1, items in active:
            fade = min(1.0, (t1 - t) / 0.08)
            for start, x, y, (spr, pad) in items:
                if t >= start: blend(text, spr, x - pad, y - pad, min(1.0, (t - start) / 0.1) * fade)
        frame = (frame * m + text * (1 - m)).astype(np.uint8)
    else:
        prev = None
    if TITLE is not None and t < 5.0:
        frame = frame.copy()
        blend(frame, TITLE, (W - TITLE.shape[1]) / 2, TY, min(1.0, t / 0.25, (5.0 - t) / 0.25))
    if flash_at is not None and 0 <= t - flash_at < 0.18:
        a = 0.75 * (1 - (t - flash_at) / 0.18)
        frame = (frame * (1 - a) + 255 * a).astype(np.uint8)
    enc.stdin.write(frame.tobytes()); fi += 1
enc.stdin.close(); enc.wait(); dec.wait()
# every sound is tied to something visible
sfx, places, drop = [], common.extra_places(os.environ.get("VD_PLACES", "")), None
if title: sfx += [["mech", 0.05, 0.22], ["whoosh", 4.75, 0.16]]        # title box in / out
if flash_at is not None: sfx.append(["flash", flash_at, 0.28])
for t0, t1, items in phrases:
    for start, *_ in items[:1]:
        if len(items) <= 2: sfx.append(["rapid", start, 0.16])          # short punchy line
for start, e in [(w[1], w[0]) for w in words if common.norm(w[0]).upper() in places][:1]:
    drop = start; sfx.append(["hit", start, 0.30])
for k, c in enumerate(cuts):
    if k % 2 == 0 and c != flash_at: sfx.append(["whoosh", c - 0.2, 0.14])   # punch-in
keep, last = [], -9
for x in sorted(sfx, key=lambda x: x[1]):
    if x[1] - last >= 2.0 or x[0] in ("hit", "flash"): keep.append(x); last = x[1]
json.dump({"arcs": [], "sfx": keep, "drop": drop}, open(out + ".events.json", "w"))
print(fi, "frames,", len(phrases), "phrases")
