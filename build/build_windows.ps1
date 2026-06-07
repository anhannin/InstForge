$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "[1/6] Creating Python 3.11 virtual environment"
py -3.11 -m venv .venvs\bs-roformer
$Python = ".venvs\bs-roformer\Scripts\python.exe"

Write-Host "[2/6] Upgrading pip"
& $Python -m pip install --upgrade pip wheel setuptools

Write-Host "[3/6] Installing GPU PyTorch for CUDA 12.8"
& $Python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128

Write-Host "[4/6] Installing app dependencies"
& $Python -m pip install -r requirements-app.txt

Write-Host "[5/6] Downloading portable yt-dlp and ffmpeg"
New-Item -ItemType Directory -Force .tools | Out-Null
Invoke-WebRequest -Uri "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe" -OutFile ".tools\yt-dlp.exe"
$FfmpegZip = ".tools\ffmpeg-release-essentials.zip"
Invoke-WebRequest -Uri "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip" -OutFile $FfmpegZip
Expand-Archive -Force $FfmpegZip ".tools\ffmpeg_tmp"
$Ffmpeg = Get-ChildItem ".tools\ffmpeg_tmp" -Recurse -Filter ffmpeg.exe | Select-Object -First 1
Copy-Item $Ffmpeg.FullName ".tools\ffmpeg.exe" -Force

Write-Host "[6/6] Building EXE folder"
& ".venvs\bs-roformer\Scripts\pyinstaller.exe" "build\inst_maker.spec" --clean --noconfirm

Write-Host "Build complete: dist\InstMaker\InstMaker.exe"

Write-Host "Copying external runtime venv for audio-separator CLI"
New-Item -ItemType Directory -Force "dist\InstMaker\.venvs" | Out-Null
if (Test-Path "dist\InstMaker\.venvs\bs-roformer") { Remove-Item -Recurse -Force "dist\InstMaker\.venvs\bs-roformer" }
Copy-Item -Recurse ".venvs\bs-roformer" "dist\InstMaker\.venvs\bs-roformer"

Write-Host "Note: AI models download on first run unless models/audio-separator is pre-populated."
