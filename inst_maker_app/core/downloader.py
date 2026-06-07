from __future__ import annotations

import re
import subprocess
from pathlib import Path
from urllib.parse import urlparse


def safe_filename(name: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', ' ', name)
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    return (cleaned[:160] or 'audio')


def is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)


def build_ytdlp_command(ytdlp_bin: Path, ffmpeg_bin: Path, url: str, output_template: Path) -> list[str]:
    return [
        str(ytdlp_bin),
        '-x',
        '--audio-format',
        'mp3',
        '--audio-quality',
        '0',
        '--ffmpeg-location',
        str(ffmpeg_bin),
        '-o',
        str(output_template),
        url,
    ]


def fetch_title(ytdlp_bin: Path, url: str) -> str:
    result = subprocess.run(
        [str(ytdlp_bin), '--no-warnings', '--print', '%(title)s', url],
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        return 'youtube audio'
    return safe_filename((result.stdout.splitlines() or ['youtube audio'])[0])
