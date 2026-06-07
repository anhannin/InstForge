# Inst Maker GUI

YouTube 링크 또는 로컬 음원 파일을 넣으면 로컬 AI 모델로 instrumental(inst)을 만들고, 선택한 형식으로 저장하는 GUI 앱입니다.

## 지금 이 Linux 환경에서 실행

이미 이 폴더에는 필요한 RoFormer 모델과 로컬 도구가 일부 설치되어 있습니다.

```bash
cd /home/avees/inst
source .venvs/bs-roformer/bin/activate
python run_inst_maker.py
```

GUI에서:
1. YouTube 링크 또는 로컬 파일 선택
2. 출력 폴더 선택
3. MP3/FLAC/WAV 선택
4. MP3면 128k/192k/256k/320k 선택
5. 분리 품질 선택
6. 시작하기

## 새 Linux 환경에서 준비

```bash
cd inst
bash scripts/setup_local_env.sh
source .venvs/bs-roformer/bin/activate
python run_inst_maker.py
```

## Windows EXE 만들기

### Python을 못 찾는 경우

`py : ... 인식되지 않습니다` 또는 `python --version`이 버전 없이 `Python`만 출력되면 Python 3.11이 PATH에 제대로 잡히지 않은 상태입니다.

1. python.org에서 Python 3.11 Windows installer 64-bit를 설치하세요.
2. 설치 첫 화면에서 `Add python.exe to PATH`를 반드시 체크하세요.
3. PowerShell을 새로 열고 확인하세요:

```powershell
python --version
```

`Python 3.11.x`가 나와야 합니다.

Microsoft Store alias가 방해하면 Windows 설정 > 앱 > 고급 앱 설정 > 앱 실행 별칭에서 `python.exe`, `python3.exe` 별칭을 끄세요.


Windows에서 빌드하는 것을 권장합니다. Windows PC에 Python 3.11과 NVIDIA 드라이버가 설치되어 있어야 합니다.

PowerShell:

```powershell
cd C:\path\to\inst
Set-ExecutionPolicy -Scope Process Bypass
.\build\build_windows.ps1
```

완료 후:

```text
dist\InstMaker\InstMaker.exe
```

`dist\InstMaker` 폴더 전체를 다른 PC로 복사해서 실행합니다. 이 폴더 안에는 `.tools`와 `.venvs\bs-roformer`가 포함되어야 합니다. 단, GPU 가속을 쓰려면 해당 PC에 NVIDIA 드라이버가 필요합니다.

## 로컬 AI / 인터넷 사용

- YouTube 링크 다운로드에는 인터넷이 필요합니다.
- AI 모델은 첫 실행 또는 첫 분리 시 다운로드됩니다.
- 모델이 `models/audio-separator`에 있으면 이후 로컬 파일 분리는 인터넷 없이 가능합니다.

## 포함된 파이프라인

```text
YouTube URL 또는 로컬 음원
-> FFmpeg로 48kHz WAV 변환
-> audio-separator RoFormer 모델로 Instrumental 분리
-> MP3/FLAC/WAV 최종 변환
```

## 추천 설정

- 출력 형식: MP3
- MP3 음질: 320k
- 분리 품질: 최고품질 - RoFormer Ensemble

## 주의

- PyInstaller 결과물은 단일 작은 exe가 아니라 `dist/InstMaker` 폴더 앱입니다. PyTorch/CUDA/audio-separator 때문에 용량이 클 수 있습니다.
- 저작권/사용 허가가 있는 콘텐츠에만 사용하세요.
