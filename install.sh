#!/usr/bin/env bash
# macOS and Linux installer. Run from the repo folder: bash install.sh
set -e
repo="$(cd "$(dirname "$0")" && pwd)"
if ! command -v ffmpeg >/dev/null; then
  echo "FFmpeg not found. macOS: brew install ffmpeg   Linux: sudo apt install ffmpeg"; exit 1
fi
pybin=""
for c in python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(not (3,10) <= sys.version_info[:2] <= (3,12))'; then pybin="$c"; break; fi
done
if [ -z "$pybin" ]; then
  echo "Python 3.10-3.12 not found. macOS: brew install python@3.12   Linux: install python3.12 and python3.12-venv"; exit 1
fi
"$pybin" -m venv "$repo/.venv"
py="$repo/.venv/bin/python"
"$py" -m pip install -q --upgrade pip
"$py" -m pip install -q -r "$repo/skill/requirements.txt"
mkdir -p "$repo/inbox" "$repo/renders"
printf '%s\n' "$repo" > "$repo/skill/REPO_PATH.txt"

add_commands() {
  mkdir -p "$1"
  for f in "$repo"/commands/*.md; do
    sed -e "s|{{REPO}}|$repo|g" -e "s|{{PY}}|$py|g" "$f" > "$1/$(basename "$f")"
  done
}
mkdir -p "$HOME/.claude/skills"
link="$HOME/.claude/skills/video-dna"
[ -L "$link" ] && rm "$link"
[ -e "$link" ] || ln -s "$repo/skill" "$link"
add_commands "$HOME/.claude/commands"
[ -d "$HOME/.codex" ] && add_commands "$HOME/.codex/prompts"
echo "video-dna by Monish (@lifewithmonish) - tag me if you post something made with it."
echo "Installed. Restart your AI tool, then use /edit-depth or /edit-metallic (see README)."
