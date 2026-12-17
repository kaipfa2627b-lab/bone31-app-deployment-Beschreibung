from pathlib import Path
import json

ROOT = Path(".")
def read(path):
    p = ROOT / path
    if not p.is_file():
        raise SystemExit(f"Required file missing: {path}")
    return p.read_text(encoding="utf-8")

def write(path, content):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

def replace_once(source, old, new, label):
    count = source.count(old)
    if count == 0:
        if new in source:
            return source
        raise SystemExit(f"Could not find expected text for {label}")
    if count != 1:
        raise SystemExit(f"Expected one occurrence for {label}, found {count}")
    return source.replace(old, new, 1)

NAV = r'''import React, { useState } from 'react';
import {
  BookOpen, CalendarCheck, CalendarDays, CheckSquare, Columns2, Folder,
  Home, Mail, MessageCircle, MoreHorizontal, PenTool, ScanLine, Sparkles, Users,
} from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import type { AppId } from '../../types/os';

interface AppNavigationProps {
  isPhoneLayout: boolean;
  activeApp: AppId | null;
  splitMode: boolean;
  hideTabletDock?: boolean;
  onOpenApp: (app: AppId) => void;
  onHome: () => void;
  onOpenSplitStudy: () => void;
}

const PRIMARY_APPS: Array<{ id: AppId; label: string; Icon: LucideIcon }> = [
  { id: 'stundenplan', label: 'Stundenplan', Icon: CalendarDays },
  { id: 'hausaufgaben', label: 'Aufgaben', Icon: CheckSquare },
  { id: 'scanner', label: 'Scanner', Icon: ScanLine },
];

const MORE_APPS: Array<{ id: AppId; label: string; Icon: LucideIcon }> = [
  { id: 'fachbuch', label: 'Fachbuch', Icon: BookOpen },
  { id: 'collegeblock', label: 'Collegeblock', Icon: PenTool },
  { id: 'ordner', label: 'Mein Ordner', Icon: Folder },
  { id: 'schulkalender', label: 'Schulkalender', Icon: CalendarCheck },
  { id: 'ki', label: 'KI-Tutor', Icon: Sparkles },
  { id: 'gmail', label: 'Gmail', Icon: Mail },
  { id: 'gruppenarbeit', label: 'Gruppenarbeit', Icon: Users },
  { id: 'whatsapp', label: 'Chats', Icon: MessageCircle },
];

export function AppNavigation({
  isPhoneLayout, activeApp, splitMode, hideTabletDock = false,
  onOpenApp, onHome, onOpenSplitStudy,
}: AppNavigationProps) {
  const [moreOpen, setMoreOpen] = useState(false);
  const isMoreActive = MORE_APPS.some((app) => app.id === activeApp);
  const chooseApp = (app: AppId) => {
    onOpenApp(app);
    setMoreOpen(false);
  };
  if (!isPhoneLayout && hideTabletDock) return null;

  const menu = (
    <div
      role="menu"
      aria-label="Weitere Apps"
      className={'absolute bottom-full mb-2 ' + (isPhoneLayout ? 'left-2 right-2 grid grid-cols-2' : 'right-0 grid grid-cols-4') + ' gap-2 rounded-2xl border border-slate-200 dark:border-slate-700 bg-white/98 dark:bg-slate-900/98 p-3 shadow-2xl backdrop-blur-xl'}
    >
      {MORE_APPS.map(({ id, label, Icon }) => (
        <button
          key={id}
          type="button"
          role="menuitem"
          onClick={() => chooseApp(id)}
          className={'min-h-[48px] rounded-xl px-2 py-2 flex items-center gap-2 text-left text-xs font-medium transition-colors cursor-pointer ' + (activeApp === id ? 'bg-cyan-500/15 text-cyan-700 dark:text-cyan-300' : 'text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800')}
        >
          <Icon className="w-4 h-4 shrink-0" />
          <span className="truncate">{label}</span>
        </button>
      ))}
      {!isPhoneLayout && (
        <button
          type="button"
          role="menuitem"
          onClick={() => { onOpenSplitStudy(); setMoreOpen(false); }}
          className={'min-h-[48px] rounded-xl px-2 py-2 flex items-center gap-2 text-left text-xs font-medium transition-colors cursor-pointer ' + (splitMode ? 'bg-cyan-500/15 text-cyan-700 dark:text-cyan-300' : 'text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800')}
        >
          <Columns2 className="w-4 h-4 shrink-0" />
          <span>Split-Screen</span>
        </button>
      )}
    </div>
  );

  const buttonClass = (active: boolean) =>
    'min-w-0 flex-1 min-h-[48px] flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-medium transition-colors cursor-pointer ' +
    (active ? 'text-cyan-700 dark:text-cyan-300 bg-cyan-500/10' : 'text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white');

  return (
    <div className={isPhoneLayout
      ? 'absolute bottom-0 left-0 right-0 z-30 px-2 pb-[max(6px,env(safe-area-inset-bottom))] pt-2 bg-white/95 dark:bg-[#0b0d14]/96 backdrop-blur-xl border-t border-slate-200 dark:border-cyan-400/20'
      : 'absolute bottom-3 left-1/2 -translate-x-1/2 z-30 max-w-[96vw]'}>
      <div className="relative">
        {moreOpen && menu}
        <nav
          aria-label="Hauptnavigation"
          className={isPhoneLayout
            ? 'flex items-center gap-1'
            : 'flex items-center gap-1 rounded-2xl border border-slate-200/90 dark:border-cyan-400/25 bg-white/95 dark:bg-[#0b0d14]/95 p-2 shadow-xl backdrop-blur-xl'}
        >
          <button type="button" onClick={onHome} aria-label="Startseite" className={buttonClass(activeApp === null)}>
            <Home className="w-4 h-4" /><span>Start</span>
          </button>
          {PRIMARY_APPS.map(({ id, label, Icon }) => (
            <button key={id} type="button" onClick={() => chooseApp(id)} aria-label={label} className={buttonClass(activeApp === id)}>
              <Icon className="w-4 h-4" />
              <span>{id === 'stundenplan' ? 'Plan' : id === 'hausaufgaben' ? 'Aufgaben' : 'Scan'}</span>
            </button>
          ))}
          <button
            type="button"
            onClick={() => setMoreOpen((open) => !open)}
            aria-label={moreOpen ? 'Weitere Apps schließen' : 'Weitere Apps öffnen'}
            aria-expanded={moreOpen}
            aria-haspopup="menu"
            className={buttonClass(moreOpen || isMoreActive || splitMode)}
          >
            <MoreHorizontal className="w-4 h-4" /><span>Mehr</span>
          </button>
        </nav>
      </div>
    </div>
  );
}
'''
workspace = read("src/components/os/LernOsWorkspace.tsx")
workspace = replace_once(workspace, "import { HomeWidgets } from './HomeWidgets';", "import { HomeWidgets } from './HomeWidgets';\nimport { AppNavigation } from './AppNavigation';", "navigation import")
workspace = replace_once(workspace, "initialApp ?? (initialMode === 'scanner' ? 'scanner' : null)", "initialApp ?? (initialMode === 'scanner' ? 'scanner' : 'stundenplan')", "default timetable screen")
if "<AppNavigation" not in workspace:
    start = workspace.find("      {isPhoneLayout ? (", workspace.find("</main>"))
    end = workspace.find("      <SpickerDesignerModal", start)
    if start < 0 or end < 0:
        raise SystemExit("Could not locate the existing app navigation block")
    replacement = """      <AppNavigation
        isPhoneLayout={isPhoneLayout}
        activeApp={activeApp}
        splitMode={splitMode}
        hideTabletDock={activeApp === 'fachbuch' && !splitMode}
        onOpenApp={openApp}
        onHome={() => {
          setSplitMode(false);
          setActiveApp(null);
        }}
        onOpenSplitStudy={openSplitStudy}
      />

"""
    workspace = workspace[:start] + replacement + workspace[end:]
