#!/usr/bin/env sh
set -eu
if ! command -v gradle >/dev/null 2>&1; then
  echo "Gradle is not installed. Open this project in Android Studio or install Gradle 8.9+." >&2
  exit 1
fi
if [ -z "${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}" ]; then
  echo "ANDROID_HOME/ANDROID_SDK_ROOT is not set. Install Android SDK 35 first." >&2
  exit 1
fi
gradle --no-daemon :app:assembleDebug
printf '\nAPK: app/build/outputs/apk/debug/app-debug.apk\n'
