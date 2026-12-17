# LernOS 3.0 – gebündelter Umsetzungsplan

Dieser Plan trennt nachweisbare Build-Arbeit von Funktionen, die externe Freigaben oder Gerätetests benötigen.

## Bereits im Repository umgesetzt
- Netlify-Build extrahiert zuerst das Release-Quellarchiv und verwendet danach den tatsächlichen Vite-Build-Ordner.
- GitHub Actions prüft TypeScript, erstellt den Web-Produktionsbuild und baut Android-Debug-APKs.
- Die CI prüft jetzt zusätzlich, ob die zentralen App-, Auth-, Scanner-, Firestore- und Android-Dateiauswahl-Bausteine im Release-Archiv vorhanden sind.
- Ein Fehler beim Web-Build beendet den Workflow jetzt sichtbar als fehlgeschlagen, statt durch `continue-on-error` verborgen zu werden.

## Paket A – Scanner und Dokumente
- Dateiauswahl auf Android mit Galerie und optionaler Kamera auf echten Geräten testen.
- OCR für Arbeitsblätter und Hausaufgaben mit Gemini aktivieren und mit mehreren Bildtypen testen.
- Manuelle Erfassung muss auch ohne API-Schlüssel nutzbar bleiben.
- Fehlerzustände, Dateigrößen und Bildformate testen.

## Paket B – Anmeldung und Datenschutz
- Die produktive Netlify-Domain in Firebase Authentication als autorisierte Domain eintragen.
- Google-Anmeldung auf Web und Android testen.
- Firestore-Regeln mit Emulator-Tests für nicht angemeldete Nutzer, unbestätigte E-Mail-Adressen und fremde Benutzer-IDs prüfen.
- Synchronisierung nur nach erfolgreicher Authentifizierung produktiv freigeben.

## Paket C – Geräte und Synchronisierung
- Handy, Tablet und Scanner auf echten Android-Geräten testen.
- Offline-Verhalten und erneute Synchronisierung nach Netzunterbrechung prüfen.
- Konfliktbehandlung testen, wenn zwei Geräte denselben Datensatz ändern.
- APKs erst nach bestandenen Tests als Release signieren.

## Paket D – Galaxy Watch
- Eigenständiges Wear-OS-Modul mit passendem Watch-Manifest und Watch-UI erstellen.
- Lernkarten und kurze Zusammenfassungen über eine definierte Synchronisierung übertragen.
- Installation und Laufzeit auf einer echten Wear-OS-Uhr testen. Die vorhandene Watch-WebView-APK gilt nicht als eigenständige Wear-OS-App.

## Externe Voraussetzungen
- Firebase-Console-Zugriff für die Domainfreigabe.
- Netlify-Umgebungsvariable `GEMINI_API_KEY` für OCR und KI-Hausaufgaben.
- Vorhandener Android-Release-Keystore für Updates bestehender Installationen.

## Abnahmekriterien für 3.0
- Web-Build und Android-Build sind grün.
- Google-Login funktioniert im freigegebenen Web- und Android-Kontext.
- Scanner kann ein Bild auswählen, Text erkennen oder zuverlässig manuelle Eingabe anbieten.
- Benutzer sehen ausschließlich ihre eigenen Cloud-Daten.
- Watch-App ist ein echtes Wear-OS-Paket und wurde auf Hardware getestet.

Ein grüner CI-Build allein erfüllt diese Abnahmekriterien nicht.
