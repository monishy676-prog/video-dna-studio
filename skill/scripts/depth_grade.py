"""Warm, dark, soft grade of the 'depth' look. Usage: depth_grade.py in.mp4 out.mp4 [strength=1.0]"""
import subprocess, sys
src, dst = sys.argv[1:3]; k = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
import numpy as np
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vf", "fps=1,scale=160:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
luma = max(float(np.median(np.frombuffer(raw, np.uint8))) / 255, 0.03)
gamma = float(np.clip(np.log(luma) / np.log(0.36), 1.02, 1.25))   # dark/night clips get lifted more; never darken
print(f"median luma {luma:.2f} -> gamma {gamma:.2f}")
vf = (f"hqdn3d=2:1.5:4:3,eq=gamma={1 + (gamma - 1) / k:.3f}:contrast={1 + 0.04 * k:.3f}:saturation={1 - 0.14 * k:.3f},"
      "curves=all='0/0.008 0.25/0.235 0.55/0.565 0.8/0.80 1/0.96',"
      f"colorbalance=rs={0.02 * k:.3f}:bs={-0.015 * k:.3f}:rm={0.04 * k:.3f}:gm={0.01 * k:.3f}:bm={-0.032 * k:.3f}:rh={0.035 * k:.3f}:bh={-0.045 * k:.3f},"
      "unsharp=5:5:0.5,vignette=PI/6,noise=alls=3:allf=t")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], check=True)
