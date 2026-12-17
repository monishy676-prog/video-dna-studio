"""ROYAL look (rich / vintage / bold). Usage: royal.py in.mp4 out.mp4 [strength=1.0]
Not for normal vlogs - see SKILL.md 'Video types'. Recipe: denoise + exposure lift, faded-gold vintage blacks, deep burgundy/emerald
split-tone, golden warm highlights, rich saturation, soft halation glow, heavy vignette, film grain."""
import re, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "fps=2,signalstats", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
ys = sorted(float(x) for x in re.findall(r"YAVG:([\d.]+)", log)) or [100.0]; y = ys[len(ys) // 2] / 255
gamma = 1 + (min(max((0.44 / max(y, 0.05)) ** 0.5, 1.0), 1.5) - 1)
base = ",".join([
    "hqdn3d=4:3:8:6",
    f"eq=gamma={gamma:.3f}:contrast={1 + .12 * k:.3f}:saturation={1 + .18 * k:.3f}",
    f"curves=all='0/{.045 * k:.3f} 0.2/{0.2 - .03 * k:.3f} 0.5/{0.5 + .01 * k:.3f} 0.8/{0.8 + .03 * k:.3f} 1/{1 - .03 * k:.3f}'",   # faded vintage blacks + contrast
    f"colorbalance=rs={.025 * k:.3f}:gs={.0 * k:.3f}:bs={.01 * k:.3f}:rm={.05 * k:.3f}:gm={.02 * k:.3f}:bm={-.05 * k:.3f}:rh={.08 * k:.3f}:gh={.06 * k:.3f}:bh={-.10 * k:.3f}",  # burgundy-violet shadows, gold mids and highlights
    f"vibrance=intensity={.35 * k:.2f}",
    "unsharp=5:5:0.5:5:5:0",
])
fc = (f"[0:v]{base},split[a][b];[b]gblur=sigma=22,eq=brightness=-0.04:saturation=1.3[g];"
      f"[a][g]blend=all_mode=screen:all_opacity={.28 * k:.2f},vignette=a={0.6 * k:.2f}:mode=forward,noise=alls={int(8 * k)}:allf=t[v]")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter_complex", fc, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
