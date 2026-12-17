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
