package id.daffiyanet.networktoolkit

import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.io.File
import java.io.InputStreamReader
import java.net.InetSocketAddress
import java.net.Socket
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import kotlin.concurrent.thread
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

private val BgTop = Color(0xFF0B1220)
private val BgBottom = Color(0xFF101A2E)
private val CardBg = Color(0xFF16213A)
private val CardBorder = Color(0xFF24365E)
private val Accent = Color(0xFF3B82F6)
private val AccentSoft = Color(0xFF1D3A6E)
private val TextMain = Color(0xFFE8EEF7)
private val TextMuted = Color(0xFF9FB3CE)
private val OutputBg = Color(0xFF0A0F1C)

private val menus = listOf(
    "Dashboard", "IP Scanner", "Port Tester", "Ping", "DNS", "Interface",
    "TCP Terminal", "XML", "GZIP Analyzer", "Backup", "Bandingkan", "Log", "Tentang"
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Catat crash terakhir agar penyebabnya bisa ditampilkan, bukan hilang.
        val prefs = getSharedPreferences("crash", MODE_PRIVATE)
        val previousCrash = prefs.getString("last_crash", null)
        val defaultHandler = Thread.getDefaultUncaughtExceptionHandler()
        Thread.setDefaultUncaughtExceptionHandler { thread, error ->
            runCatching {
                prefs.edit().putString(
                    "last_crash",
                    error.javaClass.name + ": " + (error.message ?: "") + "\n" +
                        error.stackTraceToString().take(3000)
                ).apply()
            }
            defaultHandler?.uncaughtException(thread, error)
        }
        setContent {
            MaterialTheme(
                colorScheme = darkColorScheme(
                    primary = Accent,
                    onPrimary = Color.White,
                    background = BgTop,
                    surface = CardBg,
                    onSurface = TextMain,
                    onBackground = TextMain
                )
            ) {
                Surface(modifier = Modifier.fillMaxSize(), color = BgTop) {
                    if (previousCrash != null) {
                        Column(modifier = Modifier.fillMaxSize().padding(20.dp)
                            .verticalScroll(rememberScrollState())) {
                            Text("Aplikasi sebelumnya tertutup karena error:",
                                fontWeight = FontWeight.Bold, color = TextMain)
                            Spacer(Modifier.height(10.dp))
                            OutputText(previousCrash)
                            Spacer(Modifier.height(14.dp))
                            Button(onClick = {
                                prefs.edit().remove("last_crash").apply()
                                recreate()
                            }) { Text("Hapus catatan & buka aplikasi") }
                        }
                    } else {
                        ToolkitApp()
                    }
                }
            }
        }
    }
}

