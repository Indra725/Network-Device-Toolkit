package id.daffiyanet.networktoolkit

import java.io.ByteArrayInputStream
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.NetworkInterface
import java.net.Socket
import java.security.MessageDigest
import java.util.zip.GZIPInputStream
import javax.xml.parsers.DocumentBuilderFactory
import org.w3c.dom.Node

/** Logika inti murni (dapat diuji unit test JVM) + operasi jaringan dasar. */
object NetworkCore {
    const val MAX_SCAN_HOSTS = 256
    private val hostRegex = Regex("""^(?=.{1,253}$)([A-Za-z0-9_-]+\.)*[A-Za-z0-9_-]+$""")
    private val ipv4Regex = Regex("""^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$""")

    fun validateHost(value: String): String {
        val host = value.trim()
        require(host.isNotEmpty()) { "Host/IP tidak boleh kosong." }
        val match = ipv4Regex.matchEntire(host)
        if (match != null) {
            require(match.groupValues.drop(1).all { it.toInt() in 0..255 }) { "IP tidak valid: $value" }
            return host
        }
        require(hostRegex.matches(host)) { "Host tidak valid: $value" }
        return host
    }

    fun validatePort(value: String): Int {
        val port = value.trim().toIntOrNull() ?: throw IllegalArgumentException("Port tidak valid: $value")
        require(port in 1..65535) { "Port harus 1-65535." }
        return port
    }

    fun parsePorts(text: String): List<Int> {
        val ports = mutableListOf<Int>()
        for (part in text.replace(';', ',').split(',')) {
            val item = part.trim()
            if (item.isEmpty()) continue
            if ('-' in item) {
                val bounds = item.split('-', limit = 2)
                val start = validatePort(bounds[0])
                val end = validatePort(bounds[1])
                require(end >= start && end - start <= 1023) { "Rentang port tidak valid (maks 1024 port)." }
                ports.addAll(start..end)
            } else {
                ports.add(validatePort(item))
            }
        }
        require(ports.isNotEmpty()) { "Daftar port kosong." }
        return ports.distinct().sorted()
    }

    /** Daftar host IPv4 dari CIDR, dibatasi [MAX_SCAN_HOSTS]. */
    fun parseCidr(text: String): List<String> {
        val parts = text.trim().split('/')
        require(parts.size == 2) { "Format CIDR contoh: 192.168.1.0/24" }
        val base = validateHost(parts[0])
        val match = ipv4Regex.matchEntire(base)
            ?: throw IllegalArgumentException("Scanner saat ini hanya IPv4.")
        val prefix = parts[1].trim().toIntOrNull()
            ?: throw IllegalArgumentException("Prefix CIDR tidak valid.")
        require(prefix in 0..32) { "Prefix CIDR harus 0-32." }
        val octets = match.groupValues.drop(1).map { it.toInt() }
        val address = (octets[0].toLong() shl 24) or (octets[1].toLong() shl 16) or
            (octets[2].toLong() shl 8) or octets[3].toLong()
        val mask = if (prefix == 0) 0L else (0xFFFFFFFFL shl (32 - prefix)) and 0xFFFFFFFFL
        val network = address and mask
        val total = 1L shl (32 - prefix)
        val hostCount = if (total <= 2) total else total - 2
        require(hostCount <= MAX_SCAN_HOSTS) {
            "Subnet terlalu besar ($hostCount host). Maksimal $MAX_SCAN_HOSTS host, gunakan /24 atau lebih kecil."
        }
        val first = if (total <= 2) network else network + 1
        return (0 until hostCount).map { offset ->
            val ip = first + offset
            "${(ip shr 24) and 255}.${(ip shr 16) and 255}.${(ip shr 8) and 255}.${ip and 255}"
        }
    }

    data class PortResult(val host: String, val port: Int, val open: Boolean, val error: String = "")

    fun checkPort(host: String, port: Int, timeoutMs: Int = 1500): PortResult {
        val validHost = validateHost(host)
        require(port in 1..65535) { "Port harus 1-65535." }
        return try {
            Socket().use { socket ->
                socket.connect(InetSocketAddress(validHost, port), timeoutMs)
            }
            PortResult(validHost, port, true)
        } catch (e: Exception) {
            PortResult(validHost, port, false, e.message ?: e.javaClass.simpleName)
        }
    }

    fun dnsLookup(name: String): String {
        val valid = validateHost(name)
        val addresses = InetAddress.getAllByName(valid).map { it.hostAddress }.distinct()
        return "Nama: $valid\nAlamat: ${addresses.joinToString(", ")}"
    }

