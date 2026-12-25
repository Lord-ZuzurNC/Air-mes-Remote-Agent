plugins {
    id("com.android.application") version "9.5.3"
    id("org.jetbrains.kotlin.plugin.compose") version "2.5.0"
}

val linkAar = layout.buildDirectory.file("link/link.aar")
val sdk = androidComponents.sdkComponents

// gomobile looks for gobind and javac on the PATH. go.mod sets the version of both.
val linkTools = layout.buildDirectory.dir("link/bin")
val installGobind = tasks.register<Exec>("installGobind") {
    inputs.files("link/go.mod", "link/go.sum")
    outputs.dir(linkTools)
    workingDir("link")
    environment("GOBIN", linkTools.get().asFile.path)
    commandLine("go", "install", "golang.org/x/mobile/cmd/gobind")
}

val buildLink = tasks.register<Exec>("buildLink") {
    description = "Compiles the Go network module"
    dependsOn(installGobind)
    inputs.files(fileTree("link") { include("*.go", "go.mod", "go.sum") })
    outputs.file(linkAar)
    workingDir("link")
    val javac = File(System.getProperty("java.home"), "bin").path
    environment("PATH", listOf(linkTools.get().asFile.path, javac, System.getenv("PATH")).joinToString(File.pathSeparator))
    environment("ANDROID_HOME", sdk.sdkDirectory.get().asFile.path)
    environment("ANDROID_NDK_HOME", sdk.ndkDirectory.get().asFile.path)
    commandLine(
        "go", "tool", "gomobile", "bind", "-target=android/arm64,android/amd64", "-androidapi", "31",
        "-javapkg", "io.github.lordzuzurnc.ara", "-trimpath", "-ldflags=-s -w", "-o", linkAar.get().asFile.path, ".",
    )
}

android {
    namespace = "io.github.lordzuzurnc.ara"
    compileSdk { version = release(37) { minorApiLevel = 2 } }
    ndkVersion = "29.0.14206865"
    defaultConfig {
        applicationId = "io.github.lordzuzurnc.ara"
        minSdk = 31
        // shortcut: 37 needs the "nearby devices" permission to reach the computer directly at home, move when a store asks for it
        targetSdk = 36
        versionCode = 1
        versionName = "0.1"
    }
    buildTypes { release { ndk { abiFilters += "arm64-v8a" } } }
    buildFeatures { compose = true }
}

dependencies {
    implementation(files(linkAar).builtBy(buildLink))
    implementation(platform("androidx.compose:compose-bom:2026.12.00"))
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.13.1")
}
