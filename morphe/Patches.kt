@file:Suppress("unused", "DEPRECATION")

package app.bare

import app.morphe.patcher.patch.ApkFileType
import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.BytecodePatchContext
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.ResourcePatchContext
import app.morphe.patcher.patch.bytecodePatch
import app.morphe.patcher.patch.rawResourcePatch
import app.morphe.patcher.util.proxy.mutableTypes.MutableField.Companion.toMutable
import app.morphe.patcher.util.proxy.mutableTypes.MutableMethod.Companion.toMutable
import com.android.tools.smali.dexlib2.Opcodes
import com.android.tools.smali.dexlib2.dexbacked.DexBackedDexFile
import java.nio.ByteBuffer

private val BARE = Compatibility(
    name = "Bare",
    packageName = "org.barebrowser",
    apkFileType = ApkFileType.APK,
    appIconColor = 0x000000,
    targets = listOf(AppTarget(version = "2.3.0")),
)

private object Bundle

private fun resource(path: String): ByteArray? = Bundle.javaClass.getResourceAsStream("/bare/$path")?.use { it.readBytes() }

/** Puts the methods and fields of the patched classes in place of the app's. */
private fun BytecodePatchContext.replaceClasses(feature: String) {
    val dex = DexBackedDexFile(Opcodes.getDefault(), ByteBuffer.wrap(resource("$feature.classes")!!))
    for (patched in dex.classes) {
        val target = mutableClassDefBy(patched.type)
        val methods = patched.methods.map { it.toMutable() }
        val fields = patched.fields.map { it.toMutable() }
        target.methods.clear()
        target.methods.addAll(methods)
        target.fields.clear()
        target.fields.addAll(fields)
    }
}

/** Writes the feature's files: new ones whole, existing ones as byte ranges replaced. */
private fun ResourcePatchContext.writeFiles(feature: String) {
    for (line in String(resource("$feature/index")!!).lines().filter { it.isNotEmpty() }) {
        val (number, kind, path) = line.split('\t')
        val arm64 = path == "AndroidManifest.xml" && listApkEntries("lib/arm64-v8a/").isNotEmpty()
        val data = resource(if (arm64) "$feature/manifest-arm64" else "$feature/$number")!!
        if (kind == "new") {
            // "./" keeps res/ files and the manifest out of the decoded-resource folders, so that
            // raw mode copies them into the APK as the bytes written here.
            val file = get(if (path.startsWith("res/") || path == "AndroidManifest.xml") "./$path" else path, false)
            file.parentFile.mkdirs()
            file.writeBytes(data)
            continue
        }
        val file = get(path, true)
        val old = file.readBytes()
        val out = java.io.ByteArrayOutputStream(old.size)
        val ops = ByteBuffer.wrap(data)
        var at = 0
        while (ops.hasRemaining()) {
            val offset = ops.int
            val length = ops.int
            val new = ByteArray(ops.int)
            ops.get(new)
            out.write(old, at, offset - at)
            out.write(new)
            at = offset + length
        }
        out.write(old, at, old.size - at)
        file.writeBytes(out.toByteArray())
    }
}

/** The bare.* Java the other patches call. */
private val runtime = bytecodePatch {
    extendWith("bare/runtime.mpe")
}

val renamePatch = rawResourcePatch(
    name = "Ayrı uygulama olarak kur",
    description = "org.barebrowser.test adıyla, resmi Bare'in yanına kurulur.",
) {
    compatibleWith(BARE)
    finalize { writeFiles("rename") }
}

val welcomePatch = bytecodePatch(
    name = "Hızlı açılış animasyonu",
    description = "Karşılama animasyonunu kısaltır; tek satır araç çubuğunu seçili getirmez.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("welcome") }
}

val blackMenuPatch = bytecodePatch(
    name = "Siyah menü",
    description = "Tema tam siyahken Bare menüsü de siyah olur.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("blackmenu") }
}

val captionsPatch = bytecodePatch(
    name = "Sitelerin kendi altyazısı",
    description = "Video oynatıcıda sayfanın altyazısını da gösterir.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("captions") }
}

