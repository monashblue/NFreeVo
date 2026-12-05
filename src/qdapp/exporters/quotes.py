from qdapp.exporters.common import ensure_extension, safe_excel_text, split_excel_text
from qdapp.services.retrieval import get_references


def quote_rows(conn):
    return get_references(conn)


def export_quotes_xlsx(conn, path):
    from openpyxl import Workbook
    path = ensure_extension(str(path), ".xlsx")
    wb = Workbook()
    ws = wb.active
    ws.title = "Kutipan"
    ws.append(["Kode", "Dokumen", "Awal", "Akhir", "Bagian", "Kutipan"])
    for row in quote_rows(conn):
        parts = split_excel_text(row["quote"])
        for index, part in enumerate(parts, 1):
            ws.append([safe_excel_text(row["code_name"]), safe_excel_text(row["document_name"]),
                       row["start_index"], row["end_index"], f"{index}/{len(parts)}", safe_excel_text(part)])
            for cell in (ws.cell(ws.max_row, 1), ws.cell(ws.max_row, 2), ws.cell(ws.max_row, 5), ws.cell(ws.max_row, 6)):
                cell.data_type = "s"
    wb.save(path)
    return path


def export_quotes_docx(conn, path):
    from docx import Document
    path = ensure_extension(str(path), ".docx")
    doc = Document()
    doc.add_heading("Kutipan per Kode - NFreeVo", 0)
    current = None
    for row in quote_rows(conn):
        if row["code_name"] != current:
            current = row["code_name"]
            doc.add_heading(current, level=1)
        p = doc.add_paragraph()
        p.add_run("“" + row["quote"] + "”").italic = True
        doc.add_paragraph(f"Sumber: {row['document_name']} | Posisi: [{row['start_index']}, {row['end_index']})")
    doc.save(path)
    return path
