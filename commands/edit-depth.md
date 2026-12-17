---
description: Edit a clip in the depth style (words behind your head, hook title on top)
argument-hint: <clip name> [hook title]
---
Edit my video with the video-dna skill, type `depth`. Input: $ARGUMENTS

- Repo: `{{REPO}}`. Python: `{{PY}}`. A clip name without a path is in `inbox/`. No clip given: use the newest file in `inbox/`.
- If I speak English, add `--lang english` to every `run.py` call; for Hindi/English mix leave it out.
- Follow `skill/SKILL.md`: run `run.py --stop-after transcript`, correct misheard words, ask me only about ones you cannot work out.
- Text after the clip name is the hook title. If none, suggest one and ask. The part after `|` is written in script, e.g. "Which city is|next?".
- Full run: `run.py --type depth --in <clip> --out renders/<name>-depth.mp4 --corrections <file> --title "<hook>" [--places "A,B"]`
- Check it says IN SYNC, look at a few frames, then send me the `_preview.mp4`. Never post it anywhere.
