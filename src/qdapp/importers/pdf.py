from __future__ import annotations

from qdapp.core.textnorm import normalize_text

SCANNED_PDF_MESSAGE = "PDF ini berupa gambar pindaian. Versi ini hanya membaca PDF berbasis teks."
PDF_IMPORT_NOTE = (
    "PDF diimpor dari lapisan teks; OCR tidak dilakukan dan urutan kolom atau tata letak kompleks "
    "perlu diperiksa pada pratinjau."
)


def read_pdf_with_warnings(path: str) -> tuple[str, list[str]]:
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise RuntimeError("Impor PDF membutuhkan pypdfium2.") from exc

    try:
        pdf = pdfium.PdfDocument(path)
    except Exception as exc:
        raise ValueError(f"PDF tidak dapat dibuka atau rusak: {exc}") from exc

    pages: list[str] = []
    try:
        for page_number in range(len(pdf)):
            page = None
            textpage = None
            try:
                page = pdf[page_number]
                textpage = page.get_textpage()
                pages.append(textpage.get_text_range() or "")
            except Exception as exc:
                raise ValueError(
                    f"Teks halaman {page_number + 1} PDF tidak dapat diekstrak: {exc}"
                ) from exc
            finally:
                if textpage is not None:
                    textpage.close()
                if page is not None:
                    page.close()
    finally:
        pdf.close()

    result = normalize_text("\n\n".join(pages))
    if not result.strip():
        raise ValueError(SCANNED_PDF_MESSAGE)
    return result, [PDF_IMPORT_NOTE]


def read_pdf(path: str) -> str:
    return read_pdf_with_warnings(path)[0]