    fun interfaceInfo(): String {
        val builder = StringBuilder()
        val interfaces = NetworkInterface.getNetworkInterfaces()
        while (interfaces.hasMoreElements()) {
            val iface = interfaces.nextElement()
            val addresses = iface.inetAddresses.toList().map { it.hostAddress }
            builder.appendLine("${iface.displayName} (${iface.name}) up=${iface.isUp} alamat=${addresses.joinToString(", ")}")
        }
        return builder.toString().ifBlank { "Tidak ada interface terdeteksi." }
    }

    fun ping(host: String, count: Int = 4): String {
        val valid = validateHost(host)
        val safeCount = count.coerceIn(1, 20)
        return runCommand(listOf("/system/bin/ping", "-c", safeCount.toString(), "-W", "2", valid))
    }

    fun traceroute(host: String): String {
        val valid = validateHost(host)
        // Banyak perangkat Android tidak menyediakan traceroute; error ditampilkan apa adanya.
        return runCommand(listOf("/system/bin/traceroute", "-m", "20", valid))
    }

    private fun runCommand(command: List<String>): String {
        return try {
            val process = ProcessBuilder(command).redirectErrorStream(true).start()
            val output = process.inputStream.bufferedReader().readText()
            process.waitFor()
            output.ifBlank { "Perintah selesai tanpa output: ${command.joinToString(" ")}" }
        } catch (e: Exception) {
            "Perintah tidak tersedia/gagal di perangkat ini: ${command.first()} (${e.message})"
        }
    }

    fun sha256(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    fun analyzeBytes(name: String, bytes: ByteArray): String {
        val format: String
        var detail = ""
        when {
            bytes.size >= 2 && bytes[0] == 0x1F.toByte() && bytes[1] == 0x8B.toByte() -> {
                format = "gzip"
                detail = try {
                    val raw = GZIPInputStream(ByteArrayInputStream(bytes)).readBytes()
                    "ukuran setelah dekompresi: ${raw.size} byte"
                } catch (e: Exception) {
                    "gzip rusak: ${e.message}"
                }
            }
            bytes.size >= 4 && bytes[0] == 'P'.code.toByte() && bytes[1] == 'K'.code.toByte() -> format = "zip"
            else -> {
                val text = try { String(bytes, Charsets.UTF_8) } catch (e: Exception) { "" }
                format = try {
                    val summary = parseXml(text)
                    detail = summary
                    "xml"
                } catch (e: Exception) {
                    if (text.any { it.code < 9 }) "biner" else "teks"
                }
            }
        }
        return "File: $name\nUkuran: ${bytes.size} byte\nFormat: $format\nSHA-256: ${sha256(bytes)}" +
            if (detail.isNotEmpty()) "\nDetail: $detail" else ""
    }

    fun parseXml(text: String): String {
        val factory = DocumentBuilderFactory.newInstance().apply {
            isNamespaceAware = false
            // Cegah XXE: file lokal tidak boleh memicu akses eksternal.
            runCatching { setFeature("http://apache.org/xml/features/disallow-doctype-decl", true) }
            runCatching { setFeature("http://xml.org/sax/features/external-general-entities", false) }
            runCatching { setFeature("http://xml.org/sax/features/external-parameter-entities", false) }
            isExpandEntityReferences = false
        }
        val document = try {
            factory.newDocumentBuilder().parse(ByteArrayInputStream(text.toByteArray(Charsets.UTF_8)))
        } catch (e: Exception) {
            throw IllegalArgumentException("XML tidak valid: ${e.message}")
        }
        val tags = mutableMapOf<String, Int>()
        var total = 0
        fun walk(node: Node) {
            if (node.nodeType == Node.ELEMENT_NODE) {
                total++
                tags[node.nodeName] = (tags[node.nodeName] ?: 0) + 1
            }
            val children = node.childNodes
            for (i in 0 until children.length) walk(children.item(i))
        }
        walk(document)
        val top = tags.entries.sortedByDescending { it.value }.joinToString("\n") { "${it.key}: ${it.value}" }
        return "Root: ${document.documentElement.nodeName}\nElemen: $total\n$top"
    }

    /** Perbandingan baris sederhana: baris hanya di kiri (-) dan hanya di kanan (+). */
    fun compareTexts(left: String, right: String): String {
        if (left == right) return "(tidak ada perbedaan)"
        val leftLines = left.lines()
        val rightLines = right.lines()
        val builder = StringBuilder()
        val max = maxOf(leftLines.size, rightLines.size)
        for (i in 0 until max) {
            val l = leftLines.getOrNull(i)
            val r = rightLines.getOrNull(i)
            if (l != r) {
                if (l != null) builder.appendLine("- $l")
                if (r != null) builder.appendLine("+ $r")
            }
        }
        return builder.toString().trimEnd().ifEmpty { "(tidak ada perbedaan)" }
    }
}
