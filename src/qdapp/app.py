import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QIcon
from pathlib import Path
from qdapp.ui.main_window import NFreeVoWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("NFreeVo")
    app.setApplicationDisplayName("NFreeVo")
    icon_path = Path(__file__).resolve().parent / "assets" / "nfreevo.ico"
    if not icon_path.is_file():
        icon_path = Path(__file__).resolve().parent / "assets" / "nfreevo.png"
    if icon_path.is_file():
        app.setWindowIcon(QIcon(str(icon_path)))
    app.setOrganizationName("NFreeVo")
    app.setFont(QFont("Segoe UI", 10))
    window = NFreeVoWindow()
    window.show()
    sys.exit(app.exec())
