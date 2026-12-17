from pathlib import Path
import re

api = Path("netlify/functions/api.mjs")
if not api.is_file():
    raise SystemExit("Netlify API source missing")

source = api.read_text(encoding="utf-8")
start = source.find("const memoryStore = new Map();")
end_marker = "const kv = createStoreClient();"
end = source.find(end_marker, start)
if start < 0 or end < 0:
    raise SystemExit("Could not locate live-sync store implementation")

replacement = """function createStoreClient() {
  let store;
  const getDurableStore = () => {
    if (!store) {
      store = getStore({ name: 'lernos-live-sync', consistency: 'strong' });
    }
    return store;
  };
  return {
    async getJson(key, fallback) {
      const value = await getDurableStore().get(key, { type: 'json' });
      return value ?? fallback;
    },
    async setJson(key, value) {
      await getDurableStore().setJSON(key, value);
    },
  };
}

"""
source = source[:start] + replacement + source[end:]
if "memoryStore" in source:
    raise SystemExit("In-memory fallback still exists after patch")
if "await getDurableStore().setJSON(key, value);" not in source:
    raise SystemExit("Durable write implementation missing")
api.write_text(source, encoding="utf-8")
print("Removed volatile live-sync fallback; Blobs read/write errors now propagate.")
