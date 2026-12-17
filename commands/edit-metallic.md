---
description: Edit a clip in the metallic-caption style (dark power look, face spotlight)
argument-hint: <clip name> [place words]
---
Edit my video with the video-dna skill, type `power` with metallic captions. Input: $ARGUMENTS

- Repo: `{{REPO}}`. Python: `{{REPO}}\.venv\Scripts\python.exe`. A clip name without a path is in `inbox\`. No clip given: use the newest file in `inbox\`.
- Follow `skill\SKILL.md`: run `run.py --stop-after transcript`, correct misheard words, ask me only about ones you cannot work out.
- Text after the clip name is a list of place words.
- Full run: `run.py --type power --mode moving --in <clip> --out renders\<name>-metallic.mp4 --corrections <file> [--places "A,B"]`
  (`--mode moving` is what gives the metallic captions.)
- Check it says IN SYNC, look at a few frames, then send me the `_preview.mp4`. Never post it anywhere.
