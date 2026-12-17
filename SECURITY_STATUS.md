# LernOS security status

## Verified protections

- Firestore user data is stored below `users/{uid}` and the rules require a verified Firebase account whose `request.auth.uid` matches that path.
- Firestore has a default-deny catch-all rule.
- The profile, timetable, scanned documents, folders, notes, and homework collections each validate ownership and constrain writable fields.

## Important unresolved live-channel risk

The Supabase live-channel tables are a separate sharing mechanism from private Firestore account storage.

The current release source configures Supabase with the public anon key and does not establish a Supabase user session. The SQL policies for `live_channel_docs`, `live_channel_timetables`, `live_channel_homeworks`, `live_channel_spickers`, and the pairing tables permit access based only on a channel string of at least three characters. The default channel is a fixed, guessable classroom code.

Consequently, these live-channel tables must be treated as public-to-anyone-who-knows-or-guesses-the-channel, not as private per-user storage. The current live-channel payload can include worksheet text and other school data. Firestore UID isolation does not protect these Supabase tables.

## Required remediation before production use of private live sync

1. Move live-channel reads and writes behind authenticated server endpoints, or establish a real authenticated Supabase session and enforce ownership / membership in RLS.
2. Replace the fixed classroom channel with high-entropy invite credentials, store only a verifier server-side, and support revocation / rotation.
3. Authorize every paired device against an explicit channel membership record; do not rely on channel length or secrecy alone.
4. Add integration tests proving an unrelated account cannot read, overwrite, or subscribe to another user's channel.
5. Keep private personal data in the UID-scoped Firestore collections until this migration is complete.

No live-channel policy or pairing behavior was changed in this update because simply tightening the existing RLS rules would break the current no-Supabase-login pairing flow. This is a security finding and a required architecture task, not a claim that the risk has been fixed.


## Second finding: Netlify live-sync API is also unauthenticated

The deployed function source contains public GET/POST/DELETE handlers for:
- `/api/live-sync/pair/status`, `/api/live-sync/pair`, and `/api/live-sync/pair/respond`
- `/api/live-docs/list`, `/api/live-docs/publish`, and `/api/live-docs/:channel/:id`
- `/api/live-timetable/list` and `/api/live-timetable/publish`
- `/api/live-homeworks/list` and `/api/live-homeworks/publish`
- `/api/live-spicker/list` and `/api/live-spicker/publish`

These handlers currently accept channel names without verifying a Firebase ID token, and the storage keys are based on the channel rather than an authenticated owner. The default channel is a predictable classroom code. The Netlify API therefore has the same access-control problem independently of Supabase. Fixing only the Supabase RLS policies would not make live sync private.

## Required implementation order

1. Add server-side Firebase ID-token verification for all private live-sync and pairing routes. Reject missing, expired, unverified, or invalid tokens with HTTP 401.
2. Scope every live-sync storage key and pairing request to the verified Firebase UID. Device pairing must require the same owner or an explicit owner-approved invite.
3. Update web and Android WebView clients to attach fresh Firebase ID tokens. Do not put service-role keys or Firebase service-account credentials in client code.
4. Disable direct browser Supabase live-channel reads/writes; route live sync through the authenticated API only. Apply deny-by-default RLS to legacy live-channel tables after migration.
5. Add integration tests for unauthenticated denial, cross-account isolation, same-account device pairing, token expiry, and durable storage failures.

The current implementation is not production-private until these steps are complete. No API authorization change was made in this review because the native watch / scanner pairing flows also need to be migrated together; changing only one client would strand existing devices.


## Mitigation implementation status (2026-12-17)

A repository build patch has now been added in `.github/scripts/patch-live-sync-auth.py` and wired into both the GitHub Actions build and the Netlify build command.

The patch:
- verifies Firebase ID-token signature using Google's published Secure Token signing certificates;
- checks issuer, audience, expiry, issued-at time, subject, and verified-email claim;
- rejects unauthenticated requests to all `/api/live-*` routes with HTTP 401;
- namespaces live storage keys by verified Firebase UID plus the existing channel;
- sends the current Firebase ID token from the web workspace for the live API requests;
- disables direct browser access to the legacy Supabase live-channel tables.

The GitHub Actions run for commit `42747fa0e176eb902e507f1de92c8a30cea54cc1` has passed the authenticated-patch step, source checks, and web lint/production build. Android and Wear OS build steps were still running at the time of this note. This is not yet evidence of a live Netlify deployment or physical device verification.

Remaining checks before calling this production-ready:
1. Complete Android and Wear OS CI builds.
2. Deploy the new web bundle and Netlify function.
3. Test signed-in sync, expired/missing token rejection, and cross-account isolation against the deployed server.
4. Verify scanner and watch pairing behavior on actual devices.


## Follow-up correction and storage fail-closed behavior (2026-12-17)

A further source review found that the Firebase token verifier must use the Firebase project's `projectId`, not the Firestore `firestoreDatabaseId`. The build patch now reads `projectId` directly from `firebase-applet-config.json` and injects it as the token audience. CI explicitly compares the generated verifier audience against that configured project ID.

The authenticated live API now also checks the durable Netlify Blobs readiness probe before handling private live-sync requests. If durable storage is unavailable, the endpoint returns HTTP 503 rather than silently accepting writes into an in-memory fallback that would be lost between function instances.

These changes are covered by the GitHub Actions build checks. They still require a successful Netlify deployment and live-server verification; no claim is made that the public deployment has already updated.


## WhatsApp incoming-message API hardening (2026-12-17)

The WhatsApp message bridge had two additional private endpoints outside the `/api/live-*` route prefix: `GET /api/whatsapp/messages` and `POST /api/whatsapp/bridge-incoming`. They previously used a caller-supplied channel without verifying account ownership.

