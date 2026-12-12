# GODFORGED

Automated build repository for the GODFORGED Fabric mod.

## Build a JAR with GitHub Actions

1. Open the **Actions** tab.
2. Select **Build GODFORGED**.
3. Choose **Run workflow** (or push a new commit to start a build automatically).
4. Open the successful workflow run and download the `godforged-jar` artifact.

The workflow extracts `godforged-source.tar.gz`, builds the Fabric project with Java 21 and Gradle 9.2.0, and uploads the distributable remapped mod JAR.

## Build locally

Requirements: JDK 21 and Gradle 9.2.0.

```bash
tar -xzf godforged-source.tar.gz
cd godforged
gradle build --no-daemon
```

The distributable JAR is created in `build/libs/`. Use `godforged-1.1.0.jar`; do not use the `-sources.jar` or `-dev.jar` files.

Install the JAR on both the Fabric server and each connecting client, along with Fabric API.