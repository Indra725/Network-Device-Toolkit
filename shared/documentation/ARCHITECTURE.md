# Arsitektur

- `windows/src/network_toolkit/` - modul inti Python (stdlib) terpisah dari
  GUI PySide6 (`app.py`) agar dapat diuji tanpa GUI.
- `android/app/src/main/java/id/daffiyanet/networktoolkit/NetworkCore.kt` -
  logika inti Kotlin yang dapat diuji unit test JVM.
- `MainActivity.kt` - UI Jetpack Compose.
- Fungsi inti kedua platform konsisten: validasi host/port/CIDR, port tester,
  DNS, XML, GZIP, hash, perbandingan teks.