@Composable
private fun ToolkitApp() {
    var menu by remember { mutableStateOf(menus[0]) }
    val logs = remember { mutableStateListOf<String>() }
    fun log(message: String) {
        val stamp = SimpleDateFormat("HH:mm:ss", Locale.US).format(Date())
        logs.add("[$stamp] $message")
    }
    Box(
        modifier = Modifier.fillMaxSize()
            .background(Brush.verticalGradient(listOf(BgTop, BgBottom)))
    ) {
    Column(modifier = Modifier.fillMaxSize().padding(16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            LogoMark()
            Column(modifier = Modifier.padding(start = 14.dp)) {
                Text("Network Device Toolkit", fontSize = 21.sp,
                    fontWeight = FontWeight.Bold, color = TextMain)
                Text("Diagnostik jaringan teknisi", fontSize = 13.sp, color = TextMuted)
            }
        }
        Spacer(Modifier.height(6.dp))
        Text("v0.1.2 \u00b7 gunakan hanya pada jaringan yang Anda kelola/berwenang uji.",
            fontSize = 12.sp, color = TextMuted)
        Row(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState())
                .padding(vertical = 14.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            menus.forEach { item ->
                val selected = item == menu
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(50))
                        .background(if (selected) Accent else AccentSoft)
                        .border(1.dp, if (selected) Accent else CardBorder, RoundedCornerShape(50))
                        .clickable { menu = item }
                        .padding(horizontal = 16.dp, vertical = 9.dp)
                ) {
                    Text(item, fontSize = 13.sp,
                        fontWeight = if (selected) FontWeight.Bold else FontWeight.Normal,
                        color = if (selected) Color.White else TextMuted)
                }
            }
        }
        Column(
            modifier = Modifier.weight(1f)
                .clip(RoundedCornerShape(20.dp))
                .background(CardBg)
                .border(1.dp, CardBorder, RoundedCornerShape(20.dp))
                .padding(16.dp)
                .verticalScroll(rememberScrollState())
        ) {
            when (menu) {
                "Dashboard" -> DashboardScreen(::log)
                "IP Scanner" -> ScannerScreen(::log)
                "Port Tester" -> PortScreen(::log)
                "Ping" -> PingScreen(::log)
                "DNS" -> DnsScreen(::log)
                "Interface" -> InterfaceScreen()
                "TCP Terminal" -> TcpScreen(::log)
                "XML" -> XmlScreen(::log)
                "GZIP Analyzer" -> GzipScreen(::log)
                "Backup" -> BackupScreen(::log)
                "Bandingkan" -> CompareScreen()
                "Log" -> OutputText(if (logs.isEmpty()) "Belum ada aktivitas." else logs.joinToString("\n"))
                else -> OutputText(
                    "Network Device Toolkit v0.1.2\n\nPerangkat bantu teknisi jaringan " +
                        "untuk Windows dan Android.\nLisensi MIT."
                )
            }
        }
    }
    }
}

@Composable
private fun LogoMark() {
    Canvas(
        modifier = Modifier.size(56.dp)
            .clip(RoundedCornerShape(16.dp))
            .background(Color(0xFF0D1626))
            .border(1.dp, CardBorder, RoundedCornerShape(16.dp))
            .padding(8.dp)
    ) {
        val center = Offset(size.width / 2, size.height / 2)
        val radius = size.minDimension * 0.38f
        val nodes = (0 until 6).map { i ->
            val angle = Math.toRadians(-90.0 + i * 60)
            Offset(center.x + radius * kotlin.math.cos(angle).toFloat(),
                center.y + radius * kotlin.math.sin(angle).toFloat())
        }
        nodes.forEachIndexed { i, node ->
            drawLine(Accent, node, nodes[(i + 1) % 6], strokeWidth = 5f, cap = StrokeCap.Round)
            drawLine(Color(0xFF2563EB), center, node, strokeWidth = 4f, cap = StrokeCap.Round)
        }
        drawCircle(Accent, radius = size.minDimension * 0.17f, center = center)
        drawCircle(Color.White, radius = size.minDimension * 0.17f, center = center,
            style = Stroke(width = 3f))
        drawCircle(Color.White, radius = size.minDimension * 0.06f, center = center)
        nodes.forEach { node ->
            drawCircle(Color(0xFF0D1626), radius = size.minDimension * 0.11f, center = node)
            drawCircle(Color(0xFF58C4FF), radius = size.minDimension * 0.11f, center = node,
                style = Stroke(width = 4f))
            drawCircle(Color(0xFF58C4FF), radius = size.minDimension * 0.04f, center = node)
        }
    }
}

@Composable
private fun OutputText(text: String) {
    Box(
        modifier = Modifier.fillMaxWidth().padding(top = 10.dp)
            .clip(RoundedCornerShape(14.dp))
            .background(OutputBg)
            .border(1.dp, CardBorder, RoundedCornerShape(14.dp))
            .padding(14.dp)
    ) {
        Text(
            text = if (text.isBlank()) "Hasil akan tampil di sini." else text,
            fontFamily = FontFamily.Monospace,
            fontSize = 13.sp,
            lineHeight = 19.sp,
            color = if (text.isBlank()) TextMuted else TextMain
        )
    }
}

