package com.tacticalvision.overlay

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Handler
import android.os.HandlerThread
import android.os.IBinder
import android.provider.Settings
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView
import android.graphics.drawable.GradientDrawable
import android.content.res.Configuration
import android.content.pm.ServiceInfo
import kotlin.math.abs

class OverlayService : Service() {

    companion object {
        const val ACTION_STOP = "com.tacticalvision.overlay.STOP"
        private const val CHANNEL_ID = "tactical_vision_capture"
        private const val NOTIFICATION_ID = 7301
    }

    private lateinit var windowManager: WindowManager
    private lateinit var workerThread: HandlerThread
    private lateinit var worker: Handler
    private val detector = AttackDirectionDetector()

    private var projection: MediaProjection? = null
    private var virtualDisplay: VirtualDisplay? = null
    private var imageReader: ImageReader? = null
    private var drawingView: DirectionOverlayView? = null
    private var controlsView: LinearLayout? = null
    private var controlLabel: TextView? = null
    private var drawingParams: WindowManager.LayoutParams? = null
    private var controlsParams: WindowManager.LayoutParams? = null
    @Volatile private var analysisEnabled = true
    @Volatile private var shuttingDown = false
    @Volatile private var lastAnalysisAtMs = 0L

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (intent?.action == ACTION_STOP) {
            stopSelf()
            return START_NOT_STICKY
        }
        if (projection != null) return START_STICKY

        val resultCode = intent?.getIntExtra(MainActivity.EXTRA_RESULT_CODE, 0) ?: 0
        val resultData = getResultData(intent)
        if (resultCode == 0 || resultData == null) {
            stopSelf()
            return START_NOT_STICKY
        }

