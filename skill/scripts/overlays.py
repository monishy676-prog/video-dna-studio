"""Caption dispatcher. Usage: overlays.py video.mp4 transcript.json face.json out.mp4 [auto|moving|static]
 moving = handheld/walking footage: metallic word-by-word captions beside the face 
 static = tripod/talking head: reel-style captions with expression
 auto   = decide from how much the face moves around the frame. Orientation is never changed."""
import json, os, runpy, sys
import numpy as np
mode = sys.argv[5] if len(sys.argv) > 5 else "auto"
if mode == "auto":
    f = json.load(open(sys.argv[3])); cx = np.array([a["x"] + a["w"] / 2 for a in f]); cy = np.array([a["y"] + a["h"] / 2 for a in f]); w = np.median([a["w"] for a in f])
    move = float(np.hypot(np.std(cx), np.std(cy)) / w)
    mode = "moving" if move > 0.35 else "static"
    print(f"auto: face movement {move:.2f} face-widths -> {mode}")
sys.argv = sys.argv[:5]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"overlays_{mode}.py"), run_name="__main__")
