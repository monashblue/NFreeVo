from __future__ import annotations

import pytest

pytest.importorskip("PySide6")
pytest.importorskip("pytestqt")

from PySide6.QtGui import QTextCursor

from qdapp.ui.panels.reader import Reader


def test_reader_is_read_only_and_displays_long_transcript(qtbot):
    reader = Reader()
    qtbot.addWidget(reader)

    transcript = ("Baris transkrip untuk pengujian.\n" * 5000).rstrip()
    reader.set_document_text(transcript)

    assert reader.isReadOnly()
    assert reader.toPlainText() == transcript
    assert reader.document().characterCount() >= len(transcript)


def test_reader_selection_emits_python_codepoint_offsets_for_emoji(qtbot):
    reader = Reader()
    qtbot.addWidget(reader)
    reader.set_document_text("A🙂B")

    emitted = []
    reader.selectionChangedCodePoints.connect(lambda start, end: emitted.append((start, end)))

    cursor = reader.textCursor()
    cursor.setPosition(1)
    cursor.setPosition(3, QTextCursor.MoveMode.KeepAnchor)
    reader.setTextCursor(cursor)

    assert emitted
    assert emitted[-1] == (1, 2)


def test_reader_uses_document_font_size_and_widget_width_wrapping(qtbot):
    reader = Reader()
    qtbot.addWidget(reader)

    assert reader.font().pointSize() == 14
    assert reader.lineWrapMode() == Reader.LineWrapMode.WidgetWidth
