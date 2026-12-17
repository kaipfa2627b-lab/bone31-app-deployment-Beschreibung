from pathlib import Path

path = Path("netlify/functions/api.mjs")
source = path.read_text(encoding="utf-8")
old = """    const base = resolvePublicBase(url);
    const targets = ['scanner', 'tablet', 'handy', 'watch', 'netffly'];
    const payload = { version: CURRENT_APP_VERSION, aaaFiles: [] };
    for (const target of targets) {
      payload[target] = {
        target,
        available: true,
        version: CURRENT_APP_VERSION,
        minAndroid: target === 'netffly' ? 'Android 9.0+' : 'Android 7.0+',
        downloadUrl: `${base}/downloads/${target}.apk`,
      };
    }
    return jsonResponse(payload);"""
new = """    const base = resolvePublicBase(url);
    const targets = ['scanner', 'tablet', 'handy', 'watch', 'netffly'];
    const payload = { version: CURRENT_APP_VERSION, aaaFiles: [] };
    await Promise.all(targets.map(async (target) => {
      const downloadUrl = `${base}/downloads/${target}.apk`;
      let available = false;
      try {
        const response = await fetch(downloadUrl, { method: 'HEAD', redirect: 'follow' });
        available = response.ok;
      } catch {
        available = false;
      }
      payload[target] = {
        target,
        available,
        version: CURRENT_APP_VERSION,
        minAndroid: target === 'netffly' ? 'Android 9.0+' : 'Android 7.0+',
        downloadUrl: available ? downloadUrl : null,
      };
    }));
    return jsonResponse(payload);"""
if source.count(old) != 1:
    raise SystemExit(f"APK status fallback block expected once, found {source.count(old)}")
path.write_text(source.replace(old, new, 1), encoding="utf-8")
print("APK status now checks real download URLs and never advertises missing APKs.")
