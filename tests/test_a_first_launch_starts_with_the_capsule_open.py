"""A first launch opens the floating toolbar and remembers its settings."""

import json

import pytest
from PySide6.QtWidgets import QLabel


@pytest.fixture
def windows(tmp_path, monkeypatch, _qapp):
    monkeypatch.setenv("SERP3D_CONFIG", str(tmp_path / "settings.json"))
    monkeypatch.setenv("SERP3D_NO_RECOVER", "1")
    monkeypatch.setenv("SERP3D_AUTOSAVE_DIR", str(tmp_path / "autosave"))
    opened = []

    def open_window():
        from serpentine3d.app import MainWindow
        window = MainWindow()
        opened.append(window)
        window.setUpdatesEnabled(False)
        window.show()
        _qapp.processEvents()
        return window

    yield open_window
    for window in opened:
        window.processor.cancel()
        window.mark_saved()
        window.close()


def _stored(tmp_path) -> dict:
    return json.loads((tmp_path / "settings.json").read_text())


def _close(window):
    window.mark_saved()
    window.close()


def test_a_first_launch_has_the_toolbar_open(windows, tmp_path):
    window = windows()
    assert window.first_launch
    assert window.capsule.mode == "open"
    assert _stored(tmp_path)["capsule"]["mode"] == "open", "kept at once"


def test_the_second_launch_keeps_the_first_ones_choice(windows):
    _close(windows())
    again = windows()
    assert not again.first_launch
    assert again.capsule.mode == "open"


def test_an_earlier_version_without_toolbar_settings_opens_it(windows, tmp_path):
    _close(windows())
    stored = _stored(tmp_path)
    del stored["capsule"]
    (tmp_path / "settings.json").write_text(json.dumps(stored))
    upgraded = windows()
    assert not upgraded.first_launch
    assert upgraded.capsule.mode == "open"


def test_a_way_of_showing_you_chose_is_kept(windows, tmp_path):
    _close(windows())
    stored = _stored(tmp_path)
    stored["capsule"]["mode"] = "auto"
    (tmp_path / "settings.json").write_text(json.dumps(stored))
    assert windows().capsule.mode == "auto"


def _hints(dialog) -> list[str]:
    return [label.text() for label in dialog.findChildren(QLabel)
            if label.objectName() == "toolsHint"]


def test_the_welcome_screen_points_to_the_floating_toolbar(windows):
    from serpentine3d.ui.welcome import WelcomeScreen
    hint, = _hints(WelcomeScreen(windows()))
    assert "floating toolbar" in hint and "+" in hint
