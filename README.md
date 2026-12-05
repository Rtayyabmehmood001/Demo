# NEXUS Calculator — Android Edition

This project is an Android-focused Kivy recreation of the supplied NEXUS Calculator desktop app. It is not the original Tkinter window copied into an APK: the interface has been rebuilt for portrait touchscreen use.

## Easiest way to build the APK (GitHub Actions)

1. Download and extract `NEXUS_Android_Project.zip` on your computer.
2. On GitHub, create a **new empty repository**. A public repository is easiest for a first build; do not add a README, license, or `.gitignore` during repository creation.
3. Open the extracted `NEXUS_Android` folder. Upload the **contents inside that folder** to the top level of your GitHub repository. Make sure `.github/workflows/build-apk.yml` is included. If hidden files are not shown, enable hidden files in your file manager before selecting the contents.
4. Commit the uploaded files to the `main` branch.
5. Open the repository's **Actions** tab. Select **Build NEXUS Calculator APK** and open the latest run. It may take a while because the first Android build downloads the Android build tools.
6. When the run shows a green check mark, open it and find **Artifacts** near the bottom. Download `NEXUS-Calculator-APK`.
7. Extract that artifact ZIP. It contains the `.apk` file. Transfer the APK to your Android phone and tap it to install. Android may ask you to allow installation from the app you used to open the file.

If the workflow fails, open the failed run and share the **first actual error** from its build log. Do not share passwords, access tokens, or signing keys.

## What's included

- Portrait Kivy interface with NEXUS dark teal styling
- Basic arithmetic and scientific functions
- Degree-based trigonometry
- Live result preview and safe expression evaluation
- Calculation history saved locally on the device
- Offline operation after installation

## Important status

The GitHub Actions workflow is configured to compile a **debug APK** in GitHub's Ubuntu environment and upload it as an artifact. This project has not yet been compiled by a successful GitHub Actions run or tested on a physical phone. A green workflow result and a real-device installation test are still required to confirm the APK works on your specific device.
