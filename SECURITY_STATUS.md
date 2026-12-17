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
