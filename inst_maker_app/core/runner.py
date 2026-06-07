from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence

Progress = Optional[Callable[[str], None]]


class CommandError(RuntimeError):
    pass


def run_command(command: Sequence[str], progress: Progress = None, cwd: Optional[Path] = None, env: Optional[Mapping[str, str]] = None) -> None:
    if progress:
        progress('$ ' + ' '.join(str(part) for part in command))
    process = subprocess.Popen(
        [str(part) for part in command],
        cwd=str(cwd) if cwd else None,
        env=dict(env) if env else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert process.stdout is not None
    for line in process.stdout:
        if progress:
            progress(line.rstrip())
    code = process.wait()
    if code != 0:
        raise CommandError(f'Command failed with exit code {code}: {command[0]}')
