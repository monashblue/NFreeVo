from pathlib import Path
import pytest

from qdapp.importers.txt import read_txt
from qdapp.importers.pdf import SCANNED_PDF_MESSAGE


def test_txt_utf16_bom_is_decoded_before_legacy_fallback(tmp_path):
    path = tmp_path / "utf16.txt"
    path.write_bytes("Baris satu\r\nBaris dua".encode("utf-16"))
    assert read_txt(str(path)) == "Baris satu\nBaris dua"


def test_txt_utf8_bom_and_nfc_normalization(tmp_path):
    path = tmp_path / "utf8.txt"
    path.write_bytes("Cafe\u0301".encode("utf-8-sig"))
    assert read_txt(str(path)) == "Café"


def test_txt_non_utf8_requires_explicit_windows1252(tmp_path):
    path = tmp_path / "legacy.txt"
    path.write_bytes("café".encode("cp1252"))
    with pytest.raises(UnicodeDecodeError):
        read_txt(str(path))
    assert read_txt(str(path), "cp1252") == "café"


def test_scanned_pdf_message_is_explicit():
    assert SCANNED_PDF_MESSAGE == "PDF ini berupa gambar pindaian. Versi ini hanya membaca PDF berbasis teks."


def test_docx_preserves_paragraph_and_table_order_and_warns(tmp_path):
    docx = pytest.importorskip("docx")
    from qdapp.importers.docx import read_docx_with_warnings, DOCX_IMPORT_NOTE
    path = tmp_path / "ordered.docx"
    document = docx.Document()
    document.add_paragraph("Sebelum tabel")
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Kolom A"
    table.cell(0, 1).text = "Kolom B"
    document.add_paragraph("Sesudah tabel")
    document.save(path)

    content, warnings = read_docx_with_warnings(str(path))
    assert content == "Sebelum tabel\nKolom A\tKolom B\nSesudah tabel"
    assert DOCX_IMPORT_NOTE in warnings


def test_pdf_text_layer_is_read_and_scanned_pdf_is_rejected(tmp_path):
    reportlab = pytest.importorskip("reportlab.pdfgen.canvas")
    from reportlab.pdfgen import canvas
    from qdapp.importers.pdf import read_pdf

    text_path = tmp_path / "text.pdf"
    pdf = canvas.Canvas(str(text_path))
    pdf.drawString(72, 720, "Transkrip PDF")
    pdf.save()
    assert "Transkrip PDF" in read_pdf(str(text_path))

    scan_path = tmp_path / "scan.pdf"
    pdf = canvas.Canvas(str(scan_path))
    pdf.showPage()
    pdf.save()
    with pytest.raises(ValueError, match="gambar pindaian"):
        read_pdf(str(scan_path))


def test_corrupt_docx_has_actionable_error(tmp_path):
    from qdapp.importers.docx import read_docx

    path = tmp_path / "rusak.docx"
    path.write_bytes(b"bukan dokumen word")
    with pytest.raises(ValueError, match="DOCX tidak dapat dibuka atau rusak"):
        read_docx(str(path))


def test_pdf_import_returns_preview_warning_and_preserves_page_boundary(tmp_path):
    pytest.importorskip("reportlab.pdfgen.canvas")
    from reportlab.pdfgen import canvas
    from qdapp.importers.pdf import read_pdf_with_warnings, PDF_IMPORT_NOTE

    path = tmp_path / "multi-page.pdf"
    pdf = canvas.Canvas(str(path))
    pdf.drawString(72, 720, "Halaman pertama")
    pdf.showPage()
    pdf.drawString(72, 720, "Halaman kedua")
    pdf.save()

    content, warnings = read_pdf_with_warnings(str(path))
    assert content == "Halaman pertama\n\nHalaman kedua"
    assert warnings == [PDF_IMPORT_NOTE]


def test_invalid_pdf_has_actionable_error(tmp_path):
    from qdapp.importers.pdf import read_pdf

    path = tmp_path / "rusak.pdf"
    path.write_bytes(b"bukan berkas PDF")
    with pytest.raises(ValueError, match="PDF tidak dapat dibuka atau rusak"):
        read_pdf(str(path))