@Composable
private fun Field(label: String, value: String, onChange: (String) -> Unit) {
    OutlinedTextField(
        value = value, onValueChange = onChange, label = { Text(label) },
        modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp), singleLine = true,
        shape = RoundedCornerShape(14.dp)
    )
}

@Composable
private fun DashboardScreen(log: (String) -> Unit) {
    var output by remember { mutableStateOf("Pilih menu di atas, atau tampilkan info interface lokal.") }
    val scope = rememberCoroutineScope()
    Button(onClick = {
        scope.launch {
            output = withContext(Dispatchers.IO) { NetworkCore.interfaceInfo() }
            log("Dashboard: info interface dimuat.")
        }
    }) { Text("Info Interface Lokal") }
    OutputText(output)
}

@Composable
private fun ScannerScreen(log: (String) -> Unit) {
    var cidr by remember { mutableStateOf("192.168.1.0/24") }
    var ports by remember { mutableStateOf("80,443,22,23") }
    var output by remember { mutableStateOf("Host terdeteksi bila port probe terbuka (deteksi TCP, bukan ICMP).") }
    val scope = rememberCoroutineScope()
    Field("CIDR", cidr) { cidr = it }
    Field("Port probe", ports) { ports = it }
    Button(onClick = {
        output = "Memindai..."
        scope.launch {
            output = try {
                val hosts = NetworkCore.parseCidr(cidr)
                val probePorts = NetworkCore.parsePorts(ports)
                val found = withContext(Dispatchers.IO) {
                    hosts.mapNotNull { ip ->
                        val open = probePorts.filter { NetworkCore.checkPort(ip, it, 500).open }
                        if (open.isEmpty()) null else "$ip  port terbuka: $open"
                    }
                }
                log("Scan $cidr: ${found.size} host terdeteksi.")
                if (found.isEmpty()) "Tidak ada host dengan port probe terbuka." else found.joinToString("\n")
            } catch (e: Exception) {
                "ERROR: ${e.message}"
            }
        }
    }) { Text("Scan") }
    OutputText(output)
}

@Composable
private fun PortScreen(log: (String) -> Unit) {
    var host by remember { mutableStateOf("192.168.1.1") }
    var ports by remember { mutableStateOf("80,443,22,23,53,8080") }
    var output by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    Field("Host", host) { host = it }
    Field("Port", ports) { ports = it }
    Button(onClick = {
        output = "Menguji..."
        scope.launch {
            output = try {
                val results = withContext(Dispatchers.IO) {
                    NetworkCore.parsePorts(ports).map { NetworkCore.checkPort(host, it) }
                }
                log("Tes port $host: ${results.count { it.open }} terbuka.")
                results.joinToString("\n") {
                    "${it.host}:${it.port}  ${if (it.open) "TERBUKA" else "tertutup ${it.error}"}"
                }
            } catch (e: Exception) {
                "ERROR: ${e.message}"
            }
        }
    }) { Text("Tes Port") }
    OutputText(output)
}

@Composable
private fun PingScreen(log: (String) -> Unit) {
    var host by remember { mutableStateOf("192.168.1.1") }
    var output by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    Field("Host", host) { host = it }
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Button(onClick = {
            output = "Ping..."
            scope.launch {
                output = withContext(Dispatchers.IO) { NetworkCore.ping(host) }
                log("Ping $host selesai.")
            }
        }) { Text("Ping") }
        Button(onClick = {
            output = "Traceroute..."
            scope.launch {
                output = withContext(Dispatchers.IO) { NetworkCore.traceroute(host) }
                log("Traceroute $host selesai.")
            }
        }) { Text("Traceroute") }
    }
    OutputText(output)
}

@Composable
private fun DnsScreen(log: (String) -> Unit) {
    var name by remember { mutableStateOf("example.com") }
    var output by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    Field("Nama host", name) { name = it }
    Button(onClick = {
        scope.launch {
            output = try {
                withContext(Dispatchers.IO) { NetworkCore.dnsLookup(name) }
            } catch (e: Exception) {
                "ERROR: ${e.message}"
            }
            log("DNS lookup $name.")
        }
    }) { Text("Lookup") }
    OutputText(output)
}

