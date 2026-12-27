@echo off
set PKG=com.tacticalvision.overlay
adb shell appops set %PKG% SYSTEM_ALERT_WINDOW allow
adb shell appops get %PKG% SYSTEM_ALERT_WINDOW
pause
