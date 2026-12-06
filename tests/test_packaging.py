from __future__ import annotations

import importlib.util
import sys
import tomllib
from pathlib import Path

import pytest

from qq_notebook_exporter import __version__

REPO_ROOT = Path(__file__).resolve().parents[1]
VERIFIER_PATH = REPO_ROOT / "packaging" / "verify_release.py"
INSTALLER_PATH = REPO_ROOT / "packaging" / "installer.iss"
SPEC_PATH = REPO_ROOT / "packaging" / "QQNoteExporter.spec"


def _load_verifier():
    spec = importlib.util.spec_from_file_location("verify_release", VERIFIER_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_release_verifier_accepts_clean_application_tree(tmp_path) -> None:
    verifier = _load_verifier()
    release = _build_release_tree(tmp_path)

    result = verifier.verify_release(release)

    assert result.file_count == 3
    assert result.total_bytes > 0


def test_release_verifier_allows_python_docx_default_template(tmp_path) -> None:
    verifier = _load_verifier()
    release = _build_release_tree(tmp_path)
    template = release / "_internal" / "docx" / "templates" / "default.docx"
    template.parent.mkdir(parents=True)
    template.write_bytes(b"library-template")

    result = verifier.verify_release(release)

    assert result.file_count == 4


@pytest.mark.parametrize(
    ("relative_path", "message"),
    [
        ("exports/note.docx", "禁止的目录"),
        ("_internal/session.log", "禁止的产物类型"),
        ("_internal/browser-profile/Cookies", "禁止的目录"),
    ],
)
def test_release_verifier_rejects_private_artifacts(
    tmp_path,
    relative_path: str,
    message: str,
) -> None:
    verifier = _load_verifier()
    release = _build_release_tree(tmp_path)
    artifact = release / relative_path
    artifact.parent.mkdir(parents=True, exist_ok=True)
    artifact.write_bytes(b"private")

    with pytest.raises(verifier.ReleaseVerificationError, match=message):
        verifier.verify_release(release)


def test_release_verifier_rejects_known_private_path_marker(tmp_path) -> None:
    verifier = _load_verifier()
    release = _build_release_tree(tmp_path)
    (release / "_internal" / "data.bin").write_bytes(b"prefix C:\\Users\\private suffix")

    with pytest.raises(verifier.ReleaseVerificationError, match="隐私路径标记"):
        verifier.verify_release(
            release,
            private_markers=("C:\\Users\\private",),
        )


def test_release_verifier_requires_application_executable(tmp_path) -> None:
    verifier = _load_verifier()
    release = tmp_path / "release"
    release.mkdir()

    with pytest.raises(verifier.ReleaseVerificationError, match="缺少发布文件"):
        verifier.verify_release(release)


def test_installer_always_allows_install_directory_selection() -> None:
    content = INSTALLER_PATH.read_text(encoding="utf-8")

    assert "DisableDirPage=no" in content
    assert "DefaultDirName={localappdata}\\Programs\\QQNoteExporter" in content


def test_release_version_metadata_is_consistent() -> None:
    metadata = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = metadata["project"]["version"]
    version_info = (REPO_ROOT / "packaging" / "version_info.txt").read_text(encoding="utf-8")
    installer = INSTALLER_PATH.read_text(encoding="utf-8")

    assert __version__ == version
    assert f"filevers=({version.replace('.', ', ')}, 0)" in version_info
    assert f"StringStruct('FileVersion', '{version}')" in version_info
    assert f'#define AppVersion "{version}"' in installer


def test_packaging_spec_limits_qt_translations_to_chinese_and_english() -> None:
    content = SPEC_PATH.read_text(encoding="utf-8")

    assert "KEPT_QT_TRANSLATIONS" in content
    assert '"qt_zh_cn.qm"' in content
    assert '"qt_en.qm"' in content
    assert '"qtbase_zh_cn.qm"' in content
    assert '"qtbase_en.qm"' in content


def test_packaging_spec_excludes_optional_avif_codec() -> None:
    content = SPEC_PATH.read_text(encoding="utf-8")

    assert 'startswith("_avif.")' in content


def _build_release_tree(tmp_path: Path) -> Path:
    release = tmp_path / "release"
    resources = release / "_internal" / "qq_notebook_exporter" / "resources"
    resources.mkdir(parents=True)
    (release / "QQNoteExporter.exe").write_bytes(b"exe")
    (resources / "app.ico").write_bytes(b"ico")
    (resources / "app.png").write_bytes(b"png")
    return release
