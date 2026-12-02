package com.solhelper.app

import android.app.*
import android.content.*
import android.graphics.*
import android.hardware.display.DisplayManager
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.IBinder

/** 1) Screen reading via MediaProjection. The user grants it through the system dialog each session. */
class ScreenCaptureService : Service() {
    private var projection: MediaProjection? = null
    private var reader: ImageReader? = null

    override fun onStartCommand(i: Intent?, f: Int, id: Int): Int {
        val ch = NotificationChannel("cap", "SolHelper", NotificationManager.IMPORTANCE_LOW)
        getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
        startForeground(1, Notification.Builder(this, "cap").setContentTitle("SolHelper يقرأ الشاشة")
            .setSmallIcon(R.mipmap.ic_launcher).build())
        val code = i?.getIntExtra("code", 0) ?: 0
        val data = i?.getParcelableExtra<Intent>("data") ?: return START_NOT_STICKY
        val mpm = getSystemService(MediaProjectionManager::class.java)
        projection = mpm.getMediaProjection(code, data)
        val m = resources.displayMetrics
        reader = ImageReader.newInstance(m.widthPixels, m.heightPixels, PixelFormat.RGBA_8888, 2)
        projection!!.registerCallback(object : MediaProjection.Callback() {}, null)
        projection!!.createVirtualDisplay("sol", m.widthPixels, m.heightPixels, m.densityDpi,
            DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR, reader!!.surface, null, null)
        Coordinator.capture = { grab() }
        return START_NOT_STICKY
    }

    /** Latest frame as a Bitmap (or null if none yet). */
    private fun grab(): Bitmap? {
        val img = reader?.acquireLatestImage() ?: return null
        img.use {
            val p = it.planes[0]; val w = it.width; val h = it.height
            val rowPad = p.rowStride - p.pixelStride * w
            val bmp = Bitmap.createBitmap(w + rowPad / p.pixelStride, h, Bitmap.Config.ARGB_8888)
            bmp.copyPixelsFromBuffer(p.buffer)
            return Bitmap.createBitmap(bmp, 0, 0, w, h)
        }
    }

    override fun onDestroy() { projection?.stop(); super.onDestroy() }
    override fun onBind(i: Intent?): IBinder? = null
}
