"""Colour grade for phone footage. Usage: grade.py in.mp4 out.mp4 [strength=1.7]
Order (standard grading workflow): denoise -> exposure (auto, measured) -> contrast S-curve -> colour balance
(warm highlights / cool shadows, skin kept natural) -> saturation -> gentle sharpen -> light vignette.
Only FFmpeg is needed. strength 0..1.5 scales how strong the look is."""
import re, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]
k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.7
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "fps=2,signalstats", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
ys = [float(x) for x in re.findall(r"YAVG:([\d.]+)", log)] or [100.0]
ys.sort(); y = ys[len(ys) // 2] / 255                      # median brightness 0..1
gamma = 1 + (min(max((0.46 / max(y, 0.05)) ** 0.5, 1.05), 1.7) - 1) * k      # always a little lift, more for dark clips
f = ",".join([
    f"hqdn3d={2 + 2 * k:.1f}:{1.5 + 1.5 * k:.1f}:{4 + 4 * k:.1f}:{3 + 3 * k:.1f}",           # night-sensor noise (stronger at higher strength)
    f"eq=gamma={gamma:.3f}:saturation={1 + .06 * k:.3f}:contrast={1 + .06 * k:.3f}",
    f"curves=all='0/{.015 * k:.3f} 0.14/{0.14 + .035 * k:.3f} 0.5/{0.5 + .04 * k:.3f} 0.86/{0.86 + .05 * k:.3f} 1/1'",   # lifted blacks + S-curve
    f"colorbalance=bs={.04 * min(k, 1.5):.3f}:rm={.005 * k:.3f}:rh={.01 * k:.3f}",              # tiny teal in shadows; keep whites and skin natural
    f"vibrance=intensity={.30 * k:.2f}",                                                       # lifts dull colours, spares skin
    f"unsharp=13:13:{.45 * k:.2f}:13:13:0",                                                    # local contrast ("clarity")
    f"unsharp=5:5:{.55 * k:.2f}:5:5:0",                                                        # fine detail
    f"vignette=a={0.25 * k:.3f}",
])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "copy", dst], check=True)
print(f"median luma {y:.2f} -> gamma {gamma:.2f}")
