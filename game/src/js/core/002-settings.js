// Player settings, stored apart from the campaign save (rule 5 in docs/AGENTS.md).
// Loaded before every other game file, so any later code may read SETTINGS at load time.
// Values (other agents read them):
//   master, music, sfx, ambient   0..100 volume; audio code gets them through applyAudioSettings(SETTINGS)
//   vibration                     haptic() on/off
//   flashes                       full screen flashes on/off
//   reducedMotion                 null = follow the system (prefers-reduced-motion), true / false = forced
//   battleSpeed                   1, 1.5, 2, 3   animation speed of a normal battle
//   autoSpeed                     1.5, 2, 3      animation speed while auto battle runs
//   travelSpeed                   0.7, 1, 1.5    map travel speed multiplier
//   confirm                       ask before risky actions
//   textSize                      0.9, 1, 1.2    scale of dialog text
const settingsKey = 'zn_severa_settings_V';
const settingsDefaults = {
  master: 80,
  music: 60,
  sfx: 80,
  ambient: 60,
  vibration: true,
  flashes: true,
  reducedMotion: null,
  battleSpeed: 1,
  autoSpeed: 2,
  travelSpeed: 1,
  confirm: true,
  textSize: 1
};
const SETTINGS = Object.assign({}, settingsDefaults);
try {
  const stored = JSON.parse(localStorage.getItem(settingsKey) || 'null');
  const choices = {
    battleSpeed: [1, 1.5, 2, 3],
    autoSpeed: [1.5, 2, 3],
    travelSpeed: [0.7, 1, 1.5],
    textSize: [0.9, 1, 1.2],
    reducedMotion: [true, false, null]
  };
  if (stored && typeof stored === 'object') {
    for (const [k, def] of Object.entries(settingsDefaults)) {
      const v = stored[k];
      if (
        choices[k]
          ? choices[k].includes(v)
          : typeof def === 'boolean'
            ? typeof v === 'boolean'
            : Number.isFinite(v) && v >= 0 && v <= 100
      )
        SETTINGS[k] = v;
    }
  }
} catch (e) {}
function saveSettings() {
  try {
    localStorage.setItem(settingsKey, JSON.stringify(SETTINGS));
  } catch (e) {}
}
function systemReducedMotion() {
  try {
    return !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  } catch (e) {
    return false;
  }
}
function reducedMotion() {
  return SETTINGS.reducedMotion == null ? systemReducedMotion() : !!SETTINGS.reducedMotion;
}
// Root classes and variables used by src/css/400-shell.css.
function applyDisplaySettings() {
  const root = document.documentElement;
  if (!root) return;
  root.style.setProperty('--fs', String(SETTINGS.textSize || 1));
  root.classList.toggle('calm', reducedMotion());
}
function applySettings() {
  applyDisplaySettings();
  if (typeof sound !== 'undefined') sound = SETTINGS.master > 0;
  if (window.applyAudioSettings) applyAudioSettings(SETTINGS);
}
function setSetting(k, v) {
  SETTINGS[k] = v;
  saveSettings();
  applySettings();
}
// Native plugin access: the Capacitor bridge fills window.Capacitor.Plugins inside the APK.
function capPlugin(name) {
  try {
    const cap = window.Capacitor;
    return (cap && cap.Plugins && cap.Plugins[name]) || null;
  } catch (e) {
    return null;
  }
}
// haptic('tap' | 'success' | 'warning' | 'heavy')
function haptic(kind = 'tap') {
  if (!SETTINGS.vibration) return;
  const h = capPlugin('Haptics');
  try {
    if (h) {
      if (kind === 'success') h.notification({ type: 'SUCCESS' });
      else if (kind === 'warning') h.notification({ type: 'WARNING' });
      else h.impact({ style: kind === 'heavy' ? 'HEAVY' : 'LIGHT' });
      return;
    }
    if (navigator.vibrate)
      navigator.vibrate({ tap: 8, success: [12, 40, 22], warning: [30, 50, 30], heavy: 40 }[kind] || 8);
  } catch (e) {}
}
applyDisplaySettings();