write("src/components/os/LernOsWorkspace.tsx", workspace)
write("src/components/os/AppNavigation.tsx", NAV)

watch = read("src/components/apps/LernOsWatchApp.tsx")
watch = replace_once(watch, "// Timer state (Pomodoro / Focus Timer on Wrist)", "// Pausen-Timer mit festen 15- oder 30-Minuten-Pausen", "break timer comment")
watch = replace_once(watch, "const [timerPresetMins, setTimerPresetMins] = useState<number>(25);", "const [timerPresetMins, setTimerPresetMins] = useState<number>(15);", "break timer default")
watch = replace_once(watch, "const [timerRemainingSec, setTimerRemainingSec] = useState<number>(25 * 60);", "const [timerRemainingSec, setTimerRemainingSec] = useState<number>(15 * 60);", "break timer initial time")
watch = replace_once(watch, "<span>Lern-Timer</span>", "<span>Pausen-Timer</span>", "break timer label")
watch = replace_once(watch, "{[15, 25, 45].map((mins) => (", "{[15, 30].map((mins) => (", "break timer presets")
watch = replace_once(watch, '<div className="grid grid-cols-3 gap-1.5">\\n                  {[15, 25, 45].map((mins) => (', '<div className="grid grid-cols-2 gap-1.5">\\n                  {[15, 25, 45].map((mins) => (', "break timer preset layout")
watch = replace_once(watch, "{/* Compact Watch Focus Timer with Circular SVG Progress Ring */}", "{/* Kompakter Pausen-Timer mit Fortschrittsring */}", "break timer heading")
watch = replace_once(watch, "<span>Tools</span>", "<span>Pause</span>", "watch pause tab label")
write("src/components/apps/LernOsWatchApp.tsx", watch)

