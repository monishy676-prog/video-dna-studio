"""ONE-COMMAND editor. Usage (use the venv's python):
  run.py --type vlog|royal|power|depth --in clip.mov --out final.mp4 [--work DIR] [--corrections corr.json] [--places "Dubai,Paris"]
         [--mode auto|moving|static] [--strength 1.0] [--typing-sound] [--title "Text|script"]  [--no-stabilize] [--stop-after transcript]
Typical flow: 1) run with --stop-after transcript, read work/tr.json, write corr.json {"<segment index>": "fixed line"}; 2) run the full thing.
Steps: cut_pauses -> stabilize -> (look) -> effects -> captions -> sound. Orientation is never changed. Output: final.mp4 (+ final_preview.mp4 720p)."""
import argparse, json, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
PY = sys.executable
ap = argparse.ArgumentParser()
ap.add_argument("--type", required=True, choices=["vlog", "royal", "power", "depth"]); ap.add_argument("--in", dest="src", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--work"); ap.add_argument("--corrections"); ap.add_argument("--places", default=""); ap.add_argument("--mode", default="auto", choices=["auto", "moving", "static"])
ap.add_argument("--strength", default=None); ap.add_argument("--typing-sound", action="store_true"); ap.add_argument("--title", default=""); ap.add_argument("--lang", default="hinglish", choices=["hinglish", "english"], help="spoken language, used for the captions"); ap.add_argument("--music", default="beat", choices=["beat"]); ap.add_argument("--no-stabilize", action="store_true"); ap.add_argument("--stop-after", choices=["transcript"])
a = ap.parse_args()
out = Path(a.out).resolve(); work = Path(a.work).resolve() if a.work else out.parent / (out.stem + "_work"); work.mkdir(parents=True, exist_ok=True)
W = lambda n: str(work / n)
def run(script, *args, env=None):
    print(">>", script, flush=True)
    subprocess.run([PY, str(HERE / script)] + [str(x) for x in args], check=True, env={**os.environ, **(env or {})})
def fresh(path, *deps):                       # skip a step whose output already exists (resume after a crash or a transcript edit)
    return Path(path).exists() and all(Path(path).stat().st_mtime >= Path(d).stat().st_mtime for d in deps if Path(d).exists())

if not fresh(W("cut.mp4"), a.src): run("cut_pauses.py", a.src, W("cut.mp4"))
if not fresh(W("tr.json"), W("cut.mp4")): run("transcribe.py", W("cut.mp4"), W("tr.json"), env={"VD_LANG": a.lang})
if a.stop_after == "transcript":
    print("\nTRANSCRIPT (fix misheard words in a corrections file):")
    for i, s in enumerate(json.load(open(W("tr.json"), encoding="utf-8"))): print(f"  {i}: {s['text']}")
    sys.exit(0)
tr = W("tr.json")
if a.corrections: run("fix_transcript.py", W("tr.json"), W("trf.json"), a.corrections); tr = W("trf.json")
src = W("cut.mp4")
if not a.no_stabilize:
    if not fresh(W("stab.mp4"), W("cut.mp4")): run("stabilize.py", W("cut.mp4"), W("stab.mp4"))
    src = W("stab.mp4")
# movement is measured BEFORE stabilising (stabilising hides the shake that decides which caption style fits)
run("track_face.py", W("cut.mp4"), W("face_raw.json"))
mode = a.mode
if mode == "auto":
    import numpy as np
    f = json.load(open(W("face_raw.json"))); cx = np.array([x["x"] + x["w"] / 2 for x in f]); cy = np.array([x["y"] + x["h"] / 2 for x in f]); w = np.median([x["w"] for x in f])
    mv = float(np.hypot(np.std(cx), np.std(cy)) / w); mode = "moving" if mv > 0.35 else "static"; print(f"face movement {mv:.2f} -> {mode}")
k = [a.strength] if a.strength else []
def finish(caps, cutsfile):
    run("sound.py", caps, caps + ".events.json", cutsfile, out, env={"VD_MUSIC": a.music, **({"VD_TYPING": "1"} if a.typing_sound else {})})
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out), "-vf", "scale=-2:720", "-crf", "25", "-c:a", "aac", "-b:a", "128k", str(out.with_name(out.stem + "_preview.mp4"))], check=True)
    v, au = [float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", s, "-show_entries", "stream=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.split()[0]) for s in ("v:0", "a:0")]
    print(f"\nDONE {out}\nvideo {v:.2f}s audio {au:.2f}s", "(IN SYNC)" if abs(v - au) < 0.3 else "(WARNING: out of sync)")
if a.type == "depth":                          # warm dark grade, words behind the head, punch-in cuts, music only
    run("depth_grade.py", src, W("dg.mp4"), *(k or ["1.0"])); run("track_face.py", W("dg.mp4"), W("face_s.json"))
    run("depth.py", W("dg.mp4"), tr, W("face_s.json"), W("cut.mp4.cuts.json"), W("caps.mp4"), a.title, env={"VD_PLACES": a.places})
    json.dump([], open(W("nocuts.json"), "w"))  # no whooshes: the reference is quiet
    finish(W("caps.mp4"), W("nocuts.json")); sys.exit(0)
if a.type == "vlog": run("grade.py", src, W("look.mp4"), *(k or ["1.7"])); run("track_face.py", W("look.mp4"), W("face_s.json"))
elif a.type == "royal": run("royal.py", src, W("look.mp4"), *(k or ["1.0"])); run("track_face.py", W("look.mp4"), W("face_s.json"))
else:
    run("track_face.py", src, W("face_s.json")); run("power.py", src, W("pow.mp4"), *(k or ["1.0"])); run("spot.py", W("pow.mp4"), W("face_s.json"), W("look.mp4"), "1.0")
# place words (for the snap zoom + the big sound hit) come from the transcript
sys.path.insert(0, str(HERE)); import common
PLACES = common.extra_places(a.places)
arcs, seen = [], set()
for seg in json.load(open(tr, encoding="utf-8")):
    for wd in seg["words"]:
        u = re.sub(r"[^A-Za-z]", "", wd["w"]).upper()
        if u in PLACES and u not in seen: seen.add(u); arcs.append(wd["s"])
json.dump({"arcs": arcs}, open(W("ev0.json"), "w"))
run("effects.py", W("look.mp4"), W("face_s.json"), W("cut.mp4.cuts.json"), W("ev0.json"), W("fx.mp4"))
run("track_face.py", W("fx.mp4"), W("face_fx.json"))
env = {"VD_STYLE": "royal" if a.type == "royal" else "vlog", "VD_PLACES": a.places}
run("overlays.py", W("fx.mp4"), tr, W("face_fx.json"), W("caps.mp4"), mode, env=env)
finish(W("caps.mp4"), W("cut.mp4.cuts.json"))