val scrollPatch = bytecodePatch(
    name = "Görünmez kaydırma çubuğu",
    description = "Çizilmez, kenardan yine tutulur.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("scroll") }
}

val backupPatch = bytecodePatch(
    name = "Şifresiz yedek seçeneği",
    description = "Yedek alırken şifre zorunlu olmaz. Şifresiz dosyayı eline geçiren açabilir.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    extendWith("bare/backup.mpe")
    execute { replaceClasses("backup") }
}

val downloadPatch = bytecodePatch(
    name = "İndirme çizgisi kalsın",
    description = "Adres çubuğundaki indirme göstergesi indirme bitene kadar durur, yazısı ortalanır.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("download") }
}

private val faviconFiles = rawResourcePatch {
    execute { writeFiles("favicons") }
}

val faviconsPatch = bytecodePatch(
    name = "Sade site ikonları",
    description = "Bilinen siteler için arka plansız, temaya göre siyah ya da beyaz ikon.",
) {
    compatibleWith(BARE)
    dependsOn(runtime, downloadPatch, faviconFiles)
    extendWith("bare/favicons.mpe")
    execute { replaceClasses("favicons") }
}

val greysPatch = bytecodePatch(
    name = "AMOLED: koddaki griler",
    description = "Adres çubuğu gibi rengi koda yazılmış yerler de siyah olur.",
) {
    compatibleWith(BARE)
    dependsOn(faviconsPatch)
    execute { replaceClasses("greys") }
}

val progressPatch = bytecodePatch(
    name = "Beyaz yükleme çubuğu",
    description = "Koyu temada sayfa yükleme çubuğu beyaz.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("progress") }
}

val stripPatch = bytecodePatch(
    name = "Sekme grubu ikonları",
    description = "Daha küçük ikon, temaya uyan daire.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    execute { replaceClasses("strip") }
}

val chipPatch = bytecodePatch(
    name = "Okuma modu yalnız ikon",
    description = "Araç çubuğundaki okuma modu düğmesinin yanından yazı açılmaz.",
) {
    compatibleWith(BARE)
    execute { replaceClasses("chip") }
}

val menuPatch = bytecodePatch(
    name = "Menü düzenleme",
    description = "Menüde uzun basınca sırala ve gizle.",
) {
    compatibleWith(BARE)
    extendWith("bare/menu.mpe")
    execute { replaceClasses("menu") }
}

val extrasPatch = bytecodePatch(
    name = "Bare+ ayarları",
    description = "Ayarlardaki Bare+ düğmesi: duvar kağıdı, kilit, sekme uyutma, sekme şeridi, düzeltmeler.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    execute { replaceClasses("extras") }
}

val tweaksPatch = bytecodePatch(
    name = "Ortalı arama ve köşede eklenti düğmesi",
    description = "Boş adres çubuğunda yazı ortada, düğmeler köşede; sekme kartında ikon yazının rengini alır.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    execute { replaceClasses("tweaks") }
}

val downloadsPatch = bytecodePatch(
    name = "İndirilenler: ikon, seçme, sıralama",
    description = "APK kendi ikonuyla, diğerleri önizleme ya da uzantıyla; uzun basınca seçim; en yeni en üstte.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    execute { replaceClasses("downloads") }
}

val cleanLinksPatch = bytecodePatch(
    name = "Temiz link",
    description = "Kopyalanan ve paylaşılan linklerden takip parametreleri silinir.",
) {
    compatibleWith(BARE)
    dependsOn(runtime)
    execute { replaceClasses("clean") }
}

val amoledPatch = rawResourcePatch(
    name = "AMOLED siyah",
    description = "Koyu temanın grileri tam siyah.",
) {
    compatibleWith(BARE)
    execute { writeFiles("amoled") }
}

private val iconCode = bytecodePatch {
    execute { replaceClasses("icon") }
}

val iconPatch = rawResourcePatch(
    name = "Çizgi ikon",
    description = "Siyah beyaz uygulama ikonu ve logo.",
) {
    compatibleWith(BARE)
    dependsOn(iconCode)
    // after AMOLED, which changes the same resource table without moving anything
    finalize { writeFiles("icon") }
}
