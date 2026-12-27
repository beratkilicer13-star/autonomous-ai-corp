@echo off
where gradle >nul 2>nul || (echo Gradle is not installed. Open this project in Android Studio or install Gradle 8.9+. & exit /b 1)
if "%ANDROID_HOME%"=="" if "%ANDROID_SDK_ROOT%"=="" (echo Android SDK 35 is not configured. & exit /b 1)
gradle --no-daemon :app:assembleDebug
if errorlevel 1 exit /b %errorlevel%
echo APK: app\build\outputs\apk\debug\app-debug.apk
