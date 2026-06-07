# YouTube MP3 Downloader Design

## Goal
Build a small local CLI program that accepts a YouTube URL and extracts the audio as a high-quality MP3 file.

## Recommended approach
Use Python as a thin, testable wrapper around `yt-dlp` and FFmpeg. `yt-dlp` handles YouTube extraction reliably, and FFmpeg performs MP3 conversion. This avoids reimplementing fragile YouTube parsing logic.

## Alternatives considered
1. Direct `pytube`/custom downloader: simpler dependency shape, but less reliable when YouTube changes.
2. Shell script only: shortest, but poor validation, testing, and error messages.
3. Python wrapper around `yt-dlp`: recommended because it is easy to test, automate, and extend later for instrumental extraction.

## Architecture
- `src/inst_downloader/youtube_mp3.py`: URL validation, dependency checks, command construction, subprocess execution.
- `src/inst_downloader/__main__.py`: `python -m inst_downloader` entry point.
- `download_youtube_mp3.py`: convenience script from repository root.
- `tests/test_youtube_mp3.py`: behavior tests with subprocess calls mocked.

## Data flow
User URL -> validate HTTP/YouTube-ish URL -> ensure FFmpeg is installed -> run `python -m yt_dlp -x --audio-format mp3 --audio-quality 0 ...` -> save under `downloads/%(title)s.%(ext)s`.

## Error handling
- Reject non-HTTP URLs before running tools.
- Report missing FFmpeg with install guidance.
- Convert `yt-dlp` failures into a clear `DownloadError`.

## Testing
Use standard-library `unittest` and mocks. Tests verify command construction, invalid URL rejection, missing FFmpeg behavior, output directory creation, and CLI argument handling.
