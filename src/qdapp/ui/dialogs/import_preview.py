from pathlib import Path
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPlainTextEdit, QDialogButtonBox


class ImportPreviewDialog(QDialog):
    def __init__(self, filename: str, content: str, parent=None, notes=None):
        super().__init__(parent)
        self.setWindowTitle("Pratinjau impor")
        self.resize(760, 560)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"<b>{Path(filename).name}</b>  •  {len(content):,} karakter"))
        note = QLabel(
            "Periksa hasil ekstraksi. Setelah diimpor, isi dokumen dikunci agar posisi kutipan tidak bergeser."
        )
        note.setWordWrap(True)
        layout.addWidget(note)
        for message in notes or []:
            warning = QLabel(f"Catatan: {message}")
            warning.setWordWrap(True)
            warning.setObjectName("importWarning")
            layout.addWidget(warning)
        preview = QPlainTextEdit()
        preview.setReadOnly(True)
        preview.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        preview.setPlainText(content)
        layout.addWidget(preview, 1)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Impor dokumen")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Batalkan")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
