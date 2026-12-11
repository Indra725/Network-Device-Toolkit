"""GUI PySide6 Network Device Toolkit (dark mode, Bahasa Indonesia)."""
from __future__ import annotations

import threading
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMainWindow, QMessageBox, QPushButton, QStackedWidget, QTextEdit,
    QVBoxLayout, QWidget,
)

from . import __version__
from .activity import ActivityLogger
from .file_tools import (analyze_file, backup_file, compare_files, format_xml,
                         parse_xml_text, restore_file, validate_xml_for_save)
from .network_tools import (check_ports, dns_lookup, interface_info, ping,
                            scan_subnet, traceroute)
from .tcp_client import TcpClient
from .validation import parse_ports

DARK_STYLE = """
QWidget { background: #12161d; color: #e6edf3; font-size: 13px; }
QListWidget { background: #0d1117; border: none; }
QListWidget::item:selected { background: #1f6feb; }
QLineEdit, QTextEdit { background: #0d1117; border: 1px solid #30363d; border-radius: 6px; padding: 6px; }
QPushButton { background: #1f6feb; border: none; border-radius: 6px; padding: 8px 14px; }
QPushButton:hover { background: #388bfd; }
QPushButton:disabled { background: #30363d; }
"""

MENUS = ["Dashboard", "IP Scanner", "Port Tester", "Ping & Traceroute", "DNS Lookup",
         "Interface Info", "TCP Terminal", "XML Viewer/Editor", "GZIP Analyzer",
         "Backup & Restore", "Bandingkan Konfigurasi", "Activity Log", "Tentang"]


