import java.util.Properties

plugins {
    id("com.android.application")
    id("com.google.devtools.ksp")
    id("org.jetbrains.kotlin.plugin.compose")
}

val localProperties = Properties().apply {
    val file = rootProject.file("local.properties")
    if (file.isFile) file.inputStream().use { load(it) }
}
val braveSearchApiKey = localProperties.getProperty("BRAVE_SEARCH_API_KEY", "")
    .replace("\\", "\\\\")
    .replace("\"", "\\\"")

// Recorded in the debug-only eval run_meta.json so results can be tied to the exact build.
val gitDescribe = providers.exec {
    commandLine("git", "describe", "--always", "--dirty")
    isIgnoreExitValue = true
}.standardOutput.asText.map { it.trim() }.getOrElse("unknown")

android {
    namespace = "com.sheldondesousa.uncork"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.sheldondesousa.uncork"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "0.1.0"

        buildConfigField("String", "BRAVE_SEARCH_API_KEY", "\"$braveSearchApiKey\"")

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug {
            buildConfigField("String", "GIT_DESCRIBE", "\"$gitDescribe\"")
        }
        release {
            buildConfigField("String", "GIT_DESCRIBE", "\"n/a\"")
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        buildConfig = true
        compose = true
    }
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2026.08.00")

    implementation(composeBom)
    androidTestImplementation(composeBom)

    implementation("androidx.activity:activity-compose:1.13.0")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.10.0")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.10.0")
    implementation("androidx.room:room-ktx:2.8.4")
    implementation("androidx.room:room-runtime:2.8.4")
    implementation("com.google.ai.edge.litertlm:litertlm-android:0.17.0")
    implementation("com.squareup.moshi:moshi-kotlin:1.15.2")

    ksp("androidx.room:room-compiler:2.8.4")

    debugImplementation("androidx.compose.ui:ui-tooling")
    debugImplementation("androidx.compose.ui:ui-test-manifest")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20231013")
    androidTestImplementation("androidx.test.ext:junit:1.3.0")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.7.0")
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("androidx.room:room-testing:2.8.4")
}

// Chat's derived database must be rebuilt offline whenever a bundled source changes.
val verifyChatSearchDebug by tasks.registering(Exec::class) {
    workingDir(rootProject.projectDir)
    commandLine("python3", "scripts/verify_chat_search.py", "--allow-missing")
}
val verifyChatSearchRelease by tasks.registering(Exec::class) {
    workingDir(rootProject.projectDir)
    commandLine("python3", "scripts/verify_chat_search.py")
}
tasks.matching { it.name == "preDebugBuild" }.configureEach { dependsOn(verifyChatSearchDebug) }
tasks.matching { it.name == "preReleaseBuild" }.configureEach { dependsOn(verifyChatSearchRelease) }
