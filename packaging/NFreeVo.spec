# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec, single-file build (onefile). Run from the project root:
#   pyinstaller packaging/NFreeVo.spec --noconfirm --clean
from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).parent          # SPECPATH is provided by PyInstaller
SRC = ROOT / "src"
PKG = SRC / "qdapp"

# Files the code reads through __file__: icons/logo, SQL migrations, resources.
datas = [
    (str(PKG / "assets"), "qdapp/assets"),
    (str(PKG / "db" / "migrations"), "qdapp/db/migrations"),
    (str(PKG / "resources"), "qdapp/resources"),
]
binaries = []
hiddenimports = []

# Optional importers/exporters are imported lazily, so collect them explicitly.
for package in ("pypdfium2", "pypdfium2_raw", "docx", "openpyxl"):
    try:
        pkg_datas, pkg_binaries, pkg_hidden = collect_all(package)
    except Exception as exc:  # package not installed: the feature is skipped at runtime
        print(f"[spec] skip {package}: {exc}")
        continue
    datas += pkg_datas
    binaries += pkg_binaries
    hiddenimports += pkg_hidden

a = Analysis(
    [str(ROOT / "packaging" / "run_nfreevo.py")],
    pathex=[str(SRC)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "pytest", "pytestqt", "_pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)

# One-file build: binaries and data are packed into the exe and unpacked to a
# temporary folder at each launch, so there is no COLLECT step.
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="NFreeVo",
    console=False,                    # windowed app, no terminal
    icon=str(PKG / "assets" / "nfreevo.ico"),
    upx=False,                        # UPX raises antivirus false positives
)
