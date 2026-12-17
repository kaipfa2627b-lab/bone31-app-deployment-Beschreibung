from pathlib import Path

path = Path("src/lib/apiBase.ts")
source = path.read_text(encoding="utf-8")
old = """export function getApiUrl(path: string): string {
  const normalized = path.startsWith('/') ? path : `/${path}`;
  const base = activeRemoteBase || getCustomApiBase();"""
new = """export function getApiUrl(path: string): string {
  const normalized = path.startsWith('/') ? path : `/${path}`;
  // APKs load their UI from bundled appassets; API calls must always use the
  // configured remote server instead of falling back to the local asset host.
  const base =
    activeRemoteBase ||
    getCustomApiBase() ||
    (isEmbeddedApkHost() ? REMOTE_LERNOS_URL : '');"""
if source.count(old) != 1:
    raise SystemExit(f"API URL block expected once, found {source.count(old)}")
path.write_text(source.replace(old, new, 1), encoding="utf-8")
print("Embedded APK API calls now fall back to the configured remote LernOS server.")
