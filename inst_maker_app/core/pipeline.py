from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from .config import AppSettings
from .converter import build_ffmpeg_convert_command, build_ffmpeg_wav_command, extension_for_format
from .downloader import build_ytdlp_command, fetch_title, is_url, safe_filename
from .runner import run_command
from .separator import build_separator_command

Progress = Optional[Callable[[str], None]]


@dataclass(frozen=True)
class JobRequest:
    source_type: str  # 'url' or 'file'
    source: str
    title: str = ''


class InstPipeline:
    def __init__(self, settings: AppSettings):
        self.settings = settings

    def _ensure_dirs(self) -> None:
        for directory in [self.settings.output_dir, self.settings.work_dir, self.settings.download_dir, self.settings.model_dir]:
            directory.mkdir(parents=True, exist_ok=True)

    def _resolve_source(self, request: JobRequest, progress: Progress) -> tuple[Path, str]:
        if request.source_type == 'url':
            if not is_url(request.source):
                raise ValueError('YouTube 링크는 http(s) URL이어야 합니다.')
            title = safe_filename(request.title) if request.title.strip() else fetch_title(self.settings.ytdlp_bin, request.source)
            if progress:
                progress(f'YouTube 오디오 다운로드: {title}')
            output_template = self.settings.download_dir / f'{title}.%(ext)s'
            run_command(build_ytdlp_command(self.settings.ytdlp_bin, self.settings.ffmpeg_bin, request.source, output_template), progress)
            return self.settings.download_dir / f'{title}.mp3', title

        source = Path(request.source).expanduser().resolve()
        if not source.exists():
            raise FileNotFoundError(source)
        title = safe_filename(request.title) if request.title.strip() else safe_filename(source.stem)
        return source, title

    def run(self, request: JobRequest, progress: Progress = None) -> Path:
        self._ensure_dirs()
        source_audio, title = self._resolve_source(request, progress)

        input_wav = self.settings.work_dir / f'{title}.input.wav'
        if progress:
            progress('입력 오디오를 48kHz WAV로 변환 중...')
        run_command(build_ffmpeg_wav_command(self.settings.ffmpeg_bin, source_audio, input_wav), progress)

        sep_dir = self.settings.work_dir / f'{title}.separated'
        sep_dir.mkdir(parents=True, exist_ok=True)
        sep_name = f'{title} inst best'
        if progress:
            progress(f'로컬 AI 모델로 inst 분리 중: {self.settings.model_preset}')
        run_command(
            build_separator_command(
                self.settings.audio_separator_bin,
                input_wav,
                self.settings.model_dir,
                sep_dir,
                self.settings.model_preset,
                sep_name,
            ),
            progress,
        )

        inst_flac = sep_dir / f'{sep_name}.flac'
        if not inst_flac.exists():
            candidates = sorted(sep_dir.glob('*.flac'))
            if not candidates:
                raise FileNotFoundError(f'분리 결과 FLAC을 찾을 수 없습니다: {sep_dir}')
            inst_flac = candidates[-1]

        final_ext = extension_for_format(self.settings.output_format)
        final_path = self.settings.output_dir / f'{title} inst{final_ext}'
        if progress:
            progress(f'최종 파일 변환 중: {self.settings.output_format} {self.settings.mp3_bitrate if self.settings.output_format.upper() == "MP3" else ""}'.strip())
        run_command(build_ffmpeg_convert_command(self.settings.ffmpeg_bin, inst_flac, final_path, self.settings.output_format, self.settings.mp3_bitrate), progress)

        if not self.settings.keep_intermediate:
            # Keep downloads/models. Remove transient WAV and separated temp only.
            try:
                input_wav.unlink(missing_ok=True)
                shutil.rmtree(sep_dir, ignore_errors=True)
            except Exception:
                pass
        if progress:
            progress(f'완료: {final_path}')
        return final_path
