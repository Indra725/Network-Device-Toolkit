"""Validasi input jaringan."""
from __future__ import annotations

import ipaddress
import re

_HOST_RE = re.compile(r"^(?=.{1,253}$)([A-Za-z0-9_-]+\.)*[A-Za-z0-9_-]+$")

MAX_SCAN_HOSTS = 256


def validate_host(value: str) -> str:
    host = (value or "").strip()
    if not host:
        raise ValueError("Host/IP tidak boleh kosong.")
    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass
    if not _HOST_RE.match(host):
        raise ValueError(f"Host tidak valid: {value!r}")
    return host


def validate_port(value) -> int:
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"Port tidak valid: {value!r}") from None
    if not 1 <= port <= 65535:
        raise ValueError("Port harus 1-65535.")
    return port


def parse_ports(text: str) -> list[int]:
    ports: list[int] = []
    for part in (text or "").replace(";", ",").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start, end = validate_port(start_s), validate_port(end_s)
            if end < start or end - start > 1023:
                raise ValueError("Rentang port tidak valid (maks 1024 port).")
            ports.extend(range(start, end + 1))
        else:
            ports.append(validate_port(part))
    if not ports:
        raise ValueError("Daftar port kosong.")
    return sorted(set(ports))


def parse_cidr(text: str) -> list[str]:
    """Daftar host dari CIDR, dibatasi MAX_SCAN_HOSTS agar scan tetap wajar."""
    try:
        network = ipaddress.ip_network((text or "").strip(), strict=False)
    except ValueError as exc:
        raise ValueError(f"CIDR tidak valid: {text!r}") from exc
    if network.version != 4:
        raise ValueError("Scanner saat ini hanya IPv4.")
    hosts = [str(ip) for ip in network.hosts()] or [str(network.network_address)]
    if len(hosts) > MAX_SCAN_HOSTS:
        raise ValueError(
            f"Subnet terlalu besar ({len(hosts)} host). Maksimal {MAX_SCAN_HOSTS} host, "
            "gunakan /24 atau lebih kecil."
        )
    return hosts
