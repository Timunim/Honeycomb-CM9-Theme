# HoneycombCM9
<img width="1280" height="720" alt="image" src="https://github.com/user-attachments/assets/2a6db7c6-6035-496d-ac26-44e1c12e7173" />

Honeycomb-inspired theme for the CyanogenMod 9.1 Theme Chooser, developed from the Achromatic theme.

## How to compile

Run the following commands from the repository root on Linux. You'll need a
JDK, Apache Ant, `rsync`, `unzip`, the Android SDK platform for API 14, and
legacy Android SDK Tools with Ant support (tested with 25.2.5). The project
uses the bundled `./aapt` to package theme resources. The signing commands use
`apksigner` from Android SDK Build Tools 36.0.0.

### Set up the SDK and CM9.1 framework

Set `sdk.dir` in `local.properties` to your SDK's absolute path. If you're
setting up a fresh checkout and your SDK is at `~/Android/Sdk`, run:

```bash
printf 'sdk.dir=%s\n' "$HOME/Android/Sdk" > local.properties
```

The redirected dialog layout references internal CM9.1 resource IDs. Extract
`framework-res.apk` from your CM9.1 ROM ZIP. The default build looks for it in
`../cm9-ref`:

```bash
mkdir -p ../cm9-ref
unzip -j /path/to/cm-9.1.0-wingray.zip system/framework/framework-res.apk -d ../cm9-ref
```

### Build the release APK

```bash
ant release
```

If your framework APK is elsewhere, specify it when running Ant:

```bash
ant -Dcm9.framework.apk=/path/to/cm9/framework-res.apk release
```

With Ant signing left unconfigured, the build produces
`bin/HoneycombCM9-release-unsigned.apk`.

### Sign and verify

Use your own keystore. If you need a new one for local builds, create it once:

```bash
keytool -genkeypair -keystore ~/honeycomb-theme.keystore -alias honeycomb \
  -keyalg RSA -keysize 2048 -validity 10000
```

Sign the APK and enter the keystore password when prompted:

```bash
~/Android/Sdk/build-tools/36.0.0/apksigner sign \
  --ks ~/honeycomb-theme.keystore \
  --ks-key-alias honeycomb \
  --out bin/HoneycombCM9-release.apk \
  bin/HoneycombCM9-release-unsigned.apk
```

Verify the signature for CM9.1 (Android 4.0.4, API 15):

```bash
~/Android/Sdk/build-tools/36.0.0/apksigner verify \
  --min-sdk-version 15 --verbose bin/HoneycombCM9-release.apk
```

Look for `Verifies` and `Verified using v1 scheme (JAR signing): true`.
Use the same signing key for future updates to your build. Keep your keystore
and passwords outside the repository.

Install `bin/HoneycombCM9-release.apk` on your CM9.1 device or VM and apply
HoneycombCM9 in Theme Chooser.

## Optional test environment

You can test the theme on an Android phone using
[AEmulator Plus](https://github.com/somerandomusernam2/AEmulator-Plus) with a
CM9.1 guest. The main test setup for this project used a tablet layout at
1280 × 800 and 160 dpi (`mdpi`).

1. Start your CM9.1 guest and transfer the signed theme APK into it.
2. Install the APK inside the guest, apply HoneycombCM9 in Theme Chooser and reboot.
3. Check the tablet navigation bar, the clock and notification panel, and
   Settings in landscape.

When reporting a visual issue, include the guest ROM, resolution, and density.
