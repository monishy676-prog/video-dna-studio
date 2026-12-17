"""POWER look (authority / entrepreneur / 'the one'). Usage: power.py in.mp4 out.mp4 [strength=1.0]
Research (Beverly Boy 2025 grading trends, colorist notes, PHLEARN curves): low-key = deeper shadows + subtle highlights, slightly lower
saturation, split-tone, but NOT murky or hard-contrast; the face must stay readable. Recipe: exposure set a little under target,
S-curve that keeps shadow detail, highlight roll-off, cool shadows / warm skin mids, saturation -12%, strong vignette so the eye lands on the
face, fine grain."""
import re, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "fps=2,signalstats", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
ys = sorted(float(x) for x in re.findall(r"YAVG:([\d.]+)", log)) or [100.0]; y = ys[len(ys) // 2] / 255
gamma = min(max((0.34 / max(y, 0.05)) ** 0.5, 0.9), 1.25)           # target a darker mid-grey than the vlog look, but never crush a dark clip further
f = ",".join([
    "hqdn3d=4:3:8:6",
    f"eq=gamma={gamma:.3f}:contrast={1 + .10 * k:.3f}:saturation={1 - .12 * k:.3f}",
    f"curves=all='0/{.012 * k:.3f} 0.12/{0.12 - .045 * k:.3f} 0.4/{0.4 - .05 * k:.3f} 0.7/{0.7 + .03 * k:.3f} 0.9/{0.9 - .01 * k:.3f} 1/{1 - .05 * k:.3f}'",   # deep but detailed shadows, rolled-off highlights
    f"colorbalance=bs={.06 * k:.3f}:gs={.01 * k:.3f}:rm={.03 * k:.3f}:bm={-.02 * k:.3f}:rh={.03 * k:.3f}:bh={-.02 * k:.3f}",         # cool shadows, warm skin and highlights
    "unsharp=5:5:0.55:5:5:0",
    f"vignette=a={0.75 * k:.2f}:mode=forward",
    f"noise=alls={int(5 * k)}:allf=t",
])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
print(f"median luma {y:.2f} -> gamma {gamma:.2f}")
