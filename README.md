
# NFreeVo

### Free and Open-Source Qualitative Data Analysis Software

NFreeVo adalah aplikasi desktop untuk membantu proses analisis data kualitatif melalui lingkungan kerja yang terstruktur, praktis, dan mudah digunakan.

NFreeVo dikembangkan sebagai alternatif perangkat lunak analisis data kualitatif dengan mengadaptasi konsep dan alur kerja yang umum digunakan dalam penelitian kualitatif.

Aplikasi ini dirancang untuk mendukung mahasiswa, peneliti, akademisi, dan pengguna lain dalam mengelola serta menganalisis data penelitian.

---

## About NFreeVo

Dalam penelitian kualitatif, proses pengolahan data membutuhkan ketelitian, konsistensi, dan pengelolaan informasi yang baik.

NFreeVo hadir sebagai upaya menyediakan perangkat bantu analisis kualitatif dalam bentuk aplikasi desktop yang dikembangkan secara independen.

Fokus pengembangan NFreeVo meliputi:

- Kemudahan penggunaan.
- Pengelolaan data penelitian yang terstruktur.
- Lingkungan kerja analisis yang terintegrasi.
- Pengembangan fitur secara modular.
- Pengalaman pengguna yang intuitif.

## Features

NFreeVo dikembangkan untuk mendukung berbagai kebutuhan analisis data kualitatif.

Fitur dan modul yang dikembangkan meliputi:

- **Project Management** — pengelolaan proyek penelitian.
- **Data Management** — pengorganisasian data penelitian.
- **Qualitative Coding** — proses pengodean data kualitatif.
- **Memo Management** — pencatatan memo dan pemikiran analitis.
- **Document Analysis** — dukungan terhadap proses analisis dokumen.
- **Reporting** — penyusunan dan ekspor laporan analisis.

Ketersediaan dan cakupan setiap fitur mengikuti versi aplikasi yang digunakan.

## Technology Stack

NFreeVo dikembangkan menggunakan teknologi berikut:

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| PySide6 | Desktop graphical user interface |
| Qt | Application interface framework |
| Pytest | Automated testing |
| PyInstaller | Application packaging |

## System Requirements

Persyaratan lingkungan aplikasi:

- Operating System: Windows 10/11 (pengujian utama).
- Python: Sesuai versi yang didukung oleh dependencies proyek.
- RAM: Disarankan minimal 4 GB.
- Storage: Menyesuaikan kebutuhan proyek dan data penelitian.

**Note:** Kompatibilitas dengan macOS dan Linux masih perlu melalui pengujian tersendiri.

## Installation

### Option 1 — Windows Executable

1. Buka halaman [Releases](../../releases).
2. Unduh versi NFreeVo yang tersedia.
3. Ekstrak file jika didistribusikan dalam bentuk ZIP.
4. Jalankan executable NFreeVo.
5. Ikuti petunjuk penggunaan aplikasi.

### Option 2 — Run from Source

Clone repository:

```bash
git clone https://github.com/USERNAME/NFreeVo.git
```

Masuk ke direktori proyek:

```bash
cd NFreeVo
```

Buat virtual environment:

```bash
python -m venv .venv
```

Aktifkan virtual environment pada Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Jalankan aplikasi menggunakan entry point yang tersedia pada repository.

> Pastikan nama repository dan perintah entry point disesuaikan dengan struktur source code yang digunakan.

## Development

NFreeVo dikembangkan menggunakan pendekatan modular untuk mempermudah pemeliharaan, pengujian, dan penambahan fitur.

Setiap perubahan dikembangkan secara bertahap melalui milestone.

Untuk menjalankan pengujian:

```bash
pytest -q
```

## Project Status

**Current Version: v0.9.0**

NFreeVo berada dalam tahap pengembangan aktif.

Pengembangan dilakukan secara bertahap dengan memperhatikan:

- Stabilitas aplikasi.
- Konsistensi penyimpanan data.
- Keandalan setiap modul.
- Pengalaman pengguna.
- Kesiapan distribusi aplikasi.

## Roadmap

Rencana pengembangan NFreeVo:

- [x] Modular application architecture
- [x] Desktop graphical interface
- [x] Initial automated testing
- [x] Application packaging development
- [ ] Further usability improvements
- [ ] Extended qualitative analysis capabilities
- [ ] Cross-platform compatibility testing
- [ ] Documentation and user guide improvements
- [ ] Stable release

Roadmap dapat berubah mengikuti hasil pengujian dan kebutuhan pengembangan.

## Contributing

Kontribusi terhadap pengembangan NFreeVo sangat terbuka.

Jika ingin berkontribusi:

1. Fork repository ini.
2. Buat branch baru untuk perubahan.
3. Lakukan perubahan dan pengujian.
4. Ajukan Pull Request dengan penjelasan yang jelas.

Pastikan perubahan tidak merusak fungsi yang sudah tersedia.

## Disclaimer

NFreeVo merupakan proyek perangkat lunak independen.

NFreeVo bukan produk resmi, afiliasi, atau bagian dari NVivo maupun Lumivero.

Nama NVivo digunakan hanya sebagai referensi kategori perangkat lunak analisis data kualitatif.

## License

NFreeVo is licensed under the [MIT License](LICENSE).

You are free to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of this software, subject to the conditions of the MIT License.

See the [LICENSE](LICENSE) file for the full license text.

---

**NFreeVo — Making Qualitative Data Analysis More Accessible.**
