# LernOS deployment status

## Verified in CI
- The release archive is extracted before the frontend build and Netlify function packaging.
- The production frontend is type-checked and built by GitHub Actions; a failure now fails the workflow instead of being silently ignored.
- The Android debug APK build completes and the workflow verifies that an APK artifact exists.
- CI checks that the release archive contains the app entry points, Firebase Google-auth integration, scanner endpoints, Firestore default-deny rules, and Android file chooser implementation.

## Repository and deployment layout
- The deployable frontend and Netlify function source are stored in `LernOS-release-ready-source.zip`.
- Netlify must extract that archive before installing dependencies or building the Vite app.
- The Netlify function directory is `extracted/netlify/functions`; the published frontend is `extracted/dist`.

## Required external setup before production
- Add the actual deployed hostname under Firebase Authentication → Settings → Authorized domains.
- Configure `GEMINI_API_KEY` in Netlify if automatic worksheet OCR and homework AI processing should be enabled. Without it, scan endpoints return a manual-entry fallback.
- Configure the existing production Android signing keystore secrets before creating a release APK:
  - `ANDROID_RELEASE_KEYSTORE_BASE64`
  - `ANDROID_RELEASE_STORE_PASSWORD`
  - `ANDROID_RELEASE_KEY_ALIAS`
  - `ANDROID_RELEASE_KEY_PASSWORD`
- Use the existing production keystore so installed apps can receive updates.

## Not claimed as complete
- A successful CI run is not proof of a live Netlify deployment or real-device behavior.
- Google sign-in still requires the deployed hostname to be authorized in Firebase Authentication and then tested on Android and web.
- Automatic scanner OCR requires a valid Gemini API key and a real image test.
- The current watch APK is a WebView wrapper, not a standalone Wear OS application.
- Account isolation and sync rules need emulator/integration tests before production use.
