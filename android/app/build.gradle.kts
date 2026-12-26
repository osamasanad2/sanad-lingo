import java.util.Properties
import java.io.FileInputStream

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Firebase config is owner-held: android/app/google-services.json is
// gitignored and must never be committed (see docs/FIREBASE_OWNER_GUIDE.md).
// Apply the google-services plugin only when the file exists, so builds
// without Firebase config keep working (app falls back / release shows
// "service unavailable") instead of failing on a missing file.
if (file("google-services.json").exists()) {
    apply(plugin = "com.google.gms.google-services")
}

// Release signing is owner-held: android/key.properties and the keystore
// (*.jks / *.keystore) are gitignored and must never be committed.
// See docs/RELEASE.md for how to create them.
//
// Safety rule: a release build must NEVER silently fall back to debug
// signing. If release signing is not configured, release assemble/bundle
// tasks fail with a clear error (see the taskGraph hook below), while
// debug/profile builds, `flutter analyze` and `flutter test` keep working
// without key.properties.
val keystoreProperties = Properties()
val keystorePropertiesFile = rootProject.file("key.properties")
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(FileInputStream(keystorePropertiesFile))
}

val requiredKeystoreProperties = listOf("storeFile", "storePassword", "keyAlias", "keyPassword")
val missingKeystoreProperties = requiredKeystoreProperties.filter {
    keystoreProperties.getProperty(it).isNullOrBlank()
}
val releaseStoreFile = keystoreProperties.getProperty("storeFile")
    ?.takeIf { it.isNotBlank() }
    ?.let { file(it) }
val hasReleaseSigning = keystorePropertiesFile.exists() &&
    missingKeystoreProperties.isEmpty() &&
    releaseStoreFile?.exists() == true

android {
    namespace = "com.sanadlingo.sanad_lingo"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        applicationId = "com.sanadlingo.sanad_lingo"
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    signingConfigs {
        if (hasReleaseSigning) {
            create("release") {
                keyAlias = keystoreProperties.getProperty("keyAlias")
                keyPassword = keystoreProperties.getProperty("keyPassword")
                // Non-null here: hasReleaseSigning requires an existing file.
                storeFile = releaseStoreFile!!
                storePassword = keystoreProperties.getProperty("storePassword")
            }
        }
    }

    buildTypes {
        release {
            // Only assign the real release signing config. When it is not
            // configured, leave signing unset (never the debug config);
            // the taskGraph hook below then fails release packaging tasks
            // with instructions instead of producing a debug-signed or
            // unsigned artifact that could be mistaken for a release.
            if (hasReleaseSigning) {
                signingConfig = signingConfigs.getByName("release")
            }
        }
    }
}

// Fail fast, but only when a release packaging task is actually in the
// task graph (assembleRelease, bundleRelease, packageRelease,
// installRelease, signReleaseBundle, ...). Debug/profile builds and
// non-packaging tasks (analyze, test, lint) are unaffected.
gradle.taskGraph.whenReady {
    val releasePackagingTask = Regex(
        "(?i)(assemble|bundle|package|install|sign).*release.*"
    )
    val requestedReleasePackaging = allTasks.any { task ->
        releasePackagingTask.matches(task.name)
    }
    if (requestedReleasePackaging && !hasReleaseSigning) {
        val reason = when {
            !keystorePropertiesFile.exists() ->
                "android/key.properties does not exist."
            missingKeystoreProperties.isNotEmpty() ->
                "android/key.properties is missing required entries: " +
                    missingKeystoreProperties.joinToString(", ") + "."
            else ->
                "the keystore file referenced by storeFile in " +
                    "android/key.properties does not exist: $releaseStoreFile"
        }
        throw GradleException(
            """
            Release signing is not configured: $reason

            SanadLingo release builds are never signed with the debug key.
            To build a release APK/AAB:
              1. Create an upload keystore with keytool (owner only, back it
                 up securely; losing it can block future app updates).
              2. Create android/key.properties with storeFile, storePassword,
                 keyAlias and keyPassword (see docs/RELEASE.md).
              3. Re-run the release build.

            key.properties and the keystore are gitignored: never commit them.
            Debug/profile builds do not need key.properties.
            """.trimIndent()
        )
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}
