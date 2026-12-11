# Network Device Toolkit

Perangkat bantu teknisi jaringan untuk **Windows 10/11** dan **Android 10+**:
diagnostik jaringan lokal dan pengelolaan file konfigurasi secara lokal.

## Fitur

1. IP Address Scanner (probe TCP, subnet maks /24)
2. TCP Port Connectivity Tester
3. Ping dan Traceroute
4. DNS Lookup
5. Network Interface Information
6. TCP Client Terminal untuk server yang diizinkan
7. XML Viewer dan Editor untuk file lokal
8. GZIP dan format file analyzer (gzip, gzip+tar, zip, XML, teks, biner)
9. File Backup dan Restore lokal dengan verifikasi SHA-256
10. Configuration File Comparison (diff)
11. Activity Logger
12. Dark Mode Dashboard

## Teknologi

- Windows: Python 3.11+ dan Tkinter (bawaan Python), build EXE dengan PyInstaller.
- Android: Kotlin dan Jetpack Compose, build APK dengan Gradle.
- Modul inti Windows hanya memakai standard library Python.

## Status

Versi 0.1.0. Modul inti Windows teruji unit test lokal. Build EXE/APK
diverifikasi lewat GitHub Actions; pengujian perangkat fisik dicatat terpisah
dan belum diklaim sebelum benar-benar dilakukan.

## Keamanan penggunaan

Gunakan hanya pada jaringan dan perangkat yang Anda miliki atau yang Anda
berwenang mengujinya. Scanner dibatasi maksimal 256 host per pemindaian.
Aplikasi tidak mengirim file konfigurasi ke server eksternal.

## Dokumentasi

- [Instalasi](docs/INSTALLATION.md)
- [Build Windows](docs/WINDOWS_BUILD.md)
- [Build Android](docs/ANDROID_BUILD.md)
- [Panduan Pengguna](docs/USER_GUIDE.md)

## Lisensi

MIT. Lihat [LICENSE](LICENSE).