vite = read("vite.config.ts")
vite = replace_once(vite, "name: '$coolZz.HooD',", "name: 'LernOS',", "PWA app name")
vite = replace_once(vite, "short_name: '$coolZz.HooD',", "short_name: 'LernOS',", "PWA short name")
vite = replace_once(vite, "start_url: '/?mode=scanner',", "start_url: '/',", "PWA default start page")
write("vite.config.ts", vite)

html = read("index.html")
html = replace_once(html, "<title>$coolZz.HooD — Digitaler Lern-Arbeitsplatz & Android-Apps</title>", "<title>LernOS – Digitaler Lern-Arbeitsplatz</title>", "browser title")
html = replace_once(html, '<meta name="apple-mobile-web-app-title" content="$coolZz.HooD" />', '<meta name="apple-mobile-web-app-title" content="LernOS" />', "Apple app title")
html = replace_once(html, '<link rel="icon" type="image/jpeg" href="/assets/aistudio/1797373416112_f0ddaf24.jpg" />', '<link rel="icon" type="image/svg+xml" href="/icon.svg" />', "favicon")
html = replace_once(html, '<link rel="apple-touch-icon" href="/assets/aistudio/1797373416112_f0ddaf24.jpg" />', '<link rel="apple-touch-icon" href="/apple-touch-icon.png" />', "Apple touch icon")
write("index.html", html)

watch_manifest = json.loads(read("public/manifest-watch.webmanifest"))
watch_manifest["name"] = "LernOS Watch"
watch_manifest["short_name"] = "LernOS"
watch_manifest["description"] = "Stundenplan, Lernkarten, Aufgaben und Pausen-Timer auf der Smartwatch."
write("public/manifest-watch.webmanifest", json.dumps(watch_manifest, ensure_ascii=False, indent=2) + "\n")

metadata = json.loads(read("metadata.json"))
metadata["name"] = "LernOS"
metadata["description"] = "Digitaler Lern-Arbeitsplatz mit Stundenplan, Aufgaben, Scanner, Lernkarten und geräteübergreifender Synchronisierung."
write("metadata.json", json.dumps(metadata, ensure_ascii=False, indent=2) + "\n")

package = json.loads(read("package.json"))
package["name"] = "lernos"
write("package.json", json.dumps(package, ensure_ascii=False, indent=2) + "\n")

android_gradle_path = ROOT / "android-apks/app/build.gradle"
if android_gradle_path.is_file():
    gradle = android_gradle_path.read_text(encoding="utf-8")
    gradle = gradle.replace("'$coolZz.HooD Scanner'", "'LernOS Scanner'")
    gradle = gradle.replace("'$coolZz.HooD Tablet'", "'LernOS Tablet'")
    gradle = gradle.replace("'$coolZz.HooD Handy'", "'LernOS Handy'")
    gradle = gradle.replace("'$coolZz.HooD Watch'", "'LernOS Watch'")
    gradle = gradle.replace("'$coolZz.HooD'", "'LernOS'")
    android_gradle_path.write_text(gradle, encoding="utf-8")

checks = {
    "src/components/os/AppNavigation.tsx": ["Weitere Apps", "Stundenplan", "Aufgaben", "Scanner"],
    "src/components/os/LernOsWorkspace.tsx": ["<AppNavigation", "'stundenplan')"],
    "src/components/apps/LernOsWatchApp.tsx": ["Pausen-Timer", "{[15, 30].map"],
    "vite.config.ts": ["name: 'LernOS'", "start_url: '/'"],
    "index.html": ['href="/icon.svg"', 'content="LernOS"'],
}
for filename, needles in checks.items():
    text = read(filename)
    for needle in needles:
        if needle not in text:
            raise SystemExit(f"UI cleanup verification failed: {filename} missing {needle}")
print("PASS compact app navigation, timetable-first start, 15/30-minute watch break timer, LernOS branding and app icons.")
