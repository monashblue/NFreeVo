from __future__ import annotations

from qdapp.core.textnorm import normalize_text

DOCX_IMPORT_NOTE = "Header, footer, dan catatan kaki tidak diimpor pada versi MVP."


def read_docx_with_warnings(path: str) -> tuple[str, list[str]]:
    try:
        from docx import Document
        from docx.text.paragraph import Paragraph
        from docx.table import Table
    except ImportError as exc:
        raise RuntimeError("Impor DOCX membutuhkan python-docx.") from exc

    try:
        doc = Document(path)
    except Exception as exc:
        raise ValueError(f"DOCX tidak dapat dibuka atau rusak: {exc}") from exc

    parts: list[str] = []
    # Walk body XML so paragraphs and tables retain their original order.
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            parts.append(Paragraph(child, doc).text)
        elif child.tag.endswith("}tbl"):
            table = Table(child, doc)
            for row in table.rows:
                parts.append("\t".join(cell.text for cell in row.cells))
    return normalize_text("\n".join(parts)), [DOCX_IMPORT_NOTE]


def read_docx(path: str) -> str:
    return read_docx_with_warnings(path)[0]
