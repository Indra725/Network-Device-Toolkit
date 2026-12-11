"""XML viewer/editor lokal, GZIP analyzer, backup/restore, perbandingan file."""
from __future__ import annotations

import difflib
import gzip
import hashlib
import io
import json
import shutil
import tarfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


# --- XML -----------------------------------------------------------------

def parse_xml_text(text: str) -> dict:
    """Parse XML dan kembalikan ringkasan struktur (tanpa mengubah apa pun)."""
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"XML tidak valid: {exc}") from exc
    tags: dict[str, int] = {}
    total = 0
    for element in root.iter():
        total += 1
        tags[element.tag] = tags.get(element.tag, 0) + 1
    return {"root": root.tag, "elements": total,
            "tags": dict(sorted(tags.items(), key=lambda kv: -kv[1]))}


def format_xml(text: str) -> str:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError(f"XML tidak valid: {exc}") from exc
    ET.indent(root, space="  ")
    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def validate_xml_for_save(text: str) -> None:
    parse_xml_text(text)


# --- GZIP / arsip ----------------------------------------------------------

def analyze_file(path: str | Path) -> dict:
    path = Path(path)
    data = path.read_bytes()
    info: dict = {"path": str(path), "size": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                  "format": "tidak dikenal", "detail": ""}
    if data[:2] == b"\x1f\x8b":
        info["format"] = "gzip"
        try:
            raw = gzip.decompress(data)
            info["detail"] = f"ukuran setelah dekompresi: {len(raw)} byte"
            try:
                with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
                    info["format"] = "gzip+tar"
                    info["detail"] += "; isi tar: " + ", ".join(tar.getnames()[:50])
            except tarfile.TarError:
                pass
        except (OSError, EOFError) as exc:
            info["detail"] = f"gzip rusak: {exc}"
    elif data[:4] == b"PK\x03\x04":
        info["format"] = "zip"
    else:
        try:
            summary = parse_xml_text(data.decode("utf-8"))
            info["format"] = "xml"
            info["detail"] = f"root={summary['root']} elemen={summary['elements']}"
        except (UnicodeDecodeError, ValueError):
            try:
                data.decode("utf-8")
                info["format"] = "teks"
            except UnicodeDecodeError:
                info["format"] = "biner"
    return info


# --- Backup / restore ------------------------------------------------------

def backup_file(source: str | Path, dest_dir: str | Path) -> dict:
    source, dest_dir = Path(source), Path(dest_dir)
    if not source.is_file():
        raise FileNotFoundError(f"File sumber tidak ada: {source}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = dest_dir / f"{source.stem}_{stamp}{source.suffix}"
    shutil.copy2(source, target)
    manifest = {"source": str(source), "backup": str(target),
                "sha256": sha256_file(target), "size": target.stat().st_size,
                "created_at": datetime.now().isoformat(timespec="seconds")}
    if manifest["sha256"] != sha256_file(source):
        target.unlink(missing_ok=True)
        raise IOError("Verifikasi hash backup gagal; backup dibatalkan.")
    (dest_dir / f"{target.name}.manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def restore_file(backup: str | Path, target: str | Path) -> dict:
    """Restore file lokal dengan backup pengaman file tujuan yang sudah ada."""
    backup, target = Path(backup), Path(target)
    if not backup.is_file():
        raise FileNotFoundError(f"File backup tidak ada: {backup}")
    safety = None
    if target.is_file():
        safety = backup_file(target, target.parent / "backup-sebelum-restore")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(backup, target)
    if sha256_file(target) != sha256_file(backup):
        raise IOError("Verifikasi hash setelah restore gagal.")
    return {"restored": str(target), "sha256": sha256_file(target),
            "safety_backup": safety["backup"] if safety else None}


# --- Perbandingan konfigurasi ----------------------------------------------

def compare_texts(left: str, right: str, left_name: str = "kiri",
                  right_name: str = "kanan") -> str:
    diff = difflib.unified_diff(left.splitlines(), right.splitlines(),
                                fromfile=left_name, tofile=right_name, lineterm="")
    result = "\n".join(diff)
    return result if result else "(tidak ada perbedaan)"


def compare_files(left: str | Path, right: str | Path) -> str:
    left, right = Path(left), Path(right)
    return compare_texts(left.read_text(encoding="utf-8", errors="replace"),
                         right.read_text(encoding="utf-8", errors="replace"),
                         left.name, right.name)
