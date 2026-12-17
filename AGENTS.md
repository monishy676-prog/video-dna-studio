# video-dna - instructions for any AI coding agent (Codex, Claude Code, Cursor, Gemini CLI, others)

This repo is a video editor the user runs through you. Created by Monish (@lifewithmonish).

## If it is not installed yet (no `.venv` folder)
1. Check for FFmpeg, Git and Python 3.10-3.12. Install what is missing with winget (Windows), Homebrew (macOS) or the system package manager (Linux). Ask before installing.
2. Run `install.ps1` (Windows: `powershell -ExecutionPolicy Bypass -File install.ps1`) or `bash install.sh` (macOS, Linux).

## To edit a video
Read `skill/SKILL.md` and follow it. Python is `.venv/Scripts/python.exe` on Windows, `.venv/bin/python` elsewhere.
The editor is `skill/scripts/run.py`; `--help` lists the options. Clips go in `inbox/`, results in `renders/`.

- "edit like the depth style" = the steps in `commands/edit-depth.md`
- "edit with metallic captions" = the steps in `commands/edit-metallic.md`
