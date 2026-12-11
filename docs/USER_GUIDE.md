# Panduan Pengguna

Gunakan aplikasi hanya pada jaringan/perangkat yang Anda miliki atau
berwenang Anda uji.

## IP Scanner
Masukkan CIDR (contoh `192.168.1.0/24`, maksimal 256 host) dan port probe.
Host terdeteksi bila salah satu port probe terbuka. Ini deteksi TCP, bukan
ICMP: host yang menutup semua port probe tidak terdeteksi.

## Port Tester
Masukkan host dan daftar port (`80,443,8000-8002`). Hasil menampilkan
status terbuka/tertutup dan latensi koneksi.

## Ping & Traceroute
Memakai perintah sistem operasi. Di Android, traceroute tidak tersedia di
banyak perangkat; aplikasi menampilkan error apa adanya.

## DNS Lookup
Menampilkan alamat hasil resolusi nama host.

## TCP Terminal
Koneksi TCP generik ke host/port yang Anda tentukan, untuk server yang
diizinkan. Teks dikirim per baris; respons ditampilkan langsung.

## XML Viewer/Editor
Buka file XML lokal, lihat ringkasan struktur, format rapi, dan simpan
setelah validasi XML lolos. File tidak dikirim ke mana pun.

## GZIP Analyzer
Mengenali gzip, gzip+tar, zip, XML, teks, dan biner, lengkap dengan ukuran
dan SHA-256. File gzip rusak dilaporkan sebagai rusak.

## Backup & Restore
Backup menyalin file dengan timestamp dan manifest SHA-256, lalu
memverifikasi hash. Restore di Windows membuat backup pengaman file tujuan
sebelum menimpa dan memverifikasi hash hasil. Di Android restore menulis ke
lokasi yang dipilih lewat dialog sistem.

## Bandingkan Konfigurasi
Menampilkan diff dua file/teks konfigurasi.

## Activity Log
Mencatat aktivitas aplikasi secara lokal tanpa menyimpan kredensial.
