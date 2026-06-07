#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p .tools .venvs models/audio-separator
if [ ! -x .tools/uv-bin/uv ]; then
  curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="$ROOT/.tools/uv-bin" sh
fi
.tools/uv-bin/uv python install 3.11
.tools/uv-bin/uv venv --python 3.11 .venvs/bs-roformer
.tools/uv-bin/uv pip install --python .venvs/bs-roformer/bin/python torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
.tools/uv-bin/uv pip install --python .venvs/bs-roformer/bin/python -r requirements-app.txt
if [ ! -x .tools/yt-dlp ]; then
  curl -L --fail -o .tools/yt-dlp https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux
  chmod +x .tools/yt-dlp
fi
if [ ! -x .tools/ffmpeg ]; then
  if [ -x node_modules/ffmpeg-static/ffmpeg ]; then
    ln -sf "$ROOT/node_modules/ffmpeg-static/ffmpeg" .tools/ffmpeg
  else
    cat > .tools/ffmpeg <<'PYEOF'
#!/usr/bin/env python3
import os, sys
import imageio_ffmpeg
exe = imageio_ffmpeg.get_ffmpeg_exe()
os.execv(exe, [exe] + sys.argv[1:])
PYEOF
    chmod +x .tools/ffmpeg
  fi
fi
echo "Ready. Run: source .venvs/bs-roformer/bin/activate && python run_inst_maker.py"
