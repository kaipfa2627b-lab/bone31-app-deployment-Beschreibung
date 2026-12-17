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

## Server health and cloud diagnostics (2026-12-17)
- `/api/health` is the liveness check: it reports whether the HTTP function responds and separately reports durable live-sync storage.
- `/api/health/ready` is the readiness check: it returns HTTP 503 when Netlify Blobs cannot complete a write/read probe.
- The readiness payload distinguishes Firebase client configuration from Firebase Authorized Domains. The latter still requires a manual Firebase Console check and a real Google sign-in test.
- Gemini availability is reported from the server-side `GEMINI_API_KEY` environment variable; OCR/AI is not considered configured merely because the endpoint exists.
- The health patch is applied both in the Netlify build and the Android CI validation build.
- Latest verified Android CI before this health-readiness refinement: run 50050622776 succeeded, including web production build, Android debug APK, and native Wear OS APK. The later health-readiness refinement has not yet been confirmed by a new workflow run or live Netlify deployment.

## Additional security review (2026-12-17)
- Firestore personal data paths are UID-scoped and guarded by verified Firebase ownership rules.
- The separate Supabase live-channel feature is not private: current RLS policies authorize by a guessable channel code, and the browser uses the public anon key without a Supabase user session. Do not treat those channel tables as private account storage.
- The required remediation and migration constraints are documented in `SECURITY_STATUS.md`. The current channel flow was not changed because a simple RLS lock-down would break existing device pairing.

## Live-sync security review update (2026-12-17)
A second access-control finding was confirmed: the Netlify live-sync endpoints also accept channel-only requests without Firebase ID-token verification, and their storage keys are channel-scoped. This is independent of the Supabase RLS issue. The complete endpoint list and migration sequence are recorded in `SECURITY_STATUS.md`. Do not treat live device sync as private or production-secure until server token verification, UID-scoped storage, client token forwarding, and cross-account tests are implemented together. No runtime behavior was changed in this documentation-only review.


## Live-sync storage hardening and current deployment boundary (2026-12-17)

- The generated Netlify function now uses Netlify Blobs directly for live-sync reads and writes; the process-local in-memory fallback has been removed by `.github/scripts/patch-live-store-failclosed.py`.
- The fail-closed patch is included in both the Netlify build command and GitHub Actions before authenticated live-sync patching.
- The latest CI workflow for this change is [run 50130042859](https://github.com/kaipfa2627b-lab/bone31-app-deployment-Beschreibung/actions/runs/50130042859). The storage patch, Firebase authorization patch, and Firebase project-ID check have completed successfully in its build job; the web production build was still running at the last check.
- The public health endpoints at `https://coolzzhood.netlify.app/api/health` and `/api/health/ready` could not be reached from the current verification environment. Therefore the live Netlify deployment and production Blobs readiness remain unverified.
- No Netlify deployment connector or deployment credential is available in this workspace. The repository's `netlify.toml` is ready for Netlify Git-based builds, but a successful Netlify publish must be confirmed in the Netlify site dashboard or by a reachable live health endpoint.


## Latest complete build (2026-12-17)

GitHub Actions run [50130042859](https://github.com/kaipfa2627b-lab/bone31-app-deployment-Beschreibung/actions/runs/50130042859) completed successfully for commit `3d8f4a2666857f1e1250d5a5c25fe9606c4e330d`. The hosted web production build, Android debug APK variants (handy, scanner, tablet, watch WebView), and native Wear OS APK were built and uploaded. The generated source diagnostics were inspected to confirm that the in-memory live-sync fallback is absent and Firebase token verification / UID namespacing remain present.

A successful CI build does not verify the public Netlify deployment or actual device operation. The Netlify health endpoints and real login/sync tests remain outstanding.
