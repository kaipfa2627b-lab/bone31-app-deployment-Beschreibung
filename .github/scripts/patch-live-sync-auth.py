from pathlib import Path
import json
import re

api = Path("netlify/functions/api.mjs")
workspace = Path("src/components/os/LernOsWorkspace.tsx")
supabase = Path("src/lib/supabaseSync.ts")
whatsapp_client = Path("src/lib/whatsappClient.ts")
for p in (api, workspace, supabase, whatsapp_client):
    if not p.is_file():
        raise SystemExit(f"Required source missing: {p}")

s = api.read_text(encoding="utf-8")
firebase_config_path = Path("firebase-applet-config.json")
if not firebase_config_path.is_file():
    raise SystemExit("Firebase config missing; cannot determine token audience.")
firebase_project_id = json.loads(firebase_config_path.read_text(encoding="utf-8")).get("projectId")
if not isinstance(firebase_project_id, str) or not firebase_project_id.strip():
    raise SystemExit("Firebase projectId missing from firebase-applet-config.json.")
if "async function verifyFirebaseIdToken" not in s:
    import_marker = "import { GoogleGenAI, Type } from '@google/genai';"
    if import_marker not in s:
        raise SystemExit("API import marker missing")
    s = s.replace(import_marker, import_marker + "\nimport { createVerify } from 'node:crypto';", 1)
    helper = r'''
const FIREBASE_PROJECT_ID = '__FIREBASE_PROJECT_ID__';
let firebaseCertCache = { certs: null, expiresAt: 0 };

async function getFirebaseSigningCertificates() {
  if (firebaseCertCache.certs && firebaseCertCache.expiresAt > Date.now()) {
    return firebaseCertCache.certs;
  }
  const response = await fetch('https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com');
  if (!response.ok) throw new Error('Firebase signing certificates unavailable');
  const certs = await response.json();
  const cacheControl = response.headers.get('cache-control') || '';
  const maxAge = Number(cacheControl.match(/max-age=(\d+)/i)?.[1] || 300);
  firebaseCertCache = { certs, expiresAt: Date.now() + Math.max(60, maxAge) * 1000 };
  return certs;
}

async function verifyFirebaseIdToken(req) {
  const header = req.headers.get('authorization') || '';
  const match = header.match(/^Bearer\s+([A-Za-z0-9._~-]+)$/i);
  if (!match) return null;
  try {
    const token = match[1];
    const parts = token.split('.');
    if (parts.length !== 3) return null;
    const decode = (part) => JSON.parse(Buffer.from(part, 'base64url').toString('utf8'));
    const jwtHeader = decode(parts[0]);
    const claims = decode(parts[1]);
    if (jwtHeader.alg !== 'RS256' || !jwtHeader.kid) return null;
    const now = Math.floor(Date.now() / 1000);
    if (
      claims.iss !== ('https://securetoken.google.com/' + FIREBASE_PROJECT_ID) ||
      claims.aud !== FIREBASE_PROJECT_ID ||
      typeof claims.sub !== 'string' || !claims.sub ||
      !Number.isFinite(claims.exp) || claims.exp <= now ||
      !Number.isFinite(claims.iat) || claims.iat > now + 60 ||
      claims.email_verified !== true
    ) return null;
    const certs = await getFirebaseSigningCertificates();
    const cert = certs[jwtHeader.kid];
    if (!cert) return null;
    const verifier = createVerify('RSA-SHA256');
    verifier.update(parts[0] + '.' + parts[1]);
    verifier.end();
    if (!verifier.verify(cert, parts[2], 'base64url')) return null;
    return { uid: claims.sub, email: claims.email || null };
  } catch {
    return null;
  }
}
'''
    helper = helper.replace('__FIREBASE_PROJECT_ID__', firebase_project_id)
    marker = "const CORS_HEADERS = {"
    if marker not in s:
        raise SystemExit("API CORS marker missing")
    s = s.replace(marker, helper + "\n" + marker, 1)

gate_marker = "  // Live Pairing"
gate = r'''  // Every private live-sync endpoint requires a verified Firebase ID token.
  // Storage is namespaced by UID so channel names cannot cross account boundaries.
  let liveOwnerUid = null;
  if (routePath.startsWith('/api/live-') || routePath === '/api/whatsapp/messages' || routePath === '/api/whatsapp/bridge-incoming') {
    const liveUser = await verifyFirebaseIdToken(req);
    if (!liveUser) {
      return jsonResponse({ ok: false, error: 'Anmeldung erforderlich oder Sitzung abgelaufen.' }, 401);
    }
    liveOwnerUid = liveUser.uid;
    if (!(await isPersistentStoreReady())) {
      return jsonResponse({ ok: false, error: 'Live-Synchronisierung ist wegen nicht verfügbarem dauerhaftem Speicher vorübergehend deaktiviert.' }, 503);
    }
  }

'''
if "let liveOwnerUid = null;" not in s:
    if gate_marker not in s:
        raise SystemExit("Live pairing marker missing")
    s = s.replace(gate_marker, gate + gate_marker, 1)

