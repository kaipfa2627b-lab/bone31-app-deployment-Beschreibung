from pathlib import Path

def read(path):
    p = Path(path)
    if not p.is_file():
        raise SystemExit(f"Required file missing: {path}")
    return p.read_text(encoding="utf-8")

def write(path, content):
    Path(path).write_text(content, encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0:
        if new in source:
            return source
        raise SystemExit(f"Missing expected text for {label}")
    if count != 1:
        raise SystemExit(f"Expected one occurrence for {label}, found {count}")
    return source.replace(old, new, 1)

server = read("server.ts")
auth_block = r'''
  const FIREBASE_PROJECT_ID = (() => {
    try {
      const configPath = path.resolve(__dirname, 'firebase-applet-config.json');
      const config = JSON.parse(fs.readFileSync(configPath, 'utf-8')) as { projectId?: string };
      return String(config.projectId || '').trim();
    } catch {
      return '';
    }
  })();
  let firebaseSigningCertificates: { certs: Record<string, string>; expiresAt: number } = {
    certs: {},
    expiresAt: 0,
  };

  const getFirebaseSigningCertificates = async (): Promise<Record<string, string>> => {
    if (
      Object.keys(firebaseSigningCertificates.certs).length > 0 &&
      firebaseSigningCertificates.expiresAt > Date.now()
    ) {
      return firebaseSigningCertificates.certs;
    }
    const response = await fetch(
      'https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com'
    );
    if (!response.ok) throw new Error('Firebase-Zertifikate sind nicht erreichbar.');
    const certs = (await response.json()) as Record<string, string>;
    const cacheControl = response.headers.get('cache-control') || '';
    const maxAge = Number(cacheControl.match(/max-age=(\d+)/i)?.[1] || 300);
    firebaseSigningCertificates = {
      certs,
      expiresAt: Date.now() + Math.max(60, maxAge) * 1000,
    };
    return certs;
  };

  const verifyFirebaseAccount = async (
    req: Request
  ): Promise<{ uid: string; email: string | null } | null> => {
    const token = extractBearerToken(req);
    if (!token || !FIREBASE_PROJECT_ID) return null;
    try {
      const parts = token.split('.');
      if (parts.length !== 3) return null;
      const decode = (part: string) =>
        JSON.parse(Buffer.from(part, 'base64url').toString('utf-8')) as Record<string, unknown>;
      const jwtHeader = decode(parts[0]);
      const claims = decode(parts[1]);
      const now = Math.floor(Date.now() / 1000);
      if (
        jwtHeader.alg !== 'RS256' ||
        typeof jwtHeader.kid !== 'string' ||
        claims.iss !== ('https://securetoken.google.com/' + FIREBASE_PROJECT_ID) ||
        claims.aud !== FIREBASE_PROJECT_ID ||
        typeof claims.sub !== 'string' ||
        !claims.sub ||
        typeof claims.exp !== 'number' ||
        claims.exp <= now ||
        typeof claims.iat !== 'number' ||
        claims.iat > now + 60 ||
        claims.email_verified !== true
      ) {
        return null;
      }
      const certs = await getFirebaseSigningCertificates();
      const cert = certs[jwtHeader.kid];
      if (!cert) return null;
      const verifier = crypto.createVerify('RSA-SHA256');
      verifier.update(parts[0] + '.' + parts[1]);
      verifier.end();
      if (!verifier.verify(cert, parts[2], 'base64url')) return null;
      return {
        uid: claims.sub,
        email: typeof claims.email === 'string' ? claims.email : null,
      };
    } catch {
      return null;
    }
  };

  const requireVerifiedFirebaseAccount = async (
    req: Request,
    res: Response,
    next: express.NextFunction
  ) => {
    const account = await verifyFirebaseAccount(req);
    if (!account) {
      return res.status(401).json({
        error: 'Bitte mit einem bestätigten Google-Konto anmelden.',
      });
    }

    res.locals.firebaseUid = account.uid;
    const scopeChannel = (raw: unknown) =>
      account.uid + '-' + normalizeChannel(raw);
    const query = { ...req.query, channel: scopeChannel(req.query.channel) };
    Object.defineProperty(req, 'query', {
      configurable: true,
      enumerable: true,
      writable: true,
      value: query,
    });
    if (req.body && typeof req.body === 'object' && !Array.isArray(req.body)) {
      req.body.channel = scopeChannel(req.body.channel);
    }
    if (req.params && typeof req.params.channel === 'string') {
      req.params.channel = scopeChannel(req.params.channel);
    }
    return next();
  };
'''
if "const requireVerifiedFirebaseAccount =" not in server:
    server = replace_once(
        server,
        "  const requireAdminAuth = (\n    req: Request,\n    res: Response,\n    next: express.NextFunction\n  ) => {\n    if (!isAdminRequest(req)) {\n      return res.status(401).json({\n        error: 'Zugriff verweigert. Bitte zuerst im Adminbereich anmelden.',\n      });\n    }\n    return next();\n  };\n",
        "  const requireAdminAuth = (\n    req: Request,\n    res: Response,\n    next: express.NextFunction\n  ) => {\n    if (!isAdminRequest(req)) {\n      return res.status(401).json({\n        error: 'Zugriff verweigert. Bitte zuerst im Adminbereich anmelden.',\n      });\n    }\n    return next();\n  };\n" + auth_block,
        "Firebase Express authentication middleware",
    )

route_replacements = [
    ("app.get('/api/live-docs/stream', (req: Request", "app.get('/api/live-docs/stream', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.get('/api/live-sync/pair/status', (req: Request", "app.get('/api/live-sync/pair/status', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.post('/api/live-sync/pair', express.json(), (req: Request", "app.post('/api/live-sync/pair', express.json(), requireVerifiedFirebaseAccount, (req: Request"),
    ("app.post('/api/live-sync/pair/respond', express.json(), (req: Request", "app.post('/api/live-sync/pair/respond', express.json(), requireVerifiedFirebaseAccount, (req: Request"),
    ("    '/api/live-docs/publish',\n    express.json({ limit: '25mb' }),", "    '/api/live-docs/publish',\n    express.json({ limit: '25mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("app.delete('/api/live-docs/:channel/:id', (req: Request", "app.delete('/api/live-docs/:channel/:id', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.get('/api/live-docs/list', (req: Request", "app.get('/api/live-docs/list', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.get('/api/live-timetable/list', (req: Request", "app.get('/api/live-timetable/list', requireVerifiedFirebaseAccount, (req: Request"),
    ("    '/api/live-timetable/publish',\n    express.json({ limit: '5mb' }),", "    '/api/live-timetable/publish',\n    express.json({ limit: '5mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("app.get('/api/live-homeworks/list', (req: Request", "app.get('/api/live-homeworks/list', requireVerifiedFirebaseAccount, (req: Request"),
    ("    '/api/live-homeworks/publish',\n    express.json({ limit: '5mb' }),", "    '/api/live-homeworks/publish',\n    express.json({ limit: '5mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("app.get('/api/live-spicker/list', (req: Request", "app.get('/api/live-spicker/list', requireVerifiedFirebaseAccount, (req: Request"),
    ("    '/api/live-spicker/publish',\n    express.json({ limit: '5mb' }),", "    '/api/live-spicker/publish',\n    express.json({ limit: '5mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("app.get('/api/whatsapp/status', (req: Request", "app.get('/api/whatsapp/status', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.get('/api/whatsapp/qr/status', async (req: Request", "app.get('/api/whatsapp/qr/status', requireVerifiedFirebaseAccount, async (req: Request"),
    ("app.post('/api/whatsapp/qr/connect', express.json({ limit: '256kb' }), async (req: Request", "app.post('/api/whatsapp/qr/connect', express.json({ limit: '256kb' }), requireVerifiedFirebaseAccount, async (req: Request"),
    ("app.post('/api/whatsapp/qr/disconnect', express.json({ limit: '128kb' }), async (req: Request", "app.post('/api/whatsapp/qr/disconnect', express.json({ limit: '128kb' }), requireVerifiedFirebaseAccount, async (req: Request"),
    ("app.get('/api/whatsapp/qr/chat-history', (req: Request", "app.get('/api/whatsapp/qr/chat-history', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.post('/api/whatsapp/qr/send', express.json({ limit: '1mb' }), async (req: Request", "app.post('/api/whatsapp/qr/send', express.json({ limit: '1mb' }), requireVerifiedFirebaseAccount, async (req: Request"),
    ("app.get('/api/whatsapp/messages', (req: Request", "app.get('/api/whatsapp/messages', requireVerifiedFirebaseAccount, (req: Request"),
    ("app.post('/api/whatsapp/bridge-incoming', express.json({ limit: '1mb' }), (req: Request", "app.post('/api/whatsapp/bridge-incoming', express.json({ limit: '1mb' }), requireVerifiedFirebaseAccount, (req: Request"),
    ("    '/api/ai-tutor',\n    express.json({ limit: '2mb' }),", "    '/api/ai-tutor',\n    express.json({ limit: '2mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("    '/api/generate-spicker',\n    express.json({ limit: '25mb' }),", "    '/api/generate-spicker',\n    express.json({ limit: '25mb' }),\n    requireVerifiedFirebaseAccount,"),
    ("    '/api/generate-presentation',\n    express.json({ limit: '25mb' }),", "    '/api/generate-presentation',\n    express.json({ limit: '25mb' }),\n    requireVerifiedFirebaseAccount,"),
]
for old, new in route_replacements:
    server = replace_once(server, old, new, "route auth " + old[:60])

cors_old = """      } else if (req.headers.origin) {
        const host = req.get('host');
        try {
          const parsedOrigin = new URL(req.headers.origin);
          if (host && parsedOrigin.host === host) {
            res.setHeader('Access-Control-Allow-Origin', req.headers.origin);
            res.setHeader('Vary', 'Origin');
          }
        } catch {
          // ignore malformed origin
        }
      }
"""
cors_new = """      } else if (req.headers.origin) {
        try {
          const parsedOrigin = new URL(req.headers.origin);
          const configuredOrigin = new URL(DEFAULT_PUBLIC_APP_URL).origin;
          const isLocalDevelopment =
            parsedOrigin.hostname === 'localhost' ||
            parsedOrigin.hostname === '127.0.0.1';
          if (parsedOrigin.origin === configuredOrigin || isLocalDevelopment) {
            res.setHeader('Access-Control-Allow-Origin', req.headers.origin);
            res.setHeader('Vary', 'Origin');
          }
        } catch {
          // ignore malformed or untrusted origins
        }
      }
"""
server = replace_once(server, cors_old, cors_new, "allow configured frontend origin for authenticated requests")

if server.count("requireVerifiedFirebaseAccount") < len(route_replacements) + 1:
    raise SystemExit("Not all Express live-sync/WhatsApp routes require verified Firebase auth.")
if "res.locals.firebaseUid = account.uid" not in server or "scopeChannel(req.query.channel)" not in server:
    raise SystemExit("Express UID channel isolation marker missing.")
write("server.ts", server)

client = read("src/lib/whatsappClient.ts")
if "async function authenticatedWhatsAppFetch" not in client:
    helper = """
async function authenticatedWhatsAppFetch(
  input: RequestInfo | URL,
  init: RequestInit = {}
): Promise<Response> {
  const authHeaders = await getWhatsAppAuthHeaders();
  if (!authHeaders) {
    throw new Error('Bitte mit einem bestätigten Google-Konto anmelden.');
  }
  const headers = new Headers(init.headers);
  new Headers(authHeaders).forEach((value, key) => headers.set(key, value));
  return fetch(input, { ...init, headers });
}

"""
    client = replace_once(
        client,
        "async function getWhatsAppAuthHeaders(): Promise<HeadersInit | null> {",
        helper + "async function getWhatsAppAuthHeaders(): Promise<HeadersInit | null> {",
        "WhatsApp authenticated fetch helper",
    )
if "authenticatedWhatsAppFetch(" not in client:
    raise SystemExit("WhatsApp authenticated fetch helper missing")
# These API client methods only call the configured LernOS API; always forward the verified account token.
client = client.replace("await fetch(", "await authenticatedWhatsAppFetch(")
if client.count("await authenticatedWhatsAppFetch(") < 6:
    raise SystemExit("Not all WhatsApp QR API requests use authenticated fetch.")
write("src/lib/whatsappClient.ts", client)

# Protect Gemini-backed endpoints against unauthenticated API-key usage.
api = read("netlify/functions/api.mjs")
api = replace_once(
    api,
    "const requiresVerifiedAccount = isPrivateLiveRoute || routePath.startsWith('/api/scan-');",
    "const requiresVerifiedAccount = isPrivateLiveRoute || routePath.startsWith('/api/scan-') || ['/api/ai-tutor', '/api/generate-spicker', '/api/generate-presentation'].includes(routePath);",
    "Gemini API account gate",
)
write("netlify/functions/api.mjs", api)

for filename, export_marker in [
    ("src/lib/aiTutorClient.ts", "export async function askAiTutor"),
    ("src/lib/spickerClient.ts", "export async function generateAiSpicker"),
    ("src/lib/gruppenarbeitClient.ts", "export async function generateGroupPresentationAi"),
]:
    source = read(filename)
    if "getVerifiedAiAuthHeaders" not in source:
        source = "import { auth } from './firebase';\n" + source
        helper = """
async function getVerifiedAiAuthHeaders(): Promise<HeadersInit> {
  const user = auth.currentUser;
  if (!user || !user.emailVerified) {
    throw new Error('Bitte mit einem bestätigten Google-Konto anmelden, um die KI-Funktion zu verwenden.');
  }
  return { Authorization: 'Bearer ' + await user.getIdToken() };
}

"""
        source = replace_once(source, export_marker, helper + export_marker, filename + " Firebase auth helper")
    source = replace_once(
        source,
        "headers: { 'Content-Type': 'application/json' },",
        "headers: { 'Content-Type': 'application/json', ...(await getVerifiedAiAuthHeaders()) },",
        filename + " authenticated API headers",
    )
    write(filename, source)

# Verify the AI endpoints are gated in both backend implementations.
for endpoint in ["'/api/ai-tutor'", "'/api/generate-spicker'", "'/api/generate-presentation'"]:
    if endpoint not in api or endpoint not in server:
        raise SystemExit("Gemini endpoint auth coverage missing for " + endpoint)

print("PASS Express and Netlify private routes, WhatsApp QR and Gemini API calls require verified Firebase authentication.")