@Composable
private fun InterfaceScreen() {
    var output by remember { mutableStateOf("") }
    val scope = rememberCoroutineScope()
    Button(onClick = {
        scope.launch { output = withContext(Dispatchers.IO) { NetworkCore.interfaceInfo() } }
    }) { Text("Muat Info Interface") }
    OutputText(output)
}

@Composable
private fun TcpScreen(log: (String) -> Unit) {
    var host by remember { mutableStateOf("192.168.1.1") }
    var port by remember { mutableStateOf("23") }
    var message by remember { mutableStateOf("") }
    var output by remember { mutableStateOf("") }
    var socket by remember { mutableStateOf<Socket?>(null) }
    Field("Host", host) { host = it }
    Field("Port", port) { port = it }
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Button(onClick = {
            thread {
                try {
                    val validHost = NetworkCore.validateHost(host)
                    val validPort = NetworkCore.validatePort(port)
                    val sock = Socket()
                    sock.connect(InetSocketAddress(validHost, validPort), 5000)
                    socket = sock
                    output += "Terhubung ke $validHost:$validPort\n"
                    log("TCP connect $validHost:$validPort")
                    val reader = InputStreamReader(sock.getInputStream(), Charsets.UTF_8)
                    val buffer = CharArray(2048)
                    while (true) {
                        val count = reader.read(buffer)
                        if (count < 0) break
                        output += String(buffer, 0, count)
                    }
                    output += "\nKoneksi ditutup server.\n"
                } catch (e: Exception) {
                    output += "\nERROR: ${e.message}\n"
                }
            }
        }) { Text("Connect") }
        Button(onClick = {
            runCatching { socket?.close() }
            socket = null
            output += "Terputus.\n"
        }) { Text("Disconnect") }
    }
    Field("Teks kirim", message) { message = it }
    Button(onClick = {
        val sock = socket
        if (sock == null) {
            output += "Belum terhubung.\n"
        } else {
            thread {
                try {
                    sock.getOutputStream().write((message + "\n").toByteArray(Charsets.UTF_8))
                    sock.getOutputStream().flush()
                    output += "> $message\n"
                } catch (e: Exception) {
                    output += "ERROR kirim: ${e.message}\n"
                }
            }
        }
    }) { Text("Kirim") }
    OutputText(output)
}

@Composable
private fun XmlScreen(log: (String) -> Unit) {
    var text by remember { mutableStateOf("<root>\n  <contoh>isi</contoh>\n</root>") }
    var output by remember { mutableStateOf("") }
    val context = LocalContext.current
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) {
            thread {
                try {
                    val content = context.contentResolver.openInputStream(uri)
                        ?.bufferedReader()?.readText() ?: ""
                    text = content
                    log("Buka XML dari penyimpanan.")
                } catch (e: Exception) {
                    output = "ERROR: ${e.message}"
                }
            }
        }
    }
    OutlinedTextField(
        value = text, onValueChange = { text = it }, label = { Text("Isi XML") },
        modifier = Modifier.fillMaxWidth().height(180.dp)
    )
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Button(onClick = { picker.launch(arrayOf("*/*")) }) { Text("Buka File") }
        Button(onClick = {
            output = try { NetworkCore.parseXml(text) } catch (e: Exception) { "ERROR: ${e.message}" }
            log("Parse XML.")
        }) { Text("Parse") }
    }
    OutputText(output)
}

@Composable
private fun GzipScreen(log: (String) -> Unit) {
    var output by remember { mutableStateOf("Pilih file untuk dianalisis format dan hash-nya.") }
    val context = LocalContext.current
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) {
            thread {
                try {
                    val bytes = context.contentResolver.openInputStream(uri)?.readBytes() ?: ByteArray(0)
                    output = NetworkCore.analyzeBytes(displayName(context, uri), bytes)
                    log("Analisis file selesai.")
                } catch (e: Exception) {
                    output = "ERROR: ${e.message}"
                }
            }
        }
    }
    Button(onClick = { picker.launch(arrayOf("*/*")) }) { Text("Pilih File") }
    OutputText(output)
}

