from __future__ import annotations

from pathlib import Path


def extension_for_format(output_format: str) -> str:
    fmt = output_format.upper()
    if fmt == 'MP3':
        return '.mp3'
    if fmt == 'FLAC':
        return '.flac'
    if fmt == 'WAV':
        return '.wav'
    raise ValueError(f'Unsupported output format: {output_format}')


def build_ffmpeg_wav_command(ffmpeg_bin: Path, input_file: Path, output_file: Path) -> list[str]:
    return [str(ffmpeg_bin), '-y', '-hide_banner', '-i', str(input_file), '-ar', '48000', '-ac', '2', str(output_file)]


def build_ffmpeg_convert_command(ffmpeg_bin: Path, input_file: Path, output_file: Path, output_format: str, mp3_bitrate: str) -> list[str]:
    fmt = output_format.upper()
    base = [str(ffmpeg_bin), '-y', '-hide_banner', '-i', str(input_file)]
    if fmt == 'MP3':
        return base + ['-codec:a', 'libmp3lame', '-b:a', mp3_bitrate, str(output_file)]
    if fmt == 'FLAC':
        return base + ['-codec:a', 'flac', str(output_file)]
    if fmt == 'WAV':
        return base + ['-codec:a', 'pcm_s16le', str(output_file)]
    raise ValueError(f'Unsupported output format: {output_format}')
