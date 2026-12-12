# GODFORGED

Automated build repository for the GODFORGED Fabric mod.

## Build a JAR with GitHub Actions

1. Open the **Actions** tab.
2. Select **Build GODFORGED**.
3. Wait for the workflow run to finish successfully.
4. Download the **GODFORGED-Minecraft-1.21.11-Fabric** artifact from the run.

The workflow extracts the uploaded source archive at `.github/workflows/GODFORGED-build-ready.zip`, builds the Fabric project with Java 21 and Gradle 9.2.0, and uploads the distributable remapped mod JAR.

## Build locally

Requirements: JDK 21 and Gradle 9.2.0.

```bash
unzip -q .github/workflows/GODFORGED-build-ready.zip -d .build-source
gradle -p .build-source/godforged clean build --no-daemon
```

The distributable JAR is created in `.build-source/godforged/build/libs/`. Use `godforged-1.1.0.jar`; do not use the `-sources.jar` or `-dev.jar` files.

Install the JAR on both the Fabric server and each connecting client, along with Fabric API.
