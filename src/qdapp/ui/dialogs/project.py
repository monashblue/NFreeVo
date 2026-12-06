from pathlib import Path
from PySide6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QTextEdit, QDialogButtonBox, QLabel, QPlainTextEdit

class CreateProjectDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Buat proyek NFreeVo")
        self.setMinimumWidth(430)
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.title_edit = QLineEdit()
        self.researcher_edit = QLineEdit()
        self.description_edit = QTextEdit()
        self.description_edit.setFixedHeight(85)
        form.addRow("Judul proyek *", self.title_edit)
        form.addRow("Nama peneliti", self.researcher_edit)
        form.addRow("Deskripsi", self.description_edit)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def values(self):
        return (self.title_edit.text().strip(), self.researcher_edit.text().strip(),
                self.description_edit.toPlainText().strip())
