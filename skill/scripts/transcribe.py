"""Hinglish transcript with word timestamps. Usage: transcribe.py in.mp4 out.json [model=medium] [lang=en|hi]
lang=en with a Hinglish prompt makes Whisper write Hindi in Roman letters."""
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src, dst = sys.argv[1], sys.argv[2]
model = sys.argv[3] if len(sys.argv) > 3 else "medium"
lang = sys.argv[4] if len(sys.argv) > 4 else "en"
audio = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', src, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'],
                                     capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True,
                       initial_prompt=("Hi everyone, welcome back. Today I want to show you something." if os.environ.get("VD_LANG") == "english"
                                       else "Aaj hum Stuttgart se Rome ja rahe hain. Yaar, tram lena hai, phir Milan jayenge. Hinglish vlog."))
out = [{"start": s.start, "end": s.end, "text": s.text.strip(),
        "words": [{"w": w.word.strip(), "s": w.start, "e": w.end} for w in (s.words or [])]} for s in segs]
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for s in out: print(f"[{s['start']:.1f}] {s['text']}")