class MainWindow(QMainWindow):
    output_ready = Signal(str)
    task_done = Signal(str, object)

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Network Device Toolkit v{__version__}")
        self.resize(1080, 700)
        self.logger = ActivityLogger(Path.home() / "NetworkDeviceToolkit" / "activity.log")
        self.tcp = TcpClient(on_data=lambda t: self.output_ready.emit(t))
        self.output_ready.connect(self._append_tcp)
        self.task_done.connect(lambda text, out: out.setPlainText(text))

        self.sidebar = QListWidget()
        self.sidebar.addItems(MENUS)
        self.sidebar.setFixedWidth(210)
        self.pages = QStackedWidget()
        self.builders = [self._page_dashboard, self._page_scanner, self._page_ports,
                         self._page_ping, self._page_dns, self._page_interfaces,
                         self._page_tcp, self._page_xml, self._page_gzip,
                         self._page_backup, self._page_compare, self._page_log,
                         self._page_about]
        for builder in self.builders:
            self.pages.addWidget(builder())
        self.sidebar.currentRowChanged.connect(self.pages.setCurrentIndex)
        self.sidebar.setCurrentRow(0)

        layout = QHBoxLayout()
        layout.addWidget(self.sidebar)
        layout.addWidget(self.pages, 1)
        central = QWidget()
        central.setLayout(layout)
        self.setCentralWidget(central)
        self.logger.log("Aplikasi dimulai.")

    # -- helper ---------------------------------------------------------
    def _run_async(self, fn, out: QTextEdit):
        out.setPlainText("Memproses...")

        def worker():
            try:
                result = fn()
            except Exception as exc:  # tampilkan error apa adanya
                result = f"ERROR: {exc}"
            self.task_done.emit(str(result), out)

        threading.Thread(target=worker, daemon=True).start()

    def _append_tcp(self, text: str):
        if hasattr(self, "tcp_out"):
            self.tcp_out.moveCursor(self.tcp_out.textCursor().MoveOperation.End)
            self.tcp_out.insertPlainText(text)

    @staticmethod
    def _page(title: str) -> tuple[QWidget, QVBoxLayout, QTextEdit]:
        page = QWidget()
        layout = QVBoxLayout(page)
        label = QLabel(title)
        label.setFont(QFont("", 16, QFont.Weight.Bold))
        layout.addWidget(label)
        out = QTextEdit()
        out.setReadOnly(True)
        return page, layout, out

    @staticmethod
    def _row(*widgets) -> QHBoxLayout:
        row = QHBoxLayout()
        for widget in widgets:
            row.addWidget(widget)
        return row

    # -- halaman --------------------------------------------------------
    def _page_dashboard(self):
        page, layout, out = self._page("Dashboard")
        layout.addWidget(QLabel(
            "Perangkat bantu teknisi jaringan: scanner IP, tes port, ping/traceroute, "
            "DNS, terminal TCP, XML/GZIP analyzer, backup/restore file lokal, dan "
            "perbandingan konfigurasi. Gunakan hanya pada jaringan yang Anda kelola "
            "atau yang Anda berwenang mengujinya."))
        button = QPushButton("Tampilkan info interface lokal")
        button.clicked.connect(lambda: self._run_async(
            lambda: "\n".join(f"{e['interface']}: {e['address']}" for e in interface_info()), out))
        layout.addWidget(button)
        layout.addWidget(out, 1)
        return page

    def _page_scanner(self):
        page, layout, out = self._page("IP Address Scanner (TCP probe)")
        cidr = QLineEdit("192.168.1.0/24")
        ports = QLineEdit("80,443,22,23")
        button = QPushButton("Scan")

        def work():
            found = scan_subnet(cidr.text(), tuple(parse_ports(ports.text())))
            self.logger.log(f"Scan {cidr.text()}: {len(found)} host terdeteksi.")
            if not found:
                return "Tidak ada host dengan port probe terbuka pada subnet ini."
            return "\n".join(f"{h.ip}\tport terbuka: {h.open_ports}\t{h.hostname}" for h in found)

        button.clicked.connect(lambda: self._run_async(work, out))
        layout.addLayout(self._row(QLabel("CIDR:"), cidr, QLabel("Port probe:"), ports, button))
        layout.addWidget(out, 1)
        return page

    def _page_ports(self):
        page, layout, out = self._page("TCP Port Connectivity Tester")
        host = QLineEdit("192.168.1.1")
        ports = QLineEdit("80,443,22,23,53,8080")
        button = QPushButton("Tes Port")

        def work():
            results = check_ports(host.text(), parse_ports(ports.text()))
            self.logger.log(f"Tes port {host.text()}: {sum(r.open for r in results)} terbuka.")
            return "\n".join(
                f"{r.host}:{r.port}\t{'TERBUKA' if r.open else 'tertutup'}"
                + (f"\t{r.latency_ms:.0f} ms" if r.latency_ms is not None else f"\t{r.error}")
                for r in results)

        button.clicked.connect(lambda: self._run_async(work, out))
        layout.addLayout(self._row(QLabel("Host:"), host, QLabel("Port:"), ports, button))
        layout.addWidget(out, 1)
        return page

    def _page_ping(self):
        page, layout, out = self._page("Ping & Traceroute")
        host = QLineEdit("192.168.1.1")
        ping_btn = QPushButton("Ping")
        trace_btn = QPushButton("Traceroute")
        ping_btn.clicked.connect(lambda: self._run_async(lambda: ping(host.text()), out))
        trace_btn.clicked.connect(lambda: self._run_async(lambda: traceroute(host.text()), out))
        layout.addLayout(self._row(QLabel("Host:"), host, ping_btn, trace_btn))
        layout.addWidget(out, 1)
        return page

    def _page_dns(self):
        page, layout, out = self._page("DNS Lookup")
        name = QLineEdit("example.com")
        button = QPushButton("Lookup")

        def work():
            result = dns_lookup(name.text())
            return (f"Nama: {result['name']}\nAlamat: {', '.join(result['addresses'])}\n"
                    f"Reverse: {result['reverse'] or '-'}")

        button.clicked.connect(lambda: self._run_async(work, out))
        layout.addLayout(self._row(QLabel("Nama host:"), name, button))
        layout.addWidget(out, 1)
        return page

    def _page_interfaces(self):
        page, layout, out = self._page("Network Interface Information")
        button = QPushButton("Muat Info Interface")
        button.clicked.connect(lambda: self._run_async(
            lambda: "\n".join(f"{e['interface']}: {e['address']}" for e in interface_info()), out))
        layout.addWidget(button)
        layout.addWidget(out, 1)
        return page

    def _page_tcp(self):
        page, layout, out = self._page("TCP Client Terminal")
        self.tcp_out = out
        host = QLineEdit("192.168.1.1")
        port = QLineEdit("23")
        connect_btn = QPushButton("Connect")
        disconnect_btn = QPushButton("Disconnect")
        message = QLineEdit()
        message.setPlaceholderText("Ketik teks lalu Enter untuk mengirim")
        send_btn = QPushButton("Kirim")

        def connect():
            try:
                self.tcp.connect(host.text(), int(port.text()))
                out.append(f"Terhubung ke {host.text()}:{port.text()}")
                self.logger.log(f"TCP connect {host.text()}:{port.text()}")
            except Exception as exc:
                QMessageBox.warning(self, "Gagal terhubung", str(exc))

        def send():
            try:
                self.tcp.send(message.text())
                out.append(f"> {message.text()}")
                message.clear()
            except Exception as exc:
                QMessageBox.warning(self, "Gagal mengirim", str(exc))

        connect_btn.clicked.connect(connect)
        disconnect_btn.clicked.connect(lambda: (self.tcp.disconnect(), out.append("Terputus.")))
        send_btn.clicked.connect(send)
        message.returnPressed.connect(send)
        layout.addLayout(self._row(QLabel("Host:"), host, QLabel("Port:"), port,
                                   connect_btn, disconnect_btn))
        layout.addWidget(out, 1)
        layout.addLayout(self._row(message, send_btn))
        return page

    def _page_xml(self):
        page, layout, out = self._page("XML Viewer & Editor (file lokal)")
        editor = QTextEdit()
        editor.setReadOnly(False)
        self._xml_path = None
        open_btn = QPushButton("Buka XML")
        parse_btn = QPushButton("Parse / Ringkasan")
        format_btn = QPushButton("Format Rapi")
        save_btn = QPushButton("Simpan (validasi dulu)")

        def open_file():
            path, _ = QFileDialog.getOpenFileName(self, "Buka XML", "", "XML (*.xml);;Semua (*)")
            if path:
                self._xml_path = path
                editor.setPlainText(Path(path).read_text(encoding="utf-8", errors="replace"))
                self.logger.log(f"Buka XML {path}")

        def parse():
            try:
                summary = parse_xml_text(editor.toPlainText())
                out.setPlainText(f"Root: {summary['root']}\nElemen: {summary['elements']}\n"
                                 + "\n".join(f"{t}: {c}" for t, c in summary["tags"].items()))
            except Exception as exc:
                out.setPlainText(f"ERROR: {exc}")

        def save():
            try:
                validate_xml_for_save(editor.toPlainText())
            except Exception as exc:
                QMessageBox.warning(self, "XML tidak valid", str(exc))
                return
            path = self._xml_path
            if not path:
                path, _ = QFileDialog.getSaveFileName(self, "Simpan XML", "", "XML (*.xml)")
            if path:
                Path(path).write_text(editor.toPlainText(), encoding="utf-8")
                self._xml_path = path
                self.logger.log(f"Simpan XML {path}")
                out.setPlainText(f"Tersimpan: {path}")

        open_btn.clicked.connect(open_file)
        parse_btn.clicked.connect(parse)
        format_btn.clicked.connect(lambda: editor.setPlainText(
            format_xml(editor.toPlainText())) if editor.toPlainText() else None)
        save_btn.clicked.connect(save)
        layout.addLayout(self._row(open_btn, parse_btn, format_btn, save_btn))
        layout.addWidget(editor, 2)
        layout.addWidget(out, 1)
        return page

    def _page_gzip(self):
        page, layout, out = self._page("GZIP & Format File Analyzer")
        button = QPushButton("Pilih File")

        def choose():
            path, _ = QFileDialog.getOpenFileName(self, "Pilih file")
            if path:
                info = analyze_file(path)
                out.setPlainText("\n".join(f"{k}: {v}" for k, v in info.items()))
                self.logger.log(f"Analisis file {path}: {info['format']}")

        button.clicked.connect(choose)
        layout.addWidget(button)
        layout.addWidget(out, 1)
        return page

    def _page_backup(self):
        page, layout, out = self._page("File Backup & Restore (lokal)")
        backup_btn = QPushButton("Backup File...")
        restore_btn = QPushButton("Restore File...")

        def backup():
            source, _ = QFileDialog.getOpenFileName(self, "File yang di-backup")
            if not source:
                return
            dest = QFileDialog.getExistingDirectory(self, "Folder tujuan backup")
            if dest:
                manifest = backup_file(source, dest)
                out.setPlainText(f"Backup: {manifest['backup']}\nSHA-256: {manifest['sha256']}")
                self.logger.log(f"Backup {source} -> {manifest['backup']}")

        def restore():
            backup_path, _ = QFileDialog.getOpenFileName(self, "File backup")
            if not backup_path:
                return
            target, _ = QFileDialog.getSaveFileName(self, "Restore ke file")
            if not target:
                return
            confirm = QMessageBox.question(
                self, "Konfirmasi restore",
                "File tujuan yang sudah ada akan di-backup pengaman dulu. Lanjutkan?")
            if confirm == QMessageBox.StandardButton.Yes:
                result = restore_file(backup_path, target)
                out.setPlainText(f"Restore selesai: {result['restored']}\n"
                                 f"SHA-256: {result['sha256']}\n"
                                 f"Backup pengaman: {result['safety_backup'] or '-'}")
                self.logger.log(f"Restore {backup_path} -> {target}")

        backup_btn.clicked.connect(backup)
        restore_btn.clicked.connect(restore)
        layout.addLayout(self._row(backup_btn, restore_btn))
        layout.addWidget(out, 1)
        return page

    def _page_compare(self):
        page, layout, out = self._page("Configuration File Comparison")
        self._compare_paths: list[str] = []
        label = QLabel("Belum ada file dipilih.")
        choose_btn = QPushButton("Pilih 2 File & Bandingkan")

        def choose():
            paths, _ = QFileDialog.getOpenFileNames(self, "Pilih tepat 2 file")
            if len(paths) != 2:
                QMessageBox.information(self, "Pilih 2 file", "Pilih tepat dua file untuk dibandingkan.")
                return
            label.setText(f"{paths[0]}  vs  {paths[1]}")
            out.setPlainText(compare_files(paths[0], paths[1]))
            self.logger.log("Bandingkan dua file konfigurasi.")

        choose_btn.clicked.connect(choose)
        layout.addWidget(label)
        layout.addWidget(choose_btn)
        layout.addWidget(out, 1)
        return page

    def _page_log(self):
        page, layout, out = self._page("Activity Log")
        button = QPushButton("Muat Ulang Log")
        button.clicked.connect(lambda: out.setPlainText(self.logger.text()))
        layout.addWidget(button)
        layout.addWidget(out, 1)
        out.setPlainText(self.logger.text())
        return page

    def _page_about(self):
        page, layout, out = self._page("Tentang")
        out.setPlainText(
            f"Network Device Toolkit v{__version__}\n\n"
            "Perangkat bantu teknisi jaringan untuk Windows dan Android.\n"
            "Gunakan hanya pada jaringan/perangkat yang Anda miliki atau berwenang kelola.\n"
            "Lisensi MIT.")
        layout.addWidget(out, 1)
        return page


def main() -> int:
    app = QApplication([])
    app.setStyleSheet(DARK_STYLE)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
