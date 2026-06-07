from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


def app_root() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class AppSettings:
    app_dir: Path
    output_dir: Path
    model_preset: str = 'instrumental_clean'
    output_format: str = 'MP3'
    mp3_bitrate: str = '320k'
    keep_intermediate: bool = False

    @classmethod
    def defaults(cls) -> 'AppSettings':
        root = app_root()
        return cls(app_dir=root, output_dir=root / 'outputs')

    @property
    def tools_dir(self) -> Path:
        return self.app_dir / '.tools'

    @property
    def work_dir(self) -> Path:
        return self.app_dir / 'work'

    @property
    def download_dir(self) -> Path:
        return self.app_dir / 'downloads'

    @property
    def model_dir(self) -> Path:
        return self.app_dir / 'models' / 'audio-separator'

    @property
    def venv_dir(self) -> Path:
        return self.app_dir / '.venvs' / 'bs-roformer'

    @property
    def ffmpeg_bin(self) -> Path:
        if os.name == 'nt':
            bundled = self.tools_dir / 'ffmpeg.exe'
        else:
            bundled = self.tools_dir / 'ffmpeg'
        return bundled if bundled.exists() else Path('ffmpeg')

    @property
    def ytdlp_bin(self) -> Path:
        if os.name == 'nt':
            bundled = self.tools_dir / 'yt-dlp.exe'
        else:
            bundled = self.tools_dir / 'yt-dlp'
        return bundled if bundled.exists() else Path('yt-dlp')

    @property
    def audio_separator_bin(self) -> Path:
        if os.name == 'nt':
            bundled = self.venv_dir / 'Scripts' / 'audio-separator.exe'
        else:
            bundled = self.venv_dir / 'bin' / 'audio-separator'
        return bundled if bundled.exists() else Path('audio-separator')
