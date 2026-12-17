# Set up video-dna

## What you need
- **Windows 10/11, macOS or Linux** on a 64-bit Intel/AMD PC or a Mac. Not supported: Chromebooks, phones, Windows-on-ARM and Linux-on-ARM.
- About **4 GB free disk space** and internet for the first run.
- An AI tool that can run commands on your computer (**Claude Code, Codex, Gemini CLI, Cursor** and the like), or none: it also runs by itself.
  A chat website alone cannot run it.
- **No connectors, no MCP servers, no API keys** for the editor.

## Easiest way: let your AI do it
Paste this into your AI tool:

> Clone https://github.com/monishy676-prog/video-dna-studio into a video-dna folder in my home folder, read its AGENTS.md,
> and set it up on this computer. Ask me before installing anything.

## Or by hand

**Windows (PowerShell)**
```powershell
winget install Git.Git Python.Python.3.12 Gyan.FFmpeg
```
Open a new PowerShell, then:
```powershell
git clone https://github.com/monishy676-prog/video-dna-studio "$HOME\video-dna"
```
```powershell
cd "$HOME\video-dna"; powershell -ExecutionPolicy Bypass -File install.ps1
```

**macOS** (needs [Homebrew](https://brew.sh))
```bash
brew install git python@3.12 ffmpeg
git clone https://github.com/monishy676-prog/video-dna-studio ~/video-dna
cd ~/video-dna && bash install.sh
```

**Linux (Ubuntu/Debian)**
```bash
sudo apt install git ffmpeg python3 python3-venv fonts-liberation
git clone https://github.com/monishy676-prog/video-dna-studio ~/video-dna
cd ~/video-dna && bash install.sh
```
If your Linux ships Python 3.13 or newer, install Python 3.12 first.

## Use it
Put a clip in the `inbox` folder, then:

| Tool | What to type |
|---|---|
| Claude Code | `/edit-depth clip.mov Which city is\|next?` or `/edit-metallic clip.mov Dubai,Paris` |
| Codex | open the `video-dna` folder and say "edit inbox/clip.mov in the depth style, title: ..." (or `/prompts:edit-depth`) |
| Any other AI | open the `video-dna` folder and say the same |
| No AI | `.venv/bin/python skill/scripts/run.py --type depth --in inbox/clip.mov --out renders/clip.mp4 --title "Which city is\|next?"` (Windows: `.venv\Scripts\python.exe`) |

## Good to know
- Speaking English? Add `--lang english`, or just tell your AI the video is in English.
- The first edit downloads the speech model (about 1.5 GB), once. A 40 second clip takes about 10-15 minutes without a graphics card.
- On Mac and Linux the fonts differ a little from Windows. If your FFmpeg has no stabiliser (vidstab), that step is skipped.
- **Filming:** talk to the camera, chest up, with a little room left and right of your head.
- Update later: `git pull`, then run the installer again.
