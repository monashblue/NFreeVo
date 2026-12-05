# NFreeVo 0.9.0 - Milestone 6

Aplikasi desktop offline analisis data kualitatif berbasis Python, PySide6, dan SQLite.

## Menjalankan dari source (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[import,export,dev]"
python -m qdapp
```

Jika Python Launcher tidak tersedia, ganti `py -3.11` dengan `python`.

## Menjalankan pengujian

```powershell
.venv\Scripts\Activate.ps1
pytest -q
```

## Fitur Milestone 3

- Alur impor TXT UTF-8/UTF-8 BOM dan UTF-16 BOM; Windows-1252 hanya setelah persetujuan pengguna.
- Pratinjau isi sebelum disimpan ke proyek.
- Pembaca dokumen hanya-baca dengan pembungkusan baris mengikuti lebar panel.
- Tipografi pembaca Source Serif 4 pada ukuran awal 14 pt dan kontrol zoom.
- Seleksi teks dikonversi dari offset UTF-16 Qt ke code point Python, termasuk karakter di luar BMP seperti emoji.
- Integritas teks diperiksa menggunakan SHA-256 dan panjang konten saat dokumen dibuka.
- Pengujian UI untuk transkrip panjang, status hanya-baca, ukuran font, pembungkusan baris, dan seleksi emoji.

## Fitur Milestone 2

- Folder bertingkat: buat, ganti nama, pindahkan, dan hapus folder daun. Folder yang dihapus harus tidak memiliki subfolder; dokumen di dalamnya dipindahkan ke tingkat teratas.
- Dokumen: impor ke folder aktif, ganti nama, pindahkan folder, dan hapus dengan konfirmasi jumlah coding/kutipan serta anotasi yang ikut terhapus.
- Penghapusan dokumen membuat cadangan proyek terlebih dahulu.
- Impor banyak berkas dengan pratinjau dan persetujuan/batal per berkas.
- DOCX: paragraf dan tabel diproses sesuai urutan body; header, footer, dan catatan kaki dinyatakan tidak diimpor.
- PDF: ekstraksi lapisan teks; PDF pindaian ditolak dengan pesan khusus.
- Isi dokumen dinormalisasi dan dikunci setelah impor.

## Fitur fondasi Milestone 1

- Konversi offset code point Unicode dan UTF-16 Qt.
- Normalisasi teks impor (baris baru, karakter kontrol, surrogate, NFC).
- Operasi interval gabung, potong, dan coverage.
- Semua koneksi SQLite melalui `db.connection.connect_db()` dengan `foreign_keys=ON`, `synchronous=FULL`, `journal_mode=DELETE`, dan `busy_timeout`.
- Lock sidecar eksklusif, backup, validasi proyek, dan pemeriksaan `PRAGMA quick_check`.

## Catatan keselamatan data

- Proyek SQLite lokal belum dienkripsi. Siapa pun yang memiliki file `.qdaproj` dapat membacanya.
- Ekstraksi PDF tidak melakukan OCR dan tidak menjamin urutan kolom kompleks; pratinjau wajib diperiksa pengguna.
- Uji gulir transkrip panjang tetap perlu dilakukan secara manual pada Windows.

## Pengujian

```powershell
python -m compileall -q src tests
pytest -q
```


## Milestone 4 (v0.6.0)\n\n- Hierarchical codebook: create, rename, move, and delete codes.\n- Context menu for code management; deletion creates a database backup first.\n- Coding and uncoding snapshots can be undone during the current session with `Ctrl+Z`.\n- Recent codes can be applied to the current selection with `Ctrl+1` through `Ctrl+9`.\n- Coding ranges remain stored as Python Unicode code-point offsets in SQLite and highlights are rebuilt from persisted rows when a project opens.\n\n\n## Milestone 5 (v0.7.0)\n\n- Retrieval kutipan terpusat melalui `services/retrieval.py` dengan validasi rentang sumber.\n- Ekspor DOCX dan XLSX memakai hasil retrieval yang sama.\n- Uji integrasi memastikan kutipan Unicode/emoji dan posisi sumber tetap tepat serta teks Excel disimpan sebagai teks literal.\n

## Milestone 6 (v0.9.0)

- DOCX yang rusak menghasilkan pesan kesalahan yang dapat ditindaklanjuti.
- PDF yang rusak atau gagal diekstrak menghasilkan pesan yang menyebut berkas/halaman terkait.
- Ekstraksi PDF menutup objek halaman dan text page meskipun proses gagal.
- Pratinjau PDF menampilkan catatan bahwa OCR tidak dilakukan dan tata letak kompleks perlu diperiksa.
- Pengujian integrasi mencakup DOCX rusak, PDF rusak, PDF multi-halaman, batas halaman, dan catatan pratinjau.


## Milestone 7 — Memo, anotasi, pencarian, dan frekuensi

- Memo analitis per dokumen disimpan otomatis di database proyek.
- Anotasi terikat pada rentang teks dengan offset code point Unicode; anotasi dapat dibuat, dibuka kembali pada posisi sumber, diedit, dan dihapus.
- Pencarian literal kata/frasa lintas dokumen menampilkan posisi half-open `[start, end)` dan konteks.
- Frekuensi kata mendukung stopword proyek; frekuensi coding menampilkan jumlah references, dokumen, dan karakter yang dikode.
- Isi dokumen sumber tetap immutable.
