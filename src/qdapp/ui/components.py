"""Small reusable Qt widgets styled by qdapp.ui.theme."""
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QFontMetrics, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QFrame, QLabel, QListWidget, QPushButton, QSizePolicy, QTreeWidget, QWidget,
)


class Panel(QFrame):
    """Surface container with the shared NFreeVo panel treatment."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("nfreevoPanel")


def card(object_name: str) -> QWidget:
    """Plain QWidget that paints the card surface defined in the stylesheet.

    A bare QWidget ignores stylesheet backgrounds and borders unless
    WA_StyledBackground is set.
    """
    widget = QWidget()
    widget.setObjectName(object_name)
    widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    return widget


class SectionLabel(QLabel):
    """Compact, consistently styled section heading."""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setObjectName("nfreevoSection")


class PrimaryButton(QPushButton):
    """Primary action button; secondary buttons remain standard QPushButton."""
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setProperty("variant", "primary")


def compact(button: QPushButton) -> QPushButton:
    """Tighter padding for buttons that sit in a section header."""
    button.setProperty("variant", "compact")
    return button


class Divider(QFrame):
    """One-pixel rule between regions of a card."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("nfreevoDivider")
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setFixedHeight(1)


class ElidedLabel(QLabel):
    """Single-line label that shortens long text with an ellipsis.

    The full text stays available as the tooltip, and the label can shrink
    below its text width instead of forcing the window wider.
    """
    def __init__(self, text="", parent=None, padding=0, max_width=16777215):
        super().__init__(parent)
        self._full = ""
        self._padding = padding      # horizontal padding the stylesheet adds, in px
        self._max_width = max_width
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setText(text)

    def setText(self, text):
        self._full = text or ""
        self.setToolTip(self._full)
        self._refresh()
        self.updateGeometry()

    def text(self):
        return self._full

    def sizeHint(self):
        hint = super().sizeHint()
        wanted = QFontMetrics(self.font()).horizontalAdvance(self._full) + self._padding
        hint.setWidth(min(wanted, self._max_width))
        return hint

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        hint.setWidth(0)
        return hint

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._refresh()

    def _refresh(self):
        room = max(self.width() - self._padding, 0)
        elided = QFontMetrics(self.font()).elidedText(
            self._full, Qt.TextElideMode.ElideRight, room)
        super().setText(elided)


def color_swatch(fill: str, size: int = 12) -> QIcon:
    """Small rounded square used to show a code's highlight color."""
    color = QColor(fill)
    if not color.isValid():
        return QIcon()
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setBrush(color)
    painter.setPen(QColor(0, 0, 0, 80))  # neutral edge, readable on both themes
    painter.drawRoundedRect(QRectF(0.5, 0.5, size - 1, size - 1), 3, 3)
    painter.end()
    return QIcon(pixmap)


class _EmptyHint:
    """Paints a short message over an empty item view.

    The message should say why the view is empty and what to do next.
    """
    hint_text = ""
    hint_color = QColor("#5B6780")

    def set_hint(self, text: str, color: str | None = None):
        self.hint_text = text
        if color:
            self.hint_color = QColor(color)
        self.viewport().update()

    def _is_empty(self) -> bool:
        raise NotImplementedError

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.hint_text and self._is_empty():
            painter = QPainter(self.viewport())
            painter.setPen(self.hint_color)
            area = self.viewport().rect().adjusted(14, 14, -14, -14)
            # Flags come from two different enums, so combine their integer values.
            flags = (Qt.AlignmentFlag.AlignTop.value
                     | Qt.AlignmentFlag.AlignHCenter.value
                     | Qt.TextFlag.TextWordWrap.value)
            painter.drawText(area, flags, self.hint_text)
            painter.end()


class HintListWidget(_EmptyHint, QListWidget):
    def _is_empty(self) -> bool:
        return self.count() == 0


class HintTreeWidget(_EmptyHint, QTreeWidget):
    def _is_empty(self) -> bool:
        return self.topLevelItemCount() == 0
