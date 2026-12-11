"""GUI Tkinter Network Device Toolkit (dark mode, Bahasa Indonesia).

Tkinter dipakai agar EXE berjalan di Windows 10/11 dan juga di Winlator
(Wine di Android); PySide6/Qt6 gagal dimuat di Winlator
(DLL load failed while importing QtCore).
"""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import __version__
from .activity import ActivityLogger
from .file_tools import (analyze_file, backup_file, compare_files, format_xml,
                         parse_xml_text, restore_file, validate_xml_for_save)
from .network_tools import (check_ports, dns_lookup, interface_info, ping,
                            scan_subnet, traceroute)
from .tcp_client import TcpClient
from .validation import parse_ports

BG = "#12161d"
PANEL = "#0d1117"
FG = "#e6edf3"
ACCENT = "#1f6feb"

MENUS = ["Dashboard", "IP Scanner", "Port Tester", "Ping & Traceroute", "DNS Lookup",
         "Interface Info", "TCP Terminal", "XML Viewer/Editor", "GZIP Analyzer",
         "Backup & Restore", "Bandingkan Konfigurasi", "Activity Log", "Tentang"]


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Network Device Toolkit v{__version__}")
        self.geometry("1080x700")
        self.configure(bg=BG)
        self.logger = ActivityLogger(Path.home() / "NetworkDeviceToolkit" / "activity.log")
        self._queue: queue.Queue = queue.Queue()
        self.tcp = TcpClient(on_data=lambda t: self._queue.put(("tcp", t)))
        self._xml_path: str | None = None

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("TButton", background=ACCENT, foreground="white", padding=6)
        style.configure("TEntry", fieldbackground=PANEL, foreground=FG)

        sidebar = tk.Listbox(self, width=26, bg=PANEL, fg=FG, selectbackground=ACCENT,
                             borderwidth=0, highlightthickness=0, font=("", 11))
        for menu in MENUS:
            sidebar.insert(tk.END, menu)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.bind("<<ListboxSelect>>", self._on_menu)

        self.content = ttk.Frame(self)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=12)
        self.pages: dict[str, ttk.Frame] = {}
        builders = [self._page_dashboard, self._page_scanner, self._page_ports,
                    self._page_ping, self._page_dns, self._page_interfaces,
                    self._page_tcp, self._page_xml, self._page_gzip,
                    self._page_backup, self._page_compare, self._page_log,
                    self._page_about]
        for menu, builder in zip(MENUS, builders):
            page = builder()
            self.pages[menu] = page
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._show(MENUS[0])
        sidebar.selection_set(0)
        self.logger.log("Aplikasi dimulai.")
        self.after(100, self._poll_queue)

    # -- helper ---------------------------------------------------------
    def _on_menu(self, _event):
        selection = _event.widget.curselection()
        if selection:
            self._show(MENUS[selection[0]])

    def _show(self, menu: str):
        self.pages[menu].tkraise()
        if menu == "Activity Log" and hasattr(self, "log_out"):
            self._set_text(self.log_out, self.logger.text())

    def _poll_queue(self):
        try:
            while True:
                kind, payload = self._queue.get_nowait()
                if kind == "tcp" and hasattr(self, "tcp_out"):
                    self.tcp_out.insert(tk.END, payload)
                    self.tcp_out.see(tk.END)
                elif kind == "result":
                    out, text = payload
                    self._set_text(out, text)
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    @staticmethod
    def _set_text(widget: tk.Text, text: str):
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, text)
        widget.configure(state=tk.DISABLED)

    def _run_async(self, fn, out: tk.Text):
        self._set_text(out, "Memproses...")

        def worker():
            try:
                result = fn()
            except Exception as exc:
                result = f"ERROR: {exc}"
            self._queue.put(("result", (out, str(result))))

        threading.Thread(target=worker, daemon=True).start()

    def _page(self, title: str) -> tuple[ttk.Frame, tk.Text]:
        page = ttk.Frame(self.content)
        ttk.Label(page, text=title, font=("", 16, "bold")).pack(anchor=tk.W, pady=(0, 8))
        out = tk.Text(page, bg=PANEL, fg=FG, insertbackground=FG, wrap=tk.WORD)
        return page, out

    @staticmethod
    def _row(page, *widgets):
        row = ttk.Frame(page)
        row.pack(fill=tk.X, pady=4)
        for widget in widgets:
            widget.pack(side=tk.LEFT, padx=(0, 6))
        return row

    def _entry(self, page, label: str, default: str) -> tk.Entry:
        ttk.Label(page, text=label).pack(side=tk.LEFT, padx=(0, 4))
        entry = ttk.Entry(page, width=28)
        entry.insert(0, default)
        entry.pack(side=tk.LEFT, padx=(0, 10))
        return entry

    # -- halaman --------------------------------------------------------
    def _page_dashboard(self):
        page, out = self._page("Dashboard")
        ttk.Label(page, wraplength=760, text=(
            "Perangkat bantu teknisi jaringan: scanner IP, tes port, ping/traceroute, "
            "DNS, terminal TCP, XML/GZIP analyzer, backup/restore file lokal, dan "
            "perbandingan konfigurasi. Gunakan hanya pada jaringan yang Anda kelola "
            "atau yang Anda berwenang mengujinya.")).pack(anchor=tk.W, pady=4)
        ttk.Button(page, text="Tampilkan info interface lokal",
                   command=lambda: self._run_async(
                       lambda: "\n".join(f"{e['interface']}: {e['address']}"
                                         for e in interface_info()), out)).pack(anchor=tk.W, pady=4)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_scanner(self):
        page, out = self._page("IP Address Scanner (TCP probe)")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        cidr = self._entry(row, "CIDR:", "192.168.1.0/24")
        ports = self._entry(row, "Port probe:", "80,443,22,23")

        def work():
            found = scan_subnet(cidr.get(), tuple(parse_ports(ports.get())))
            self.logger.log(f"Scan {cidr.get()}: {len(found)} host terdeteksi.")
            if not found:
                return "Tidak ada host dengan port probe terbuka pada subnet ini."
            return "\n".join(f"{h.ip}\tport terbuka: {h.open_ports}\t{h.hostname}" for h in found)

        ttk.Button(row, text="Scan", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_ports(self):
        page, out = self._page("TCP Port Connectivity Tester")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        ports = self._entry(row, "Port:", "80,443,22,23,53,8080")

        def work():
            results = check_ports(host.get(), parse_ports(ports.get()))
            self.logger.log(f"Tes port {host.get()}: {sum(r.open for r in results)} terbuka.")
            return "\n".join(
                f"{r.host}:{r.port}\t{'TERBUKA' if r.open else 'tertutup'}"
                + (f"\t{r.latency_ms:.0f} ms" if r.latency_ms is not None else f"\t{r.error}")
                for r in results)

        ttk.Button(row, text="Tes Port", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_ping(self):
        page, out = self._page("Ping & Traceroute")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        ttk.Button(row, text="Ping",
                   command=lambda: self._run_async(lambda: ping(host.get()), out)).pack(side=tk.LEFT, padx=4)
        ttk.Button(row, text="Traceroute",
                   command=lambda: self._run_async(lambda: traceroute(host.get()), out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_dns(self):
        page, out = self._page("DNS Lookup")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        name = self._entry(row, "Nama host:", "example.com")

        def work():
            result = dns_lookup(name.get())
            return (f"Nama: {result['name']}\nAlamat: {', '.join(result['addresses'])}\n"
                    f"Reverse: {result['reverse'] or '-'}")

        ttk.Button(row, text="Lookup", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_interfaces(self):
        page, out = self._page("Network Interface Information")
        ttk.Button(page, text="Muat Info Interface",
                   command=lambda: self._run_async(
                       lambda: "\n".join(f"{e['interface']}: {e['address']}"
                                         for e in interface_info()), out)).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_tcp(self):
        page, out = self._page("TCP Client Terminal")
        self.tcp_out = out
        out.configure(state=tk.NORMAL)
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        port = self._entry(row, "Port:", "23")

        def connect():
            try:
                self.tcp.connect(host.get(), int(port.get()))
                out.insert(tk.END, f"Terhubung ke {host.get()}:{port.get()}\n")
                self.logger.log(f"TCP connect {host.get()}:{port.get()}")
            except Exception as exc:
                messagebox.showwarning("Gagal terhubung", str(exc))

        ttk.Button(row, text="Connect", command=connect).pack(side=tk.LEFT, padx=4)
        ttk.Button(row, text="Disconnect",
                   command=lambda: (self.tcp.disconnect(),
                                    out.insert(tk.END, "Terputus.\n"))).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        row2 = ttk.Frame(page)
        row2.pack(fill=tk.X)
        message = ttk.Entry(row2)
        message.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        def send(_event=None):
            try:
                self.tcp.send(message.get())
                out.insert(tk.END, f"> {message.get()}\n")
                message.delete(0, tk.END)
            except Exception as exc:
                messagebox.showwarning("Gagal mengirim", str(exc))

        message.bind("<Return>", send)
        ttk.Button(row2, text="Kirim", command=send).pack(side=tk.LEFT)
        return page

    def _page_xml(self):
        page, out = self._page("XML Viewer & Editor (file lokal)")
        editor = tk.Text(page, bg=PANEL, fg=FG, insertbackground=FG, wrap=tk.NONE, height=16)

        def open_file():
            path = filedialog.askopenfilename(filetypes=[("XML", "*.xml"), ("Semua", "*.*")])
            if path:
                self._xml_path = path
                editor.delete("1.0", tk.END)
                editor.insert(tk.END, Path(path).read_text(encoding="utf-8", errors="replace"))
                self.logger.log(f"Buka XML {path}")

        def parse():
            try:
                summary = parse_xml_text(editor.get("1.0", tk.END))
                self._set_text(out, f"Root: {summary['root']}\nElemen: {summary['elements']}\n"
                               + "\n".join(f"{t}: {c}" for t, c in summary["tags"].items()))
            except Exception as exc:
                self._set_text(out, f"ERROR: {exc}")

        def format_rapi():
            try:
                text = format_xml(editor.get("1.0", tk.END))
                editor.delete("1.0", tk.END)
                editor.insert(tk.END, text)
            except Exception as exc:
                messagebox.showwarning("XML tidak valid", str(exc))

        def save():
            try:
                validate_xml_for_save(editor.get("1.0", tk.END))
            except Exception as exc:
                messagebox.showwarning("XML tidak valid", str(exc))
                return
            path = self._xml_path or filedialog.asksaveasfilename(
                defaultextension=".xml", filetypes=[("XML", "*.xml")])
            if path:
                Path(path).write_text(editor.get("1.0", tk.END), encoding="utf-8")
                self._xml_path = path
                self.logger.log(f"Simpan XML {path}")
                self._set_text(out, f"Tersimpan: {path}")

        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        for label, command in [("Buka XML", open_file), ("Parse / Ringkasan", parse),
                               ("Format Rapi", format_rapi), ("Simpan (validasi dulu)", save)]:
            ttk.Button(row, text=label, command=command).pack(side=tk.LEFT, padx=(0, 6))
        editor.pack(fill=tk.BOTH, expand=True, pady=6)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_gzip(self):
        page, out = self._page("GZIP & Format File Analyzer")

        def choose():
            path = filedialog.askopenfilename()
            if path:
                info = analyze_file(path)
                self._set_text(out, "\n".join(f"{k}: {v}" for k, v in info.items()))
                self.logger.log(f"Analisis file {path}: {info['format']}")

        ttk.Button(page, text="Pilih File", command=choose).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_backup(self):
        page, out = self._page("File Backup & Restore (lokal)")

        def backup():
            source = filedialog.askopenfilename(title="File yang di-backup")
            if not source:
                return
            dest = filedialog.askdirectory(title="Folder tujuan backup")
            if dest:
                manifest = backup_file(source, dest)
                self._set_text(out, f"Backup: {manifest['backup']}\nSHA-256: {manifest['sha256']}")
                self.logger.log(f"Backup {source} -> {manifest['backup']}")

        def restore():
            backup_path = filedialog.askopenfilename(title="File backup")
            if not backup_path:
                return
            target = filedialog.asksaveasfilename(title="Restore ke file")
            if not target:
                return
            if messagebox.askyesno("Konfirmasi restore",
                                   "File tujuan yang sudah ada akan di-backup pengaman dulu. Lanjutkan?"):
                result = restore_file(backup_path, target)
                self._set_text(out, f"Restore selesai: {result['restored']}\n"
                               f"SHA-256: {result['sha256']}\n"
                               f"Backup pengaman: {result['safety_backup'] or '-'}")
                self.logger.log(f"Restore {backup_path} -> {target}")

        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        ttk.Button(row, text="Backup File...", command=backup).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(row, text="Restore File...", command=restore).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_compare(self):
        page, out = self._page("Configuration File Comparison")
        label = ttk.Label(page, text="Belum ada file dipilih.")
        label.pack(anchor=tk.W)

        def choose():
            paths = filedialog.askopenfilenames(title="Pilih tepat 2 file")
            if len(paths) != 2:
                messagebox.showinfo("Pilih 2 file", "Pilih tepat dua file untuk dibandingkan.")
                return
            label.configure(text=f"{paths[0]}  vs  {paths[1]}")
            self._set_text(out, compare_files(paths[0], paths[1]))
            self.logger.log("Bandingkan dua file konfigurasi.")

        ttk.Button(page, text="Pilih 2 File & Bandingkan", command=choose).pack(anchor=tk.W, pady=4)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_log(self):
        page, out = self._page("Activity Log")
        self.log_out = out
        ttk.Button(page, text="Muat Ulang Log",
                   command=lambda: self._set_text(out, self.logger.text())).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_about(self):
        page, out = self._page("Tentang")
        out.pack(fill=tk.BOTH, expand=True)
        self._set_text(out, f"Network Device Toolkit v{__version__}\n\n"
                       "Perangkat bantu teknisi jaringan untuk Windows dan Android.\n"
                       "Gunakan hanya pada jaringan/perangkat yang Anda miliki atau berwenang kelola.\n"
                       "Lisensi MIT.")
        return page


def main() -> int:
    window = MainWindow()
    window.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
