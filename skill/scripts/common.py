"""Shared helpers: transcript word clean-up and the per-install place list (skill/places.txt)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))

def norm(t): return re.sub(r"[^\w]", "", t).lower()

def clean_words(raw):
    """raw: list of (text, start, end, ...) tuples. Drops Whisper echoes: the same word repeated back to back
    (or overlapping in time) and any word that sits on top of the previous one. Keeps order and extra fields."""
    raw = sorted(raw, key=lambda w: w[1]); out = []
    for w in raw:
        if out:
            p = out[-1]; ov = min(p[2], w[2]) - max(p[1], w[1]); shortest = max(min(p[2] - p[1], w[2] - w[1]), 0.01)
            if norm(w[0]) == norm(p[0]) and w[1] < p[2] + 0.25: continue          # "hain hain" ghost
            if ov > 0.6 * shortest and norm(w[0]) != norm(p[0]): continue         # two words stacked on the same moment
        out.append(w)
    return out

def extra_places(env=""):
    """Places from skill/places.txt (one per line, # comments allowed) plus a comma list (env or --places)."""
    s = set()
    p = os.path.join(HERE, "..", "places.txt")
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            l = l.split("#")[0].strip()
            if l: s.add(l.upper())
    s |= {x.strip().upper() for x in env.split(",") if x.strip()}
    return s

# ---------- fonts that work on Windows, macOS and Linux ----------
_MAC, _DV, _LIB = "/System/Library/Fonts/Supplemental/", "/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/truetype/liberation/"
_REG = ["segoeui.ttf", _MAC + "Arial.ttf", _LIB + "LiberationSans-Regular.ttf", _DV + "DejaVuSans.ttf"]
_BOLD = ["segoeuib.ttf", _MAC + "Arial Bold.ttf", _LIB + "LiberationSans-Bold.ttf", _DV + "DejaVuSans-Bold.ttf"]
_FONTS = {"segoeui.ttf": _REG, "segoeuil.ttf": _REG, "segoeuib.ttf": _BOLD,
          "palai.ttf": ["palai.ttf", _MAC + "Georgia Italic.ttf", _LIB + "LiberationSerif-Italic.ttf", _DV + "DejaVuSerif.ttf"],
          "palab.ttf": ["palab.ttf", _MAC + "Georgia Bold.ttf", _LIB + "LiberationSerif-Bold.ttf", _DV + "DejaVuSerif-Bold.ttf"],
          "Gabriola.ttf": ["Gabriola.ttf", _MAC + "Brush Script.ttf", _MAC + "Georgia Italic.ttf",
                           _LIB + "LiberationSerif-Italic.ttf", _DV + "DejaVuSerif.ttf"]}

def font(name, size):
    """First available font for this role; Pillow's built-in scalable font if the system has none of them."""
    from PIL import ImageFont
    for c in _FONTS.get(name, [name]):
        path = c if "/" in c else os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", c)
        if os.path.exists(path): return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)
