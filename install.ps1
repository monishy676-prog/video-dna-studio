# Windows installer. Run from the repo folder: powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Error "FFmpeg not found. Run: winget install Gyan.FFmpeg  (then open a new terminal)"; exit 1 }
# the cutout library needs Python 3.10 to 3.12
$pyexe = $null
foreach ($c in @("py -3.12", "py -3.11", "py -3.10", "python")) {
    $exe, $arg = $c -split " "
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
    try { $v = & $exe $arg -c "import sys; print(sys.version_info[:2] >= (3,10) and sys.version_info[:2] <= (3,12))" 2>$null } catch { continue }
    if ($v -eq "True") { $pyexe = $exe; $pyarg = $arg; break }
}
if (-not $pyexe) { Write-Error "Python 3.10-3.12 not found. Run: winget install Python.Python.3.12"; exit 1 }
& $pyexe $pyarg -m venv "$repo\.venv"
$py = "$repo\.venv\Scripts\python.exe"
& $py -m pip install -q --upgrade pip
& $py -m pip install -q -r "$repo\skill\requirements.txt"
if ($LASTEXITCODE -ne 0) { Write-Error "Installing the Python libraries failed."; exit 1 }
foreach ($d in "inbox", "renders") { New-Item -ItemType Directory -Force "$repo\$d" | Out-Null }
Set-Content -Path "$repo\skill\REPO_PATH.txt" -Value $repo -Encoding ascii

function Add-Commands($dir) {
    New-Item -ItemType Directory -Force $dir | Out-Null
    Get-ChildItem "$repo\commands\*.md" | ForEach-Object {
        $text = (Get-Content $_.FullName -Raw -Encoding UTF8).Replace("{{REPO}}", $repo).Replace("{{PY}}", $py)
        [IO.File]::WriteAllText((Join-Path $dir $_.Name), $text)
    }
}
# Claude Code: skill + slash commands
$skills = Join-Path $env:USERPROFILE ".claude\skills"
New-Item -ItemType Directory -Force $skills | Out-Null
$link = Join-Path $skills "video-dna"
if (Test-Path $link) { cmd /c rmdir "$link" 2>$null }
New-Item -ItemType Junction -Path $link -Target "$repo\skill" | Out-Null
Add-Commands (Join-Path $env:USERPROFILE ".claude\commands")
# Codex: custom prompts, if Codex is on this PC
if (Test-Path (Join-Path $env:USERPROFILE ".codex")) { Add-Commands (Join-Path $env:USERPROFILE ".codex\prompts") }
Write-Host "video-dna by Monish (@lifewithmonish) - tag me if you post something made with it."
Write-Host "Installed. Restart your AI tool, then use /edit-depth or /edit-metallic (see README)."
