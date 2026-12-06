<<<<<<< HEAD
=======
<<<<<<< HEAD
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
# Packaging dan installer (Windows)

Hasil akhir: `dist_installer\NFreeVo-Setup-0.9.0.exe`. Installer ini dipasang per pengguna ke
`C:\Users\<nama>\AppData\Local\Programs\NFreeVo`, tanpa hak administrator.

## Untuk pengguna awam

1. Unduh `NFreeVo-Setup-0.9.0.exe`.
2. Klik dua kali. Jika Windows menampilkan "Windows protected your PC", klik "More info", lalu "Run anyway".
3. Klik "Finish". NFreeVo terpasang dan ikonnya ada di Start Menu dan desktop.

Tidak perlu Python, tidak perlu hak administrator, tidak ada pilihan folder.

## Membuat installer, cara 1: GitHub (disarankan)

Tidak perlu memasang apa pun di komputer Anda. File `.github\workflows\build-installer.yml` mengerjakannya di server GitHub.

1. Letakkan folder `.github` di akar repositori, lalu push.
2. Buka tab Actions, pilih "Build installer", klik "Run workflow".
3. Setelah selesai (sekitar 10 menit), unduh artifact `NFreeVo-Setup` di bagian bawah halaman run.

Untuk rilis yang bisa diunduh publik: `git tag v0.9.0` lalu `git push origin v0.9.0`. Setup.exe otomatis terlampir di halaman Releases.

## Membuat installer, cara 2: di komputer sendiri

1. Pasang Python 64-bit 3.10 atau lebih baru (centang "py launcher") dan Inno Setup 6.3+.
2. Klik dua kali `packaging\build_installer.bat`.
3. Ambil `dist_installer\NFreeVo-Setup-0.9.0.exe`.

Skrip membuat virtualenv `.venv-build`, memasang dependensi, menjalankan PyInstaller
(`NFreeVo.spec`), lalu mengompilasi `installer.iss`. Build harus dijalankan di Windows.

## Isi

| File | Fungsi |
|---|---|
| `run_nfreevo.py` | Titik masuk untuk PyInstaller |
| `NFreeVo.spec` | Build satu file `dist\NFreeVo.exe` (onefile, tanpa konsol), membundel aset, migrasi SQL, importer/exporter |
| `installer.iss` | Skrip Inno Setup: lokasi AppData, shortcut Start Menu, shortcut desktop opsional, uninstaller |
| `build_installer.bat` | Menjalankan semuanya berurutan |

## Cek setelah build (belum pernah dijalankan oleh pembuatnya)

- Aplikasi terbuka dari `dist\NFreeVo.exe` sebelum membuat installer.
- Buat proyek, impor `.txt`, `.docx`, dan `.pdf`, beri kode, ekspor `.xlsx` dan `.docx`.
  Impor PDF dan ekspor memakai pustaka yang dimuat belakangan, jadi di sinilah build paling mungkin kurang.
- Setelah install: ikon Start Menu muncul, `Uninstall` di Settings > Apps menghapus folder aplikasi.
- Uninstall tidak menghapus berkas proyek `.qdaproj`. Pengaturan (tema, proyek terakhir) tersimpan di registry pengguna dan tidak dihapus.

## Catatan

- Mode onefile membongkar isinya ke folder sementara setiap kali aplikasi dibuka, jadi start pertama
  tiap sesi lebih lambat (beberapa detik) daripada build folder. Antivirus juga lebih sering menandainya.
  Jika itu mengganggu, kembalikan ke onedir dengan menambahkan `exclude_binaries=True` pada `EXE` dan blok `COLLECT`.

- Windows SmartScreen bisa memberi peringatan "unknown publisher" karena installer belum ditandatangani.
- Antarmuka installer berbahasa Inggris: Inno Setup tidak menyertakan terjemahan Indonesia resmi.
- Lisensi proyek masih "pending" (lihat `LICENSE`), jadi installer tidak menampilkan halaman lisensi.
  Sebelum didistribusikan, penuhi kewajiban PySide6 (LGPL) di `THIRD_PARTY.md`.
- Asosiasi `.qdaproj` tidak dipasang: `app.py` belum membaca argumen berkas saat dibuka.
<<<<<<< HEAD
=======
=======
# Packaging

Konfigurasi PyInstaller `onedir` dan panduan build Windows dikerjakan pada Milestone 5.
>>>>>>> 7130b88fa9b3162c3ce7a5a157172b19a54944a0
>>>>>>> bc84f0dd8a41a3be3f0477d9bf5e9687b1f4934b
