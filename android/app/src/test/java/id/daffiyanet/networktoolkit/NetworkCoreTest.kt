package id.daffiyanet.networktoolkit

import java.io.ByteArrayOutputStream
import java.util.zip.GZIPOutputStream
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class NetworkCoreTest {
    @Test
    fun validateHostAndPort() {
        assertEquals("192.168.1.1", NetworkCore.validateHost("192.168.1.1"))
        assertEquals("router.local", NetworkCore.validateHost("router.local"))
        assertEquals(8080, NetworkCore.validatePort("8080"))
        try {
            NetworkCore.validateHost("host tidak valid!")
            fail("harus gagal")
        } catch (expected: IllegalArgumentException) {
        }
        try {
            NetworkCore.validatePort("70000")
            fail("harus gagal")
        } catch (expected: IllegalArgumentException) {
        }
    }

    @Test
    fun parsePortsAndCidr() {
        assertEquals(listOf(80, 443, 8000, 8001, 8002), NetworkCore.parsePorts("80,443,8000-8002"))
        assertEquals(254, NetworkCore.parseCidr("192.168.1.0/24").size)
        assertEquals("192.168.1.1", NetworkCore.parseCidr("192.168.1.0/24").first())
        try {
            NetworkCore.parseCidr("10.0.0.0/16")
            fail("subnet besar harus ditolak")
        } catch (expected: IllegalArgumentException) {
        }
    }

    @Test
    fun xmlParse() {
        val summary = NetworkCore.parseXml("<root><a>1</a><a>2</a></root>")
        assertTrue(summary.contains("Root: root"))
        assertTrue(summary.contains("Elemen: 3"))
        try {
            NetworkCore.parseXml("<root><tidak-tutup>")
            fail("XML rusak harus ditolak")
        } catch (expected: IllegalArgumentException) {
        }
    }

    @Test
    fun gzipAnalyze() {
        val out = ByteArrayOutputStream()
        GZIPOutputStream(out).use { it.write("halo".toByteArray()) }
        val info = NetworkCore.analyzeBytes("uji.gz", out.toByteArray())
        assertTrue(info.contains("Format: gzip"))
        assertTrue(info.contains("SHA-256:"))
    }

    @Test
    fun compare() {
        assertEquals("(tidak ada perbedaan)", NetworkCore.compareTexts("sama\n", "sama\n"))
        assertTrue(NetworkCore.compareTexts("a=1\n", "a=2\n").contains("- a=1"))
    }
}
