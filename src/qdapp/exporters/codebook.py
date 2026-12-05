from qdapp.services.codebook import codebook_rows
from qdapp.exporters.common import ensure_extension, safe_excel_text

def export_codebook_xlsx(conn, path):
    from openpyxl import Workbook
    path = ensure_extension(path, ".xlsx")
    wb = Workbook()
    ws = wb.active
    ws.title = "Codebook"
    ws.append(["Jalur hierarki","Nama","Deskripsi","Files","References"])
    for row in codebook_rows(conn):
        ws.append([safe_excel_text(row[0]),safe_excel_text(row[1]),safe_excel_text(row[2]),row[3],row[4]])
        for cell in ws[ws.max_row][:3]:
            cell.data_type = "s"
    wb.save(path)
    return path
