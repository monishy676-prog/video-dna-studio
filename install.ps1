# Installs video-dna on this laptop. Run from the repo folder: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Error "FFmpeg not found. Run: winget install Gyan.FFmpeg  (then open a new terminal)"; exit 1 }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Write-Error "Python not found. Install Python 3.12 from python.org (tick 'Add to PATH')"; exit 1 }
python -m venv "$repo\.venv"
& "$repo\.venv\Scripts\python.exe" -m pip install -q --upgrade pip
& "$repo\.venv\Scripts\python.exe" -m pip install -q -r "$repo\skill\requirements.txt"
foreach ($d in "inbox", "renders") { New-Item -ItemType Directory -Force "$repo\$d" | Out-Null }
Set-Content -Path "$repo\skill\REPO_PATH.txt" -Value $repo -Encoding ascii
$skills = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force $skills | Out-Null
$link = Join-Path $skills "video-dna"
if (Test-Path $link) { cmd /c rmdir "$link" 2>$null }
New-Item -ItemType Junction -Path $link -Target "$repo\skill" | Out-Null
$cmds = Join-Path $env:USERPROFILE ".claude\commands"
New-Item -ItemType Directory -Force $cmds | Out-Null
Get-ChildItem "$repo\commands\*.md" | ForEach-Object {
    $text = (Get-Content $_.FullName -Raw -Encoding UTF8).Replace("{{REPO}}", $repo)
    [IO.File]::WriteAllText((Join-Path $cmds $_.Name), $text)
}
Write-Host "video-dna by Monish (@lifewithmonish) - tag me if you post something made with it."
Write-Host "Installed. Skill linked at $link. Restart Claude Code, then type /edit-depth yourclip.mov or /edit-metallic yourclip.mov"
