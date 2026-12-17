"""Apply hand corrections to a transcript. Usage: fix_transcript.py in.json out.json corrections.json
corrections.json = {"<segment index>": "corrected line", ...}; word timings are spread evenly over the original span."""
import json, sys
tr = json.load(open(sys.argv[1], encoding="utf-8")); fix = json.load(open(sys.argv[3], encoding="utf-8"))
for k, text in fix.items():
    seg = tr[int(k)]; ws = seg["words"]; new = text.split()
    a, b = ws[0]["s"], ws[-1]["e"]; step = (b - a) / len(new)
    seg["words"] = [{"w": w, "s": a + i * step, "e": a + (i + 1) * step} for i, w in enumerate(new)]
    seg["text"] = text
json.dump(tr, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
