# Set up video-dna

Edit your own videos with Claude: cut pauses, grade, Hinglish captions, sound effects, one command.

## What you need
- A **Windows 10/11** PC. Mac and Linux are not supported yet (the captions use Windows fonts).
- **Claude Code** (the Code tab in the Claude desktop app, or the terminal). This needs a paid Claude plan.
- About **4 GB free disk space** and internet for the first run.
- **No connectors, no MCP servers, no API keys.** Everything runs on your own PC and your videos are not uploaded by the editor.
  (Claude itself sees the transcript and a few still frames while it checks the edit.)

## Easiest way: let Claude do it
Open Claude Code and paste this:

> Set up the video-dna editor on this Windows PC. Install anything missing from this list with winget: Git (Git.Git),
> Python 3.12 (Python.Python.3.12), FFmpeg (Gyan.FFmpeg). Then clone
> https://github.com/monishy676-prog/video-dna-studio into a video-dna folder in my user folder, run `install.ps1` from it with
> `powershell -ExecutionPolicy Bypass -File install.ps1`, and tell me when to restart you.

Approve the steps when Claude asks.

## Or do it by hand (PowerShell)
```powershell
winget install Git.Git Python.Python.3.12 Gyan.FFmpeg
```
Close PowerShell, open it again, then:
```powershell
git clone https://github.com/monishy676-prog/video-dna-studio "$HOME\video-dna"
```
```powershell
cd "$HOME\video-dna"; powershell -ExecutionPolicy Bypass -File install.ps1
```
Restart Claude Code.

## Use it
Put a clip in the `inbox` folder of `video-dna`, then type in Claude Code:

- `/edit-depth clip.mov Which city is|next?` : words behind your head, hook title on top (part after `|` is in script).
- `/edit-metallic clip.mov Dubai,Paris` : dark look with metallic captions, the listed places get highlighted.

Claude shows you the transcript if words are unclear, renders into `renders`, and sends you a preview. Nothing is posted anywhere.

## Good to know
- The first edit downloads the speech model (about 1.5 GB), once. A 40 second clip takes about 10-15 minutes on a laptop without a graphics card.
- **Filming:** talk to the camera, chest up, with a little room left and right of your head.
- Installed for you by `install.ps1`: the Python libraries (OpenCV, faster-whisper, MediaPipe, Pillow, NumPy), the skill and the two commands.
  The music beat and sound effects are made by the code itself.
- Update later: `git pull`, then run `install.ps1` again.
- Stuck? Paste the error into Claude.
