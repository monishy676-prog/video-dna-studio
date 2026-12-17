"""MOVING-footage captions (handheld vlogs): metallic, beside the face, word by word.
Usage: render_overlays.py video.mp4 transcript.json face.json out.mp4
Fonts unchanged (Segoe UI Light small / Segoe UI Bold key words). No cursive."""
import json, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

video, tr, facef, out = sys.argv[1:5]
CENTER = False
FS = 1.0
pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                     "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
W, H = int(pr[0]), int(pr[1]); VERT = H > W; n_, d_ = map(int, pr[2].split("/")); FPS = n_ / d_
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import common
import os
ROYAL = os.environ.get("VD_STYLE") == "royal"      # royal type: serif (Palatino) captions in gold + champagne
if ROYAL:
    F_SMALL = common.font("palai.ttf", int(60 * FS))
    F_KEY = common.font("palab.ttf", int(96 * FS))
    F_HUGE = common.font("palab.ttf", int(120 * FS))
else:
    F_SMALL = common.font("segoeui.ttf", int(56 * FS))
    F_KEY = common.font("segoeuib.ttf", int(92 * FS))
    F_HUGE = common.font("segoeuib.ttf", int(118 * FS))
F_LBL = common.font("segoeuib.ttf", 40)
F_LBL2 = common.font("segoeuil.ttf", 27)

STOPS = {  # vertical metal gradients: (position, colour)
    "silver_s": [(0, (255, 255, 255)), (.5, (238, 242, 247)), (.58, (200, 208, 220)), (1, (255, 255, 255))],
    "champagne": [(0, (255, 250, 232)), (.5, (240, 222, 178)), (.58, (214, 188, 130)), (1, (255, 246, 216))],
    "chrome":   [(0, (255, 255, 255)), (.42, (205, 214, 226)), (.50, (96, 108, 126)), (.58, (190, 200, 214)), (1, (250, 252, 255))],
    "gold":     [(0, (255, 246, 196)), (.42, (255, 214, 96)), (.50, (170, 112, 12)), (.60, (238, 190, 64)), (1, (255, 236, 160))],
}

def gradient(h, stops):
    ys = np.linspace(0, 1, h)
    cols = np.stack([np.interp(ys, [p for p, _ in stops], [c[k] for _, c in stops]) for k in range(3)], 1)
    return cols

def metal_sprite(txt, font, kind, pad=30, stroke=1):
    """RGBA sprite: soft drop shadow + steel bevel edge + gradient metal fill + top highlight."""
    l, t, r, b = font.getbbox(txt)
    asc, desc = font.getmetrics()
    w, h = int(r - l) + 2 * pad, asc + desc + 2 * pad
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).text((pad - l, pad), txt, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    grad = gradient(h, STOPS[kind])
    fill = Image.fromarray(np.repeat(grad[:, None, :], w, 1).astype(np.uint8), "RGB")
    # bevel edge: dilated mask minus mask, dark steel, semi transparent
    edge = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask)
    sh = mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * .95)))
    sh2 = mask.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: min(255, int(v * .95)))   # tight contact shadow
    spr = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    spr.alpha_composite(Image.merge("RGBA", (Image.new("L", (w, h), 0),) * 3 + (ImageChops.offset(sh, 3, 7),)))
    spr.alpha_composite(Image.merge("RGBA", (Image.new("L", (w, h), 0),) * 3 + (ImageChops.offset(sh2, 1, 4),)))
    spr.alpha_composite(Image.merge("RGBA", (Image.new("L", (w, h), 40), Image.new("L", (w, h), 46), Image.new("L", (w, h), 56),
                                             edge.point(lambda v: int(v * .75)))))
    spr.paste(fill, (0, 0), mask)
    hl = ImageChops.subtract(mask, ImageChops.offset(mask, 0, 2))          # 2px specular rim on top edges
    spr.alpha_composite(Image.merge("RGBA", (Image.new("L", (w, h), 255),) * 3 + (hl.point(lambda v: int(v * .85)),)))
    return spr, (w, h), pad

# ---------- data ----------
face = json.load(open(facef)); ft = np.array([f["t"] for f in face])
def face_at(a, b):
    sel = [f for f, k in zip(face, (ft >= a - .2) & (ft <= b + .2)) if k] or [min(face, key=lambda f: abs(f["t"] - a))]
    return [float(np.median([f[k] for f in sel])) for k in "xywh"]
PLACES = {"STUTTGART", "ROME", "MILAN", "GERMANY", "AUSTRIA", "SWITZERLAND", "ITALY", "AIRPORT", "TRAM"}
import common; PLACES |= common.extra_places(os.environ.get("VD_PLACES", ""))   # extra place words per video, e.g. VD_PLACES=Dubai,Paris
STOP = set("THIS THAT WITH FROM HAVE WILL YOUR THEY THEM WHAT WHEN WERE BEEN JUST VERY ALSO THERE HERE ABOUT WOULD COULD SHOULD GOING HAIN HO HAI KE KA KI MEIN SE KO PE AUR YE WOH TO BHI NAHI MAIN MAI HUM AND THE A TRIP ABHI".split())
CITIES = {"STUTTGART": ("Stuttgart", "Germany"), "ROME": ("Rome", "Italy"), "MILAN": ("Milan", "Italy"), "PARIS": ("Paris", "France"),
          "ZURICH": ("Zurich", "Switzerland"), "VIENNA": ("Vienna", "Austria"), "MUNICH": ("Munich", "Germany"), "BERLIN": ("Berlin", "Germany")}
