package com.solhelper.app

import android.graphics.Bitmap
import android.os.Handler
import android.os.Looper
import com.chaquo.python.Python
import java.io.File

/**
 * Loop: capture -> Python engines (vision + state + solver) -> show move -> WAIT for user approval
 * -> tap from, tap to -> re-capture -> verify -> next move. Any failed check stops the loop.
 * Python side: solver/android_api.py (Chaquopy). Screenshot is passed as a file path.
 */
object Coordinator {
    var capture: (() -> Bitmap?)? = null
    var tapper: ((Float, Float, (Boolean) -> Unit) -> Unit)? = null
    var showMove: ((String, FloatArray, FloatArray) -> Unit)? = null   // overlay: text, from(x,y), to(x,y)
    var askApproval: ((String, (Boolean) -> Unit) -> Unit)? = null     // user taps "نفّذ" or "إلغاء"
    var report: ((String) -> Unit)? = null
    private val ui = Handler(Looper.getMainLooper())

    fun step(cacheDir: File) {
        val bmp = capture?.invoke() ?: return report?.invoke("لا توجد لقطة بعد") ?: Unit
        val f = File(cacheDir, "shot.png").also { out -> out.outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) } }
        val api = Python.getInstance().getModule("android_api")
        val r = api.callAttr("next_move", f.absolutePath).asMap().mapKeys { it.key.toString() }
        when (r["status"].toString()) {
            "move" -> {
                val from = (r["from"]!!.asList().map { it.toFloat() }).toFloatArray()
                val to = (r["to"]!!.asList().map { it.toFloat() }).toFloatArray()
                val text = r["text"].toString()
                showMove?.invoke(text, from, to)
                askApproval?.invoke(text) { ok -> if (ok) execute(from, to, cacheDir) else report?.invoke("أُلغيت الحركة") }
            }
            else -> report?.invoke(r["message"].toString())     // blocked_needs_review / won / error
        }
    }

    private fun execute(from: FloatArray, to: FloatArray, cacheDir: File) {
        tapper?.invoke(from[0], from[1]) { a ->
            if (!a) return@invoke report?.invoke("فشلت النقرة الأولى")!!
            ui.postDelayed({ tapper?.invoke(to[0], to[1]) { b ->
                if (!b) return@invoke report?.invoke("فشلت النقرة الثانية")!!
                ui.postDelayed({ verify(cacheDir) }, 900)        // wait for the game animation
            } }, 250)
        }
    }

    private fun verify(cacheDir: File) {
        val bmp = capture?.invoke() ?: return
        val f = File(cacheDir, "after.png").also { out -> out.outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) } }
        val v = Python.getInstance().getModule("android_api").callAttr("verify", f.absolutePath).asMap()
            .mapKeys { it.key.toString() }
        if (v["ok"].toString() == "True") step(cacheDir)        // next move, again needs approval
        else report?.invoke("توقف: ${v["reason"]}")
    }
}
