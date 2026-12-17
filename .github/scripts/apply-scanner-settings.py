from pathlib import Path

path = Path("src/components/apps/ArbeitsblattScannerApp.tsx")
source = path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one match, found {count}")
    source = source.replace(old, new, 1)

replace_once(
    "async function compressImageFile(file: File): Promise<{ dataUrl: string; mimeType: string }> {\n  const maxDim = 1800;",
    "async function compressImageFile(\n  file: File,\n  maxDim = 1800,\n  quality = 0.86\n): Promise<{ dataUrl: string; mimeType: string }> {",
    "image compression parameters",
)
replace_once("canvas.toDataURL('image/jpeg', 0.86)", "canvas.toDataURL('image/jpeg', quality)", "JPEG quality")
replace_once(
    "  const [heroImgFailed, setHeroImgFailed] = useState(false);",
    "  const [heroImgFailed, setHeroImgFailed] = useState(false);\n"
    "  const [showScannerSettings, setShowScannerSettings] = useState(false);\n"
    "  const [scanMaxDimension, setScanMaxDimension] = useState<number>(1800);\n"
    "  const [scanJpegQuality, setScanJpegQuality] = useState<number>(0.86);",
    "scanner settings state",
)
replace_once(
    "  useEffect(() => {\n    setChannelInput(syncChannel);\n  }, [syncChannel]);",
    "  useEffect(() => {\n    setChannelInput(syncChannel);\n  }, [syncChannel]);\n\n"
    "  const scannerSettingsInitialized = useRef(false);\n\n"
    "  useEffect(() => {\n"
    "    if (!scannerSettingsInitialized.current) return;\n"
    "    try {\n"
    "      localStorage.setItem('lernos-scanner-max-dimension', String(scanMaxDimension));\n"
    "      localStorage.setItem('lernos-scanner-jpeg-quality', String(scanJpegQuality));\n"
    "    } catch { /* settings remain active for this session */ }\n"
    "  }, [scanMaxDimension, scanJpegQuality]);\n\n"
    "  useEffect(() => {\n"
    "    try {\n"
    "      const dimension = Number(localStorage.getItem('lernos-scanner-max-dimension'));\n"
    "      const quality = Number(localStorage.getItem('lernos-scanner-jpeg-quality'));\n"
    "      if ([1200, 1800, 2400].includes(dimension)) setScanMaxDimension(dimension);\n"
    "      if ([0.72, 0.86, 0.94].includes(quality)) setScanJpegQuality(quality);\n"
    "    } catch { /* browser storage may be unavailable */ }\n"
    "    scannerSettingsInitialized.current = true;\n"
    "  }, []);",
    "persist scanner preferences",
)
if source.count("compressImageFile(file)") != 3:
    raise SystemExit("Expected three scan paths to use the shared image compressor.")
source = source.replace(
    "compressImageFile(file)",
    "compressImageFile(file, scanMaxDimension, scanJpegQuality)",
)
panel = """  const scannerSettingsPanel = showScannerSettings ? (
    <div className="rounded-2xl border border-sky-200 dark:border-sky-900 bg-white dark:bg-slate-900 p-4 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <div className="text-sm font-semibold text-slate-900 dark:text-white">Scanner-Einstellungen</div>
        <button type="button" onClick={() => setShowScannerSettings(false)} className="p-1 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800" aria-label="Einstellungen schließen"><X className="w-4 h-4" /></button>
      </div>
      <label className="block space-y-1.5 text-xs text-slate-600 dark:text-slate-300">
        <span className="font-medium">Bildauflösung</span>
        <select value={scanMaxDimension} onChange={(e) => setScanMaxDimension(Number(e.target.value))} className="w-full h-10 px-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm">
          <option value={1200}>1200 px · kleine Dateien</option>
          <option value={1800}>1800 px · empfohlen</option>
          <option value={2400}>2400 px · mehr Details</option>
        </select>
      </label>
      <label className="block space-y-1.5 text-xs text-slate-600 dark:text-slate-300">
        <span className="font-medium">Bildqualität</span>
        <select value={scanJpegQuality} onChange={(e) => setScanJpegQuality(Number(e.target.value))} className="w-full h-10 px-3 rounded-xl border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-800 text-sm">
          <option value={0.72}>Klein · schneller Upload</option>
          <option value={0.86}>Ausgewogen · empfohlen</option>
          <option value={0.94}>Hoch · feinere Schrift</option>
        </select>
      </label>
      <p className="text-[11px] leading-relaxed text-slate-500 dark:text-slate-400">Die Einstellungen gelten für Arbeitsblätter und Hausaufgaben und werden auf diesem Gerät gespeichert. Die KI-Texterkennung benötigt zusätzlich einen Gemini-Schlüssel auf dem Server.</p>
    </div>
  ) : null;

"""
replace_once(
    "  const chromeScannerHref = buildChromeScannerUrl(effectiveChannel);",
    panel + "  const chromeScannerHref = buildChromeScannerUrl(effectiveChannel);",
    "scanner settings panel",
)
replace_once(
    "  Save,\n  Search,",
    "  Save,\n  Search,\n  Settings,",
    "Settings icon import",
)
replace_once(
    '          <div className="flex items-center gap-1.5 shrink-0">\n            {(onForceSyncPoll || onRecheckServer) && (',
    '          <div className="flex items-center gap-1.5 shrink-0">\n'
    '            <button type="button" onClick={() => setShowScannerSettings((open) => !open)} className="min-h-[40px] w-10 rounded-xl bg-slate-100 dark:bg-slate-800/90 flex items-center justify-center cursor-pointer" title="Scanner-Einstellungen" aria-label="Scanner-Einstellungen">\n'
    '              <Settings className="w-4 h-4 text-slate-700 dark:text-cyan-300" />\n'
    '            </button>\n'
    '            {(onForceSyncPoll || onRecheckServer) && (',
    "dedicated scanner settings button",
)
replace_once(
    '        <div className="flex-1 overflow-y-auto os-scroll p-4 space-y-4">\n          {/* High-craft Hero Visual */}',
    '        <div className="flex-1 overflow-y-auto os-scroll p-4 space-y-4">\n'
    '          {scannerSettingsPanel}\n'
    '          {/* High-craft Hero Visual */}',
    "dedicated scanner settings panel",
)
replace_once(
    '                <div className="p-6 flex flex-col justify-center space-y-4">',
    '                <div className="p-6 flex flex-col justify-center space-y-4">\n'
    '                  <button type="button" onClick={() => setShowScannerSettings((open) => !open)} className="self-start min-h-[38px] px-3 rounded-xl bg-slate-100 dark:bg-slate-800 text-xs font-medium inline-flex items-center gap-1.5 cursor-pointer">\n'
    '                    <Settings className="w-4 h-4" /> Scanner-Einstellungen\n'
    '                  </button>\n'
    '                  {scannerSettingsPanel}',
    "desktop scanner settings control",
)
path.write_text(source, encoding="utf-8")
print("Scanner settings patch applied.")
