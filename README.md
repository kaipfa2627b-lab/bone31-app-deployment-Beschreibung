# LernOS / $coolZz.HooD

## Lokal starten
Voraussetzungen: Node.js 22 und Bun.

```bash
bun install --frozen-lockfile
cp .env.example .env.local
bun run dev
```

Produktions-Webbuild:

```bash
bun run build
```

## Netlify
Die Konfiguration steht in `netlify.toml`. Build-Befehl: `bun install --frozen-lockfile && bun run build`, Publish-Verzeichnis: `dist`, Node.js 22. Das Repository muss mit dem Netlify-Projekt verbunden und die benötigten Server-/API-Variablen müssen in Netlify gesetzt werden.

## Android
Der GitHub-Actions-Workflow baut fünf APK-Varianten. Für Release-Builds wird zwingend der bereits bestehende Produktions-Signaturschlüssel benötigt. Ein neu erzeugter Schlüssel kann bestehende Installationen nicht als Update signieren.

Folgende GitHub Actions Secrets müssen im Repository hinterlegt werden:
- `ANDROID_RELEASE_KEYSTORE_BASE64`
- `ANDROID_RELEASE_STORE_PASSWORD`
- `ANDROID_RELEASE_KEY_ALIAS`
- `ANDROID_RELEASE_KEY_PASSWORD`

Die APK-Signaturen werden im Workflow mit `apksigner verify` geprüft. Ohne vollständige Secrets bricht der Release-Build absichtlich ab.

## Wichtiger Status
Dieses Quellpaket wurde lokal vorbereitet. Ein GitHub-Push, ein erfolgreicher Cloud-Build und ein Netlify-Deployment sind damit noch nicht erfolgt.
