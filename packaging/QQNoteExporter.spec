# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path

from PyInstaller.utils.hooks import collect_all

ROOT = Path(SPECPATH).resolve().parent
RESOURCE_DIR = ROOT / "src" / "qq_notebook_exporter" / "resources"

playwright_datas, playwright_binaries, playwright_hidden = collect_all("playwright")
docx_datas, docx_binaries, docx_hidden = collect_all("docx")

datas = [
    (str(RESOURCE_DIR / "app.png"), "qq_notebook_exporter/resources"),
    (str(RESOURCE_DIR / "app.ico"), "qq_notebook_exporter/resources"),
    *playwright_datas,
    *docx_datas,
]
binaries = [*playwright_binaries, *docx_binaries]
hiddenimports = [
    "qq_notebook_exporter.resources",
    *playwright_hidden,
    *docx_hidden,
]
KEPT_QT_TRANSLATIONS = {
    "qt_zh_cn.qm",
    "qt_en.qm",
    "qtbase_zh_cn.qm",
    "qtbase_en.qm",
}

a = Analysis(
    [str(ROOT / "src" / "qq_notebook_exporter" / "desktop" / "app.py")],
    pathex=[str(ROOT / "src")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "ruff", "tests"],
    noarchive=False,
)


def keep_qt_translation(entry):
    normalized = "/" + entry[0].replace("\\", "/").casefold()
    if "/pyside6/translations/" in normalized:
        return Path(entry[0]).name.casefold() in KEPT_QT_TRANSLATIONS
    return True


a.datas = [entry for entry in a.datas if keep_qt_translation(entry)]
a.binaries = [entry for entry in a.binaries if keep_qt_translation(entry)]
# The optional AVIF codec adds ~8 MB to the portable package. WebP remains enabled.
a.binaries = [
    entry
    for entry in a.binaries
    if not Path(entry[0]).name.casefold().startswith("_avif.")
]
external_icu_names = {"icudt78.dll", "icuuc.dll"}
a.binaries = [
    entry
    for entry in a.binaries
    if Path(entry[0]).name.casefold() not in external_icu_names
]
a.datas = [
    entry
    for entry in a.datas
    if Path(entry[0]).name.casefold() not in external_icu_names
]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="QQNoteExporter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(RESOURCE_DIR / "app.ico"),
    version=str(ROOT / "packaging" / "version_info.txt"),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="QQNoteExporter",
)
