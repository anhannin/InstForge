$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

function Find-Python311 {
    $candidates = @()

    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $out = & py -3.11 -c "import sys; print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $out) { return @("py", "-3.11") }
        } catch {}
    }

    foreach ($name in @("python", "python3")) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd) {
            try {
                $version = & $name -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
                if ($LASTEXITCODE -eq 0 -and $version -eq "3.11") { return @($name) }
            } catch {}
        }
    }

    $known = @(
        "$env:LocalAppData\Programs\Python\Python311\python.exe",
        "$env:ProgramFiles\Python311\python.exe",
        "${env:ProgramFiles(x86)}\Python311\python.exe"
    )
    foreach ($path in $known) {
        if ($path -and (Test-Path $path)) { return @($path) }
    }

    throw @"
Python 3.11을 찾지 못했습니다.

해결 방법:
1. https://www.python.org/downloads/release/python-3119/ 에서 Windows installer (64-bit)를 설치하세요.
2. 설치 첫 화면에서 반드시 'Add python.exe to PATH'를 체크하세요.
3. PowerShell을 새로 열고 아래를 확인하세요:
   python --version
4. 다시 실행하세요:
   Set-ExecutionPolicy -Scope Process Bypass
   .\build\build_windows.ps1

참고: Microsoft Store Python alias만 켜져 있으면 'python --version'이 제대로 안 나올 수 있습니다.
Windows 설정 > 앱 > 고급 앱 설정 > 앱 실행 별칭에서 python.exe/python3.exe 별칭을 끄거나 python.org 버전을 설치하세요.
"@
}

Write-Host "[1/6] Creating Python 3.11 virtual environment"
$PythonCmd = Find-Python311
Write-Host "Using Python command: $($PythonCmd -join ' ')"
& $PythonCmd[0] @($PythonCmd[1..($PythonCmd.Count - 1)]) -m venv .venvs\bs-roformer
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
