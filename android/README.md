# SolHelper Android module (not yet built/verified)

Open the `android/` folder in Android Studio (JDK 17, Android SDK 34). Gradle wrapper files are not
committed: run `gradle wrapper --gradle-version 8.7` once, or let Android Studio create them.

Python engines (`solver/`, `vision/`) are packaged with Chaquopy from the repo root.
Untested points: Chaquopy wheel availability for numpy/opencv versions, and loading
`vision/templates.npz` from the packaged Python sources. Test on an emulator first.
Taps happen only after the user approves each move.
