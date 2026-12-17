from pathlib import Path

api_path = Path("extracted/netlify/functions/api.mjs")
if not api_path.is_file():
    raise SystemExit("Netlify API function missing from release source archive.")

source = api_path.read_text(encoding="utf-8")
probe_marker = "const kv = createStoreClient();"
probe_code = r'''
const kv = createStoreClient();

// Probe durable Netlify Blobs storage once per function instance.
let persistentStoreHealthPromise;
async function isPersistentStoreReady() {
  if (!persistentStoreHealthPromise) {
    persistentStoreHealthPromise = (async () => {
      try {
        const store = getStore({ name: 'lernos-live-sync', consistency: 'strong' });
        const key = 'system-health/live-sync-probe';
        await store.setJSON(key, { ok: true, checkedAt: Date.now() });
        const result = await store.get(key, { type: 'json' });
        return Boolean(result && result.ok === true);
      } catch {
        return false;
      }
    })();
  }
  return persistentStoreHealthPromise;
}
'''
if "async function isPersistentStoreReady()" not in source:
    if probe_marker not in source:
        raise SystemExit("Netlify storage initialization marker missing.")
    source = source.replace(probe_marker, probe_code.strip(), 1)

start_marker = "  // Health check\n"
end_marker = "  if (req.method === 'GET' && routePath === '/api/cloud/config') {"
start = source.find(start_marker)
end = source.find(end_marker, start + len(start_marker))
if start < 0 or end < 0:
    raise SystemExit("Netlify health route block not found; refusing unsafe replacement.")

new_health = r'''  // Health check reports durable storage readiness instead of assuming
  // live sync works whenever the serverless function can answer HTTP requests.
  if (req.method === 'GET' && (routePath === '/api/health' || routePath === '/api/health/ready')) {
    const publicBase = resolvePublicBase(url);
    const storageReady = await isPersistentStoreReady();
    const services = {
      http: true,
      liveSyncStorage: storageReady,
      firebase: true,
      gemini: Boolean(process.env.GEMINI_API_KEY && process.env.GEMINI_API_KEY.trim()),
    };
    return jsonResponse({
      ok: true,
      status: storageReady ? 'ready' : 'degraded',
      version: CURRENT_APP_VERSION,
      appUrl: publicBase,
      lernosUrl: publicBase + '/lernos',
      transport: 'poll',
      liveSync: storageReady,
      services,
      checkedAt: new Date().toISOString(),
    });
  }

'''
source = source[:start] + new_health + source[end:]
api_path.write_text(source, encoding="utf-8")
print("Netlify API health endpoint now checks durable Blobs storage and reports service readiness.")
