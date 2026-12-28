"""Live theme and workspace previews in Settings."""

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (QButtonGroup, QComboBox, QFormLayout, QGridLayout,
                               QLabel, QScrollArea, QToolButton, QVBoxLayout, QWidget)

from . import theme


_LAYOUTS = (("classic", "Classic"), ("vertical", "Vertical"), ("web", "Web"))


def _preview(look, layout):
    """Draw a small schematic of the chrome, workspace and tool positions."""
    pixmap = QPixmap(288, 144)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(look.color("#1b1c1f")))
    painter.drawRoundedRect(QRectF(0, 0, 144, 72), 5, 5)
    painter.fillRect(QRectF(4, 4, 136, 8), QColor(look.color("#2e2f34")))
    canvas = QColor.fromRgbF(*look.canvas_top)
    left = 20 if layout == "vertical" else 4
    floor = 53 if layout == "classic" else 63
    painter.fillRect(QRectF(left, 15, 108 - left, floor - 15), canvas)
    chrome = QColor(look.color("#35363c"))
    painter.fillRect(QRectF(111, 15, 29, floor - 15), chrome)
    accent = QColor(look.color("#d9a441"))
    painter.fillRect(QRectF(85, 19, 18, 3), accent)
    if layout == "vertical":
        painter.fillRect(QRectF(4, 15, 12, 48), chrome)
        for y in range(19, 62, 7):
            painter.fillRect(QRectF(8, y, 4, 3), accent)
    elif layout == "web":
        painter.setBrush(chrome)
        painter.drawRoundedRect(QRectF(37, 51, 42, 8), 3, 3)
        for x in range(42, 76, 8):
            painter.fillRect(QRectF(x, 54, 4, 2), accent)
    else:
        painter.fillRect(QRectF(4, 56, 136, 12), chrome)
        painter.fillRect(QRectF(10, 61, 58, 2), accent)
    painter.end()
    return QIcon(pixmap)


class AppearanceGallery(QScrollArea):
    def __init__(self, window):
        super().__init__()
        self.window = window
        self.setWidgetResizable(True)
        self.setFrameShape(QScrollArea.Shape.NoFrame)
        body = QWidget()
        self.content = QVBoxLayout(body)
        self.content.setContentsMargins(18, 14, 18, 14)
        self.content.setSpacing(12)
        look = theme.appearance(window.cfg)
        self.theme_cards = self._cards(
            "Theme", [(key, item.label, item, "classic")
                      for key, item in theme.APPEARANCES.items()],
            next(key for key, item in theme.APPEARANCES.items() if item is look),
            self._select_theme)
        style = window.cfg.get("window", "interface_style", default="classic")
        self.layout_cards = self._cards(
            "Interface style", [(key, label, look, key) for key, label in _LAYOUTS],
            style, self._select_layout)
        from .capsule import DENSITIES, EDGES
        form = QFormLayout()
        self.toolbar_position = self._toolbar_choice(
            EDGES, "edge", "bottom", lambda key: window.capsule.set_edge(key))
        self.toolbar_density = self._toolbar_choice(
            DENSITIES, "density", "compact", lambda key: window.capsule.set_density(key))
        form.addRow("Toolbar position", self.toolbar_position)
        form.addRow("Toolbar density", self.toolbar_density)
        self.content.addLayout(form)
        self.content.addStretch(1)
        self.setWidget(body)

    def _toolbar_choice(self, options, setting, default, apply):
        combo = QComboBox()
        for key, label in options:
            combo.addItem(label, key)
        combo.setCurrentIndex(max(0, combo.findData(
            self.window.cfg.get("capsule", setting, default=default))))
        combo.activated.connect(lambda _: apply(combo.currentData()))
        return combo

    def _select_layout(self, key):
        self.window._set_interface_style(key)
        self.toolbar_position.setCurrentIndex(
            self.toolbar_position.findData(self.window.capsule.edge))
        self.toolbar_density.setCurrentIndex(
            self.toolbar_density.findData(self.window.capsule.density))

    def _cards(self, heading, entries, current, choose):
        label = QLabel(heading)
        label.setObjectName("appearanceHeading")
        self.content.addWidget(label)
        grid = QGridLayout()
        grid.setSpacing(8)
        group = QButtonGroup(self)
        cards = {}
        for index, (key, name, look, layout) in enumerate(entries):
            card = QToolButton()
            card.setObjectName("appearanceCard")
            card.setCheckable(True)
            card.setText(name)
            card.setIcon(_preview(look, layout))
            card.setIconSize(QSize(144, 72))
            card.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            group.addButton(card)
            card.setChecked(key == current)
            card.clicked.connect(lambda _checked, key=key: choose(key))
            grid.addWidget(card, index // 3, index % 3)
            cards[key] = card
        self.content.addLayout(grid)
        return cards

    def _select_theme(self, key):
        self.window._set_theme(key)
        look = theme.APPEARANCES[key]
        for name, card in self.layout_cards.items():
            card.setIcon(_preview(look, name))
