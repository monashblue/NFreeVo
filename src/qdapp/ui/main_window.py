from __future__ import annotations
import hashlib, os, re, sqlite3, sys
from pathlib import Path
from typing import Optional
from PySide6.QtCore import Qt, QTimer, Signal, QSettings
from PySide6.QtGui import QAction, QColor, QFont, QPalette, QTextCharFormat, QTextCursor, QKeySequence, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication, QAbstractItemView, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPlainTextEdit, QPushButton,
    QSplitter, QStatusBar, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget, QMenu,
    QTabWidget, QTextEdit, QFrame
)
from qdapp.core.offsets import OffsetMap
from qdapp.core.textnorm import normalize_metadata, normalize_text
from qdapp.core.intervals import merge_intervals, subtract_interval, interval_coverage
from qdapp.db.connection import connect_db, initialize_schema, backup_database, ProjectLock
from qdapp.db.repositories.documents import list_documents, get_document, add_document
from qdapp.services.folders import list_folders, create_folder, rename_folder, move_folder, delete_folder
from qdapp.services.documents import rename_document, move_document, document_delete_impact, delete_document
from qdapp.services.projects import (create_project, validate_project, PROJECT_EXTENSION,
    warn_if_cloud_synced, get_project_properties, update_project_properties)
<<<<<<< HEAD
from qdapp.services.coding import add_coding, code_in_vivo, uncode, CodingUndoManager
=======
from qdapp.services.coding import add_coding, uncode, CodingUndoManager
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
from qdapp.services.codebook import create_code as service_create_code, rename_code as service_rename_code, move_code as service_move_code, delete_code as service_delete_code
from qdapp.services.annotations import list_annotations, create_annotation, update_annotation, delete_annotation
from qdapp.services.search import search_documents as service_search_documents
from qdapp.services.frequency import word_frequency as service_word_frequency, coding_frequency
from qdapp.importers.txt import read_txt
from qdapp.importers.docx import read_docx_with_warnings
from qdapp.importers.pdf import read_pdf_with_warnings
from qdapp.ui.theme import LIGHT, DARK, CODE_COLORS, DARK_CODE, stylesheet
from qdapp.ui.components import (
    Divider, ElidedLabel, HintListWidget, HintTreeWidget, PrimaryButton,
    SectionLabel, card, color_swatch, compact,
)
from qdapp.ui.panels.reader import Reader
from qdapp.ui.dialogs.project import CreateProjectDialog
from qdapp.ui.dialogs.import_preview import ImportPreviewDialog

APP_NAME = "NFreeVo"
<<<<<<< HEAD
APP_VERSION = "0.9.1"
=======
APP_VERSION = "0.9.0"
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
ASSET_DIR = Path(__file__).resolve().parents[1] / "assets"


def app_icon():
    """Load the bundled Windows application icon, with PNG fallback."""
    for name in ("nfreevo.ico", "nfreevo.png"):
        path = ASSET_DIR / name
        if path.is_file():
            return QIcon(str(path))
    return QIcon()


class NFreeVoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.setWindowIcon(app_icon())
        self.resize(1450, 900)
        self.setMinimumSize(900, 620)
        self.db_path: Optional[str] = None
        self.project_lock: Optional[ProjectLock] = None
        self.settings = QSettings("NFreeVo", "NFreeVo")
        self.conn: Optional[sqlite3.Connection] = None
        self.current_document_id: Optional[int] = None
        self.current_folder_id: Optional[int] = None
        self.current_code_id: Optional[int] = None
        self._coding_undo = CodingUndoManager()
        self.current_theme = "light"
        self.theme = LIGHT
        self._memo_timer = QTimer(self)
        self._memo_timer.setSingleShot(True)
        self._memo_timer.timeout.connect(self.save_memo)
        self._build_ui()
        self._build_menus()
        self._apply_theme()
        self._set_project_state(False)

    def _build_ui(self):
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(14, 8, 14, 10)
        root.setSpacing(10)

        # Header is chrome, not a card: the three work panels below carry the weight.
        heading = QWidget()
        heading_layout = QHBoxLayout(heading)
        heading_layout.setContentsMargins(2, 0, 2, 0)
        heading_layout.setSpacing(10)

        logo = QLabel()
        logo.setObjectName("nfreevoLogo")
        logo.setFixedSize(36, 36)
        logo_path = ASSET_DIR / "nfreevo.png"
        if logo_path.is_file():
            logo.setPixmap(QPixmap(str(logo_path)).scaled(
                36, 36, Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            ))
        brand_stack = QVBoxLayout()
        brand_stack.setSpacing(0)
        brand = QLabel(APP_NAME)
        brand.setObjectName("nfreevoBrand")
        tagline = QLabel("Explore  •  Analyze  •  Discover")
        tagline.setObjectName("nfreevoTagline")
        brand_stack.addWidget(brand)
        brand_stack.addWidget(tagline)
        # Long project titles are shortened (full text in the tooltip) instead of
        # widening the window.
        self.project_label = ElidedLabel("Belum ada proyek", padding=22, max_width=460)
        self.project_label.setObjectName("nfreevoProjectLabel")
        self.project_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.theme_button = compact(QPushButton("Tema gelap"))
        self.theme_button.setToolTip("Ganti tema terang atau gelap")
        self.theme_button.clicked.connect(self.toggle_theme)

        heading_layout.addWidget(logo)
        heading_layout.addLayout(brand_stack)
        heading_layout.addStretch(1)
        heading_layout.addWidget(self.project_label, 0)
        heading_layout.addWidget(self.theme_button)
        root.addWidget(heading)

        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.main_splitter.setHandleWidth(10)
        self.main_splitter.setChildrenCollapsible(False)

        # Left: document list and codebook
        left = card("nfreevoSidebar")
        left.setMinimumWidth(250)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)
        doc_header = QHBoxLayout()
        doc_header.setSpacing(6)
        doc_header.addWidget(SectionLabel("Dokumen"))
        self.new_folder_button = compact(QPushButton("+ Folder"))
        self.new_folder_button.setToolTip("Buat folder baru di proyek ini")
        self.new_folder_button.clicked.connect(self.create_folder_dialog)
        self.import_button = compact(QPushButton("+ Impor"))
        self.import_button.setToolTip("Impor dokumen .txt, .docx, atau .pdf")
        self.import_button.clicked.connect(self.import_documents)
        doc_header.addStretch()
        doc_header.addWidget(self.new_folder_button)
        doc_header.addWidget(self.import_button)
        left_layout.addLayout(doc_header)
        self.folder_tree = QTreeWidget()
        self.folder_tree.setHeaderLabel("Folder proyek")
        self.folder_tree.setMaximumHeight(170)
        self.folder_tree.setMinimumHeight(90)
        self.folder_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.folder_tree.customContextMenuRequested.connect(self.folder_context_menu)
        self.folder_tree.itemSelectionChanged.connect(self.on_folder_selected)
        left_layout.addWidget(self.folder_tree)
        self.document_list = HintListWidget()
        self.document_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.document_list.customContextMenuRequested.connect(self.document_context_menu)
        self.document_list.currentItemChanged.connect(self.on_document_selected)
        left_layout.addWidget(self.document_list, 2)

        left_layout.addSpacing(4)
        code_header = QHBoxLayout()
        code_header.setSpacing(6)
        code_header.addWidget(SectionLabel("Kode"))
        self.add_code_button = compact(QPushButton("+ Kode"))
        self.add_code_button.setToolTip("Tambah kode induk")
        self.add_code_button.clicked.connect(lambda: self.create_code(parent_id=None))
        self.add_subcode_button = compact(QPushButton("+ Sub-kode"))
        self.add_subcode_button.setToolTip("Tambah sub-kode di bawah kode yang dipilih")
        self.add_subcode_button.clicked.connect(self.create_subcode)
        code_header.addStretch()
        code_header.addWidget(self.add_code_button)
        code_header.addWidget(self.add_subcode_button)
        left_layout.addLayout(code_header)
        self.code_tree = HintTreeWidget()
        self.code_tree.setHeaderHidden(True)
        self.code_tree.setDragDropMode(QAbstractItemView.DragDropMode.NoDragDrop)
        self.code_tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.code_tree.customContextMenuRequested.connect(self.code_context_menu)
        self.code_tree.itemSelectionChanged.connect(self.on_code_selected)
        left_layout.addWidget(self.code_tree, 3)

        # Center: reader
        center = card("nfreevoWorkspace")
        center.setMinimumWidth(360)
        center_layout = QVBoxLayout(center)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        reader_header = QHBoxLayout()
        reader_header.setContentsMargins(16, 10, 12, 10)
        reader_header.setSpacing(6)
        self.document_title = ElidedLabel("Pembaca dokumen")
        self.document_title.setObjectName("nfreevoDocTitle")
        self.zoom_out = compact(QPushButton("A−"))
        self.zoom_out.setToolTip("Perkecil teks pembaca")
        self.zoom_out.setAccessibleName("Perkecil teks")
        self.zoom_in = compact(QPushButton("A+"))
        self.zoom_in.setToolTip("Perbesar teks pembaca")
        self.zoom_in.setAccessibleName("Perbesar teks")
        self.zoom_out.clicked.connect(lambda: self.change_reader_font(-1))
        self.zoom_in.clicked.connect(lambda: self.change_reader_font(1))
        reader_header.addWidget(self.document_title, 1)
        reader_header.addWidget(self.zoom_out)
        reader_header.addWidget(self.zoom_in)
        center_layout.addLayout(reader_header)
        center_layout.addWidget(Divider())
        self.reader = Reader()
        self.reader.selectionChangedCodePoints.connect(self.on_text_selected)
        center_layout.addWidget(self.reader, 1)
        center_layout.addWidget(Divider())
        coding_bar = QHBoxLayout()
        coding_bar.setContentsMargins(16, 10, 12, 10)
        coding_bar.setSpacing(8)
        self.selection_label = QLabel("Blok teks untuk mulai memberi kode.")
        self.selection_label.setObjectName("nfreevoMuted")
        self.code_selection_button = PrimaryButton("Beri kode (Ctrl+E)")
        self.code_selection_button.setToolTip("Pilih kode untuk teks yang sedang diblok")
        self.code_selection_button.clicked.connect(self.code_selection)
        self.uncode_button = QPushButton("Hapus kode dari seleksi")
        self.uncode_button.clicked.connect(self.uncode_selection)
        coding_bar.addWidget(self.selection_label, 1)
        coding_bar.addWidget(self.uncode_button)
        coding_bar.addWidget(self.code_selection_button)
        center_layout.addLayout(coding_bar)

        # Right: retrieval and memo
        right = card("nfreevoInspector")
        right.setMinimumWidth(280)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(12, 8, 12, 12)
        right_layout.setSpacing(8)
        self.right_tabs = QTabWidget()
        self.references_list = HintListWidget()
        self.references_list.itemDoubleClicked.connect(self.open_reference)
        self.memo_title = QLineEdit()
        self.memo_title.setPlaceholderText("Judul memo")
        self.memo_body = QTextEdit()
        self.memo_body.setPlaceholderText("Catatan analitis untuk proyek, dokumen, atau kode...")
        self.memo_body.textChanged.connect(self.schedule_memo_save)
        self.memo_title.textChanged.connect(self.schedule_memo_save)
        memo_widget = QWidget()
        memo_widget.setObjectName("nfreevoPlain")
        memo_layout = QVBoxLayout(memo_widget)
        memo_layout.setContentsMargins(0, 8, 0, 0)
        memo_layout.setSpacing(8)
        memo_layout.addWidget(self.memo_title)
        memo_layout.addWidget(self.memo_body, 1)
        self.annotations_list = HintListWidget()
        self.annotations_list.itemDoubleClicked.connect(self.open_annotation)
        self.annotations_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.annotations_list.customContextMenuRequested.connect(self.annotation_context_menu)
        self.right_tabs.addTab(self.references_list, "Kutipan")
        self.right_tabs.addTab(self.annotations_list, "Anotasi")
        self.right_tabs.addTab(memo_widget, "Memo")
        right_layout.addWidget(self.right_tabs, 1)
        self.reference_summary = QLabel("Pilih kode untuk melihat kutipan.")
        self.reference_summary.setObjectName("nfreevoMuted")
        self.reference_summary.setWordWrap(True)
        right_layout.addWidget(self.reference_summary)

        self.main_splitter.addWidget(left)
        self.main_splitter.addWidget(center)
        self.main_splitter.addWidget(right)
        self.main_splitter.setStretchFactor(0, 0)
        self.main_splitter.setStretchFactor(1, 1)
        self.main_splitter.setStretchFactor(2, 0)
        self.main_splitter.setSizes([280, 760, 340])
        root.addWidget(self.main_splitter, 1)
        self.setCentralWidget(central)

        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Siap. Buat atau buka proyek untuk memulai.")

        self._memo_id = None

    def _build_menus(self):
        menu_file = self.menuBar().addMenu("Berkas")
        self._action(menu_file, "Buat proyek", "Ctrl+N", self.new_project)
        self._action(menu_file, "Buka proyek", "Ctrl+O", self.open_project)
        self.recent_menu = menu_file.addMenu("Proyek terakhir")
        self._refresh_recent_menu()
        self._action(menu_file, "Properti proyek", "", self.edit_project_properties)
        self._action(menu_file, "Simpan cadangan", "", self.backup_project)
        menu_file.addSeparator()
        self._action(menu_file, "Ekspor codebook (.xlsx)", "", self.export_codebook)
        self._action(menu_file, "Ekspor kutipan (.docx)", "", self.export_quotes_docx)
        self._action(menu_file, "Ekspor kutipan (.xlsx)", "", self.export_quotes_xlsx)
        menu_file.addSeparator()
        self._action(menu_file, "Keluar", "Ctrl+Q", self.close)

        menu_edit = self.menuBar().addMenu("Edit")
        self._action(menu_edit, "Beri kode pada seleksi", "Ctrl+E", self.code_selection)
<<<<<<< HEAD
        self._action(menu_edit, "Beri kode in vivo pada seleksi", "Ctrl+Shift+E", self.code_in_vivo_selection)
