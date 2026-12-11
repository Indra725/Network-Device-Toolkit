# Changelog

## 0.1.1 - 2026-12-12

### Diperbaiki
- GUI Windows diganti dari PySide6/Qt6 ke Tkinter bawaan Python karena
  EXE gagal dibuka di Winlator (DLL load failed while importing QtCore).
  Semua fitur dipertahankan, dependensi eksternal Windows dihapus.

## 0.1.0 - 2026-12-12

Rilis awal Network Device Toolkit.

### Ditambahkan
- Aplikasi Windows PySide6 dark mode: IP scanner, port tester,
  ping/traceroute, DNS lookup, info interface, terminal TCP,
  XML viewer/editor, GZIP analyzer, backup/restore lokal,
  perbandingan konfigurasi, activity log.
- Aplikasi Android Kotlin + Jetpack Compose dengan fungsi inti yang sama.
- Unit test modul inti Windows dan Android.
- GitHub Actions build EXE (PyInstaller) dan APK (Gradle) sebagai artifact.
- Dokumentasi Bahasa Indonesia.
