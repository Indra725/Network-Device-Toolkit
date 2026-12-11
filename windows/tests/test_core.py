import gzip
import socket
import sys
import tarfile
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from network_toolkit.file_tools import (analyze_file, backup_file, compare_texts,
                                        format_xml, parse_xml_text, restore_file)
from network_toolkit.network_tools import check_port, dns_lookup
from network_toolkit.tcp_client import TcpClient
from network_toolkit.validation import parse_cidr, parse_ports, validate_host, validate_port


class ValidationTest(unittest.TestCase):
    def test_host(self):
        self.assertEqual(validate_host("192.168.1.1"), "192.168.1.1")
        self.assertEqual(validate_host("router.local"), "router.local")
        with self.assertRaises(ValueError):
            validate_host("host tidak valid!")
        with self.assertRaises(ValueError):
            validate_host("")

    def test_port(self):
        self.assertEqual(validate_port("8080"), 8080)
        with self.assertRaises(ValueError):
            validate_port(0)
        with self.assertRaises(ValueError):
            validate_port(70000)

    def test_parse_ports(self):
        self.assertEqual(parse_ports("80,443,8000-8002"), [80, 443, 8000, 8001, 8002])
        with self.assertRaises(ValueError):
            parse_ports("")

    def test_parse_cidr_limit(self):
        self.assertEqual(len(parse_cidr("192.168.1.0/24")), 254)
        with self.assertRaises(ValueError):
            parse_cidr("10.0.0.0/16")
        with self.assertRaises(ValueError):
            parse_cidr("bukan-cidr")


class FileToolsTest(unittest.TestCase):
    def test_xml_parse_and_format(self):
        summary = parse_xml_text("<root><a>1</a><a>2</a></root>")
        self.assertEqual(summary["root"], "root")
        self.assertEqual(summary["elements"], 3)
        self.assertEqual(summary["tags"]["a"], 2)
        self.assertIn("<a>1</a>", format_xml("<root><a>1</a></root>"))
        with self.assertRaises(ValueError):
            parse_xml_text("<root><tidak-tutup>")

    def test_gzip_tar_analyze(self):
        with tempfile.TemporaryDirectory() as tmp:
            inner = Path(tmp) / "config.txt"
            inner.write_text("halo", encoding="utf-8")
            archive = Path(tmp) / "backup.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                tar.add(inner, arcname="config.txt")
            info = analyze_file(archive)
            self.assertEqual(info["format"], "gzip+tar")
            self.assertIn("config.txt", info["detail"])

    def test_gzip_corrupt(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "rusak.gz"
            broken.write_bytes(b"\x1f\x8b" + b"\x00" * 20)
            self.assertEqual(analyze_file(broken)["format"], "gzip")

    def test_backup_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "config.xml"
            source.write_text("<root/>", encoding="utf-8")
            manifest = backup_file(source, Path(tmp) / "backups")
            self.assertTrue(Path(manifest["backup"]).is_file())
            target = Path(tmp) / "target.xml"
            target.write_text("<lama/>", encoding="utf-8")
            result = restore_file(manifest["backup"], target)
            self.assertEqual(target.read_text(encoding="utf-8"), "<root/>")
            self.assertIsNotNone(result["safety_backup"])

    def test_compare(self):
        self.assertIn("-a=1", compare_texts("a=1\n", "a=2\n"))
        self.assertEqual(compare_texts("sama\n", "sama\n"), "(tidak ada perbedaan)")


class NetworkTest(unittest.TestCase):
    def test_check_port_open_and_closed(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        try:
            self.assertTrue(check_port("127.0.0.1", port, timeout=2).open)
        finally:
            server.close()
        self.assertFalse(check_port("127.0.0.1", port, timeout=0.5).open)

    def test_dns_localhost(self):
        result = dns_lookup("localhost")
        self.assertTrue(result["addresses"])

    def test_tcp_client_echo(self):
        server = socket.socket()
        server.bind(("127.0.0.1", 0))
        server.listen(1)
        port = server.getsockname()[1]
        received = []

        def serve():
            conn, _ = server.accept()
            data = conn.recv(1024)
            conn.sendall(b"echo:" + data)
            conn.close()
            server.close()

        threading.Thread(target=serve, daemon=True).start()
        client = TcpClient(on_data=received.append)
        client.connect("127.0.0.1", port, timeout=2)
        client.send("halo")
        for _ in range(50):
            if received:
                break
            threading.Event().wait(0.05)
        client.disconnect()
        self.assertIn("echo:halo", "".join(received))


if __name__ == "__main__":
    unittest.main()
