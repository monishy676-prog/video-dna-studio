"""STATIC-footage captions (tripod / talking head), with expression:
- phrase pops in at once (scale + rise), sits in the chest zone under the chin, leaves exactly when the phrase ends
- ONE key word: bold + lime-yellow, and it PULSES (scale up and settle) at the moment it is spoken
- questions ("?") become a small tilted lime side-note beside the head, like her thought bubbles
- first mention of a place arcs over the head
Usage: overlays_static.py video.mp4 transcript.json face.json out.mp4"""
import json, math, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

video, tr, facef, out = sys.argv[1:5]
pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                     "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
W, H = int(pr[0]), int(pr[1]); n_, d_ = map(int, pr[2].split("/")); FPS = n_ / d_
U = min(W, H) / 1080.0
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common
F_REG = common.font("segoeui.ttf", int(54 * U)); F_BOLD = common.font("segoeuib.ttf", int(62 * U))
F_ARC = common.font("segoeui.ttf", int(60 * U)); F_NOTE = common.font("segoeui.ttf", int(44 * U))
WHITE, LIME = (255, 255, 255), (232, 255, 64)

face = json.load(open(facef)); ft = np.array([f["t"] for f in face])
def face_at(a, b):
    sel = [f for f, k in zip(face, (ft >= a - .2) & (ft <= b + .2)) if k] or [min(face, key=lambda f: abs(f["t"] - a))]
    return [float(np.median([f[k] for f in sel])) for k in "xywh"]

PLACES = {"STUTTGART", "ROME", "MILAN", "GERMANY", "AUSTRIA", "SWITZERLAND", "ITALY", "PARIS", "LONDON", "DUBAI"}
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common; PLACES |= common.extra_places(os.environ.get("VD_PLACES", ""))
STOP = set("THIS THAT WITH FROM HAVE WILL YOUR THEY THEM WHAT WHEN WERE BEEN JUST VERY ALSO THERE HERE ABOUT WOULD COULD SHOULD GOING HAIN HO HAI KE KA KI MEIN SE KO PE AUR YE WOH TO BHI NAHI MAIN MAI HUM AND THE A TRIP ABHI LIKE THEN YEH US UN IS IN ON OF".split())
raw = [(w["w"], w["s"], w["e"]) for s in json.load(open(tr, encoding="utf-8")) for w in s["words"]]
words = [(re.sub(r"[^\w'’-]", "", t), s, e, t.strip().endswith("?")) for t, s, e in raw if re.sub(r"[^\w'’-]", "", t)]
words = common.clean_words(words)
groups, cur = [], []
for k, w in enumerate(words):
    cur.append(w); gap = words[k + 1][1] - w[2] if k + 1 < len(words) else 9
    if len(cur) >= 5 or gap > 0.4 or w[3]: groups.append(cur); cur = []
if cur: groups.append(cur)

def shadowed(layer):
    a = layer.split()[3]
    big = np.asarray(a.filter(ImageFilter.GaussianBlur(7 * U))); tight = np.asarray(a.filter(ImageFilter.GaussianBlur(1.6 * U)))
    al = np.maximum(np.roll(big, int(4 * U), 0), (np.roll(tight, int(2 * U), 0) * .85).astype(np.uint8))
    sh = Image.merge("RGBA", (Image.new("L", layer.size, 0),) * 3 + (Image.fromarray((al * .75).astype(np.uint8)),))
    sh.alpha_composite(layer); return sh

