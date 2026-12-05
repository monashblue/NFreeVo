# UI tests

Pengujian widget menggunakan `pytest-qt`. Jalankan pada lingkungan desktop yang memiliki PySide6:

```powershell
pytest -q tests/ui
```

Tes pembaca memeriksa status hanya-baca, pemuatan transkrip panjang, pemetaan seleksi emoji dari UTF-16 Qt ke code point Python, dan pengaturan tipografi/pembungkusan baris. Tes ini belum menggantikan uji gulir manual pada Windows.
