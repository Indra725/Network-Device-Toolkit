# Build Windows

Prasyarat: Windows 10/11, Python 3.11+.

```powershell
cd windows
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt pyinstaller
python -m unittest discover -s tests -v
python src\main.py
```

Build EXE:

```powershell
pyinstaller --noconfirm --onefile --windowed --name NetworkDeviceToolkit --paths src src\main.py
```

Hasil: `dist\NetworkDeviceToolkit.exe`. Pengguna akhir tidak perlu Python.

GitHub Actions workflow `windows-build.yml` melakukan langkah yang sama di
`windows-latest` dan mengunggah EXE sebagai artifact.
