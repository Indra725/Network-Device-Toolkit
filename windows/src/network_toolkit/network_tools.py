"""Diagnostik jaringan: port tester, scanner, ping, traceroute, DNS, interface."""
from __future__ import annotations

import concurrent.futures
import platform
import socket
import subprocess
import time
from dataclasses import dataclass

from .validation import parse_cidr, validate_host, validate_port


@dataclass
class PortResult:
    host: str
    port: int
    open: bool
    latency_ms: float | None
    error: str = ""


def check_port(host: str, port: int, timeout: float = 1.5) -> PortResult:
    host = validate_host(host)
    port = validate_port(port)
    start = time.monotonic()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return PortResult(host, port, True, (time.monotonic() - start) * 1000)
    except OSError as exc:
        return PortResult(host, port, False, None, str(exc))


def check_ports(host: str, ports: list[int], timeout: float = 1.5) -> list[PortResult]:
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
        return list(pool.map(lambda p: check_port(host, p, timeout), ports))


@dataclass
class HostResult:
    ip: str
    alive: bool
    open_ports: list[int]
    hostname: str = ""


def scan_subnet(cidr: str, ports: tuple[int, ...] = (80, 443, 22, 23),
                timeout: float = 0.6) -> list[HostResult]:
    """Host dianggap hidup bila salah satu port probe terbuka.

    Ini deteksi TCP, bukan ICMP: host yang menutup semua port probe
    tidak akan terdeteksi. Batasan ini didokumentasikan di USER_GUIDE.
    """
    hosts = parse_cidr(cidr)

    def probe(ip: str) -> HostResult:
        results = check_ports(ip, list(ports), timeout)
        open_ports = [r.port for r in results if r.open]
        hostname = ""
        if open_ports:
            try:
                hostname = socket.gethostbyaddr(ip)[0]
            except OSError:
                hostname = ""
        return HostResult(ip, bool(open_ports), open_ports, hostname)

    with concurrent.futures.ThreadPoolExecutor(max_workers=64) as pool:
        return [r for r in pool.map(probe, hosts) if r.alive]


def _run(command: list[str], timeout: int = 30) -> str:
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        return (proc.stdout or "") + (proc.stderr or "")
    except FileNotFoundError:
        return f"Perintah tidak ditemukan di sistem ini: {command[0]}"
    except subprocess.TimeoutExpired:
        return f"Timeout setelah {timeout} detik: {' '.join(command)}"


def ping(host: str, count: int = 4) -> str:
    host = validate_host(host)
    count = max(1, min(int(count), 20))
    if platform.system() == "Windows":
        return _run(["ping", "-n", str(count), host], timeout=count * 5 + 10)
    return _run(["ping", "-c", str(count), "-W", "2", host], timeout=count * 5 + 10)


def traceroute(host: str) -> str:
    host = validate_host(host)
    if platform.system() == "Windows":
        return _run(["tracert", "-d", "-h", "20", host], timeout=90)
    return _run(["traceroute", "-n", "-m", "20", host], timeout=90)


def dns_lookup(name: str) -> dict:
    name = validate_host(name)
    infos = socket.getaddrinfo(name, None)
    addresses = sorted({info[4][0] for info in infos})
    result = {"name": name, "addresses": addresses, "reverse": ""}
    if addresses:
        try:
            result["reverse"] = socket.gethostbyaddr(addresses[0])[0]
        except OSError:
            result["reverse"] = ""
    return result


def interface_info() -> list[dict]:
    """Info interface dari stdlib: hostname + alamat lokal yang terikat."""
    hostname = socket.gethostname()
    entries = [{"interface": "hostname", "address": hostname}]
    try:
        for info in socket.getaddrinfo(hostname, None):
            entries.append({"interface": f"keluarga {info[0].name}", "address": info[4][0]})
    except OSError:
        pass
    # Alamat yang dipakai untuk rute keluar (tanpa benar-benar mengirim data).
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            entries.append({"interface": "IP lokal (rute keluar)", "address": sock.getsockname()[0]})
    except OSError:
        pass
    seen, unique = set(), []
    for entry in entries:
        key = (entry["interface"], entry["address"])
        if key not in seen:
            seen.add(key)
            unique.append(entry)
    return unique
