from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QToolButton

from serpentine3d.app import MainWindow


def test_panel_menu_hides_and_restores_each_area(_qapp):
    window = MainWindow()
    try:
        window.setUpdatesEnabled(False)
        window.show()
        _qapp.processEvents()
        menu = window.findChild(QToolButton, "panelsButton").menu()
        menu.aboutToShow.emit()
        for action in menu.actions():
            action.trigger()
            assert not action.isChecked()
        assert all(dock.isHidden() for dock in window._panel_docks)
        assert not window.capsule.shown
        assert window._cmd_dock.isHidden()
        for action in menu.actions():
            action.trigger()
            assert action.isChecked()
        assert all(dock.isVisible() for dock in window._panel_docks)
        assert window.capsule.shown and window._cmd_dock.isVisible()
    finally:
        window.close()


def test_double_click_collapses_dock_contents(_qapp):
    window = MainWindow()
    try:
        for dock in window._panel_docks:
            title = dock.titleBarWidget()
            initial_height = dock.widget().maximumHeight()
            QTest.mouseDClick(title, Qt.MouseButton.LeftButton)
            assert title.collapsed and dock.widget().maximumHeight() == 0
            QTest.mouseDClick(title, Qt.MouseButton.LeftButton)
            assert not title.collapsed
            assert dock.widget().maximumHeight() == initial_height
    finally:
        window.close()


def test_toolbar_position_and_density_are_kept(_qapp):
    first = MainWindow()
    try:
        first.capsule.set_position("right", 0.72)
        first.capsule.set_density("expanded")
    finally:
        first.close()
    second = MainWindow()
    try:
        assert second.capsule.edge == "right"
        assert second.capsule.offset == 0.72
        assert second.capsule.density == "expanded"
    finally:
        second.close()
