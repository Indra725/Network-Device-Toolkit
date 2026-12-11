"""TCP Client Terminal generik untuk server yang diizinkan pengguna."""
from __future__ import annotations

import socket
import threading
from collections.abc import Callable

from .validation import validate_host, validate_port


class TcpClient:
    def __init__(self, on_data: Callable[[str], None] | None = None):
        self._sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._on_data = on_data or (lambda text: None)
        self.connected = False

    def connect(self, host: str, port: int, timeout: float = 5.0) -> None:
        host = validate_host(host)
        port = validate_port(port)
        self.disconnect()
        sock = socket.create_connection((host, port), timeout=timeout)
        sock.settimeout(None)
        self._sock = sock
        self.connected = True
        self._thread = threading.Thread(target=self._reader, daemon=True)
        self._thread.start()

    def _reader(self) -> None:
        sock = self._sock
        try:
            while sock is not None:
                data = sock.recv(4096)
                if not data:
                    break
                self._on_data(data.decode("utf-8", errors="replace"))
        except OSError:
            pass
        finally:
            self.connected = False

    def send(self, text: str) -> None:
        if not self.connected or self._sock is None:
            raise ConnectionError("Belum terhubung ke server TCP.")
        if not text.endswith("\n"):
            text += "\n"
        self._sock.sendall(text.encode("utf-8"))

    def disconnect(self) -> None:
        self.connected = False
        if self._sock is not None:
            try:
                self._sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self._sock.close()
            self._sock = None
