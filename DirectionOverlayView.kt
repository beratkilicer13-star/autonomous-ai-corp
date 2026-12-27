package com.tacticalvision.overlay

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Color
import android.view.View

class DirectionOverlayView(context: Context) : View(context) {
    private val linePaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(235, 255, 55, 55)
        strokeWidth = 7f * resources.displayMetrics.density
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val glowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(55, 255, 30, 30)
        strokeWidth = 18f * resources.displayMetrics.density
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
    }
    private val arrowPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(245, 255, 70, 70)
        style = Paint.Style.FILL
    }
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.WHITE
        textSize = 14f * resources.displayMetrics.scaledDensity
        typeface = android.graphics.Typeface.create("sans-serif", android.graphics.Typeface.BOLD)
    }
    private val boxPaint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        color = Color.argb(215, 90, 15, 20)
        style = Paint.Style.FILL
    }

    @Volatile private var detection: AttackDirectionDetector.Detection? = null
    @Volatile private var enabled = true

    fun setDetection(value: AttackDirectionDetector.Detection?) {
        detection = value
        postInvalidateOnAnimation()
    }

    fun setEnabledState(value: Boolean) {
        enabled = value
        if (!value) detection = null
        postInvalidateOnAnimation()
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        if (!enabled) return
        val hit = detection ?: return
        if (System.currentTimeMillis() - hit.timestampMs > 1700L) {
            detection = null
            return
        }

        val cx = width / 2f
        val cy = height / 2f
        val distance = minOf(width, height) * 0.43f
        val ex = cx + hit.dx * distance
        val ey = cy + hit.dy * distance

        canvas.drawLine(cx, cy, ex, ey, glowPaint)
        canvas.drawLine(cx, cy, ex, ey, linePaint)
        canvas.drawCircle(cx, cy, 11f * resources.displayMetrics.density, arrowPaint)

        val angle = kotlin.math.atan2(hit.dy, hit.dx)
        val headLength = 24f * resources.displayMetrics.density
        val headAngle = Math.toRadians(27.0)
        val path = Path().apply {
            moveTo(ex, ey)
            lineTo(
                ex - headLength * kotlin.math.cos(angle - headAngle).toFloat(),
                ey - headLength * kotlin.math.sin(angle - headAngle).toFloat()
            )
            lineTo(
                ex - headLength * kotlin.math.cos(angle + headAngle).toFloat(),
                ey - headLength * kotlin.math.sin(angle + headAngle).toFloat()
            )
            close()
        }
        canvas.drawPath(path, arrowPaint)

        val label = "ATEŞ YÖNÜ: ${hit.label}  ${((hit.confidence * 100).toInt())}%"
        val padding = 12f * resources.displayMetrics.density
        val textWidth = textPaint.measureText(label)
        val boxWidth = textWidth + padding * 2
        val boxHeight = 38f * resources.displayMetrics.density
        val left = (ex - boxWidth / 2).coerceIn(8f, width - boxWidth - 8f)
        val top = (ey - boxHeight - 22f).coerceIn(8f, height - boxHeight - 8f)
        val rect = android.graphics.RectF(left, top, left + boxWidth, top + boxHeight)
        canvas.drawRoundRect(rect, 10f, 10f, boxPaint)
        canvas.drawText(label, left + padding, top + boxHeight * 0.66f, textPaint)
    }
}
