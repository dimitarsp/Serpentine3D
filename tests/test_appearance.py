from PySide6.QtCore import Qt
from PySide6.QtTest import QTest

from serpentine3d.app import MainWindow
from serpentine3d.ui import theme
from serpentine3d.ui.tool_palette import ToolPalette


def _choose(win, submenu, label):
    from serpentine3d.ui.settings_dialog import SettingsDialog

    settings = SettingsDialog(win, page="Appearance")
    gallery = settings.pages.currentWidget()
    cards = gallery.theme_cards if submenu == "Theme" else gallery.layout_cards
    card = next(card for card in cards.values() if card.text() == label)
    card.click()
    assert card.isChecked()


def test_appearance_changes_live_and_survives_relaunch(_qapp):
    before = _qapp.styleSheet()
    first = MainWindow()
    try:
        first.setUpdatesEnabled(False)
        first.show()
        _qapp.processEvents()
        perspective = first.viewport
        top = first.aux_viewports[0]
        top.set_display_mode("wireframe")

        _choose(first, "Theme", "Studio")
        _choose(first, "Interface style", "Vertical")
        assert _qapp.styleSheet() != before
        assert theme.appearance(top.config).label == "Studio"
        assert first._tools_toolbar.findChild(ToolPalette).columns() == 2
        assert first._tools_toolbar.isVisibleTo(first)
        assert first.viewport is perspective
        assert top.display_mode == "wireframe" and top in first.all_viewports()
        assert not first.command_line.input.isVisibleTo(first)
    finally:
        first.close()
        _qapp.setStyleSheet(before)

    second = MainWindow()
    try:
        second.setUpdatesEnabled(False)
        second.show()
        _qapp.processEvents()
        assert theme.appearance(second.cfg).label == "Studio"
        assert second._tools_toolbar.isVisibleTo(second)
        assert not second.command_line.input.isVisibleTo(second)
        _choose(second, "Interface style", "Web")
        assert second._tools_toolbar.isHidden() and second.capsule.mode == "open"
        assert theme.appearance(second.cfg).label == "Studio"
    finally:
        second.close()


def test_a_minimized_prompt_reappears_for_command_inputs(_qapp):
    win = MainWindow()
    try:
        workspace = win.command_workspace
        workspace.prompt_toggle.click()
        assert not win.command_line.input.isVisibleTo(win)
        assert not win.command_line.echo_view.isVisibleTo(win)
        assert win.space_tabs.isVisibleTo(win) and win.osnap_bar.isVisibleTo(win)

        win.run_command("circle")
        assert win.processor.busy and win.command_line.input.isVisibleTo(win)
        assert not win.command_line.echo_view.isVisibleTo(win)
        win.processor.cancel()
        assert not win.command_line.input.isVisibleTo(win)

        QTest.keyClick(win.viewport, Qt.Key.Key_C)
        assert win.command_line.input.isVisibleTo(win)
        assert win.command_line.input.text() == "c"
    finally:
        win.close()


def test_each_view_has_a_corner_menu_without_a_docked_header(_qapp):
    win = MainWindow()
    try:
        win.setUpdatesEnabled(False)
        win.show()
        _qapp.processEvents()
        for dock in win._viewport_docks():
            title_bar = dock.titleBarWidget()
            button = title_bar.controls
            assert title_bar.maximumHeight() == 0
            assert button.isVisibleTo(dock)
            assert 0 < button.y() < 15
            assert 0 < dock.width() - button.geometry().right() < 15
            assert button.geometry().intersects(dock.widget().geometry())
    finally:
        win.close()


def test_rhino_quad_order_and_click_preferences(_qapp):
    win = MainWindow()
    try:
        win.setUpdatesEnabled(False)
        win.show()
        win.set_quad_order("rhino")
        _qapp.processEvents()
        top, front, right = win.aux_docks
        perspective = win._primary_dock
        assert top.x() < perspective.x()
        assert front.x() == top.x()
        assert right.x() == perspective.x()
        assert top.y() < front.y()

        title = perspective.titleBarWidget().button
        title.clicked.emit()
        assert win.maximized_viewport is None
        title.doubleClicked.emit()
        assert win.maximized_viewport is win.viewport
        win.toggle_maximized_viewport()

        win.cfg.set("display", "viewport_maximize_click", "single")
        title.clicked.emit()
        assert win.maximized_viewport is win.viewport
    finally:
        win.close()
