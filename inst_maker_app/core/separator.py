from __future__ import annotations

import json
from pathlib import Path


def build_separator_command(
    audio_separator_bin: Path,
    input_wav: Path,
    model_dir: Path,
    output_dir: Path,
    preset: str,
    output_name: str,
) -> list[str]:
    return [
        str(audio_separator_bin),
        str(input_wav),
        '--ensemble_preset',
        preset,
        '--model_file_dir',
        str(model_dir),
        '--output_dir',
        str(output_dir),
        '--output_format',
        'FLAC',
        '--single_stem',
        'Instrumental',
        '--use_autocast',
        '--sample_rate',
        '48000',
        '--custom_output_names',
        json.dumps({'Instrumental': output_name}, ensure_ascii=False),
    ]
