"""Download a YouTube URL's audio track as a high-quality MP3 file."""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional, Sequence
from urllib.parse import urlparse


class DownloadError(RuntimeError):
    """Raised when audio download or conversion cannot be completed."""


def _validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("YouTube URL must be an http(s) URL")


def _require_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise DownloadError(
            "FFmpeg is required to convert audio to MP3. Install ffmpeg and try again."
        )


def _require_yt_dlp() -> None:
    if importlib.util.find_spec("yt_dlp") is None:
        raise DownloadError(
            "yt-dlp is required. Install it with: python3 -m pip install -r requirements.txt"
        )


def build_yt_dlp_command(url: str, output_dir: Path) -> list[str]:
    """Build the yt-dlp command used for high-quality MP3 extraction."""
    output_template = output_dir / "%(title)s.%(ext)s"
    return [
        sys.executable,
        "-m",
        "yt_dlp",
        "-x",
        "--audio-format",
        "mp3",
        "--audio-quality",
        "0",
        "-o",
        str(output_template),
        url,
    ]


def download_mp3(url: str, output_dir: Optional[Path] = None) -> Path:
    """Download ``url`` as an MP3 and return the output directory path."""
    _validate_url(url)
    _require_ffmpeg()
    _require_yt_dlp()

    target_dir = Path("downloads") if output_dir is None else Path(output_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    command = build_yt_dlp_command(url, target_dir)
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode != 0:
        message = (result.stderr or result.stdout or "yt-dlp failed").strip()
        raise DownloadError(message)
    return target_dir


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Download a YouTube link's audio as a high-quality MP3 file."
    )
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "--output-dir",
        default="downloads",
        type=Path,
        help="Directory for the MP3 output (default: downloads)",
    )
    args = parser.parse_args(argv)

    try:
        output_dir = download_mp3(args.url, args.output_dir)
    except (ValueError, DownloadError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"MP3 saved in: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
