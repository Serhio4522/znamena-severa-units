#!/usr/bin/env node
// Copies the finished audio sets into public/audio/ and writes one normalized manifest
// data/audio/audio.json that src/js/audio/050-audio-manager.js inlines.
//   node scripts/audio-manifest.mjs [path/to/audio-final]
// Source folders (read-only): ui/, battle/ (SFX manifests), music/ + ambience/ (music manifest).
// Rerun after the music or SFX agents rebuild their sets. Only .ogg files are copied.
// WARNING: public/audio/{music,ambience} were re-encoded to mono Opus in 3e8e8d9 (11 MB instead of
// 22 MB). A rerun copies the large Vorbis originals back: re-encode them before committing.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const candidates = [
  process.argv[2],
  process.env.AUDIO_SRC,
  path.join(ROOT, 'work/audio-final'),
  path.join(ROOT, '../severa/work/audio-final'),
  path.join(ROOT, '../../severa/work/audio-final')
].filter(Boolean);
const SRC = candidates.find(p => fs.existsSync(path.join(p, 'ui/manifest.json')));
if (!SRC) {
  console.error('audio-final folder not found, tried:\n  ' + candidates.join('\n  '));
  process.exit(1);
}
const OUT = path.join(ROOT, 'public/audio');
const readJson = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const warn = [];
const copied = new Set();
function copy(group, file) {
  const from = path.join(SRC, group, file);
  if (!fs.existsSync(from)) {
    warn.push('missing file ' + group + '/' + file);
    return false;
  }
  fs.mkdirSync(path.join(OUT, group), { recursive: true });
  fs.copyFileSync(from, path.join(OUT, group, file));
  copied.add(group + '/' + file);
  return true;
}
for (const g of ['ui', 'battle', 'music', 'ambience']) fs.rmSync(path.join(OUT, g), { recursive: true, force: true });

// ---- SFX: UI manifest (variants, pitch_random, duck_music) + battle manifest (files, pitch_range, priority)
const events = {};
const ui = readJson(path.join(SRC, 'ui/manifest.json'));
for (const [name, e] of Object.entries(ui.events)) {
  if (name === 'scout_return' || name === 'scout_sent') continue;
  const files = (e.variants || []).filter(f => copy('ui', f)).map(f => 'ui/' + f);
  events[name] = {
    files,
    volume: e.volume ?? 1,
    pitch: e.pitch_random || [1, 1],
    cooldown: e.cooldown_ms ?? 50,
    priority: { reward: 0, ui: 0, map: 2 }[e.category] ?? 1,
    bus: e.category === 'ui' ? 'ui' : 'sfx',
    duck: !!e.duck_music,
    loop: !!e.loop,
    seq: e.playback === 'sequence',
    hit: 0,
    dur: Math.max(0, ...(e.files || []).map(f => f.duration_ms || 0))
  };
}
const battle = readJson(path.join(SRC, 'battle/manifest.json'));
for (const [name, e] of Object.entries(battle.events)) {
  if (events[name]) warn.push('duplicate event name ' + name + ' (battle overrides ui)');
  const files = (e.files || []).filter(f => copy('battle', f)).map(f => 'battle/' + f);
  events[name] = {
    files,
    volume: e.volume ?? 1,
    pitch: e.pitch_range || [1, 1],
    cooldown: e.cooldown_ms ?? 50,
    priority: e.priority ?? 1,
    bus: e.category === 'ui' ? 'ui' : 'sfx',
    duck: e.category === 'stinger',
    loop: false,
    seq: false,
    hit: e.hit_offset_ms || 0,
    dur: 0
  };
}

// ---- Music and ambience: music agent format {entries:[{id,kind,file,volume,crossfade_s,loop}], states}
// or the planned format {states:{name:{files,volume,loop}}, beds:{name:{files,volume}}} from docs/analysis/audio.md 6.2.
const tracks = {},
  states = {};
const mpath = path.join(SRC, 'music/manifest.json');
if (fs.existsSync(mpath)) {
  const m = readJson(mpath);
  if (Array.isArray(m.entries)) {
    for (const e of m.entries) {
      const [group, file] = e.file.split("/"); if (file==="alt") continue;
      if (!copy(group, file)) continue;
      tracks[e.id] = {
        kind: e.kind,
        file: e.file,
        volume: e.volume ?? 1,
        fade: e.crossfade_s ?? 1.5,
        start: e.loop ? e.loop.start_s : 0,
        end: e.loop ? e.loop.end_s : e.duration_s || 0,
        loop: !!e.loop,
        dur: e.duration_s || 0
      };
    }
    for (const [s, list] of Object.entries(m.states || {}))
      states[s] = list
        .map(x => x.split(' ')[0].split('|').filter(id => tracks[id]))
        .filter(alts => alts.length);
  } else {
    for (const [kindKey, kind] of [
      ['states', 'music'],
      ['beds', 'ambience']
    ])
      for (const [id, e] of Object.entries(m[kindKey] || {})) {
        const group = kind === 'music' ? 'music' : 'ambience';
        const file = (e.files || [])[0];
        if (!file || !copy(group, file)) continue;
        tracks[id] = { kind: e.loop === false ? 'stinger' : kind, file: group + '/' + file, volume: e.volume ?? 1, fade: 1.5, start: e.loop_start || 0, end: e.loop_end || 0, loop: e.loop !== false, dur: 0 };
        states[id] = [[id]];
      }
  }
} else warn.push('music/manifest.json missing: no music');

const out = { credits: fs.readFileSync(path.join(ROOT,'data/audio/CREDITS.md'),'utf8').trim(), generated: 'scripts/audio-manifest.mjs', events, tracks, states };
fs.mkdirSync(path.join(ROOT, 'data/audio'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'data/audio/audio.json'), JSON.stringify(out, null, 1) + '\n');
// credits: collect LICENSES.md files next to the sources for reference
for (const g of ["ui", "battle", "music", "ambience"]) if (fs.existsSync(path.join(SRC,g,"LICENSES.md"))) copy(g,"LICENSES.md");
const bytes = [...copied].reduce((s, f) => s + fs.statSync(path.join(OUT, f)).size, 0);
console.log(
  'source', SRC,
  '\nevents', Object.keys(events).length,
  'tracks', Object.keys(tracks).length,
  'states', Object.keys(states).length,
  'files', copied.size,
  (bytes / 1048576).toFixed(2) + ' MB'
);
for (const w of warn) console.warn('WARN', w);
