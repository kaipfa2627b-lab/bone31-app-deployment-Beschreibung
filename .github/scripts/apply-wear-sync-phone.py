from pathlib import Path

root = Path(".")
gradle = root / "android-apks/app/build.gradle"
activity = root / "android-apks/app/src/main/java/de/lernos/app/MainActivity.java"
workspace = root / "src/components/os/LernOsWorkspace.tsx"

for path in (gradle, activity, workspace):
    if not path.is_file():
        raise SystemExit(f"Required file missing: {path}")

g = gradle.read_text(encoding="utf-8")
# Keep the sync-enabled phone app side-by-side with existing installs, avoiding
# signature-update conflicts and preserving the user's current local app data.
g = g.replace('applicationId "de.lernos.handy"', 'applicationId "de.lernos.handy.sync"', 1)
g = g.replace("resValue \"string\", \"app_name\", '$coolZz.HooD Handy'", "resValue \"string\", \"app_name\", 'LernOS Handy Sync'", 1)
dependency = "    implementation 'com.google.android.gms:play-services-wearable:19.0.0'"
if "play-services-wearable" not in g:
    marker = "dependencies {"
    if marker not in g:
        raise SystemExit("Gradle dependencies block not found")
    g = g.replace(marker, marker + "\n" + dependency, 1)
    gradle.write_text(g, encoding="utf-8")

a = activity.read_text(encoding="utf-8")
if "import com.google.android.gms.wearable.Wearable;" not in a:
    marker = "import org.json.JSONObject;"
    if marker not in a:
        raise SystemExit("MainActivity JSON import marker not found")
    a = a.replace(marker, marker + "\nimport com.google.android.gms.wearable.Wearable;", 1)

bridge_name = '}, "LernOsWearBridge");'
if bridge_name not in a:
    marker = "        webView.addJavascriptInterface(new Object() {"
    if marker not in a:
        raise SystemExit("MainActivity JavaScript bridge insertion point not found")
    bridge = '''        webView.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void sendTimetable(String timetable) {
                if (timetable == null) return;
                byte[] payload = timetable.getBytes(StandardCharsets.UTF_8);
                if (payload.length == 0 || payload.length > 48 * 1024) return;
                Wearable.getNodeClient(MainActivity.this).getConnectedNodes()
                    .addOnSuccessListener(nodes -> {
                        for (com.google.android.gms.wearable.Node node : nodes) {
                            Wearable.getMessageClient(MainActivity.this)
                                .sendMessage(node.getId(), "/lernos/timetable", payload);
                        }
                    });
            }

            @JavascriptInterface
            public void sendStudyData(String json) {
                if (json == null) return;
                byte[] payload = json.getBytes(StandardCharsets.UTF_8);
                if (payload.length == 0 || payload.length > 48 * 1024) return;
                Wearable.getNodeClient(MainActivity.this).getConnectedNodes()
                    .addOnSuccessListener(nodes -> {
                        for (com.google.android.gms.wearable.Node node : nodes) {
                            Wearable.getMessageClient(MainActivity.this)
                                .sendMessage(node.getId(), "/lernos/study-data", payload);
                        }
                    });
            }
        }, "LernOsWearBridge");

'''
    a = a.replace(marker, bridge + marker, 1)
activity.write_text(a, encoding="utf-8")

w = workspace.read_text(encoding="utf-8")
marker = "  const effectiveSyncChannel = googleUser?.email ? googleUser.email.toLowerCase() : syncChannel;"
effect_marker = "  // Send the current phone timetable directly to the paired Wear OS app."
if effect_marker not in w:
    if marker not in w:
        raise SystemExit("LernOsWorkspace timetable sync insertion point not found")
    effect = '''
  // Send the signed-in user's current timetable directly to the paired Wear OS app.
  useEffect(() => {
    const bridge = (window as Window & {
      LernOsWearBridge?: { sendTimetable: (value: string) => void };
    }).LernOsWearBridge;
    if (!bridge || typeof bridge.sendTimetable !== 'function') return;

    const sendToday = () => {
      const weekdays = ['Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag'];
      const weekText = weekdays.map((day) => {
        const entries = scheduleEntries
          .filter((entry) => String(entry.day).toLocaleLowerCase('de-DE') === day.toLocaleLowerCase('de-DE'))
          .sort((a, b) => a.startTime.localeCompare(b.startTime));
        const lines = entries.length
          ? entries.map((entry) =>
              `${entry.startTime}–${entry.endTime}  ${entry.subject}${entry.room ? ` · ${entry.room}` : ''}`
            ).join('\\n')
          : 'Kein Unterricht eingetragen.';
        return `[[${day}]]\\n${lines}`;
      }).join('\\n\\n');
      bridge.sendTimetable(weekText);
    };

    // Retry while the phone app is open so a temporarily disconnected watch
    // receives the latest schedule after it reconnects.
    sendToday();
    const retry = window.setInterval(sendToday, 30_000);
    const onVisible = () => {
      if (document.visibilityState === 'visible') sendToday();
    };
    window.addEventListener('focus', sendToday);
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      window.clearInterval(retry);
      window.removeEventListener('focus', sendToday);
      document.removeEventListener('visibilitychange', onVisible);
    };
  }, [scheduleEntries]);

'''
    w = w.replace(marker, marker + "\n" + effect, 1)
if (study_effect.strip() not in w:
    if effect_marker not in w:
        raise SystemExit("Timetable sync effect marker missing")
    w = w.replace(effect_marker, study_effect + effect_marker, 1)

workspace.write_text(w, encoding="utf-8")
print("Wear OS phone bridge and automatic daily timetable push are configured.")