The build patch now:
- requires a verified Firebase ID token for both incoming-message endpoints;
- namespaces the WhatsApp message store with the verified Firebase UID and channel;
- updates `src/lib/whatsappClient.ts` so incoming-message reads send a fresh Firebase ID token and do not request private messages when no verified account is signed in;
- adds CI checks for the protected route and authenticated client helper.

The Android notification listener currently forwards notification events into the WebView, where the workspace merges them into local selected chats. The server bridge endpoint remains protected for any client that uses it. The static Netlify WhatsApp QR endpoints continue to report that persistent QR sessions require the separate Express live server; no working QR session or end-to-end WhatsApp device flow is claimed.

The changes still require the new GitHub Actions run to pass and the updated Netlify function to be deployed and tested. Until then, this is a source/build-level mitigation, not proof of live production behavior.


### CI verification for WhatsApp API hardening

GitHub Actions run `50129533056` for commit `7dd50670845c1677254ed197ce98aff9b761e625` completed the authenticated live-sync patch, Firebase project-audience check, release archive feature checks, and hosted web production build successfully. The Android debug APK and native Wear OS APK build, verification, and artifact-upload steps also completed successfully. Artifacts were published as `LernOS-debug-APK` (ID `17151701341`) and `LernOS-WearOS-native` (ID `17151832750`).

The diagnostics artifact confirms the generated Netlify API rejects unauthenticated WhatsApp message reads and stores WhatsApp message lists under a verified-UID-prefixed key. It also confirms the web client sends the Firebase bearer token when requesting incoming messages.

This validates the CI build output only. The Netlify deployment, actual signed-in WhatsApp message exchange, unauthenticated 401 response, cross-account isolation, and physical Android / Wear OS behavior have not been tested against the live service.


## Durable storage fail-closed correction (2026-12-17)

A further inspection of the generated Netlify function found that the original store wrapper could still fall back to an in-memory Map after a later Netlify Blobs read/write error, even after the initial readiness probe had passed. That could return apparent success for data that would not survive a function restart.

The new build patch `.github/scripts/patch-live-store-failclosed.py` removes the volatile fallback. Netlify Blobs read/write failures now propagate as request failures instead of being silently served from process memory. The patch is wired into both `netlify.toml` and GitHub Actions before the Firebase live-sync authorization patch. CI checks the generated durable write implementation.

This section supersedes earlier descriptions of the in-memory fallback as an acceptable fallback. It does not prove that the production Netlify site has deployed the change or that its Blobs storage is currently provisioned and healthy.


### Final CI verification of fail-closed storage patch

GitHub Actions run [50130042859](https://github.com/kaipfa2627b-lab/bone31-app-deployment-Beschreibung/actions/runs/50130042859) completed successfully for commit `3d8f4a2666857f1e1250d5a5c25fe9606c4e330d`. The generated-source diagnostics were downloaded and inspected: the Netlify API contains no `memoryStore` fallback, calls Netlify Blobs directly for durable writes, retains Firebase ID-token verification, and retains UID-scoped storage and WhatsApp route protection. The web production build, Android APK variants, and native Wear OS APK all built and uploaded successfully.

This remains build/source verification only. Live Netlify deployment, actual API responses, Firebase sign-in, cross-account isolation, and physical-device sync have not been verified.


## Scanner and watch client authentication follow-up (2026-12-17)

The generated source diagnostics from successful build 50131089304 were inspected. They confirm:
- the worksheet scanner's live document publishing, scan-worksheet, and scan-homework requests use a helper that attaches the current verified Firebase user's ID token;
- the watch workspace's timetable, homework, spicker, and pairing requests use the same authenticated helper;
- the watch workspace no longer uses unauthenticated EventSource for private sync; it polls through authenticated fetch requests instead;
- the Netlify API applies the Firebase token gate to all /api/live-* routes and both private WhatsApp incoming-message routes, and prefixes the storage channel with the verified UID;
- the live-sync store no longer contains a process-local memory fallback.

CI run 50131089304 completed successfully for the web production build, Android APK variants, and native Wear OS APK. The workflow now adds explicit source checks for scanner and watch bearer-token wiring.

Limitations remain: the live Netlify deployment and production Blobs service were not reachable for verification; token revocation / account-disabled status is not checked through the Firebase Admin SDK; and physical scanner, phone, and watch pairing/sync have not been tested on devices. Treat this as a build-verified mitigation, not a production security certification.


## Server-side authentication for scanner endpoints (2026-12-17)

A further audit found that the scanner client attached Firebase ID tokens, but the API did not yet require them on scan routes. The auth patch now requires a cryptographically verified, email-verified Firebase ID token for every `/api/scan-*` endpoint, including worksheet, homework, and timetable scans. The durable-storage readiness gate remains limited to private live-sync routes; scan requests do not incorrectly depend on the Blobs health probe. CI now asserts the server-side `requiresVerifiedAccount` and `/api/scan-` guard as well as the scanner client's authenticated fetch helper.

The change is in CI run 50133068910. At documentation time, the patch steps had succeeded and the web production build was still running. No live Netlify or physical-device validation is implied.


### Scanner authentication CI confirmation (2026-12-17)

GitHub Actions run [50133128194](https://github.com/kaipfa2627b-lab/bone31-app-deployment-Beschreibung/actions/runs/50133128194) completed successfully after the scanner route guard was added. The authenticated live-sync patch, web production build, Android APK build, and native Wear OS build and artifact uploads all passed. This confirms the patch is build-integrated; it does not confirm a live Netlify deployment, actual Firebase login, scanner behavior on a device, or physical watch pairing.
