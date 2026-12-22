// Audio manager. One AudioContext, buses, voice limits, cooldowns, ducking, music and ambience.
// Public API (globals):
//   sfx(name, opts)        opts: { enemy, volume, rate, delay (s), pan (-1..1), force }
//   music(state)           title, map-day, map-night, castle, battle, boss, victory, victory-big,
//                          defeat, levelup, ending, ending-defeat, threat, none
//   ambience(state, opts)  map-day, map-night, castle, battle, none. opts: { river, high, weather }
//   applyAudioSettings(s)  master, music, sfx, ambient, ui (0..1 or 0..100), muted
//   AUDIO                  { sfx, music, ambience, loop, preload, stopAll, unlock, state, events, aliases }
// Sounds never use Math.random (the game's battle stream is seeded from it).
// Every failure (no WebAudio, missing file, decode error, muted) degrades to silence.
const AUDIO = (() => {
  const M = __INLINE_JSON__('data/audio/audio.json');
  const EV = M.events,
    TR = M.tracks,
    ST = M.states;
  const MAX_VOICES = 24,
    MAX_SAME = 3,
    FADE = 0.015,
    LATE = 0.12;
  // private PRNG, independent from Math.random
  let seed = (Date.now() ^ 0x5bd1e995) >>> 0;
  const rnd = () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let x = Math.imul(seed ^ (seed >>> 15), seed | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  // ---- groups: names that must not stack when another agent calls an alias of the same thing
  const GROUP = {};
  for (const n of [
    'flesh_hit',
    'armor_hit',
    'sword_clash',
    'blunt_hit',
    'arrow_impact',
    'cannonball_impact',
    'fireball_impact',
    'explosion_big',
    'lightning_strike',
    'ice_blizzard',
    'poison'
  ])
    GROUP[n] = 'impact';
  for (const n of ['death_fall', 'ghost_undead']) GROUP[n] = 'death';
  for (const n of ['turn_start', 'turn_start_enemy']) GROUP[n] = 'turn';
  for (const n of ['victory_stinger', 'defeat_stinger', 'retreat']) GROUP[n] = 'stinger';
  for (const n of ['heal', 'buff']) GROUP[n] = 'heal';
  const EXCLUSIVE = { turn: 0.25, stinger: 4, horn: 3 };
  GROUP.battle_start_horn = 'horn';
  // ---- aliases: kebab-case / snake_case variants and names invented by other agents
  const ALIAS = {
    tap: 'ui_tap',
    click: 'ui_tap',
    confirm: 'ui_confirm',
    back: 'ui_back',
    close: 'ui_panel_close',
    open: 'ui_panel_open',
    error: 'ui_error',
    deny: 'ui_error',
    invalid: 'ui_drop_invalid',
    toast: 'ui_toast',
    tab: 'ui_tab',
    tooltip: 'ui_tooltip',
    peek: 'ui_tooltip',
    slider: 'ui_slider_tick',
    'toggle-on': 'ui_toggle_on',
    'toggle-off': 'ui_toggle_off',
    'panel-open': 'ui_panel_open',
    'panel-close': 'ui_panel_close',
    'sheet-open': 'ui_panel_open',
    'sheet-close': 'ui_panel_close',
    'drag-pick': 'ui_drag_pick',
    'drop-ok': 'ui_drop_ok',
    'drop-invalid': 'ui_drop_invalid',
    coin: 'coin_single',
    coins: 'coin_single',
    gold: 'coin_single',
    'gold-gain': 'coin_single',
    'coin-end': 'coin_cascade_end',
    purchase: 'spend',
    buy: 'spend',
    'buy-big': 'purchase_big',
    hire: 'hire_recruit',
    recruit: 'hire_recruit',
    equip: 'equip_item',
    'item-equip': 'equip_item',
    'level-up': 'level_up',
    levelup: 'level_up',
    promote: 'promotion',
    chest: 'chest_open',
    'chest-open': 'chest_open',
    loot: 'loot_common',
    'loot-common': 'loot_common',
    'loot-rare': 'loot_rare',
    'loot-epic': 'loot_epic',
    'loot-legendary': 'loot_legendary',
    quest: 'quest_complete',
    'quest-complete': 'quest_complete',
    achievement: 'achievement',
    streak: 'streak',
    'new-day': 'new_day',
    dawn: 'new_day',
    night: 'night_falls',
    'night-falls': 'night_falls',
    invasion: 'invasion_horn',
    'invasion-horn': 'invasion_horn',
    raid: 'invasion_horn',
    'castle-captured': 'castle_captured',
    capture: 'castle_captured',
    'village-gate': 'village_gate',
    'site-enter': 'site_enter',
    arrive: 'site_enter',
    fog: 'fog_revealed',
    'fog-revealed': 'fog_revealed',
    step: 'footstep_road',
    footstep: 'footstep_road',
    'step-map': 'footstep_road',
    'coin-spend': 'spend',
    'day-dusk': 'night_falls',
    'day-dawn': 'new_day',
    'coin-final': 'coin_cascade_end',
    'coin-tick': 'coin_count',
    'reward-open': 'chest_open',
    'coin-final-big': 'purchase_big',
    'coin-land': 'coin_single',
    'coin-purse': 'coin_cascade_end',
    'xp-tick': 'ui_scroll_tick',
    'level-ready': 'level_up',
    'loot-riser': 'chest_open',
    'loot-reveal-common': 'loot_common',
    'loot-reveal-rare': 'loot_rare',
    'loot-reveal-epic': 'loot_epic',
    'loot-reveal-legendary': 'loot_legendary',
    // battle (juice agent names)
    hit: 'flesh_hit',
    'hit-arrow': 'arrow_impact',
    'hit-fire': 'fireball_impact',
    'hit-magic': 'lightning_strike',
    'hit-shadow': 'ghost_undead',
    'hit-holy': 'buff',
    'hit-poison': 'poison',
    'hit-cannon': 'cannonball_impact',
    'hit-crit': 'crit_hit',
    crit: 'crit_hit',
    'hit-final': 'crit_hit',
    'hit-boss': 'blunt_hit',
    kill: 'death_fall',
    death: 'death_fall',
    block: 'shield_block',
    'shield-up': 'shield_up',
    shield: 'shield_up',
    miss: 'miss_whoosh',
    swing: 'melee_swing',
    'turn-player': 'turn_start',
    'turn-enemy': 'turn_start_enemy',
    turn: 'turn_start',
    'battle-intro': 'battle_start_horn',
    'battle-intro-boss': 'battle_start_horn',
    'battle-start': 'battle_start_horn',
    horn: 'battle_start_horn',
    'units-drop': 'step_grass',
    'boss-land': 'roar_dragon',
    roar: 'roar_dragon',
    victory: 'victory_stinger',
    'victory-stinger': 'victory_stinger',
    win: 'victory_stinger',
    defeat: 'defeat_stinger',
    'defeat-stinger': 'defeat_stinger',
    lose: 'defeat_stinger',
    retreat: 'retreat'
  };
  for (const n of Object.keys(EV)) {
    ALIAS[n.replace(/_/g, '-')] ??= n;
    ALIAS[n.replace(/_/g, '')] ??= n;
  }
  const warned = new Set();
  function resolve(name) {
    if (EV[name]) return name;
    let key = String(name || '').toLowerCase();
    if (!(key in ALIAS)) key = key.replace(/_/g, '-');
    if (key in ALIAS) return ALIAS[key];
    if (!warned.has(name)) {
      warned.add(name);
      console.info('[audio] unknown sound name: ' + name);
    }
    return undefined;
  }

  // ---- context and buses
  let ctx = null,
    bus = null,
    unlocked = false,
    hidden = false;
  let settings = { master: 0.8, music: 0.6, sfx: 0.9, ambient: 0.5, ui: null, muted: false };
  const stats = { maxVoices: 0, played: 0, dropped: 0, decodeErrors: [], missing: [], unknown: warned };
  function ensure() {
    if (ctx) return ctx;
    try {
      const C = window.AudioContext || window.webkitAudioContext;
      if (!C) return null;
      ctx = new C({ latencyHint: 'interactive' });
      const g = to => {
        const n = ctx.createGain();
        n.connect(to);
        return n;
      };
      const limiter = ctx.createDynamicsCompressor();
      limiter.threshold.value = -6;
      limiter.knee.value = 4;
      limiter.ratio.value = 12;
      limiter.attack.value = 0.003;
      limiter.release.value = 0.15;
      limiter.connect(ctx.destination);
      bus = { limiter, master: g(limiter) };
      bus.musicDuck = g(bus.master);
      bus.ambDuck = g(bus.master);
      bus.music = g(bus.musicDuck);
      bus.ambient = g(bus.ambDuck);
      bus.sfx = g(bus.master);
      bus.ui = g(bus.master);
      const lp = ctx.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 6500;
      lp.Q.value = 0.5;
      lp.connect(bus.sfx);
      bus.enemy = lp;
      ctx.onstatechange = () => {
        if (ctx.state === 'interrupted' && !hidden) ctx.resume().catch(() => {});
      };
      applyAudioSettings(settings);
    } catch (e) {
      ctx = null;
    }
    return ctx;
  }

  // ---- unlock on the first gesture
  function unlock() {
    hookApp();
    if (hidden || !ensure()) return;
    try {
      if (ctx.state !== 'running') ctx.resume().catch(() => {});
      if (!unlocked) {
        const s = ctx.createBufferSource();
        s.buffer = ctx.createBuffer(1, 1, ctx.sampleRate);
        s.connect(ctx.destination);
        s.start();
        unlocked = true;
        preload('frequent');
        if (TR.levelup) load(TR.levelup.file);
        setTimeout(() => preload('battle'), 2500);
      }
      // media elements may only start inside a gesture on some WebViews
      for (const p of players)
        if (!settings.muted && p.want && p.el.paused && !p.el.ended) p.el.play().catch(() => {});
      if (pending) {
        const p = pending;
        pending = null;
        p();
      }
    } catch (e) {}
  }
  for (const t of ['pointerup', 'touchend', 'click', 'keydown'])
    document.addEventListener(t, unlock, { capture: true, passive: true });

  // ---- decoding
  const buffers = new Map(),
    loading = new Map();
  function load(url) {
    if (buffers.has(url)) return Promise.resolve(buffers.get(url));
    if (!ctx) return Promise.resolve(null);
    if (!loading.has(url))
      loading.set(
        url,
        fetch('audio/' + url)
          .then(r => {
            if (!r.ok) throw new Error('http ' + r.status);
            return r.arrayBuffer();
          })
          .then(a => new Promise((ok, no) => ctx.decodeAudioData(a, ok, no)))
          .then(b => {
            buffers.set(url, b);
            return b;
          })
          .catch(e => {
            (String(e).includes('http') ? stats.missing : stats.decodeErrors).push(
              url + ' ' + String((e && e.message) || e)
            );
            return null;
          })
          .finally(() => loading.delete(url))
      );
    return loading.get(url);
  }
  const FREQUENT =
    /^(ui_|coin_|spend|equip_item|hire_recruit|footstep_road|turn_start|melee_swing|flesh_hit|sword_clash|shield_block|bow_release|arrow_impact|death_fall)/;
  function preload(what) {
    if (!ensure()) return Promise.resolve();
    const names = Object.keys(EV).filter(n =>
      what === 'frequent'
        ? FREQUENT.test(n)
        : what === 'battle'
          ? EV[n].files.some(f => f.startsWith('battle/'))
          : what === 'all' || n === what
    );
    // Keep decoding off the critical path of taps and scene transitions.
    const files = [...new Set(names.flatMap(n => EV[n].files))];
    async function worker() {
      while (files.length) {
        await load(files.shift());
        if (files.length) await new Promise(resolve => setTimeout(resolve, 16));
      }
    }
    return Promise.all([worker(), worker()]);
  }

  // ---- voices, cooldowns, variant bags
  const voices = [],
    lastAt = new Map(),
    groupAt = new Map(),
    bags = new Map(),
    seqAt = new Map();
  function pick(name, e) {
    const n = e.files.length;
    if (n < 2) return e.files[0];
    if (e.seq) {
      // sequence playback (coin_count, streak): caller passes opts.step, else it advances
      const i = seqAt.get(name) || 0;
      seqAt.set(name, (i + 1) % n);
      return e.files[i];
    }
    let bag = bags.get(name);
    if (!bag || !bag.list.length) {
      const list = e.files.map((_, i) => i);
      for (let i = n - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        [list[i], list[j]] = [list[j], list[i]];
      }
      if (bag && list[n - 1] === bag.last) list.unshift(list.pop());
      bag = { list, last: bag ? bag.last : -1 };
      bags.set(name, bag);
    }
    bag.last = bag.list.pop();
    return e.files[bag.last];
  }
  function kill(v) {
    if (!v) return;
    const i = voices.indexOf(v);
    if (i >= 0) voices.splice(i, 1);
    try {
      const t = ctx.currentTime;
      v.gain.gain.cancelScheduledValues(t);
      v.gain.gain.setTargetAtTime(0, t, FADE / 3);
      v.src.stop(t + FADE * 2);
    } catch (e) {}
  }
  function admit(name, e) {
    const same = voices.filter(v => v.name === name);
    if (same.length >= MAX_SAME) kill(same[0]);
    if (voices.length >= MAX_VOICES) {
      if (e.priority >= 3) return false;
      const victim = voices
        .filter(v => v.priority >= e.priority)
        .sort((a, b) => b.priority - a.priority || a.t - b.t)[0];
      if (!victim) return false;
      kill(victim);
    }
    return true;
  }
  const battleFast = () => {
    try {
      return !!(typeof B !== 'undefined' && B && typeof auto !== 'undefined' && auto);
    } catch (e) {
      return false;
    }
  };
  const MUSIC_FOR = { victory_stinger: 'victory', defeat_stinger: 'defeat', level_up: 'levelup' };
  let lastBig = false; // the battle that just ended was a boss or the Baron (finish() clears B first)
  const bigWin = () => {
    try {
      if (typeof B !== 'undefined' && B) lastBig = !!(B.isLord || B.foes.some(isBoss22));
    } catch (e) {}
    return lastBig;
  };
  // returns { stop() } or null
  function play(name, opts) {
    opts = opts || {};
    const alias = !EV[name];
    const id = resolve(name);
    if (!id) return null;
    // The composed music stingers and the level-up jingle replace their SFX twins while music is
    // audible: the battle loop stops, the stinger plays, then the next state's loop fades in.
    if (MUSIC_FOR[id] && unlocked && !settings.muted && !hidden && ensure() && level('music') > 0.001) {
      const big = opts.lord || bigWin();
      return (music(MUSIC_FOR[id] === 'victory' && big ? 'victory-big' : MUSIC_FOR[id]), null);
    }
    const e = EV[id];
    if (!e || !e.files.length || settings.muted || hidden || !unlocked || !ensure()) return null;
    if (ctx.state !== 'running') return null;
    const now = ctx.currentTime;
    const at = now + Math.max(0, +opts.delay || 0);
    // cooldown on the scheduled time; opts.force (layered volley shots) skips it
    if (!opts.force) {
      const last = lastAt.get(id);
      if (last != null && Math.abs(at - last) < e.cooldown / 1000) return drop();
    }
    const grp = GROUP[id];
    if (grp && (alias || EXCLUSIVE[grp])) {
      const g = groupAt.get(grp);
      const win = Math.max(alias ? 0.2 : 0, EXCLUSIVE[grp] || 0);
      if (g != null && Math.abs(at - g) < win) return drop();
    }
    lastAt.set(id, at);
    if (grp) groupAt.set(grp, at);
    if (clickPending) clickPending.done = true;
    const url = pick(id, e);
    const buf = buffers.get(url);
    if (!buf) {
      // not decoded yet: play when ready if still roughly on time (rare one-shots), else stay silent
      const asked = now;
      load(url).then(b => {
        if (b && ctx && ctx.currentTime - asked < (e.priority === 0 ? 0.6 : LATE))
          start(id, e, b, opts, at + (ctx.currentTime - asked));
      });
      return null;
    }
    return start(id, e, buf, opts, at);
  }
  function drop() {
    stats.dropped++;
    return null;
  }
  function start(id, e, buf, opts, at) {
    try {
      if (hidden || settings.muted || !admit(id, e)) return drop();
      const [lo, hi] = e.pitch;
      let rate = (lo + rnd() * (hi - lo)) * (opts.rate || 1);
      let vol =
        e.volume *
        (opts.volume ?? 1) *
        (e.pitch[0] === e.pitch[1] ? 1 : Math.pow(10, (rnd() * 3 - 1.5) / 20));
      if (battleFast() && e.bus === 'sfx') {
        vol *= 0.8;
        rate = Math.min(rate, 1.03 * (opts.rate || 1));
      }
      const src = ctx.createBufferSource(),
        gain = ctx.createGain();
      src.buffer = buf;
      src.loop = !!e.loop || !!opts.loop;
      src.playbackRate.value = rate;
      src.connect(gain);
      let tail = gain;
      if (opts.pan && ctx.createStereoPanner) {
        const p = ctx.createStereoPanner();
        p.pan.value = Math.max(-1, Math.min(1, opts.pan));
        tail.connect(p);
        tail = p;
      }
      if ((opts.enemy || opts.foe) && e.bus === 'sfx') {
        tail.connect(bus.enemy);
        vol *= 0.84;
      } else tail.connect(bus[e.bus]);
      // hit offset: the impact inside the file lands on `at`
      let t = at - e.hit / 1000 / rate,
        offset = 0;
      const now = ctx.currentTime;
      if (t < now) {
        offset = Math.min(buf.duration - 0.01, (now - t) * rate);
        t = now;
      }
      gain.gain.setValueAtTime(0, t);
      gain.gain.linearRampToValueAtTime(vol, t + 0.003);
      if (src.loop) {
        gain.gain.setValueAtTime(0, t);
        gain.gain.linearRampToValueAtTime(vol, t + 0.15);
      }
      src.start(t, offset);
      const v = { name: id, src, gain, priority: e.priority, t, vol };
      voices.push(v);
      stats.played++;
      stats.maxVoices = Math.max(stats.maxVoices, voices.length);
      src.onended = () => {
        const i = voices.indexOf(v);
        if (i >= 0) voices.splice(i, 1);
        try {
          src.disconnect();
          gain.disconnect();
        } catch (err) {}
      };
      if (e.duck) duck(-8, t, (buf.duration - offset) / rate + 0.3);
      return {
        stop: (fade = FADE) => {
          if (fade > FADE) {
            const i = voices.indexOf(v);
            if (i >= 0) voices.splice(i, 1);
            try {
              const n = ctx.currentTime;
              gain.gain.cancelScheduledValues(n);
              gain.gain.setValueAtTime(gain.gain.value, n);
              gain.gain.linearRampToValueAtTime(0, n + fade);
              src.stop(n + fade + 0.02);
            } catch (err) {}
          } else kill(v);
        }
      };
    } catch (err) {
      return null;
    }
  }

  // ---- ducking: music and ambience under stingers and flagged events
  let duckUntil = 0;
  function duck(db, at, dur) {
    if (!bus) return;
    const k = Math.pow(10, db / 20),
      end = Math.max(duckUntil, at + dur);
    duckUntil = end;
    for (const p of [bus.musicDuck.gain, bus.ambDuck.gain]) {
      p.cancelScheduledValues(at);
      p.setTargetAtTime(k, at, 0.02);
      p.setTargetAtTime(1, end, 0.25);
    }
  }
  let ambDialog = 1;
  function ambienceDuck(on) {
    // open dialogs lower the ambience instead of cutting it
    const v = on ? 0.5 : 1;
    if (!bus || v === ambDialog) return;
    ambDialog = v;
    bus.ambient.gain.setTargetAtTime(level('ambient') * v, ctx.currentTime, on ? 0.07 : 0.15);
  }

  // ---- looping SFX (march, mill, mine): one instance per name
  const loops = new Map();
  function loop(name, on, opts) {
    const id = resolve(name);
    const cur = loops.get(id);
    if (on && !cur) {
      const h = play(id, Object.assign({ loop: true }, opts));
      if (h) loops.set(id, h);
    } else if (!on && cur) {
      loops.delete(id);
      cur.stop(0.15);
    }
  }
  function stopLoops() {
    for (const id of [...loops.keys()]) loop(id, false);
  }

  // ---- streamed loops: <audio> through MediaElementSource. Long tracks are not decoded into
  // AudioBuffers (3.6 min mono float32 = 42 MB). Each slot keeps a second element seeked to just
  // before loopStart and crossfades into it at loopEnd, so the manifest loop points are honoured.
  // The first start plays the intro (audio before loopStart) once; map, title and castle resume.
  const XF = 0.25, // seam crossfade; the music agent searched loop points with a 250 ms crossfade
    ARM = 4, // seconds before loopEnd when the next element is prepared
    RESUME = /^(map|title|castle|ending)/;
  // shell timers keep running while the game clock is paused (003-clock.js)
  const later = typeof realTimeout === 'function' ? realTimeout : setTimeout;
  const players = [],
    seams = [],
    trace = [];
  let latency = 0.02; // measured start delay of a prepared element, compensated at the next seam
  function note(kind, id) {
    trace.push({ t: ctx ? +ctx.currentTime.toFixed(2) : 0, kind, id: id || null });
    if (trace.length > 80) trace.shift();
  }
  function player() {
    let p = players.find(q => !q.busy);
    if (p) return p;
    const el = new Audio();
    el.preload = 'auto';
    el.crossOrigin = 'anonymous';
    const node = ctx.createMediaElementSource(el),
      gain = ctx.createGain();
    gain.gain.value = 0;
    node.connect(gain);
    p = { el, node, gain, busy: false, want: false, file: '' };
    el.onerror = () => p.busy && p.file && stats.missing.push(p.file);
    players.push(p);
    return p;
  }
  function prepare(p, tr, out, at) {
    p.busy = true;
    p.track = tr;
    try {
      p.gain.disconnect();
    } catch (e) {}
    p.gain.connect(out);
    p.el.loop = false;
    if (p.file !== tr.file) {
      p.file = tr.file;
      p.el.src = 'audio/' + tr.file;
    }
    try {
      p.el.currentTime = Math.max(0, at);
    } catch (e) {}
  }
  function release(p) {
    p.busy = false;
    p.want = false;
    try {
      p.el.pause();
      p.gain.disconnect();
    } catch (e) {}
  }
  // equal-power fades (manifest: "crossfade_s ... equal-power ramps")
  function fadeTo(param, to, dur) {
    const t = ctx.currentTime,
      from = param.value;
    dur = Math.max(0.03, dur);
    try {
      if (param.cancelAndHoldAtTime) param.cancelAndHoldAtTime(t);
      else param.cancelScheduledValues(t);
      param.setValueAtTime(from, t);
      const n = 24,
        c = new Float32Array(n);
      for (let i = 0; i < n; i++) {
        const x = (i / (n - 1)) * (Math.PI / 2);
        c[i] = to > from ? from + (to - from) * Math.sin(x) : to + (from - to) * Math.cos(x);
      }
      param.setValueCurveAtTime(c, t + 0.005, dur);
    } catch (e) {
      try {
        param.cancelScheduledValues(t);
        param.setValueAtTime(from, t);
        param.linearRampToValueAtTime(to, t + dur);
      } catch (err) {}
    }
  }
  function Slot(out, name) {
    this.out = out;
    this.name = name;
    this.id = null;
    this.cur = null;
    this.next = null;
    this.watch = null;
    this.vol = 1;
    this.pos = {};
  }
  Slot.prototype.disarm = function () {
    if (this.next) release(this.next);
    this.next = null;
  };
  Slot.prototype.set = function (id, fade, vol = 1, resume = false) {
    if (id === this.id && this.cur) {
      this.target(vol);
      return;
    }
    this.disarm();
    this.watch = null;
    if (this.cur) {
      const old = this.cur;
      if (this.id) this.pos[this.id] = old.el.currentTime;
      fadeTo(old.gain.gain, 0, fade);
      old.want = false;
      later(() => old.busy && old.track && !old.want && release(old), fade * 1000 + 200);
    }
    this.cur = null;
    this.id = id;
    note(this.name, id);
    const tr = id && TR[id];
    if (!tr) return;
    let from = resume ? this.pos[id] || 0 : 0;
    if (tr.loop && from >= tr.end - 0.5) from = tr.start;
    const p = player();
    prepare(p, tr, this.out, from);
    p.want = true;
    p.vol = vol;
    this.vol = vol;
    p.gain.gain.cancelScheduledValues(ctx.currentTime);
    p.gain.gain.setValueAtTime(0, ctx.currentTime);
    fadeTo(p.gain.gain, tr.volume * vol, fade);
    if (!hidden && !settings.muted) p.el.play().catch(() => {});
    this.cur = p;
  };
  Slot.prototype.target = function (vol) {
    const p = this.cur;
    this.vol = vol;
    if (!p || Math.abs(p.vol - vol) < 0.02) return;
    p.vol = vol;
    fadeTo(p.gain.gain, p.track.volume * vol, 1.2);
  };
  // called every 50 ms
  Slot.prototype.tick = function () {
    const p = this.cur;
    this.measure();
    if (!p || !p.track.loop || (p.el.paused && !p.el.ended)) return;
    const tr = p.track,
      now = p.el.ended ? tr.end : p.el.currentTime;
    if (!this.next && now >= tr.end - ARM && now < tr.end - XF) {
      // prepare the element that continues from loopStart; it waits paused and silent
      const q = player();
      prepare(q, tr, this.out, tr.start - XF - latency - 0.1);
      q.want = false;
      q.gain.gain.cancelScheduledValues(ctx.currentTime);
      q.gain.gain.setValueAtTime(0, ctx.currentTime);
      this.next = q;
    }
    if (now >= tr.end - XF - 0.06) this.swap();
  };
  Slot.prototype.swap = function () {
    const old = this.cur,
      tr = old.track;
    const rest = tr.end - (old.el.ended ? tr.end : old.el.currentTime);
    // the new element reaches loopStart exactly when the old one reaches loopEnd
    const at = Math.max(0, tr.start - rest + latency);
    let p = this.next;
    this.next = null;
    if (!p) {
      p = player();
      prepare(p, tr, this.out, at);
    } else if (Math.abs(p.el.currentTime - at) > 0.004)
      try {
        p.el.currentTime = at;
      } catch (e) {}
    p.want = true;
    p.vol = old.vol;
    if (!hidden && !settings.muted) p.el.play().catch(() => {});
    fadeTo(p.gain.gain, tr.volume * old.vol, XF);
    fadeTo(old.gain.gain, 0, XF);
    old.want = false;
    later(() => !old.want && old.busy && release(old), (XF + 0.45) * 1000);
    this.cur = p;
    this.watch = { old, p, tr, n: 0 };
    note(this.name + '-seam', this.id);
  };
  // seam alignment: position after loopStart of the new element vs after loopEnd of the old one
  Slot.prototype.measure = function () {
    const w = this.watch;
    if (!w) return;
    if (++w.n > 12 || !w.old.busy) {
      seams.push({
        slot: this.name,
        track: this.id,
        start: w.tr.start,
        end: w.tr.end,
        to: null,
        align: null
      });
      this.watch = null;
      return;
    }
    if (w.p.el.paused || w.old.el.paused || w.p.el.currentTime < w.tr.start - XF) return;
    const align = w.p.el.currentTime - w.tr.start - (w.old.el.currentTime - w.tr.end);
    // adapt the start compensation to this device (clamped)
    latency = Math.max(0, Math.min(0.12, latency - align * 0.5));
    seams.push({
      slot: this.name,
      track: this.id,
      start: w.tr.start,
      end: w.tr.end,
      to: +w.p.el.currentTime.toFixed(3),
      align: +align.toFixed(4)
    });
    if (seams.length > 40) seams.shift();
    this.watch = null;
  };

  // ---- one-shot music (victory, defeat, campaign fanfare, level-up jingle) and the threat layer:
  // short files, decoded into AudioBuffers. Loop layers use loopStart/loopEnd (sample exact).
  const OVERLAY = new Set(['levelup']);
  let musicSlot = null,
    ambSlots = [],
    pending = null,
    requested = null,
    loopTrack = null,
    stinger = null,
    overlay = null,
    lastStingerAt = -99,
    mapState = 'map-day',
    ticker = 0;
  const layers = {};
  function slots() {
    if (!musicSlot) musicSlot = new Slot(bus.music, 'music');
    if (!ticker) ticker = setInterval(tickAll, 50);
  }
  function oneShot(id, out) {
    const tr = TR[id];
    return load(tr.file).then(buf => {
      if (!buf || !ctx || hidden) return null;
      const src = ctx.createBufferSource(),
        g = ctx.createGain();
      src.buffer = buf;
      g.gain.value = tr.volume;
      src.connect(g);
      g.connect(out);
      const t = ctx.currentTime + 0.02;
      src.start(t);
      src.onended = () => {
        try {
          src.disconnect();
          g.disconnect();
        } catch (e) {}
      };
      return { src, g, t, dur: buf.duration };
    });
  }
  // ambience only: the stinger itself is on the music bus
  function duckAmbience(db, at, dur) {
    const p = bus.ambDuck.gain;
    p.cancelScheduledValues(at);
    p.setTargetAtTime(Math.pow(10, db / 20), at, 0.05);
    p.setTargetAtTime(1, at + dur, 0.6);
  }
  function playStinger(id) {
    const tok = { id, until: Infinity };
    stinger = tok;
    lastStingerAt = ctx.currentTime;
    note('stinger', id);
    if (musicSlot) musicSlot.set(null, 0.35);
    layer('threat-drums', false);
    oneShot(id, bus.music).then(h => {
      if (stinger !== tok) return h && h.src.stop();
      if (!h) {
        tok.until = 0; // missing file: hand back to the loop at once
        return;
      }
      tok.h = h;
      // the loop of the next state fades in under the last second of the stinger
      tok.until = h.t + h.dur - Math.min(1, h.dur * 0.2);
      duckAmbience(-6, h.t, h.dur);
    });
  }
  let overlayAt = -99;
  function playOverlay(id) {
    // same cooldown as the level_up SFX it replaces ('level-ready' and 'level-up' come in pairs)
    if (ctx.currentTime - overlayAt < 1) return;
    overlayAt = ctx.currentTime;
    const tok = { id, until: Infinity };
    overlay = tok;
    note('overlay', id);
    oneShot(id, bus.music).then(h => {
      if (!h) return (overlay = overlay === tok ? null : overlay);
      tok.until = h.t + h.dur;
      // duck the loop under the jingle: -10 dB, release 0.6 s (sound-design-references 2.7)
      const p = bus.musicDuck.gain;
      p.cancelScheduledValues(h.t);
      p.setTargetAtTime(Math.pow(10, -10 / 20), h.t - 0.02, 0.03);
      p.setTargetAtTime(1, h.t + h.dur, 0.6);
    });
  }
  function layer(id, on) {
    if (!ctx || !bus || !TR[id]) return;
    const L = (layers[id] ||= { on: false, src: null, gain: null });
    on = !!on && !stinger;
    if (L.on === on) return;
    L.on = on;
    note(on ? 'layer-on' : 'layer-off', id);
    const tr = TR[id];
    if (musicSlot) musicSlot.target(on ? 0.8 : 1);
    if (on) {
      load(tr.file).then(buf => {
        if (!L.on || !buf || L.src || !ctx) return;
        const src = ctx.createBufferSource(),
          g = ctx.createGain();
        src.buffer = buf;
        src.loop = true;
        src.loopStart = tr.start;
        src.loopEnd = tr.end;
        g.gain.value = 0;
        src.connect(g);
        g.connect(bus.music);
        src.start(ctx.currentTime + 0.02, 0); // the intro before loopStart plays once
        fadeTo(g.gain, tr.volume, Math.max(1, tr.fade));
        L.src = src;
        L.gain = g;
      });
    } else if (L.src) {
      const { src, gain } = L;
      L.src = L.gain = null;
      fadeTo(gain.gain, 0, 2);
      try {
        src.stop(ctx.currentTime + 2.2);
      } catch (e) {}
    }
  }
  function tickAll() {
    if (!ctx || hidden) return;
    const t = ctx.currentTime;
    if (stinger && t >= stinger.until) {
      stinger = null;
      lastStingerAt = t;
      note('stinger-end', loopTrack);
      if (loopTrack) musicSlot.set(loopTrack, TR[loopTrack].fade || 1.5, 1, RESUME.test(loopTrack));
    }
    if (overlay && t >= overlay.until) overlay = null;
    if (musicSlot) musicSlot.tick();
    for (const s of ambSlots) s.tick();
  }
  const STATE = {
    victory: 'battle-victory',
    'victory-big': 'lord-or-boss-victory',
    defeat: 'battle-defeat',
    levelup: 'level-up',
    ending: 'campaign-won',
    'ending-victory': 'campaign-won',
    'ending-defeat': 'campaign-lost',
    threat: 'map-threat'
  };
  // music ids for a state: a track id of kind music/stinger, or the manifest state list
  function musicTrack(key) {
    if (TR[key] && TR[key].kind !== 'ambience') return [key];
    return (ST[key] || [])
      .filter(alts => TR[alts[0]] && TR[alts[0]].kind !== 'ambience')
      .map(alts => alts[0]);
  }
  function setLoop(id, fade) {
    loopTrack = id;
    if (stinger) return; // the stinger hands over to loopTrack when it ends
    musicSlot.set(id, fade || 1.5, layers['threat-drums']?.on ? 0.8 : 1, !!id && RESUME.test(id));
  }
  function music(state) {
    if (!state) return;
    if (state === 'map') state = mapState;
    const key = STATE[state] || state;
    if (key === 'map-threat') return layer('threat-drums', true);
    if (/^(battle|boss)/.test(key) && TR[key]) lastBig = key === 'boss';
    if (key === requested && !OVERLAY.has(musicTrack(key)[0])) return;
    if (!unlocked || !ensure()) {
      pending = () => music(state);
      requested = null;
      return;
    }
    try {
      slots();
      if (key === 'none') {
        requested = key;
        return setLoop(null, 1);
      }
      const ids = musicTrack(key);
      if (!ids.length) return;
      if (TR[ids[0]].kind === 'stinger') {
        if (OVERLAY.has(ids[0])) return playOverlay(ids[0]);
        requested = key;
        // one stinger per moment: the juice outro and finish() both announce the same victory
        if (!stinger && ctx.currentTime - lastStingerAt > 4) playStinger(ids[0]);
        if (ids[1]) setLoop(ids[1], TR[ids[1]].fade);
        return;
      }
      requested = key;
      setLoop(ids[0], TR[ids[0]].fade);
    } catch (e) {}
  }
  // ambience: state picks the beds of the manifest state; opts: river 0..1, high 0..1, weather
  let ambState = null,
    ambKey = '';
  function ambience(state, opts) {
    opts = opts || {};
    if (!unlocked || !ensure()) return;
    try {
      slots();
      const list = (ST[state] || []).filter(alts => TR[alts[0]] && TR[alts[0]].kind === 'ambience');
      const want = list
        .map(alts => {
          if (alts.length === 1) return alts[0];
          const w = opts.weather;
          return alts.find(a => w && a.includes(w)) || alts[0];
        })
        .filter(id => id !== 'amb-river');
      // the river bed only near water (its level follows the distance to the crossing)
      if (opts.river > 0.05 && TR['amb-river'] && /^map/.test(state)) want.push('amb-river');
      while (ambSlots.length < want.length) ambSlots.push(new Slot(bus.ambient, 'bed' + ambSlots.length));
      const key = want.join(',');
      const high = opts.high || 0;
      const vols = want.map(id =>
        id === 'amb-river'
          ? opts.river
          : /wind/.test(id)
            ? 0.7 + 0.3 * high
            : /birds/.test(id)
              ? 0.8 - 0.5 * high
              : 1
      );
      if (key !== ambKey || state !== ambState) {
        ambKey = key;
        ambState = state;
        ambSlots.forEach((s, i) =>
          s.set(want[i] || null, (want[i] && TR[want[i]].fade) || 2, vols[i] ?? 1, true)
        );
      } else ambSlots.forEach((s, i) => want[i] && s.target(vols[i]));
    } catch (e) {}
  }

  // ---- settings
  function level(k) {
    let v = settings[k];
    if (v == null && k === 'ui') v = settings.sfx;
    v = Number(v);
    if (!isFinite(v)) v = 0.8;
    if (v > 1 || (v === 1 && typeof SETTINGS !== 'undefined')) v /= 100;
    v = Math.max(0, Math.min(1, v));
    return v * v;
  }
  function applyAudioSettings(s) {
    if (s && typeof s === 'object')
      for (const k of ['master', 'music', 'sfx', 'ambient', 'ui', 'muted'])
        if (s[k] !== undefined) settings[k] = s[k];
    // The settings slider can unmute after the title screen's mute toggle.
    if (s?.master !== undefined && s.muted === undefined) settings.muted = s.master === 0;
    settings.muted = !!settings.muted;
    if (!ctx || !bus) return;
    try {
      const t = ctx.currentTime;
      bus.master.gain.setTargetAtTime(settings.muted ? 0 : level('master'), t, 0.03);
      bus.music.gain.setTargetAtTime(level('music'), t, 0.03);
      bus.ambient.gain.setTargetAtTime(level('ambient') * ambDialog, t, 0.03);
      bus.sfx.gain.setTargetAtTime(level('sfx'), t, 0.03);
      bus.ui.gain.setTargetAtTime(level('ui'), t, 0.03);
      if (settings.muted) {
        stopAll();
        for (const p of players) if (!p.el.paused) p.el.pause();
      } else if (!hidden)
        for (const p of players)
          if (!settings.muted && p.want && p.el.paused && !p.el.ended) p.el.play().catch(() => {});
    } catch (e) {}
  }

  // ---- lifecycle: suspend in background (visibility and Capacitor App pause/resume)
  function setHidden(h) {
    hidden = h;
    if (!ctx) return;
    try {
      if (h) {
        stopAll();
        for (const p of players) p.el.pause();
        ctx.suspend().catch(() => {});
      } else {
        ctx.resume().catch(() => {});
        if (!settings.muted) for (const p of players) if (p.want && !p.el.ended) p.el.play().catch(() => {});
      }
    } catch (e) {}
  }
  document.addEventListener('visibilitychange', () => setHidden(document.hidden));
  // Capacitor App pause/resume; retried on the first tap in case the bridge registers late
  let appHooked = false;
  function hookApp() {
    if (appHooked) return;
    try {
      const App = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.App;
      if (App && App.addListener) {
        appHooked = true;
        App.addListener('pause', () => setHidden(true));
        App.addListener('resume', () => setHidden(false));
      }
    } catch (e) {}
  }
  hookApp();
  function stopAll() {
    if (!ctx) return;
    for (const v of voices.slice()) kill(v);
    loops.clear();
  }

  // ---- one UI response per click: generic taps yield to any specific sound the handler plays
  let clickPending = null;
  function click(name) {
    const p = { done: false };
    clickPending = p;
    setTimeout(() => {
      if (clickPending === p) clickPending = null;
      if (!p.done) play(name);
    }, 0);
  }

  // what is audible right now, for scripts/audio-check.mjs and remote debugging on a phone
  function debug() {
    const g = n => (bus ? +bus[n].gain.value.toFixed(4) : null);
    const el = p =>
      p ? { t: +p.el.currentTime.toFixed(2), paused: p.el.paused, gain: +p.gain.gain.value.toFixed(3) } : {};
    const m = musicSlot && musicSlot.cur;
    return {
      ctx: ctx ? ctx.state : 'none',
      unlocked,
      hidden,
      muted: settings.muted,
      music: Object.assign(
        { state: requested, loop: loopTrack, track: musicSlot ? musicSlot.id : null },
        el(m)
      ),
      overlay: stinger ? stinger.id : overlay ? overlay.id : null,
      layers: Object.fromEntries(
        Object.entries(layers).map(([k, L]) => [
          k,
          {
            on: L.on,
            gain: L.gain ? +L.gain.gain.value.toFixed(3) : 0,
            loop: L.src ? [L.src.loop, +L.src.loopStart.toFixed(3), +L.src.loopEnd.toFixed(3)] : null
          }
        ])
      ),
      ambience: ambState,
      beds: ambSlots.filter(s => s.id).map(s => Object.assign({ track: s.id, vol: s.vol }, el(s.cur))),
      buses: bus
        ? { master: g('master'), music: g('music'), ambient: g('ambient'), sfx: g('sfx'), ui: g('ui') }
        : {},
      elements: players.filter(p => p.want).map(p => ({ file: p.file, paused: p.el.paused })),
      pool: players.length,
      latency: +latency.toFixed(3),
      seams: seams.slice(),
      trace: trace.slice(),
      stats: {
        decodeErrors: stats.decodeErrors.slice(),
        missing: stats.missing.slice(),
        played: stats.played
      }
    };
  }
  const test = {
    // jump a playing loop to just before loopEnd to observe the seam without waiting minutes
    seekBeforeLoopEnd(which, sec = 1.5) {
      const s = which === 'music' ? musicSlot : ambSlots.find(x => x.cur);
      if (!s || !s.cur) return null;
      s.disarm();
      s.cur.el.currentTime = s.cur.track.end - sec;
      return { track: s.id, to: s.cur.track.end - sec };
    }
  };

  return {
    sfx: play,
    music,
    ambience,
    layer,
    applyAudioSettings,
    loop,
    stopLoops,
    preload,
    preloadTracks: ids => ensure() && ids.forEach(id => TR[id] && load(TR[id].file)),
    setMap: s => (mapState = s),
    stopAll,
    unlock,
    click,
    ambienceDuck,
    duck,
    credits: M.credits || '',
    events: EV,
    tracks: TR,
    states: ST,
    aliases: ALIAS,
    stats,
    debug,
    test,
    state: () => ({
      ctx: ctx ? ctx.state : 'none',
      unlocked,
      hidden,
      voices: voices.length,
      music: requested,
      loop: loopTrack,
      ambience: ambState,
      beds: ambKey,
      settings: Object.assign({}, settings),
      decoded: buffers.size,
      players: players.filter(p => p.busy).map(p => p.track && p.track.file)
    })
  };
})();
function sfx(name, opts) {
  try {
    return AUDIO.sfx(name, opts);
  } catch (e) {
    return null;
  }
}
function music(state) {
  try {
    // generic requests from the shell resolve to the current map or battle track
    if ((state === 'map' || state === 'battle') && typeof S !== 'undefined' && S && AUDIO.state().unlocked)
      return syncSoundscape();
    AUDIO.music(state);
  } catch (e) {}
}
function ambience(state, opts) {
  try {
    AUDIO.ambience(state, opts);
  } catch (e) {}
}
function applyAudioSettings(s) {
  try {
    AUDIO.applyAudioSettings(s);
  } catch (e) {}
}
const AUDIO_CREDITS = AUDIO.credits;
function audioLicenses() {
  return AUDIO_CREDITS.split('\n\n')
    .slice(1)
    .map(p => '<p><small>' + p.replace(/\n/g, '<br>') + '</small></p>')
    .join('');
}
// Battle music: boss theme for lair beasts and the Baron, the hard theme for rival lords,
// invasions and the Northern trail, otherwise the main battle theme (every third one the alternate).
const battleMusic = new WeakMap();
let battleCount = 0;
function battleTrack(b) {
  if (!battleMusic.has(b))
    battleMusic.set(
      b,
      b.isLord || b.foes.some(isBoss22)
        ? 'boss'
        : b.j >= 0 || b.mode === 'defend' || b.mode === 'north'
          ? 'battle-hard'
          : battleCount++ % 3 === 2
            ? 'battle-alt'
            : 'battle'
    );
  return battleMusic.get(b);
}
// an announced attack, or an enemy lord marching on a visible site (the Baron, or a rival away
// from his own castle: a start next to a rival's home must not drum for the whole campaign)
function threatNear() {
  if (S.attack !== -1) return true;
  if (S.bots?.some((b, j) => !b.out && b.pos >= 0 && b.pos !== bases[j] && visible(b.pos))) return true;
  return !!(S.baron && !S.baron.defeated && S.baron.pos >= 0 && visible(S.baron.pos));
}
function syncSoundscape() {
  if (!S || document.hidden || !AUDIO.state().unlocked) return;
  const title = (typeof shell !== 'undefined' && shell.title) || S.intro;
  const held = S.held?.[S.pos] && (strongholds.includes(S.pos) || kind(S.pos) === 'town');
  const castle = !travel && !overlay.hidden && held;
  // night as the in-game clock shows it: the moon icon from 1 - steps / ticks() > 0.81 (sunAt)
  const night = S.steps < ticks() * 0.19;
  const map = night ? 'map-night' : 'map-day';
  AUDIO.setMap(map);
  const state = title
    ? 'title'
    : B
      ? battleTrack(B)
      : S.end
        ? S.end === 1
          ? 'ending'
          : 'ending-defeat'
        : castle
          ? 'castle'
          : map;
  if (B) AUDIO.preloadTracks(['victory', 'victory-big', 'defeat']);
  AUDIO.music(state);
  AUDIO.layer('threat-drums', !title && !B && !S.end && threatNear());
  const [x, y] = pts[B ? B.i : S.pos] || [0, 0];
  const dist = Math.min(...crossings.map(i => Math.hypot(pts[i][0] - x, pts[i][1] - y)));
  const amb = title || S.end ? 'none' : B ? (state === 'boss' ? 'boss' : 'battle') : castle ? 'castle' : map;
  ambience(amb, {
    river: dist < 125 ? 0.8 : dist < 250 ? (0.8 * (250 - dist)) / 125 : 0,
    high: y < 620 ? 1 : 0,
    weather: B && (B.mode === 'north' || y < 400) ? 'snow' : B && night ? 'rain' : ''
  });
}
setInterval(syncSoundscape, 400);
