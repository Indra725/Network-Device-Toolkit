# Build Android

Prasyarat: JDK 17, Android SDK platform 34, Gradle 8.7.

```bash
cd android
gradle testDebugUnitTest
gradle assembleDebug
```

Hasil: `app/build/outputs/apk/debug/app-debug.apk` (minSdk 29 / Android 10).

Catatan: repository menyertakan `gradle/wrapper/gradle-wrapper.properties`.
File biner `gradle-wrapper.jar` tidak disertakan; jalankan `gradle wrapper`
sekali di mesin yang memiliki Gradle bila ingin memakai `./gradlew`.
GitHub Actions workflow `android-build.yml` memasang JDK 17, Android SDK,
dan Gradle, lalu menjalankan unit test dan `assembleDebug`.