=======
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
        self._action(menu_edit, "Uncode pada seleksi", "Ctrl+Shift+U", self.uncode_selection)
        self._action(menu_edit, "Urungkan coding terakhir", "Ctrl+Z", self.undo_coding)
        menu_codes = self.menuBar().addMenu("Kode")
        self._action(menu_codes, "Kode baru", "", lambda: self.create_code(parent_id=None))
        self._action(menu_codes, "Sub-kode baru", "", self.create_subcode)
        for number in range(1, 10):
            self._action(menu_codes, f"Beri kode terakhir #{number}", f"Ctrl+{number}", lambda checked=False, n=number: self.apply_recent_code(n))
        self._action(menu_edit, "Buat anotasi pada seleksi", "Ctrl+Shift+A", self.annotate_selection)
        self._action(menu_edit, "Memo baru", "Ctrl+M", self.new_memo)

        menu_analysis = self.menuBar().addMenu("Analisis")
        self._action(menu_analysis, "Cari di dokumen", "Ctrl+Shift+F", self.search_documents)
        self._action(menu_analysis, "Frekuensi kata", "", self.word_frequency)
        self._action(menu_analysis, "Frekuensi coding", "", self.show_coding_frequency)

        menu_help = self.menuBar().addMenu("Bantuan")
        self._action(menu_help, "Tentang NFreeVo", "", self.about)

    def _action(self, menu, label, shortcut, callback):
        action = QAction(label, self)
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        action.triggered.connect(callback)
        menu.addAction(action)
        return action

    def _apply_theme(self):
        self.theme = LIGHT if self.current_theme == "light" else DARK
        self.reader.current_theme = self.current_theme
        QApplication.instance().setStyleSheet(stylesheet(self.theme))
        self.theme_button.setText("Tema gelap" if self.current_theme == "light" else "Tema terang")
        # Placeholder and empty-state text are painted from the palette, not the
        # stylesheet, so they follow the theme explicitly.
        muted = QColor(self.theme["muted"])
        for field in (self.reader, self.memo_title, self.memo_body):
            palette = field.palette()
            palette.setColor(QPalette.ColorRole.PlaceholderText, muted)
            field.setPalette(palette)
        for listing in (self.document_list, self.code_tree,
                        self.references_list, self.annotations_list):
            listing.hint_color = muted
            listing.viewport().update()
        if self.current_document_id:
            self.refresh_reader_highlights()

    def toggle_theme(self):
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        self._apply_theme()

    def _set_project_state(self, enabled: bool):
        for widget in (self.import_button, self.new_folder_button, self.folder_tree,
                       self.document_list, self.add_code_button, self.add_subcode_button,
                       self.code_selection_button, self.uncode_button):
            widget.setEnabled(enabled)
        # Each empty list says why it is empty and what to do next.
        if enabled:
            self.document_list.set_hint(
                "Belum ada dokumen di folder ini. Klik + Impor untuk menambahkan "
                "transkrip (.txt, .docx, atau .pdf).")
            self.code_tree.set_hint(
                "Belum ada kode. Klik + Kode, lalu blok teks di pembaca dan "
                "tekan Ctrl+E.")
            self.references_list.set_hint(
                "Belum ada kutipan. Beri kode pada teks, lalu pilih kode itu "
                "di daftar Kode.")
            self.annotations_list.set_hint(
                "Belum ada anotasi. Blok teks di pembaca, lalu tekan Ctrl+Shift+A.")
        else:
            closed = "Buat proyek (Ctrl+N) atau buka proyek (Ctrl+O) untuk mulai."
            for listing in (self.document_list, self.code_tree,
                            self.references_list, self.annotations_list):
                listing.set_hint(closed)
        if not enabled:
            self.document_list.clear()
            self.folder_tree.clear()
            self.code_tree.clear()
            self.references_list.clear()
            self.annotations_list.clear()
            self.reader.clear()
            self.memo_title.clear()
            self.memo_body.clear()

    def _require_project(self) -> bool:
        if not self.conn:
            QMessageBox.information(self, "Belum ada proyek",
                                    "Buat atau buka proyek terlebih dahulu.")
            return False
        return True

    # Project lifecycle -----------------------------------------------------

    def new_project(self):
        dialog = CreateProjectDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        title, researcher, description = dialog.values()
        if not title:
            QMessageBox.warning(self, "Judul diperlukan", "Masukkan judul proyek.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Simpan proyek NFreeVo", f"{title}.qdaproj",
            "NFreeVo Project (*.qdaproj)"
        )
        if not path:
            return
        if not path.lower().endswith(PROJECT_EXTENSION):
            path += PROJECT_EXTENSION
        if warn_if_cloud_synced(path):
            answer = QMessageBox.warning(
                self, "Folder sinkronisasi cloud",
                "Lokasi proyek tampaknya berada di folder sinkronisasi cloud. "
                "Untuk mengurangi risiko konflik database, gunakan folder lokal. "
                "Tetap lanjut?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        if os.path.exists(path):
            answer = QMessageBox.question(
                self, "Timpa berkas?", "Berkas sudah ada. Cadangan .bak akan dibuat sebelum penggantian. Lanjutkan?"
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        try:
            if self.conn and self.db_path and os.path.abspath(self.db_path) == os.path.abspath(path):
                self._memo_timer.stop()
                self.save_memo()
                self.conn.close()
                self.conn = None
                if self.project_lock:
                    self.project_lock.release()
                    self.project_lock = None
                self.db_path = None
            create_project(path, title, researcher, description, overwrite=True)
            self._load_project(path)
        except Exception as exc:
            QMessageBox.critical(self, "Gagal membuat proyek", str(exc))

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Buka proyek NFreeVo", "", "NFreeVo Project (*.qdaproj);;Semua berkas (*)"
        )
        if not path:
            return
        self._open_project_path(path)

    def _load_project(self, path: str):
        target = str(Path(path).resolve())
        if self.db_path and str(Path(self.db_path).resolve()) == target and self.conn:
            return
        new_lock = ProjectLock.for_project(target)
        new_lock.acquire()
        old_conn, old_lock = self.conn, self.project_lock
        try:
            if old_conn:
                self._memo_timer.stop()
                self.save_memo()
                old_conn.commit()
                old_conn.close()
            self.conn = None
            self.project_lock = None
            self.db_path = target
            self.conn = connect_db(target)
            self.project_lock = new_lock
        except Exception:
            new_lock.release()
            if old_lock:
                old_lock.release()
            self.conn = None
            self.project_lock = None
            self.db_path = None
            raise
        if old_lock:
            old_lock.release()
        # Ensure schema objects exist for compatible early projects.
        initialize_schema(self.conn)
        project = self.conn.execute("SELECT title FROM project WHERE id=1").fetchone()
        self.project_label.setText(f"{project['title']}  •  {Path(path).name}")
        self.setWindowTitle(f"{APP_NAME} - {project['title']}")
        self.current_document_id = None
        self.current_code_id = None
        self.current_folder_id = None
        self._memo_id = None
        self._set_project_state(True)
        self.refresh_folders()
        self.refresh_documents()
        self.refresh_codes()
        self.reader.clear()
        self.document_title.setText("Pilih dokumen")
        self._remember_project(target)
        self.statusBar().showMessage(f"Proyek dibuka: {target}")

    def _recent_projects(self):
        paths = self.settings.value("recent_projects", [], type=list)
        return [p for p in paths if Path(p).is_file()]

    def _remember_project(self, path: str):
        resolved = str(Path(path).resolve())
        paths = [resolved] + [p for p in self._recent_projects() if str(Path(p).resolve()) != resolved]
        self.settings.setValue("recent_projects", paths[:10])
        self._refresh_recent_menu()

    def _refresh_recent_menu(self):
        if not hasattr(self, "recent_menu"):
            return
        self.recent_menu.clear()
        paths = self._recent_projects()
        if not paths:
            action = self.recent_menu.addAction("Belum ada proyek")
            action.setEnabled(False)
            return
        for path in paths:
            action = self.recent_menu.addAction(Path(path).name)
            action.setToolTip(path)
            action.triggered.connect(lambda checked=False, p=path: self._open_recent_project(p))

    def _open_recent_project(self, path: str):
        self._open_project_path(path)

    def _open_project_path(self, path: str):
        valid, message = validate_project(path)
        if not valid:
            QMessageBox.critical(self, "Proyek tidak dapat dibuka", str(message))
            return
        if warn_if_cloud_synced(path):
            answer = QMessageBox.warning(
                self, "Folder sinkronisasi cloud",
                "Berkas proyek tampaknya berada di folder sinkronisasi cloud. "
                "Sinkronisasi saat database sedang ditulis dapat merusak atau "
                "menggandakan berkas. Sebaiknya pindahkan proyek ke folder lokal. "
                "Tetap buka?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        try:
            self._load_project(path)
        except Exception as exc:
            QMessageBox.critical(self, "Gagal membuka proyek", str(exc))

    def edit_project_properties(self):
        if not self._require_project():
            return
        props = get_project_properties(self.conn)
        title, ok = QInputDialog.getText(self, "Properti proyek", "Judul:", text=props["title"])
        if not ok:
            return
        researcher, ok = QInputDialog.getText(
            self, "Properti proyek", "Nama peneliti:", text=props["researcher"] or ""
        )
        if not ok:
            return
        description, ok = QInputDialog.getMultiLineText(
            self, "Properti proyek", "Deskripsi:", props["description"] or ""
        )
        if not ok:
            return
        try:
            update_project_properties(self.conn, title, researcher, description)
            self.project_label.setText(f"{title}  •  {Path(self.db_path).name}")
            self.setWindowTitle(f"{APP_NAME} - {title}")
            self.statusBar().showMessage("Properti proyek diperbarui.")
        except Exception as exc:
            QMessageBox.warning(self, "Properti tidak tersimpan", str(exc))

    def backup_project(self):
        if not self._require_project():
            return
        try:
            path = backup_database(self.conn, self.db_path)
            QMessageBox.information(self, "Cadangan dibuat",
                                    f"Cadangan tersimpan:\n{path}")
        except Exception as exc:
            QMessageBox.critical(self, "Cadangan gagal", str(exc))

    # Documents ------------------------------------------------------------

    def refresh_folders(self):
        if not self.conn:
            return
        current = self.current_folder_id
        self.folder_tree.blockSignals(True)
        self.folder_tree.clear()
        root = QTreeWidgetItem(["Semua dokumen"])
        root.setData(0, Qt.ItemDataRole.UserRole, None)
        self.folder_tree.addTopLevelItem(root)
        rows = list_folders(self.conn)
        nodes = {}
        for row in rows:
            item = QTreeWidgetItem([row["name"]])
            item.setData(0, Qt.ItemDataRole.UserRole, row["id"])
            nodes[row["id"]] = item
        for row in rows:
            item = nodes[row["id"]]
            parent = nodes.get(row["parent_id"]) if row["parent_id"] else root
            (parent or root).addChild(item)
        root.setExpanded(True)
        self.folder_tree.expandAll()
        selected = root
        for item in [root] + [nodes[r["id"]] for r in rows]:
            if item.data(0, Qt.ItemDataRole.UserRole) == current:
                selected = item
                break
        self.folder_tree.setCurrentItem(selected)
        self.folder_tree.blockSignals(False)

    def on_folder_selected(self):
        item = self.folder_tree.currentItem()
        if item is None:
            return
        self.current_folder_id = item.data(0, Qt.ItemDataRole.UserRole)
        self.refresh_documents()

    def refresh_documents(self):
        if not self.conn:
            return
        current = self.current_document_id
        self.document_list.blockSignals(True)
        self.document_list.clear()
        rows = list_documents(self.conn, self.current_folder_id)
        selected_item = None
        for row in rows:
            item = QListWidgetItem(f"{row['name']}  ·  {row['source_format'].upper()}")
            item.setData(Qt.ItemDataRole.UserRole, row["id"])
            self.document_list.addItem(item)
            if row["id"] == current:
                selected_item = item
        if selected_item:
            self.document_list.setCurrentItem(selected_item)
        self.document_list.blockSignals(False)
        if selected_item:
            self.load_document(current)
        elif current is not None:
            self._memo_timer.stop()
            self.save_memo()
            self.current_document_id = None
            self._memo_id = None
            self.reader.clear()
            self.document_title.setText("Pilih dokumen")
            self.load_memo_for_document()
            self.refresh_reader_highlights()

    def create_folder_dialog(self):
        if not self._require_project():
            return
        parent_id = self.current_folder_id
        name, ok = QInputDialog.getText(self, "Folder baru", "Nama folder:")
        if not ok:
            return
        try:
            create_folder(self.conn, name, parent_id)
            self.refresh_folders()
            self.statusBar().showMessage("Folder dibuat.")
        except Exception as exc:
            QMessageBox.warning(self, "Folder tidak dibuat", str(exc))

    def folder_context_menu(self, point):
        if not self._require_project():
            return
        item = self.folder_tree.itemAt(point)
        if item is None:
            return
        folder_id = item.data(0, Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        create_action = menu.addAction("Buat subfolder")
        rename_action = menu.addAction("Ganti nama")
        move_action = menu.addAction("Pindahkan folder")
        delete_action = menu.addAction("Hapus folder")
        if folder_id is None:
            rename_action.setEnabled(False)
            move_action.setEnabled(False)
            delete_action.setEnabled(False)
        chosen = menu.exec(self.folder_tree.viewport().mapToGlobal(point))
        if chosen == create_action:
            name, ok = QInputDialog.getText(self, "Subfolder baru", "Nama folder:")
            if ok:
                try:
                    create_folder(self.conn, name, folder_id)
                    self.refresh_folders()
                except Exception as exc:
                    QMessageBox.warning(self, "Folder tidak dibuat", str(exc))
        elif chosen == rename_action:
            name, ok = QInputDialog.getText(self, "Ganti nama folder", "Nama:", text=item.text(0))
            if ok:
                try:
                    rename_folder(self.conn, folder_id, name)
                    self.refresh_folders()
                except Exception as exc:
                    QMessageBox.warning(self, "Nama folder tidak diubah", str(exc))
        elif chosen == move_action:
            self._move_folder_dialog(folder_id)
        elif chosen == delete_action:
            children = self.conn.execute("SELECT count(*) FROM folder WHERE parent_id=?", (folder_id,)).fetchone()[0]
            if children:
                QMessageBox.information(self, "Folder memiliki subfolder", "Hapus atau pindahkan subfolder terlebih dahulu.")
                return
            docs = self.conn.execute("SELECT count(*) FROM document WHERE folder_id=?", (folder_id,)).fetchone()[0]
            answer = QMessageBox.question(self, "Hapus folder", f"Hapus folder ini? {docs} dokumen di dalamnya akan dipindahkan ke tingkat teratas.")
            if answer == QMessageBox.StandardButton.Yes:
                try:
                    delete_folder(self.conn, folder_id)
                    self.current_folder_id = None
                    self.refresh_folders()
                    self.refresh_documents()
                except Exception as exc:
                    QMessageBox.warning(self, "Folder tidak dihapus", str(exc))

    def _move_folder_dialog(self, folder_id):
        rows = list_folders(self.conn)
        choices = [("Tingkat teratas", None)]
        choices.extend((r["name"], r["id"]) for r in rows if r["id"] != folder_id)
        labels = [x[0] for x in choices]
        label, ok = QInputDialog.getItem(self, "Pindahkan folder", "Folder tujuan:", labels, 0, False)
        if ok:
            try:
                move_folder(self.conn, folder_id, choices[labels.index(label)][1])
                self.refresh_folders()
            except Exception as exc:
                QMessageBox.warning(self, "Folder tidak dipindahkan", str(exc))

    def document_context_menu(self, point):
        if not self._require_project():
            return
        item = self.document_list.itemAt(point)
        if item is None:
            return
        document_id = item.data(Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        rename_action = menu.addAction("Ganti nama")
        move_action = menu.addAction("Pindahkan ke folder")
        delete_action = menu.addAction("Hapus dokumen")
        chosen = menu.exec(self.document_list.viewport().mapToGlobal(point))
        if chosen == rename_action:
            name, ok = QInputDialog.getText(self, "Ganti nama dokumen", "Nama:", text=item.text().split("  ·  ")[0])
            if ok:
                try:
                    rename_document(self.conn, document_id, name)
                    self.refresh_documents()
                except Exception as exc:
                    QMessageBox.warning(self, "Nama dokumen tidak diubah", str(exc))
        elif chosen == move_action:
            self._move_document_dialog(document_id)
        elif chosen == delete_action:
            impact = document_delete_impact(self.conn, document_id)
            answer = QMessageBox.question(
                self, "Hapus dokumen",
                f"Hapus '{impact['name']}'? Tindakan ini juga menghapus {impact['quotes']} kutipan/coding dan {impact['annotations']} anotasi. Cadangan proyek akan dibuat terlebih dahulu.",
            )
            if answer == QMessageBox.StandardButton.Yes:
                try:
                    backup_database(self.conn, self.db_path)
                    if self.current_document_id == document_id:
                        self._memo_timer.stop()
                        self.save_memo()
                        self.current_document_id = None
                        self.reader.clear()
                        self.document_title.setText("Pilih dokumen")
                    delete_document(self.conn, document_id)
                    self.refresh_documents()
                    self.refresh_references()
                    self.statusBar().showMessage("Dokumen dihapus; cadangan dibuat.")
                except Exception as exc:
                    QMessageBox.critical(self, "Dokumen tidak dihapus", str(exc))

    def _move_document_dialog(self, document_id):
        rows = list_folders(self.conn)
        choices = [("Tingkat teratas", None)] + [(r["name"], r["id"]) for r in rows]
        labels = [x[0] for x in choices]
        label, ok = QInputDialog.getItem(self, "Pindahkan dokumen", "Folder tujuan:", labels, 0, False)
        if ok:
            try:
                move_document(self.conn, document_id, choices[labels.index(label)][1])
                self.refresh_documents()
            except Exception as exc:
                QMessageBox.warning(self, "Dokumen tidak dipindahkan", str(exc))

    def import_documents(self):
        if not self._require_project():
            return
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Pilih transkrip", "", "Dokumen (*.txt *.docx *.pdf);;Teks (*.txt);;Word (*.docx);;PDF (*.pdf)"
        )
        imported = 0
        for path in paths:
            try:
                suffix = Path(path).suffix.lower()
                notes = []
                if suffix == ".txt":
                    try:
                        content = read_txt(path)
                    except UnicodeDecodeError:
                        answer = QMessageBox.question(
                            self, "Encoding tidak dikenali",
                            f"{Path(path).name} bukan UTF-8. Coba baca sebagai Windows-1252?"
                        )
                        if answer != QMessageBox.StandardButton.Yes:
                            continue
                        content = read_txt(path, encoding_fallback="cp1252")
                        notes.append("Berkas dibaca menggunakan Windows-1252.")
                elif suffix == ".docx":
                    content, notes = read_docx_with_warnings(path)
                elif suffix == ".pdf":
                    content, notes = read_pdf_with_warnings(path)
                else:
                    raise ValueError("Format belum didukung.")
                if not content.strip():
                    raise ValueError("Dokumen kosong setelah normalisasi.")
                preview = ImportPreviewDialog(path, content, self, notes=notes)
                if preview.exec() != QDialog.DialogCode.Accepted:
                    continue
                digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
                add_document(
                    self.conn, name=Path(path).stem, source_format=suffix.lstrip("."),
                    original_name=Path(path).name, content=content, digest=digest,
                    folder_id=self.current_folder_id,
                )
                imported += 1
                self.statusBar().showMessage(f"Diimpor: {Path(path).name}")
            except Exception as exc:
                QMessageBox.warning(self, "Impor gagal", f"{Path(path).name}\n{exc}")
        self.refresh_documents()
        if imported:
            self.statusBar().showMessage(f"{imported} dokumen berhasil diimpor.")
        if self.document_list.count() and self.document_list.currentRow() < 0:
            self.document_list.setCurrentRow(self.document_list.count() - 1)

    def on_document_selected(self, current, previous):
        if current:
            self.load_document(current.data(Qt.ItemDataRole.UserRole))

    def load_document(self, document_id: int):
        self._memo_timer.stop()
        self.save_memo()
        if not self.conn:
            return
        row = self.conn.execute(
            "SELECT id,name,content,content_length,content_sha256 FROM document WHERE id=?",
            (document_id,)
        ).fetchone()
        if not row:
            return
        # Integrity check protects against accidental content modification.
        digest = hashlib.sha256(row["content"].encode("utf-8")).hexdigest()
        if digest != row["content_sha256"] or len(row["content"]) != row["content_length"]:
            QMessageBox.critical(self, "Integritas dokumen gagal",
                                 "Hash atau panjang dokumen tidak cocok. Dokumen tidak dimuat.")
            return
        self.current_document_id = document_id
        self.document_title.setText(row["name"])
        self.reader.set_document_text(row["content"])
        self.refresh_reader_highlights()
        self.refresh_references()
        self.refresh_annotations()
        self.load_memo_for_document()
        self.statusBar().showMessage(
            f"Dokumen terkunci untuk coding • {row['content_length']:,} karakter"
        )

    def current_document(self):
        if not self.conn or not self.current_document_id:
            return None
        return self.conn.execute(
            "SELECT * FROM document WHERE id=?", (self.current_document_id,)
        ).fetchone()

    # Codebook -------------------------------------------------------------

    def refresh_codes(self):
        if not self.conn:
            return
        self.code_tree.blockSignals(True)
        self.code_tree.clear()
        rows = self.conn.execute(
            "SELECT id,parent_id,name,color,description FROM code ORDER BY position,id"
        ).fetchall()
        nodes = {}
        for row in rows:
            item = QTreeWidgetItem([row["name"]])
            item.setData(0, Qt.ItemDataRole.UserRole, row["id"])
            item.setToolTip(0, row["description"] or row["name"])
            # The code's color is shown as a swatch. Tinting the text itself made
            # names unreadable in the dark theme and on selected rows.
            if row["color"]:
                item.setIcon(0, color_swatch(row["color"]))
            nodes[row["id"]] = item
        for row in rows:
            item = nodes[row["id"]]
            if row["parent_id"] and row["parent_id"] in nodes:
                nodes[row["parent_id"]].addChild(item)
            else:
                self.code_tree.addTopLevelItem(item)
        self.code_tree.expandAll()
        self.code_tree.blockSignals(False)

    def create_subcode(self):
        item = self.code_tree.currentItem()
        if not item:
            QMessageBox.information(self, "Pilih kode induk", "Pilih kode yang akan menjadi induk.")
            return
        self.create_code(parent_id=item.data(0, Qt.ItemDataRole.UserRole))

    def create_code(self, parent_id=None, suggested_name=""):
        if not self._require_project():
            return
        name, ok = QInputDialog.getText(self, "Kode baru", "Nama kode:", text=suggested_name)
        name = normalize_metadata(name)
        if not ok or not name:
            return
        description, ok = QInputDialog.getMultiLineText(
            self, "Deskripsi kode", "Deskripsi (opsional):"
        )
        if not ok:
            return
        color_names = [c[0] for c in CODE_COLORS]
        color_name, ok = QInputDialog.getItem(
            self, "Warna kode", "Pilih warna:", color_names, 0, False
        )
        if not ok:
            return
        color = next(c[1] for c in CODE_COLORS if c[0] == color_name)
        try:
            code_id = service_create_code(
                self.conn, name, parent_id, normalize_metadata(description), color
            )
            self.refresh_codes()
            self._select_code_in_tree(code_id)
            self.statusBar().showMessage(f"Kode dibuat: {name}")
        except ValueError as exc:
            QMessageBox.warning(self, "Kode tidak dapat dibuat", str(exc))

    def _select_code_in_tree(self, code_id):
        iterator = [self.code_tree.topLevelItem(i) for i in range(self.code_tree.topLevelItemCount())]
        while iterator:
            item = iterator.pop()
            if item.data(0, Qt.ItemDataRole.UserRole) == code_id:
                self.code_tree.setCurrentItem(item)
                return
            iterator.extend(item.child(i) for i in range(item.childCount()))

    def code_context_menu(self, point):
        item = self.code_tree.itemAt(point)
        if not item:
            return
        self.code_tree.setCurrentItem(item)
        code_id = item.data(0, Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        rename_action = menu.addAction("Ubah nama/deskripsi")
        child_action = menu.addAction("Tambah sub-kode")
        move_action = menu.addAction("Pindahkan kode")
        menu.addSeparator()
        delete_action = menu.addAction("Hapus kode")
        chosen = menu.exec(self.code_tree.viewport().mapToGlobal(point))
        if chosen == rename_action:
            self.rename_selected_code()
        elif chosen == child_action:
            self.create_subcode()
        elif chosen == move_action:
            self.move_selected_code()
        elif chosen == delete_action:
            self.delete_selected_code()

    def rename_selected_code(self):
        if not self._require_project() or not self.current_code_id:
            return
        row = self.selected_code_info()
        name, ok = QInputDialog.getText(self, "Ubah kode", "Nama kode:", text=row["name"])
        if not ok:
            return
        description, ok = QInputDialog.getMultiLineText(
            self, "Ubah kode", "Deskripsi:", row["description"] or ""
        )
        if not ok:
            return
        try:
            service_rename_code(self.conn, self.current_code_id, name, description)
            self.refresh_codes()
            self._select_code_in_tree(self.current_code_id)
            self.refresh_reader_highlights()
            self.statusBar().showMessage("Kode diperbarui.")
        except ValueError as exc:
            QMessageBox.warning(self, "Perubahan kode ditolak", str(exc))

    def move_selected_code(self):
        if not self._require_project() or not self.current_code_id:
            return
        rows = self.conn.execute("SELECT id,name FROM code WHERE id<>? ORDER BY name COLLATE NOCASE",
                                 (self.current_code_id,)).fetchall()
        labels = ["(Akar / tanpa induk)"] + [f"{r['name']} (ID {r['id']})" for r in rows]
        choice, ok = QInputDialog.getItem(self, "Pindahkan kode", "Induk tujuan:", labels, 0, False)
        if not ok:
            return
        parent_id = None if labels.index(choice) == 0 else rows[labels.index(choice)-1]["id"]
        try:
            service_move_code(self.conn, self.current_code_id, parent_id)
            selected = self.current_code_id
            self.refresh_codes()
            self._select_code_in_tree(selected)
            self.statusBar().showMessage("Kode dipindahkan.")
        except ValueError as exc:
            QMessageBox.warning(self, "Pemindahan ditolak", str(exc))

    def delete_selected_code(self):
        if not self._require_project() or not self.current_code_id:
            return
        code_id = self.current_code_id
        children = self.conn.execute("SELECT COUNT(*) FROM code WHERE parent_id=?", (code_id,)).fetchone()[0]
        prompt = ("Kode ini memiliki sub-kode. Hapus seluruh cabang beserta coding terkait?"
                  if children else "Hapus kode ini beserta seluruh coding yang terkait?")
        answer = QMessageBox.question(self, "Hapus kode", prompt,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            backup_database(self.conn, self.db_path)
            service_delete_code(self.conn, code_id, delete_branch=bool(children))
            self.current_code_id = None
            self.refresh_codes()
            self.refresh_reader_highlights()
            self.refresh_references()
            self.statusBar().showMessage("Kode dihapus. Cadangan proyek dibuat.")
        except Exception as exc:
            QMessageBox.critical(self, "Penghapusan gagal", str(exc))

    def undo_coding(self):
        if not self._require_project():
            return
        result = self._coding_undo.undo(self.conn)
        if not result:
            self.statusBar().showMessage("Tidak ada aksi coding untuk diurungkan pada sesi ini.")
            return
        document_id, label = result
        if self.current_document_id == document_id:
            self.refresh_reader_highlights()
            self.refresh_references()
        self.statusBar().showMessage(f"Aksi {label} terakhir diurungkan.")

    def apply_recent_code(self, number):
        if not self._require_project() or not self.current_document_id:
            return
        cursor = self.reader.textCursor()
        if not cursor.hasSelection():
            self.statusBar().showMessage("Blok teks terlebih dahulu.")
            return
        recent = self.settings.value("recent_code_ids", [], type=list)
        if len(recent) < number:
            self.statusBar().showMessage(f"Belum ada kode pada urutan #{number}.")
            return
        code_id = recent[number-1]
        if not self.conn.execute("SELECT 1 FROM code WHERE id=?", (code_id,)).fetchone():
            self.statusBar().showMessage("Kode pada pintasan tersebut sudah tidak tersedia.")
            return
        start = self.reader._offset_map.from_qt(min(cursor.anchor(), cursor.position()))
        end = self.reader._offset_map.from_qt(max(cursor.anchor(), cursor.position()))
        try:
            self._coding_undo.capture(self.conn, self.current_document_id, "coding")
            add_coding(self.conn, self.current_document_id, code_id, start, end)
            self.refresh_reader_highlights()
            self.refresh_references()
            self.statusBar().showMessage(f"Coding diterapkan dengan pintasan #{number}.")
        except Exception as exc:
            QMessageBox.critical(self, "Coding gagal", str(exc))

    def on_code_selected(self):
        item = self.code_tree.currentItem()
        self.current_code_id = item.data(0, Qt.ItemDataRole.UserRole) if item else None
        self.refresh_references()
        self.refresh_reader_highlights()

    def selected_code_info(self):
        if not self.conn or not self.current_code_id:
            return None
        return self.conn.execute(
            "SELECT * FROM code WHERE id=?", (self.current_code_id,)
        ).fetchone()

    # Coding ---------------------------------------------------------------

    def on_text_selected(self, start: int, end: int):
        self.selection_label.setText(f"Seleksi: {start:,}–{end:,}  ({end-start:,} karakter)")

    def code_selection(self):
        if not self._require_project():
            return
<<<<<<< HEAD
        selected = self._selected_range()
        if not selected:
            return
        start, end = selected
=======
        if not self.current_document_id:
            QMessageBox.information(self, "Pilih dokumen", "Pilih dokumen terlebih dahulu.")
            return
        cursor = self.reader.textCursor()
        if not cursor.hasSelection():
            QMessageBox.information(self, "Seleksi kosong", "Blok bagian transkrip yang akan diberi kode.")
            return
        omap = self.reader._offset_map
        start = omap.from_qt(min(cursor.anchor(), cursor.position()))
        end = omap.from_qt(max(cursor.anchor(), cursor.position()))
        if end <= start:
            return
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
        codes = self.conn.execute("SELECT id,name FROM code ORDER BY name COLLATE NOCASE").fetchall()
        options = [f"{r['name']}  (ID {r['id']})" for r in codes]
        options.append("+ Buat kode baru")
        choice, ok = QInputDialog.getItem(self, "Beri kode", "Pilih kode:", options, 0, False)
        if not ok:
            return
        if choice == "+ Buat kode baru":
            self.create_code(parent_id=None)
            return
        code_id = codes[options.index(choice)]["id"]
        try:
            self._coding_undo.capture(self.conn, self.current_document_id, "coding")
            self._add_coding(code_id, start, end)
<<<<<<< HEAD
            self._after_coding(code_id, "Coding tersimpan.")
=======
            self.settings.setValue("recent_code_ids",
                [code_id] + [x for x in self.settings.value("recent_code_ids", [], type=list) if x != code_id][:8])
            self.current_code_id = code_id
            self.refresh_codes()
            self.refresh_reader_highlights()
            self.refresh_references()
            self.statusBar().showMessage("Coding tersimpan.")
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
        except Exception as exc:
            self.conn.rollback()
            QMessageBox.critical(self, "Coding gagal", str(exc))

<<<<<<< HEAD
    def code_in_vivo_selection(self):
        if not self._require_project():
            return
        selected = self._selected_range()
        if not selected:
            return
        color = CODE_COLORS[self.conn.execute("SELECT COUNT(*) FROM code").fetchone()[0] % len(CODE_COLORS)][1]
        try:
            self._coding_undo.capture(self.conn, self.current_document_id, "coding")
            code_id, created = code_in_vivo(self.conn, self.current_document_id, *selected, color)
            self._after_coding(code_id, "Kode in vivo dibuat dan dipasang." if created
                               else "Dipasang ke kode in vivo yang sudah ada.")
            if created:
                self._select_code_in_tree(code_id)
        except Exception as exc:
            self.conn.rollback()
            QMessageBox.critical(self, "Coding in vivo gagal", str(exc))

    def _selected_range(self):
        """Selection in code-point offsets, or None after telling the user why not."""
        if not self.current_document_id:
            QMessageBox.information(self, "Pilih dokumen", "Pilih dokumen terlebih dahulu.")
            return None
        cursor = self.reader.textCursor()
        if not cursor.hasSelection():
            QMessageBox.information(self, "Seleksi kosong", "Blok bagian transkrip yang akan diberi kode.")
            return None
        omap = self.reader._offset_map
        start = omap.from_qt(min(cursor.anchor(), cursor.position()))
        end = omap.from_qt(max(cursor.anchor(), cursor.position()))
        return (start, end) if end > start else None

    def _after_coding(self, code_id: int, message: str):
        recent = [x for x in self.settings.value("recent_code_ids", [], type=list) if x != code_id]
        self.settings.setValue("recent_code_ids", [code_id] + recent[:8])
        self.current_code_id = code_id
        self.refresh_codes()
        self.refresh_reader_highlights()
        self.refresh_references()
        self.statusBar().showMessage(message)

=======
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
    def _add_coding(self, code_id: int, start: int, end: int):
        add_coding(self.conn, self.current_document_id, code_id, start, end)

    def uncode_selection(self):
        if not self._require_project() or not self.current_document_id:
            return
        cursor = self.reader.textCursor()
        if not cursor.hasSelection():
            QMessageBox.information(self, "Seleksi kosong", "Blok teks yang ingin di-uncode.")
            return
        start = self.reader._offset_map.from_qt(min(cursor.anchor(), cursor.position()))
        end = self.reader._offset_map.from_qt(max(cursor.anchor(), cursor.position()))
        rows = self.conn.execute(
            """SELECT DISTINCT k.id,k.name FROM coding c JOIN code k ON k.id=c.code_id
               WHERE c.document_id=? AND c.start_index<? AND c.end_index>?
               ORDER BY k.name COLLATE NOCASE,k.id""",
            (self.current_document_id,end,start)
        ).fetchall()
        if not rows:
            self.statusBar().showMessage("Tidak ada coding pada rentang seleksi.")
            return

        def full_path(code_id):
            parts, seen = [], set()
            row = self.conn.execute("SELECT id,parent_id,name FROM code WHERE id=?", (code_id,)).fetchone()
            while row:
                if row["id"] in seen:
                    break
                seen.add(row["id"])
                parts.append(row["name"])
                row = self.conn.execute(
                    "SELECT id,parent_id,name FROM code WHERE id=?", (row["parent_id"],)
                ).fetchone() if row["parent_id"] else None
            return " / ".join(reversed(parts))

        labels = [full_path(row["id"]) for row in rows]
        if len(rows) == 1:
            code_id = rows[0]["id"]
        else:
            label, ok = QInputDialog.getItem(self, "Pilih kode", "Uncode kode:", labels, 0, False)
            if not ok:
                return
            code_id = rows[labels.index(label)]["id"]
        try:
            self._coding_undo.capture(self.conn, self.current_document_id, "uncode")
            uncode(self.conn, self.current_document_id, code_id, start, end)
            self.refresh_reader_highlights()
            self.refresh_references()
            self.statusBar().showMessage("Coding pada seleksi dihapus.")
        except Exception as exc:
            QMessageBox.critical(self, "Uncode gagal", str(exc))

    def refresh_reader_highlights(self):
        if not self.conn or not self.current_document_id:
            return
        rows = self.conn.execute(
            """SELECT c.start_index,c.end_index,k.name,k.color
            FROM coding c JOIN code k ON k.id=c.code_id
            WHERE c.document_id=? ORDER BY c.start_index,c.end_index""",
            (self.current_document_id,)
        ).fetchall()
        # Split at every boundary so overlapping codes remain visible and named.
        boundaries = sorted({x for r in rows for x in (r["start_index"], r["end_index"])})
        segments = []
        for i in range(len(boundaries) - 1):
            a, b = boundaries[i], boundaries[i + 1]
            active = [r for r in rows if r["start_index"] < b and r["end_index"] > a]
            if not active:
                continue
            if len(active) == 1:
                color = active[0]["color"]
            else:
                color = self.theme["stack"]
            labels = ", ".join(r["name"] for r in active)
            segments.append((a, b, color, labels, len(active)))
        annotations = list_annotations(self.conn, self.current_document_id)
        annotation_ranges = [(r["start_index"], r["end_index"], r["body"]) for r in annotations]
        self.reader.apply_highlights(segments, annotation_ranges)

    # Retrieval ------------------------------------------------------------

    def refresh_references(self):
        self.references_list.clear()
        if not self.conn or not self.current_code_id:
            self.reference_summary.setText("Pilih kode untuk melihat kutipan.")
            return
        code = self.selected_code_info()
        if not code:
            return
        rows = self.conn.execute(
            """SELECT c.id,c.start_index,c.end_index,d.id AS doc_id,d.name,d.content,
            d.content_length FROM coding c JOIN document d ON d.id=c.document_id
            WHERE c.code_id=? ORDER BY d.name,c.start_index""",
            (self.current_code_id,)
        ).fetchall()
        docs = len({r["doc_id"] for r in rows})
        coverage = 0.0
        if self.current_document_id:
            current_ranges = [(r["start_index"], r["end_index"]) for r in rows
                             if r["doc_id"] == self.current_document_id]
            doc = self.current_document()
            if doc:
                coverage = interval_coverage(current_ranges, doc["content_length"])
        for row in rows:
            quote = row["content"][row["start_index"]:row["end_index"]]
            preview = re.sub(r"\s+", " ", quote).strip()
            if len(preview) > 180:
                preview = preview[:177] + "..."
            item = QListWidgetItem(f"{row['name']}\n“{preview}”")
            item.setData(Qt.ItemDataRole.UserRole, (row["doc_id"], row["start_index"], row["end_index"]))
            item.setToolTip(f"{row['name']} • [{row['start_index']}, {row['end_index']})")
            self.references_list.addItem(item)
        self.reference_summary.setText(
            f"<b>{code['name']}</b><br>{len(rows)} references • {docs} files"
            + (f"<br>Coverage dokumen aktif: {coverage:.2f}%" if self.current_document_id else "")
        )

    def open_reference(self, item):
        data = item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return
        doc_id, start, end = data
        for i in range(self.document_list.count()):
            entry = self.document_list.item(i)
            if entry.data(Qt.ItemDataRole.UserRole) == doc_id:
                self.document_list.setCurrentItem(entry)
                break
        if self.current_document_id != doc_id:
            return
        cursor = self.reader.textCursor()
        cursor.setPosition(self.reader._offset_map.to_qt(start))
        cursor.setPosition(self.reader._offset_map.to_qt(end), QTextCursor.MoveMode.KeepAnchor)
        self.reader.setTextCursor(cursor)
        self.reader.ensureCursorVisible()
        self.statusBar().showMessage(f"Kutipan dibuka pada posisi [{start}, {end}).")

    # Memos ----------------------------------------------------------------

    def load_memo_for_document(self):
        if not self.conn:
            return
        self._memo_id = None
        row = self.conn.execute(
            """SELECT id,title,body FROM memo WHERE document_id=?
            ORDER BY updated_at DESC LIMIT 1""", (self.current_document_id,)
        ).fetchone() if self.current_document_id else None
        self.memo_title.blockSignals(True)
        self.memo_body.blockSignals(True)
        self.memo_title.setText(row["title"] if row else "")
        self.memo_body.setPlainText(row["body"] if row else "")
        self.memo_title.blockSignals(False)
        self.memo_body.blockSignals(False)
        self._memo_id = row["id"] if row else None

    def schedule_memo_save(self):
        if self.conn:
            self._memo_timer.start(700)

    def save_memo(self):
        if not self.conn:
            return
        title = normalize_metadata(self.memo_title.text())
        body = normalize_text(self.memo_body.toPlainText())
        if not title and not body:
            return
        try:
            if self._memo_id:
                self.conn.execute(
                    "UPDATE memo SET title=?,body=?,updated_at=datetime('now') WHERE id=?",
                    (title or "Memo tanpa judul", body, self._memo_id)
                )
            else:
                cur = self.conn.execute(
                    "INSERT INTO memo(title,body,document_id) VALUES(?,?,?)",
                    (title or "Memo tanpa judul", body, self.current_document_id)
                )
                self._memo_id = cur.lastrowid
            self.conn.commit()
            self.statusBar().showMessage("Memo tersimpan.")
        except Exception as exc:
            self.conn.rollback()
            self.statusBar().showMessage(f"Memo gagal disimpan: {exc}")

    def new_memo(self):
        self._memo_timer.stop()
        self.save_memo()
        if not self._require_project():
            return
        self.memo_title.clear()
        self.memo_body.clear()
        self._memo_id = None
        self.right_tabs.setCurrentIndex(1)
        self.memo_title.setFocus()

    # Search and frequency -------------------------------------------------

    def search_documents(self):
        if not self._require_project():
            return
        query, ok = QInputDialog.getText(self, "Cari di semua dokumen", "Kata atau frasa:")
        if not ok or not query.strip():
            return
        results = service_search_documents(self.conn, query)
        if not results:
            QMessageBox.information(self, "Hasil pencarian", f"Tidak ditemukan: {query}")
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Hasil pencarian: {query}")
        dialog.resize(720, 500)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        for result in results:
            item = QListWidgetItem(
                f"{result['document_name']}  [{result['start_index']}, {result['end_index']})\n{result['context']}"
            )
            item.setData(Qt.ItemDataRole.UserRole,
                         (result['document_id'], result['start_index'], result['end_index']))
            listing.addItem(item)
        listing.itemDoubleClicked.connect(lambda item: (self._open_search_result(item), dialog.accept()))
        layout.addWidget(listing)
        close = QPushButton("Tutup")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    def _open_search_result(self, item):
        doc_id, start, end = item.data(Qt.ItemDataRole.UserRole)
        for i in range(self.document_list.count()):
            entry = self.document_list.item(i)
            if entry.data(Qt.ItemDataRole.UserRole) == doc_id:
                self.document_list.setCurrentItem(entry)
                break
        if self.current_document_id != doc_id:
            return
        cursor = self.reader.textCursor()
        cursor.setPosition(self.reader._offset_map.to_qt(start))
        cursor.setPosition(self.reader._offset_map.to_qt(end), QTextCursor.MoveMode.KeepAnchor)
        self.reader.setTextCursor(cursor)
        self.reader.ensureCursorVisible()

    def word_frequency(self):
        if not self._require_project():
            return
        text = self.current_document()["content"] if self.current_document_id else ""
        if not text:
            rows = self.conn.execute("SELECT content FROM document").fetchall()
            text = "\n".join(r["content"] for r in rows)
        if not text:
            QMessageBox.information(self, "Frekuensi kata", "Belum ada dokumen.")
            return
        stopwords = {r["word"] for r in self.conn.execute("SELECT word FROM custom_stopword")}
        top = service_word_frequency(text, stopwords, 100)
        dialog = QDialog(self)
        dialog.setWindowTitle("Frekuensi kata")
        dialog.resize(430, 560)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Tanpa stemming. Bentuk kata berbeda dihitung terpisah."))
        listing = QListWidget()
        for word, count in top:
            listing.addItem(f"{word:<24} {count}")
        layout.addWidget(listing)
        close = QPushButton("Tutup")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    def show_coding_frequency(self):
        if not self._require_project():
            return
        rows = coding_frequency(self.conn)
        dialog = QDialog(self)
        dialog.setWindowTitle("Frekuensi coding")
        dialog.resize(620, 480)
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        for row in rows:
            listing.addItem(
                f"{row['code_name']}  |  {row['references_count']} references  |  "
                f"{row['documents_count']} dokumen  |  {row['coded_characters']} karakter"
            )
        layout.addWidget(listing)
        close = QPushButton("Tutup")
        close.clicked.connect(dialog.accept)
        layout.addWidget(close)
        dialog.exec()

    # Annotations ---------------------------------------------------------

    def refresh_annotations(self):
        self.annotations_list.clear()
        if not self.conn or not self.current_document_id:
            return
        for row in list_annotations(self.conn, self.current_document_id):
            item = QListWidgetItem(
                f"[{row['start_index']}, {row['end_index']})  {row['body']}"
            )
            item.setData(Qt.ItemDataRole.UserRole, row['id'])
            item.setData(Qt.ItemDataRole.UserRole + 1, (row['start_index'], row['end_index']))
            self.annotations_list.addItem(item)

    def annotate_selection(self):
        if not self._require_project() or not self.current_document_id:
            return
        cursor = self.reader.textCursor()
        if not cursor.hasSelection():
            QMessageBox.information(self, "Seleksi kosong", "Blok teks yang ingin diberi anotasi.")
            return
        start = self.reader._offset_map.from_qt(min(cursor.anchor(), cursor.position()))
        end = self.reader._offset_map.from_qt(max(cursor.anchor(), cursor.position()))
        body, ok = QInputDialog.getMultiLineText(self, "Anotasi baru", "Catatan pada seleksi:")
        if not ok:
            return
        try:
            create_annotation(self.conn, self.current_document_id, start, end, body)
            self.refresh_annotations()
            self.refresh_reader_highlights()
            self.right_tabs.setCurrentWidget(self.annotations_list)
            self.statusBar().showMessage("Anotasi tersimpan.")
        except Exception as exc:
            QMessageBox.warning(self, "Anotasi gagal", str(exc))

    def open_annotation(self, item):
        bounds = item.data(Qt.ItemDataRole.UserRole + 1)
        if not bounds:
            return
        start, end = bounds
        cursor = self.reader.textCursor()
        cursor.setPosition(self.reader._offset_map.to_qt(start))
        cursor.setPosition(self.reader._offset_map.to_qt(end), QTextCursor.MoveMode.KeepAnchor)
        self.reader.setTextCursor(cursor)
        self.reader.ensureCursorVisible()

    def annotation_context_menu(self, point):
        item = self.annotations_list.itemAt(point)
        if item is None or not self.conn:
            return
        menu = QMenu(self)
        edit_action = menu.addAction("Ubah anotasi")
        delete_action = menu.addAction("Hapus anotasi")
        chosen = menu.exec(self.annotations_list.viewport().mapToGlobal(point))
        annotation_id = item.data(Qt.ItemDataRole.UserRole)
        if chosen == edit_action:
            row = self.conn.execute("SELECT body FROM annotation WHERE id=?", (annotation_id,)).fetchone()
            body, ok = QInputDialog.getMultiLineText(self, "Ubah anotasi", "Catatan:", row['body'] if row else "")
            if ok:
                try:
                    update_annotation(self.conn, annotation_id, body)
                    self.refresh_annotations()
                    self.refresh_reader_highlights()
                except Exception as exc:
                    QMessageBox.warning(self, "Anotasi gagal", str(exc))
        elif chosen == delete_action:
            if QMessageBox.question(self, "Hapus anotasi", "Hapus anotasi ini?") == QMessageBox.StandardButton.Yes:
                delete_annotation(self.conn, annotation_id)
                self.refresh_annotations()
                self.refresh_reader_highlights()

    # Export ----------------------------------------------------------------

    def export_codebook(self):
        if not self._require_project():
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Ekspor codebook", "codebook.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            from qdapp.exporters.codebook import export_codebook_xlsx
            saved_path = export_codebook_xlsx(self.conn, path)
            QMessageBox.information(self, "Ekspor selesai", f"Codebook disimpan:\n{saved_path}")
        except ImportError:
            QMessageBox.warning(self, "Dependensi belum tersedia",
                                "Pasang openpyxl dengan: pip install openpyxl")
        except Exception as exc:
            QMessageBox.critical(self, "Ekspor gagal", str(exc))

    def _all_quote_rows(self):
        return self.conn.execute(
            """SELECT k.name AS code_name,k.color,d.name AS document_name,
            c.start_index,c.end_index,d.content
            FROM coding c JOIN code k ON k.id=c.code_id
            JOIN document d ON d.id=c.document_id
            ORDER BY k.name,d.name,c.start_index"""
        ).fetchall()

    def export_quotes_docx(self):
        if not self._require_project():
            return
        path, _ = QFileDialog.getSaveFileName(self, "Ekspor kutipan", "kutipan-per-kode.docx",
                                              "Word (*.docx)")
        if not path:
            return
        if not path.lower().endswith(".docx"):
            path += ".docx"
        try:
            from docx import Document
            doc = Document()
            doc.add_heading("Kutipan per Kode - NFreeVo", 0)
            rows = self._all_quote_rows()
            current = None
            for row in rows:
                if row["code_name"] != current:
                    current = row["code_name"]
                    doc.add_heading(current, level=1)
                quote = row["content"][row["start_index"]:row["end_index"]]
                p = doc.add_paragraph()
                p.add_run(f"“{quote}”").italic = True
                doc.add_paragraph(
                    f"Sumber: {row['document_name']} | "
                    f"Posisi: [{row['start_index']}, {row['end_index']})"
                )
            doc.save(path)
            QMessageBox.information(self, "Ekspor selesai", f"Kutipan disimpan:\n{path}")
        except ImportError:
            QMessageBox.warning(self, "Dependensi belum tersedia",
                                "Pasang python-docx dengan: pip install python-docx")
        except Exception as exc:
            QMessageBox.critical(self, "Ekspor gagal", str(exc))

    def export_quotes_xlsx(self):
        if not self._require_project():
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Ekspor kutipan", "kutipan-per-kode.xlsx", "Excel (*.xlsx)"
        )
        if not path:
            return
        try:
            from qdapp.exporters.quotes import export_quotes_xlsx
            saved_path = export_quotes_xlsx(self.conn, path)
            QMessageBox.information(self, "Ekspor selesai", f"Kutipan disimpan:\n{saved_path}")
        except ImportError:
            QMessageBox.warning(self, "Dependensi belum tersedia",
                                "Pasang openpyxl dengan: pip install openpyxl")
        except Exception as exc:
            QMessageBox.critical(self, "Ekspor gagal", str(exc))

    # Misc ------------------------------------------------------------------

    def change_reader_font(self, delta):
        font = self.reader.font()
        font.setPointSize(max(10, min(26, font.pointSize() + delta)))
        self.reader.setFont(font)

    def about(self):
        QMessageBox.about(
            self, "Tentang NFreeVo",
            f"<h2>NFreeVo {APP_VERSION}</h2>"
            "<p>Aplikasi analisis data kualitatif offline.</p>"
            "<p>Proyek disimpan secara lokal dalam satu berkas SQLite (.qdaproj).</p>"
            "<p>Versi audit awal. Belum seluruh fitur dalam dokumen rancangan tersedia.</p>"
        )

    def closeEvent(self, event):
        try:
            self._memo_timer.stop()
            self.save_memo()
            if self.conn:
                self.conn.commit()
                self.conn.close()
                self.conn = None
            if self.project_lock:
                self.project_lock.release()
                self.project_lock = None
        except Exception as exc:
            answer = QMessageBox.question(
                self, "Gagal menyimpan", f"Ada masalah saat menyimpan:\n{exc}\nTetap keluar?"
            )
            if answer != QMessageBox.StandardButton.Yes:
                event.ignore()
                return
        event.accept()