def word_sprite(txt, font, col, pad=26):
    asc, desc = font.getmetrics(); im = Image.new("RGBA", (int(font.getlength(txt)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad, pad), txt, font=font, fill=col + (255,)); return shadowed(im)

def arc_sprite(txt, radius):
    pad = 40; ws = [F_ARC.getlength(c) + 3 * U for c in txt]; total = sum(ws) / radius
    sz = int(2 * radius + 2 * pad); canvas = Image.new("RGBA", (sz, int(radius + 2 * pad + 40)), (0, 0, 0, 0)); acc = -total / 2
    for ch, w in zip(txt, ws):
        th = acc + w / radius / 2; acc += w / radius
        g = Image.new("RGBA", (int(F_ARC.getlength(ch)) + 20, int(F_ARC.size * 1.5)), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((10, 5), ch, font=F_ARC, fill=WHITE + (255,))
        g = g.rotate(-math.degrees(th), resample=Image.BICUBIC, expand=True)
        canvas.alpha_composite(g, (int(sz / 2 + radius * math.sin(th) - g.width / 2), int(radius + pad + 20 - radius * math.cos(th) - g.height / 2)))
    return shadowed(canvas)

phrases, seen = [], set()
for g in groups:
    cand = [i for i, w in enumerate(g) if w[0].upper() not in STOP and len(w[0]) >= 4] or list(range(len(g)))
    ki = max(cand, key=lambda i: (g[i][0].upper() in PLACES, len(g[i][0])))
    phrases.append(dict(g=g, ki=ki, t0=g[0][1], t1=g[-1][2] + 0.12, q=g[-1][3]))
for k, p in enumerate(phrases):
    if k + 1 < len(phrases): p["t1"] = min(p["t1"], phrases[k + 1]["t0"] - 0.02)
    g, ki = p["g"], p["ki"]
    fx, fy, fw, fh = face_at(p["t0"], p["t1"])
    note = p["q"]                                            # question -> tilted lime side-note beside the head
    fonts = [(F_NOTE if note else (F_BOLD if i == ki else F_REG)) for i in range(len(g))]
    sprites = [word_sprite(w[0], f, LIME if (note or i == ki) else WHITE) for i, (w, f) in enumerate(zip(g, fonts))]
    gap = F_REG.getlength(" ") + 12 * U
    widths = [f.getlength(w[0]) for w, f in zip(g, fonts)]
    lines, line, lw = [], [], 0
    for i, wd in enumerate(widths):
        if line and lw + wd + gap > 0.86 * W: lines.append(line); line, lw = [], 0
        line.append(i); lw += wd + gap
    lines.append(line)
    lh = max(f.getmetrics()[0] + f.getmetrics()[1] for f in fonts) * 1.05
    maxasc = max(f.getmetrics()[0] for f in fonts)
    place = []                                               # (index, x, y) top-left of the word's text box
    boxw = max(sum(widths[i] for i in ln) + gap * (len(ln) - 1) for ln in lines); boxh = lh * len(lines)
    if note:
        left = fx - fw * .15 > W - (fx + fw * 1.15)
        bx = (fx - fw * 0.15 - boxw - 20 * U) if left else (fx + fw * 1.15 + 20 * U)
        bx = min(max(bx, 30 * U), W - 30 * U - boxw); by = fy - boxh * 0.2
    else:
        bx = (W - boxw) / 2; by = min(max((0.58 if H > W else 0.72) * H, fy + fh * 1.28 + 10), (0.70 if H > W else 0.93) * H - boxh); by = max(by, fy + fh * 1.15 + 30) if not note else by   # vertical: keep out of the bottom 20% UI zone
    for li, ln in enumerate(lines):
        x = bx + (boxw - (sum(widths[i] for i in ln) + gap * (len(ln) - 1))) / 2
        for i in ln:
            place.append((i, x, by + li * lh + (maxasc - fonts[i].getmetrics()[0]))); x += widths[i] + gap
    # compose the phrase into ONE sprite for placement + rotation; keep key word separately so it can pulse
    pad = 26
    base = Image.new("RGBA", (int(boxw + 2 * pad + 20), int(boxh + 2 * pad + 20)), (0, 0, 0, 0)); key = None
    for i, x, y in place:
        if i == ki and not note: key = (sprites[i], x - bx, y - by)
        else: base.alpha_composite(sprites[i], (int(x - bx), int(y - by)))
    ang = 0
    if note:
        base = base.rotate(4 if not left else -4, resample=Image.BICUBIC, expand=True)
    p.update(base=np.asarray(base), bx=bx - pad, by=by - pad, key=key, kt=g[ki][1], arc=None)
    word = g[ki][0].upper()
    if word in PLACES and word not in seen and not note:
        seen.add(word)
        fx2, fy2, fw2, fh2 = face_at(g[ki][1], g[ki][1] + 1.5)
        asp = arc_sprite(g[ki][0], radius=max(300 * U, fw2 * 0.9))
        p["arc"] = dict(arr=np.asarray(asp), x=fx2 + fw2 / 2 - asp.width / 2, y=max(fy2 - asp.height + 30 * U, 0.04 * H), t0=g[ki][1] - 0.05, t1=g[ki][1] + 1.6)

def blend(frame, spr, x, y, alpha):
    h, w = spr.shape[:2]
    x0, y0 = max(int(x), 0), max(int(y), 0); x1, y1 = min(int(x) + w, W), min(int(y) + h, H)
    if x1 <= x0 or y1 <= y0 or alpha <= 0: return
    s = spr[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    a = (s[..., 3:4].astype(np.float32) / 255.0) * alpha
    reg = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (reg * (1 - a) + s[..., :3].astype(np.float32) * a).astype(np.uint8)

dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", video, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
                        "-i", video, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", out],
                       stdin=subprocess.PIPE)
fi, size = 0, W * H * 3
while True:
    buf = dec.stdout.read(size)
    if len(buf) < size: break
    t = fi / FPS
    frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    for p in phrases:
        if p["t0"] <= t < p["t1"]:
            a = min(1.0, (t - p["t0"]) / 0.09, (p["t1"] - t) / 0.07)
            age = min(1.0, (t - p["t0"]) / 0.16)
            ease = 1 - (1 - age) ** 3
            rise = (1 - ease) * 18 * U
            sc = 0.9 + 0.1 * ease                                     # settle in from 90 %
            base = p["base"]
            if sc < 0.999:
                im = Image.fromarray(base).resize((int(base.shape[1] * sc), int(base.shape[0] * sc)), Image.BILINEAR); base = np.asarray(im)
                ox, oy = (p["base"].shape[1] - base.shape[1]) / 2, (p["base"].shape[0] - base.shape[0]) / 2
            else: ox = oy = 0
            blend(frame, base, p["bx"] + ox, p["by"] + oy + rise, a)
            if p["key"]:
                spr, kx, ky = p["key"]; ka = (t - p["kt"])
                pulse = 1 + 0.16 * max(0.0, 1 - ka / 0.28) ** 2 * (1 if ka >= 0 else 0)          # pops when the word is SPOKEN
                arr = np.asarray(spr)
                if abs(pulse - 1) > 0.01:
                    im = Image.fromarray(arr).resize((int(arr.shape[1] * pulse), int(arr.shape[0] * pulse)), Image.BILINEAR)
                    arr2 = np.asarray(im); dx, dy = (arr.shape[1] - arr2.shape[1]) / 2, (arr.shape[0] - arr2.shape[0]) / 2
                else: arr2, dx, dy = arr, 0, 0
                blend(frame, arr2, p["bx"] + 0 + kx + dx + (ox if sc < .999 else 0), p["by"] + 0 + ky + dy + rise + (oy if sc < .999 else 0), a)
        if p["arc"] and p["arc"]["t0"] <= t < p["arc"]["t1"]:
            c = p["arc"]; a = min(1.0, (t - c["t0"]) / 0.18, (c["t1"] - t) / 0.25)
            blend(frame, c["arr"], c["x"], c["y"], a)
    enc.stdin.write(frame.tobytes()); fi += 1
enc.stdin.close(); enc.wait(); dec.wait()
json.dump({"arcs": [p["arc"]["t0"] + 0.05 for p in phrases if p["arc"]]}, open(out + ".events.json", "w"))
print(fi, "frames,", len(phrases), "phrases")
