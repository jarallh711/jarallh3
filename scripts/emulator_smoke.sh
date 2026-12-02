#!/usr/bin/env bash
set -euo pipefail
mkdir -p smoke-output
PACKAGE=com.retq.solitairebot
APK=out/SolitaireBot_0.8.11_Integrated_Candidate.apk
adb install "$APK" | tee smoke-output/install.log
adb logcat -c
adb shell am start -W -n "$PACKAGE/.ui.MainActivity" | tee smoke-output/launch.log
sleep 8
adb shell pidof "$PACKAGE" | tee smoke-output/pid.txt
adb logcat -d -b crash > smoke-output/crash.log
adb exec-out screencap -p > smoke-output/launch.png
grep -q 'Status: ok' smoke-output/launch.log
if grep -Eq "Process: $PACKAGE([,[:space:]]|$)" smoke-output/crash.log; then exit 1; fi
# Launch-only check on a clean emulator; do not connect a live game or grant accessibility automation.
