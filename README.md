# YouTube MP3 Downloader

YouTube 링크를 넣으면 오디오를 고품질 MP3로 추출하는 작은 Python CLI입니다.

## 준비

Python 3.8+와 FFmpeg가 필요합니다.

```bash
python3 -m pip install -r requirements.txt
# Ubuntu/Debian 예시
sudo apt-get install ffmpeg
```

## 사용법

```bash
python3 download_youtube_mp3.py "https://youtu.be/VIDEO_ID"
```

기본 출력 폴더는 `downloads/`입니다. 바꾸려면:

```bash
python3 download_youtube_mp3.py "https://youtu.be/VIDEO_ID" --output-dir songs
```

또는 모듈로 실행할 수 있습니다.

```bash
python3 -m src.inst_downloader "https://youtu.be/VIDEO_ID"
```

## 참고

- 내부적으로 `yt-dlp`와 FFmpeg를 사용합니다.
- 본인이 권리를 가진 음원이나 허가된 콘텐츠에 사용하세요.

---

# Inst Maker GUI

GUI 앱도 추가했습니다. 자세한 사용법은 `INST_MAKER_README.md`를 보세요.

Linux 실행:

```bash
source .venvs/bs-roformer/bin/activate
python run_inst_maker.py
```

Windows EXE 빌드:

```powershell
.\build\build_windows.ps1
```
