# LernOS deployment status

## Repository layout
- The deployable frontend and Netlify function source are stored in `LernOS-release-ready-source.zip`.
- Netlify must extract that archive before installing dependencies or building the Vite app.
- The Netlify function directory is `extracted/netlify/functions`; the published frontend is `extracted/dist`.

## CI validation
- GitHub Actions extracts the source archive, runs TypeScript validation and a production Vite build, then builds the Android debug APK.
- A successful CI build confirms compilation and artifact creation, not device-level behavior or a live Netlify deployment.

## Before production release
- Configure the Firebase Authentication authorized domain for the actual deployed hostname.
- Configure `GEMINI_API_KEY` in Netlify if automatic worksheet OCR and homework AI processing should be enabled. Without it, scan endpoints return a manual-entry fallback.
- Configure the existing production Android signing keystore secrets before creating a release APK:
  - `ANDROID_RELEASE_KEYSTORE_BASE64`
  - `ANDROID_RELEASE_STORE_PASSWORD`
  - `ANDROID_RELEASE_KEY_ALIAS`
  - `ANDROID_RELEASE_KEY_PASSWORD`
- Use the existing production keystore so installed apps can receive updates.

## Not claimed as complete
- No Netlify deployment is performed by this repository change alone.
- Google sign-in still requires the deployed hostname to be authorized in Firebase Authentication.
- The current watch APK is a WebView wrapper, not a standalone Wear OS application.
- Scanner behavior, login, and device compatibility still require real-device tests.