for prefix in ("pair", "docs", "timetable", "homeworks", "spicker", "whatsapp"):
    s = s.replace(
        "getChannelKey('" + prefix + "', channel)",
        "getChannelKey('" + prefix + "', liveOwnerUid + '-' + channel)"
    )
api.write_text(s, encoding="utf-8")

w = workspace.read_text(encoding="utf-8")
if "async function liveApiFetch" not in w:
    firebase_import = "} from '../../lib/firebase';"
    if firebase_import not in w:
        raise SystemExit("Workspace Firebase import marker missing")
    w = w.replace("  type CloudUser,\n", "  auth,\n  type CloudUser,\n", 1)
    helper = r'''

async function liveApiFetch(input: RequestInfo | URL, init: RequestInit = {}): Promise<Response> {
  const user = auth.currentUser;
  if (!user || !user.emailVerified) {
    throw new Error('Bitte mit einem bestätigten Google-Konto anmelden, um Geräte zu synchronisieren.');
  }
  const token = await user.getIdToken();
  const headers = new Headers(init.headers);
  headers.set('Authorization', 'Bearer ' + token);
  return fetch(input, { ...init, headers });
}
'''
    w = w.replace(firebase_import, firebase_import + helper, 1)

w, count = re.subn(r"fetch\((?=\s*getApiUrl\(\s*(?:'|\x60)/api/live-)", 'liveApiFetch(', w)
if count < 10:
    raise SystemExit(f"Expected at least 8 live API fetch conversions, found {count}")
workspace.write_text(w, encoding="utf-8")

# Protect WhatsApp incoming-message reads with the verified Firebase identity.
wa = whatsapp_client.read_text(encoding="utf-8")
if "async function getWhatsAppAuthHeaders" not in wa:
    wa_import = "import { getApiUrl, isApiReachable, probeActiveApiBase } from './apiBase';"
    if wa_import not in wa:
        raise SystemExit("WhatsApp client import marker missing")
    wa = wa.replace(wa_import, wa_import + "\nimport { auth } from './firebase';", 1)
    wa_helper = """

async function getWhatsAppAuthHeaders(): Promise<HeadersInit | null> {
  const user = auth.currentUser;
  if (!user || !user.emailVerified) return null;
  return { Authorization: 'Bearer ' + await user.getIdToken() };
}
"""
    wa = wa.replace("export async function fetchWhatsAppIncoming(", wa_helper + "\nexport async function fetchWhatsAppIncoming(", 1)

start = wa.find("export async function fetchWhatsAppIncoming(")
if start < 0:
    raise SystemExit("WhatsApp incoming function missing")
end = wa.find("\n}\n", start)
if end < 0:
    raise SystemExit("WhatsApp incoming function end missing")
block = wa[start:end]
if "const headers = await getWhatsAppAuthHeaders();" not in block:
    block = block.replace("  if (!isApiReachable() || !channel) return [];", "  if (!isApiReachable() || !channel) return [];\n  const headers = await getWhatsAppAuthHeaders();\n  if (!headers) return [];", 1)
block = block.replace("{ cache: 'no-store' }", "{ cache: 'no-store', headers }", 1)
if "headers" not in block:
    raise SystemExit("Could not attach Firebase auth to WhatsApp incoming fetch")
wa = wa[:start] + block + wa[end:]
whatsapp_client.write_text(wa, encoding="utf-8")
u = supabase.read_text(encoding="utf-8")
if "return false; // private live sync is routed through authenticated Netlify API" not in u:
    u, n = re.subn(
        r'export function isSupabaseConfigured\(\): boolean \{\s*return Boolean\([\s\S]*?\);\s*\}',
        "export function isSupabaseConfigured(): boolean {\n  return false; // private live sync is routed through authenticated Netlify API\n}",
        u, count=1
    )
    if n != 1:
        raise SystemExit("Could not safely disable direct Supabase live-channel access")
    supabase.write_text(u, encoding="utf-8")

api_check = api.read_text(encoding="utf-8")
workspace_check = workspace.read_text(encoding="utf-8")
assert "verifyFirebaseIdToken(req)" in api_check and "liveOwnerUid" in api_check
assert "Authorization" in workspace_check and "liveApiFetch(" in workspace_check
wa_check = whatsapp_client.read_text(encoding="utf-8")
assert "getWhatsAppAuthHeaders" in wa_check and "Authorization" in wa_check
assert "routePath === '/api/whatsapp/messages'" in api_check
print(f"Applied Firebase-authenticated, UID-scoped live API protection; converted {count} live requests; secured WhatsApp message reads; disabled direct anon-key live-channel access.")
