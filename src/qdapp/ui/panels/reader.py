from PySide6.QtCore import Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor, QFont
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit
from qdapp.core.offsets import OffsetMap
from qdapp.ui.theme import DARK_CODE, READER_INK, READER_UNDERLINE

class Reader(QPlainTextEdit):
    selectionChangedCodePoints = Signal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.setFont(QFont("Source Serif 4", 14))
        self.setAccessibleName("Pembaca transkrip")
        self.setObjectName("nfreevoReader")
        self.document().setDocumentMargin(24)
        self.setPlaceholderText(
            "Belum ada dokumen yang dibuka. Buat atau buka proyek, "
            "lalu pilih dokumen di daftar kiri untuk mulai membaca."
        )
        self._offset_map = OffsetMap("")
        self._document_text = ""
        self.current_theme = "light"
        self._ranges = []
        self._annotations = []
        self.cursorPositionChanged.connect(self._emit_selection)
        self.selectionChanged.connect(self._emit_selection)

    def set_document_text(self, text: str):
        self._document_text = text
        self._offset_map = OffsetMap(text)
        self.setPlainText(text)
        self.apply_highlights([])

    def _emit_selection(self):
        cursor = self.textCursor()
        if not cursor.hasSelection():
            return
        start_qt = min(cursor.anchor(), cursor.position())
        end_qt = max(cursor.anchor(), cursor.position())
        start = self._offset_map.from_qt(start_qt)
        end = self._offset_map.from_qt(end_qt)
        if end > start:
            self.selectionChangedCodePoints.emit(start, end)

    def apply_highlights(self, ranges, annotations=None):
        """Apply coding ranges and annotation ranges using code-point offsets."""
        self._ranges = ranges
        self._annotations = annotations or []
        selections = []
        for start, end, color, label, count in ranges:
            fmt = QTextCharFormat()
            fmt.setBackground(QColor(DARK_CODE.get(color, color) if self.current_theme == "dark" else color))
            mode = "dark" if self.current_theme == "dark" else "light"
            fmt.setForeground(QColor(READER_INK[mode]))
            fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.SingleUnderline)
            fmt.setUnderlineColor(QColor(READER_UNDERLINE[mode]))
            fmt.setToolTip(label)
            cursor = QTextCursor(self.document())
            cursor.setPosition(self._offset_map.to_qt(start))
            cursor.setPosition(self._offset_map.to_qt(end), QTextCursor.MoveMode.KeepAnchor)
            selections.append((cursor, fmt))
        for start, end, body in self._annotations:
            fmt = QTextCharFormat()
            fmt.setBackground(QColor("#FFF1B8" if self.current_theme == "light" else "#66552A"))
            fmt.setUnderlineStyle(QTextCharFormat.UnderlineStyle.WaveUnderline)
            fmt.setUnderlineColor(QColor("#A87900"))
            fmt.setToolTip(f"Anotasi: {body}")
            cursor = QTextCursor(self.document())
            cursor.setPosition(self._offset_map.to_qt(start))
            cursor.setPosition(self._offset_map.to_qt(end), QTextCursor.MoveMode.KeepAnchor)
            selections.append((cursor, fmt))
        self.setExtraSelections([
            self._make_selection(cursor, fmt) for cursor, fmt in selections
        ])

    @staticmethod
    def _make_selection(cursor, fmt):
        selection = QTextEdit.ExtraSelection()
        selection.cursor = cursor
        selection.format = fmt
        return selection
