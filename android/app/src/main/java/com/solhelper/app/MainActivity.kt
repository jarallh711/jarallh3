package com.solhelper.app

import android.app.Activity
import android.content.Intent
import android.media.projection.MediaProjectionManager
import android.os.Bundle
import android.provider.Settings
import android.widget.*

/** Minimal launcher: 1) grant screen capture, 2) enable the accessibility service, 3) run one step. */
class MainActivity : Activity() {
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        val col = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(48, 96, 48, 48) }
        val log = TextView(this)
        fun btn(t: String, a: () -> Unit) = Button(this).apply { text = t; setOnClickListener { a() } }.also { col.addView(it) }
        btn("١) السماح بقراءة الشاشة") {
            startActivityForResult(getSystemService(MediaProjectionManager::class.java).createScreenCaptureIntent(), 7)
        }
        btn("٢) تفعيل خدمة الوصول") { startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)) }
        btn("٣) اقترح الحركة التالية") { Coordinator.step(cacheDir) }
        col.addView(log); setContentView(col)
        Coordinator.report = { m -> runOnUiThread { log.text = m } }
        Coordinator.askApproval = { text, cb ->
            runOnUiThread { android.app.AlertDialog.Builder(this).setTitle("حركة مقترحة").setMessage(text)
                .setPositiveButton("نفّذ") { _, _ -> cb(true) }.setNegativeButton("إلغاء") { _, _ -> cb(false) }.show() }
        }
    }
    override fun onActivityResult(rq: Int, rc: Int, d: Intent?) {
        if (rq == 7 && rc == RESULT_OK) startForegroundService(Intent(this, ScreenCaptureService::class.java)
            .putExtra("code", rc).putExtra("data", d))
    }
}
