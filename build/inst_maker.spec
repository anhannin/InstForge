# PyInstaller spec for Inst Maker.
# Build on Windows for a Windows .exe:
#   .\.venvs\inst-maker\Scripts\pyinstaller.exe build\inst_maker.spec --clean --noconfirm

from pathlib import Path
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

ROOT = Path.cwd()

hiddenimports = []
hiddenimports += collect_submodules('inst_maker_app')
hiddenimports += collect_submodules('audio_separator')

# Keep model files outside the exe if present; users can also download on first run.
datas = []
for rel in ['models/audio-separator', '.tools']:
    path = ROOT / rel
    if path.exists():
        datas.append((str(path), rel))

block_cipher = None

a = Analysis(
    ['run_inst_maker.py'],
    pathex=[str(ROOT)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='InstMaker',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='InstMaker',
)
