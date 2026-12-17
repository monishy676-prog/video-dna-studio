---
name: video-dna
description: Edit raw talking-head, vlog or travel clips (landscape or vertical) into Reels/Shorts - cuts dead air, stabilises, grades (vlog, royal, power or depth look), Hinglish captions, punch-ins and sound design in one command. Created by Monish (@lifewithmonish).
---
# video-dna - by Monish (@lifewithmonish)

## How to use
1. Repo path is in `REPO_PATH.txt` next to this file; python is `<repo>\.venv\Scripts\python.exe`.
2. Ask which look: `depth`, `power`, `royal` or `vlog`.
3. `run.py --type <look> --in <clip> --out <repo>\renders\<name>.mp4 --stop-after transcript`
4. Read the transcript, write corrections `{"<segment index>": "fixed line"}` for misheard words; ask only about ones you cannot work out.
5. Run again without `--stop-after`, adding `--corrections <file>`. Check it prints IN SYNC, look at a few frames, send the `_preview.mp4`.
6. You cannot hear the audio: tell the user to check it on a phone speaker. Never post or schedule anything for them.

## Looks
- `depth`: warm and dark, small words split around the head and drawn BEHIND the person, hook title always on top
  (`--title "Which city is|next?"`, text after `|` in script), punch-in cuts, one white flash, beat plus paired sound effects.
- `power`: dark, low-key authority look with a face spotlight. Add `--mode moving` for metallic captions.
- `royal`: rich, bold, vintage. `vlog`: natural, bright everyday grade.

## Options
`--lang english` for English speech (default is Hinglish), `--places "A,B"` (highlight words; permanent list in `places.txt`), `--strength k`, `--typing-sound`, `--mode auto|moving|static`, `--no-stabilize`.

## Rules
- Never change orientation unless asked. Cut pauses over 0.6 s down to about 0.5 s.
- Keep captions off the face. Sound effects are felt, not heard.

## Limits
Windows only. Captions work in English (`--lang english`) and Hinglish. Face detection on vertical clips misses some frames.