@Composable
private fun BackupScreen(log: (String) -> Unit) {
    var output by remember {
        mutableStateOf("Backup menyalin file pilihan ke folder aplikasi dengan timestamp + SHA-256. " +
            "Restore menulis salinan backup ke lokasi yang Anda pilih lewat dialog sistem.")
    }
    var pendingRestore by remember { mutableStateOf<ByteArray?>(null) }
    val context = LocalContext.current

    val backupPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) {
            thread {
                try {
                    val name = displayName(context, uri)
                    val bytes = context.contentResolver.openInputStream(uri)?.readBytes() ?: ByteArray(0)
                    val dir = File(context.getExternalFilesDir(null), "backups").apply { mkdirs() }
                    val stamp = SimpleDateFormat("yyyyMMdd-HHmmss", Locale.US).format(Date())
                    val target = File(dir, "${name.substringBeforeLast('.')}_$stamp.${name.substringAfterLast('.', "bin")}")
                    target.writeBytes(bytes)
                    output = "Backup: ${target.absolutePath}\nSHA-256: ${NetworkCore.sha256(bytes)}\n" +
                        "Ukuran: ${bytes.size} byte"
                    log("Backup file $name selesai.")
                } catch (e: Exception) {
                    output = "ERROR: ${e.message}"
                }
            }
        }
    }
    val restoreSource = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) {
            thread {
                try {
                    pendingRestore = context.contentResolver.openInputStream(uri)?.readBytes()
                    output = "Backup dimuat (${pendingRestore?.size ?: 0} byte). " +
                        "Ketuk 'Tulis Restore...' untuk memilih lokasi tujuan."
                } catch (e: Exception) {
                    output = "ERROR: ${e.message}"
                }
            }
        }
    }
    val restoreTarget = rememberLauncherForActivityResult(
        ActivityResultContracts.CreateDocument("application/octet-stream")
    ) { uri: Uri? ->
        val bytes = pendingRestore
        if (uri != null && bytes != null) {
            thread {
                try {
                    context.contentResolver.openOutputStream(uri)?.use { it.write(bytes) }
                    output = "Restore selesai.\nSHA-256: ${NetworkCore.sha256(bytes)}"
                    log("Restore file selesai.")
                } catch (e: Exception) {
                    output = "ERROR: ${e.message}"
                }
            }
        }
    }
    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Button(onClick = { backupPicker.launch(arrayOf("*/*")) }) { Text("Backup File") }
        Button(onClick = { restoreSource.launch(arrayOf("*/*")) }) { Text("Pilih Backup") }
    }
    Button(onClick = { restoreTarget.launch("restore.bin") }) { Text("Tulis Restore...") }
    OutputText(output)
}

@Composable
private fun CompareScreen() {
    var left by remember { mutableStateOf("a=1\nb=2") }
    var right by remember { mutableStateOf("a=1\nb=3") }
    var output by remember { mutableStateOf("") }
    OutlinedTextField(value = left, onValueChange = { left = it }, label = { Text("Konfigurasi kiri") },
        modifier = Modifier.fillMaxWidth().height(120.dp))
    OutlinedTextField(value = right, onValueChange = { right = it }, label = { Text("Konfigurasi kanan") },
        modifier = Modifier.fillMaxWidth().height(120.dp))
    Button(onClick = { output = NetworkCore.compareTexts(left, right) }) { Text("Bandingkan") }
    OutputText(output)
}

private fun displayName(context: android.content.Context, uri: Uri): String {
    var name = "file"
    context.contentResolver.query(uri, null, null, null, null)?.use { cursor ->
        val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
        if (index >= 0 && cursor.moveToFirst()) name = cursor.getString(index) ?: name
    }
    return name
}
