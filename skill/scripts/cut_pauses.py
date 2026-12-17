"""Step 1 of the edit: cut dead air. Usage: cut_pauses.py in.mov out.mp4 [min_pause=0.6] [keep=0.25] [noise_db=-32]
Needs only Python + FFmpeg. Silences longer than min_pause are shortened to `keep` seconds on each side."""
import re, subprocess, sys

src, dst = sys.argv[1], sys.argv[2]
min_pause = float(sys.argv[3]) if len(sys.argv) > 3 else 0.6
keep = float(sys.argv[4]) if len(sys.argv) > 4 else 0.25
noise = sys.argv[5] if len(sys.argv) > 5 else "-32"

# phone clips are variable-frame-rate: force constant frame rate or later frame-by-frame steps drift out of sync with the audio
RATE = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", src],
                      capture_output=True, text=True).stdout.strip() or "30"
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"silencedetect=noise={noise}dB:d={min_pause}", "-f", "null", "-"],
                     capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log)
dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
segs, pos = [], 0.0
for i, s in enumerate(starts):
    e = ends[i] if i < len(ends) else dur
    a, b = pos, min(s + keep, dur)          # speech up to just after the silence starts
    if b - a > 0.15:
        segs.append((a, b))
    pos = max(e - keep, 0)
if dur - pos > 0.15:
    segs.append((pos, dur))
f = ";".join(f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}]" for i, (a, b) in enumerate(segs))
f += ";" + "".join(f"[v{i}][a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter_complex", f, "-map", "[v]", "-map", "[a]",
                "-fps_mode", "cfr", "-r", RATE, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", dst], check=True)
import json as _j, itertools as _it
_j.dump(list(_it.accumulate(b - a for a, b in segs))[:-1], open(dst + ".cuts.json", "w"))   # output times of the jump cuts
print(f"{dur:.1f}s -> {sum(b - a for a, b in segs):.1f}s, {len(segs)} segments")
