# Deployment handoff — 2026-12-16

## In diesem Stand korrigiert
- CI nutzt `bun install --frozen-lockfile`, passend zur vorhandenen `bun.lock`; es gibt keine `package-lock.json`.
- Release-Builds verwenden ausschließlich einen vorhandenen Produktions-Keystore.
- Keine fest eingebauten Release-Passwörter und kein Debug-Signing-Fallback.
- APK-Signaturen werden im Workflow mit `apksigner verify` geprüft.
- `start` führt TypeScript über `tsx` aus.
- `.gitignore` schließt Build-Ausgaben, lokale Laufzeitdaten und Signaturmaterial aus.
- Netlify-Buildbefehl installiert Abhängigkeiten explizit mit Bun aus `bun.lock`.

## Vor echtem Release erforderlich
GitHub Actions Secrets:
- `ANDROID_RELEASE_KEYSTORE_BASE64`
- `ANDROID_RELEASE_STORE_PASSWORD`
- `ANDROID_RELEASE_KEY_ALIAS`
- `ANDROID_RELEASE_KEY_PASSWORD`

Es muss der bereits verwendete Produktions-Keystore sein, damit installierte Apps Updates akzeptieren.

## Nicht als erledigt behaupten
Es wurde kein GitHub-Push und kein Netlify-Deployment durchgeführt. Ein vollständiger Build wurde in dieser Umgebung nicht ausgeführt.
