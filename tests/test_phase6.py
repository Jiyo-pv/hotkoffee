import tomllib
from pathlib import Path

import hotkoffee as hk
import webview


def test_phase6_desktop():
    # Verify desktop module imports and pywebview integration
    from hotkoffee.renderers.web.desktop import run_desktop
    assert callable(run_desktop)
    print("Phase 6 Desktop wrapper test PASSED!")


def test_desktop_extra_includes_qt_backend():
    pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
    data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
    desktop = data["project"]["optional-dependencies"]["desktop"]

    assert any("pywebview" in dep.lower() for dep in desktop)
    assert any("qtpy" in dep.lower() for dep in desktop)
    assert any("pyqt6" in dep.lower() for dep in desktop)


if __name__ == "__main__":
    test_phase6_desktop()
    test_desktop_extra_includes_qt_backend()