        createNotificationChannel()
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(
                    NOTIFICATION_ID,
                    buildNotification(),
                    ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION
                )
            } else {
                startForeground(NOTIFICATION_ID, buildNotification())
            }
            val manager = getSystemService(Context.MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
            projection = manager.getMediaProjection(resultCode, resultData)
            if (projection == null) {
                stopSelf()
                return START_NOT_STICKY
            }
            startCapture()
            addOverlayWindows()
        } catch (error: Exception) {
            android.util.Log.e("TacticalVision", "Unable to start overlay capture", error)
            stopSelf()
            return START_NOT_STICKY
        }
        return START_NOT_STICKY
    }

    @Suppress("DEPRECATION")
    private fun getResultData(intent: Intent?): Intent? {
        if (intent == null) return null
        return if (Build.VERSION.SDK_INT >= 33) {
            intent.getParcelableExtra(MainActivity.EXTRA_RESULT_DATA, Intent::class.java)
        } else {
            intent.getParcelableExtra(MainActivity.EXTRA_RESULT_DATA)
        }
    }

    private fun startCapture() {
        workerThread = HandlerThread("tv-screen-analyzer").apply { start() }
        worker = Handler(workerThread.looper)

        val metrics = resources.displayMetrics
        val screenWidth = metrics.widthPixels.coerceAtLeast(1)
        val screenHeight = metrics.heightPixels.coerceAtLeast(1)
        val captureWidth = screenWidth.coerceAtMost(480).coerceAtLeast(240)
        val captureHeight = (screenHeight.toFloat() * captureWidth / screenWidth).toInt().coerceAtLeast(240)

        imageReader = ImageReader.newInstance(captureWidth, captureHeight, PixelFormat.RGBA_8888, 3)
        imageReader?.setOnImageAvailableListener({ reader ->
            var image: android.media.Image? = null
            try {
                image = reader.acquireLatestImage()
                val now = System.currentTimeMillis()
                if (image != null && analysisEnabled && !shuttingDown && now - lastAnalysisAtMs >= 70L) {
                    lastAnalysisAtMs = now
                    val result = detector.analyze(image)
                    if (result != null) {
                        runOnOverlayThread { drawingView?.setDetection(result) }
                    } else {
                        runOnOverlayThread {
                            val current = drawingView
                            // Let the drawing view fade old indicators naturally.
                            current?.invalidate()
                        }
                    }
                }
            } catch (error: Exception) {
                android.util.Log.w("TacticalVision", "Frame analysis skipped", error)
            } finally {
                image?.close()
            }
        }, worker)

        projection?.registerCallback(object : MediaProjection.Callback() {
            override fun onStop() {
                if (!shuttingDown) stopSelf()
            }
        }, worker)

        virtualDisplay = projection?.createVirtualDisplay(
            "TacticalVisionCapture",
            captureWidth,
            captureHeight,
            metrics.densityDpi,
            DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,
            imageReader?.surface,
            null,
            worker
        )
    }

    private fun addOverlayWindows() {
        if (!Settings.canDrawOverlays(this)) {
            stopSelf()
            return
        }
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        drawingView = DirectionOverlayView(this)
        drawingParams = WindowManager.LayoutParams(
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.MATCH_PARENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
        }
        windowManager.addView(drawingView, drawingParams)

        val controls = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER
            background = rounded(0xE9101711.toInt(), 24f)
            setPadding(dp(8), dp(5), dp(8), dp(5))
        }
        val toggle = TextView(this).apply {
            text = "TV  ON"
            textSize = 12f
            setTextColor(0xFF8DFF6A.toInt())
            setPadding(dp(10), dp(7), dp(10), dp(7))
        }
        val close = TextView(this).apply {
            text = "×"
            textSize = 19f
            setTextColor(0xFFE8F4EB.toInt())
            setPadding(dp(10), dp(3), dp(8), dp(3))
        }
        controls.addView(toggle)
        controls.addView(close)
        controlsView = controls
        controlLabel = toggle

        controlsParams = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = dp(16)
            y = dp(110)
        }
        makeDraggable(controls, controlsParams!!)
        windowManager.addView(controls, controlsParams)
    }

    private fun makeDraggable(view: View, params: WindowManager.LayoutParams) {
        var downX = 0f
        var downY = 0f
        var startX = 0
        var startY = 0
        var dragged = false
        view.setOnTouchListener { _, event ->
            when (event.action) {
                MotionEvent.ACTION_DOWN -> {
                    downX = event.rawX
                    downY = event.rawY
                    startX = params.x
                    startY = params.y
                    dragged = false
                    true
                }
                MotionEvent.ACTION_MOVE -> {
                    val dx = (event.rawX - downX).toInt()
                    val dy = (event.rawY - downY).toInt()
                    if (abs(dx) + abs(dy) > dp(5)) dragged = true
                    if (dragged) {
                        params.x = (startX + dx).coerceAtLeast(0)
                        params.y = (startY + dy).coerceAtLeast(0)
                        runCatching { windowManager.updateViewLayout(view, params) }
                    }
                    true
                }
                MotionEvent.ACTION_UP -> {
                    if (!dragged) {
                        val localX = event.x
                        if (localX < view.width * 0.72f) toggleAnalysis() else stopSelf()
                    }
                    true
                }
                else -> true
            }
        }
    }

    private fun toggleAnalysis() {
        analysisEnabled = !analysisEnabled
        drawingView?.setEnabledState(analysisEnabled)
        controlLabel?.text = if (analysisEnabled) "TV  ON" else "TV  OFF"
        controlLabel?.setTextColor(if (analysisEnabled) 0xFF8DFF6A.toInt() else 0xFFFF7777.toInt())
    }

    private fun runOnOverlayThread(action: () -> Unit) {
        if (shuttingDown) return
        runCatching { drawingView?.post { if (!shuttingDown) action() } }
    }

    private fun buildNotification(): Notification {
        val stopIntent = Intent(this, OverlayService::class.java).setAction(ACTION_STOP)
        val stopPending = PendingIntent.getService(
            this,
            7302,
            stopIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val openPending = PendingIntent.getActivity(
            this,
            7303,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        @Suppress("DEPRECATION")
        val builder = if (Build.VERSION.SDK_INT >= 26) Notification.Builder(this, CHANNEL_ID)
        else Notification.Builder(this)
        return builder
            .setContentTitle("TACTICAL VISION aktif")
            .setContentText("Ekran hasar ipuçları analiz ediliyor")
            .setSmallIcon(android.R.drawable.ic_menu_compass)
            .setContentIntent(openPending)
            .setOngoing(true)
            .addAction(android.R.drawable.ic_media_pause, "Durdur", stopPending)
            .build()
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Tactical Vision ekran analizi",
                NotificationManager.IMPORTANCE_LOW
            ).apply { description = "Oyun ekranı analiz servisi" }
            (getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager)
                .createNotificationChannel(channel)
        }
    }

    private fun rounded(color: Int, radiusDp: Float) = GradientDrawable().apply {
        setColor(color)
        cornerRadius = dp(radiusDp.toInt()).toFloat()
        setStroke(dp(1), 0xFF334638.toInt())
    }

    private fun dp(value: Int) = (value * resources.displayMetrics.density).toInt()

    override fun onDestroy() {
        shuttingDown = true
        runCatching { imageReader?.setOnImageAvailableListener(null, null) }
        runCatching { virtualDisplay?.release() }
        runCatching { imageReader?.close() }
        runCatching { projection?.stop() }
        runCatching { if (::windowManager.isInitialized) drawingView?.let { windowManager.removeView(it) } }
        runCatching { if (::windowManager.isInitialized) controlsView?.let { windowManager.removeView(it) } }
        if (::workerThread.isInitialized) {
            runCatching { workerThread.quitSafely() }
        }
        if (Build.VERSION.SDK_INT >= 24) stopForeground(STOP_FOREGROUND_REMOVE) else {
            @Suppress("DEPRECATION")
            stopForeground(true)
        }
        super.onDestroy()
    }
}