words = [(re.sub(r"[^\w'’-]", "", w["w"]), w["s"], w["e"]) for s in json.load(open(tr, encoding="utf-8")) for w in s["words"]]
words = common.clean_words([w for w in words if w[0]])
groups, cur = [], []
for k, w in enumerate(words):
    cur.append(w); gap = words[k + 1][1] - w[2] if k + 1 < len(words) else 9
    if len(cur) >= 5 or gap > 0.4: groups.append(cur); cur = []
if cur: groups.append(cur)

def tier(w):
    u = w[0].upper()
    if u in PLACES or re.search(r"\d", u): return "h"
    return "b" if (u not in STOP and len(u) >= 4) else None

phrases = []   # each: dict(t0,t1,sprites=[dict(img,x,y,start,key)])
for gi, g in enumerate(groups):
    g0, g1 = g[0][1], g[-1][2] + 0.3
    if gi + 1 < len(groups): g1 = min(g1, groups[gi + 1][0][1])
    tiers = [tier(w) for w in g]
    cand = [i for i, x in enumerate(tiers) if x] or list(range(len(g)))
    ki = max(cand, key=lambda i: (tiers[i] == "h", len(g[i][0])))
    tiers[ki] = tiers[ki] or "b"
    lines = [("s", list(range(0, ki))), (tiers[ki], [ki]), ("s", list(range(ki + 1, len(g))))]
    lines = [(f, idx) for f, idx in lines if idx]
    spec = {"s": (F_SMALL, "champagne" if ROYAL else "silver_s"), "b": (F_KEY, "gold" if ROYAL else "chrome"), "h": (F_HUGE, "gold")}
    sp = {}
    lw, lh = [], []
    for f, idx in lines:
        font = spec[f][0]; sp_w = font.getlength(" ")
        lw.append(sum(font.getlength(g[i][0]) for i in idx) + sp_w * (len(idx) - 1))
        a_, d_ = font.getmetrics(); lh.append((a_ + d_) * 1.02)
    boxw = max(lw)
    fx, fy, fw, fh = face_at(g0, g1)
    pad = fw * 0.25
    on_left = (fx - pad) >= (W - (fx + fw + pad))
    x0 = (fx - pad - 30 - boxw) if on_left else (fx + fw + pad + 30)
    x0 = min(max(x0, 40), W - 40 - boxw)
    y = fy + fh * 0.5
    if CENTER and not VERT:
        x0 = (W - boxw) / 2
        y = max(min(max(0.70 * H, fy + fh * 1.28 + 20), 0.95 * H - sum(lh)), fy + fh * 1.15 + 30)
    if VERT:                                   # vertical: captions centred on the chest, inside the safe zone
        x0 = (W - boxw) / 2
        y = max(min(max(0.50 * H, fy + fh + 40), 0.62 * H), fy + fh * 1.15 + 30)   # never touch the chin in a close shot
    sprites = []
    for (f, idx), wline, hline in zip(lines, lw, lh):
        font, kind = spec[f]; x = x0 + ((boxw - wline) / 2 if (VERT or CENTER) else 0)
        for i in idx:
            img, (sw, sh_), pd = metal_sprite(g[i][0], font, kind)
            sprites.append(dict(img=img, x=x - pd, y=y - pd, start=g[i][1], key=f != "s", arr=None))
            x += font.getlength(g[i][0]) + font.getlength(" ")
        y += hline
    phrases.append(dict(t0=g0, t1=g1, sp=sprites))

# Sound events: first mention of each place
labels, seen = [], set()
arcs = []
for txt, st, e in words:
    u = txt.upper()
    if u in PLACES and u not in ("AIRPORT", "TRAM") and u not in seen:
        seen.add(u); arcs.append(st)
json.dump({"arcs": arcs, "keys": [sp["start"] for ph in phrases for sp in ph["sp"] if sp["key"]]}, open(out + ".events.json", "w"))

# ---------- render ----------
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
for p in phrases:
    for s in p["sp"]: s["arr"] = np.asarray(s["img"])
for l in labels: l["arr"] = np.asarray(l["img"])
fi, size = 0, W * H * 3
while True:
    buf = dec.stdout.read(size)
    if len(buf) < size: break
    t = fi / FPS
    frame = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    for p in phrases:
        if p["t0"] <= t < p["t1"]:
            out_a = min(1.0, (p["t1"] - t) / 0.12)
            for s in p["sp"]:
                if t < s["start"]: continue
                a = min(1.0, (t - s["start"]) / 0.16) * out_a
                arr = s["arr"]
                age = t - s["start"]
                if s["key"] and age < 0.22:                              # key words pop in from 85%
                    sc = 0.85 + 0.15 * (age / 0.22)
                    im = s["img"].resize((int(s["img"].width * sc), int(s["img"].height * sc)), Image.LANCZOS)
                    arr = np.asarray(im)
                    blend(frame, arr, s["x"] + (s["img"].width - im.width) / 2, s["y"] + (s["img"].height - im.height) / 2, a)
                else:
                    blend(frame, arr, s["x"], s["y"], a)
    for l in labels:
        if l["t0"] <= t < l["t1"]:
            a = min(1.0, (t - l["t0"]) / 0.28, (l["t1"] - t) / 0.35)
            dy = (1 - min(1.0, (t - l["t0"]) / 0.28)) * -16
            blend(frame, l["arr"], l["x"], l["y"] + dy, a)
    enc.stdin.write(frame.tobytes()); fi += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(fi, "frames,", len(phrases), "phrases,", len(labels), "labels")
