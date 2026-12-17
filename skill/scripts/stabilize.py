"""Stabilise handheld footage (2-pass vidstab, gentle). Usage: stabilize.py in.mp4 out.mp4 [smoothing=12]
Run BEFORE grade.py. Zoom 3% hides the stabilised edges; unsharp restores crispness lost to the warp."""
import os, subprocess, sys, tempfile
src, dst = sys.argv[1], sys.argv[2]
sm = sys.argv[3] if len(sys.argv) > 3 else "12"
if "vidstabdetect" not in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout:
    import shutil; shutil.copy(src, dst); print("this FFmpeg has no vidstab filter: skipping stabilisation"); sys.exit(0)
trf = "vd_stab.trf"  # relative path: a drive-letter colon breaks the filter syntax
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", f"vidstabdetect=shakiness=5:accuracy=15:result={trf}", "-f", "null", "-"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf",
                f"vidstabtransform=input={trf}:smoothing={sm}:zoom=3:optzoom=0,unsharp=5:5:0.4:5:5:0",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
