// Ability effects and status marks (6.2.0). Pixel icons, no shadowBlur, no screen shake or hit pause.
//
// PUBLIC API. Every function is defensive: unknown input does nothing and nothing throws.
//
//   abilityFx(kind, target, opts) -> boolean
//     One-shot cast or impact effect, drawn on its own overlay canvas above #app.
//     kind    invuln, cleanse, absorb, block, guard-team, curse, disarm, mark, brace,
//             buff-dmg, buff-move, buff-range, give-turn, rage, lifesteal, poison, burn,
//             stun, frost, heal, heal-strong, trade-coin. Anything else plays a generic sparkle.
//             Aliases: skill ids (aegis, sanctuary, bulwark, cover, empower, haste, swift,
//             farsight, bloodrage, rampage, frenzy, berserk, mend, purge, venom, plague,
//             firebomb, daze, ...) and a few synonyms (shield, barrier, weaken, gold, income).
//     target  a fighter of the battle on screen (uses u.pos; fighters of simulated or hidden
//             battles are ignored, so it is safe to call from rules code), a hex index, an element
//             (merchant card, gold counter) or a point {x, y} in #app pixels.
//             An array plays the effect on every entry with a small stagger.
//     opts    all optional; a status object can be passed as is:
//             charges  shown on the shield badge (block, absorb)
//             mul      mark multiplier, shown as ×2 / ×3 (default 2)
//             value    number for the floating text (heal +N, coin +N, buff +N)
//             text     custom floating text (short, already localized)
//             from     caster (fighter, hex, element or point): a short trail flies to the target first
//             delay    ms before the effect starts
//             sfx      true for the default sound of the kind, or a sound name. Off by default,
//                      because the battle impact already plays its own sound.
//             small    smaller variant (side targets of an area spell)
//
//   statusMarks(ctx, u, geo) -> boolean
//     Called by paintBattle for every fighter on the field, every frame. Draws the status
//     icons and auras of u. geo = { x, y, w, h, size, sy, py, R, clock, b }: hex centre and size,
//     sprite size and top, HP badge top, canvas ratio, field clock in seconds, battle.
//     Returns true when it drew the marks itself (the old marks loop is skipped).
//
//   unitStatuses(u, b) -> [{ kind, turns, charges, mul, team }]
//     Normalized statuses of a fighter, highest priority first. Sources:
//       u.statuses = [{ kind, turns, charges, mul, src, own }]   (generic list, preferred)
//       u.statuses = { kind: turns | {turns, charges} }           (object form)
//       legacy fields: poison, curse, burning, stunned, frost22, bonusPower
//       team auras from b: an ally with guard -> guard-team, an ally with empowered -> buff-dmg
//
//   AbilityFx.register(kind, def)   add or override an effect kind (see AFX_KINDS for fields)
//   AbilityFx.alias(name, kind)     map a skill id or status name to a kind
//   AbilityFx.field(name, kind)     map a fighter field (number = turns, object = status) to a kind
//   AbilityFx.icon(kind)            the cached icon canvas (1 canvas pixel = 1 art pixel)
//   AbilityFx.kinds()               list of known kinds
//   AbilityFx.showTeam = true       also show team auras (guard, empower) as faded badges on allies
//   AbilityFx.badge(kind)           the 15x15 status badge canvas (plate + icon)
//
// Debug gallery: npm run build && node scripts/fx-gallery/gallery.mjs (screenshots in work/fx-gallery).
//
// Settings: SETTINGS.reducedMotion (through Juice.reduced) removes bobbing, pulsing and halves
// particles. SETTINGS.flashes is respected: these effects never flash the screen.

const AFX_INK = '#14182b';
// ---- pixel icons: rows of palette letters, an ink outline is added around every icon.
const AFX_ICONS = {
  block: [
    [
      'aaaaaaaaa',
      'awwbbbbba',
      'awbbcbbba',
      'abbcccbba',
      'abbbcbbba',
      '.abbcbba.',
      '.abbbbba.',
      '..abbba..',
      '...aaa...'
    ],
    { a: '#d8e6f2', b: '#2f6fc4', w: '#79b0f2', c: '#ffd463' }
  ],
  absorb: [
    [
      '..aaaaa..',
      '.abbbbba.',
      'abwwbbbba',
      'abwbbbbba',
      'abbbbbbba',
      'abbbbbbca',
      'abbbbbcca',
      '.abbccca.',
      '..aaaaa..'
    ],
    { a: '#c9f6ff', b: '#45b8e8', c: '#2a7fb8', w: '#ffffff' }
  ],
  invuln: [
    [
      'aaaaaaaaa',
      'abbbwbbba',
      'abbwwwbba',
      'abwwwwwba',
      'abbwwwbba',
      '.abbwbba.',
      '.abbbbba.',
      '..abbba..',
      '...aaa...'
    ],
    { a: '#fff1b0', b: '#e09a18', w: '#ffffff' }
  ],
  'guard-team': [
    ['a.a.a.a.a', 'aaaaaaaaa', 'abbbbbbba', 'abbbbbbba', 'abbbkbbba', 'abbkkkbba', 'abbkkkbba'],
    { a: '#c8f2ea', b: '#2a9286', k: '#0d3b37' }
  ],
  curse: [
    [
      '....a....',
      '...aba...',
      '..abbba..',
      '.abwwwba.',
      'abwwkwwba',
      '.abwwwba.',
      '..abbba..',
      '...aba...',
      '....a....'
    ],
    { a: '#e6b3ff', b: '#5d2290', w: '#ffd6f5', k: '#d6168f' }
  ],
  disarm: [
    [
      '.......wa',
      '......wa.',
      '.....wa..',
      '.........',
      '...wa....',
      '..wa.....',
      'bbbc.....',
      '.cb......',
      'c.b......'
    ],
    { a: '#b9c2d6', w: '#ffffff', b: '#8f5fe0', c: '#ffd463' }
  ],
  mark: [
    [
      'aaa...aaa',
      'a.......a',
      'a.......a',
      '....w....',
      '...www...',
      '....w....',
      'a.......a',
      'a.......a',
      'aaa...aaa'
    ],
    { a: '#ff5a46', w: '#ffffff' }
  ],
  brace: [
    ['a...a...a', 'b..aba..b', 'b...b...b', 'c...c...c', 'c...c...c', 'ccccccccc', '.d.....d.'],
    { a: '#ffffff', b: '#c9d4de', c: '#b07a3e', d: '#6e4a26' }
  ],
  'buff-dmg': [
    [
      '....w....',
      '...waw...',
      '...waw...',
      '...waw...',
      '...waw...',
      '.bbbbbbb.',
      '....c....',
      '....c....',
      '...ccc...'
    ],
    { w: '#ffffff', a: '#ff9a3c', b: '#ffd463', c: '#b0683a' }
  ],
  'buff-move': [
    ['..aaa....', '..aba....', '..aba....', '..abaa...', '..abbbaa.', '.abbbbbba', '.aaaaaaaa'],
    { a: '#f0b676', b: '#94532e' }
  ],
  'buff-range': [
    [
      '.....aaaa',
      '.......aa',
      '......w.a',
      '.....w..a',
      '....w....',
      '...w.....',
      'ccw......',
      '.c.......',
      'c.c......'
    ],
    { a: '#ffffff', w: '#e0b47a', c: '#ff6a6a' }
  ],
  'give-turn': [
    ['aaaaaaa', '.bwwwb.', '..bwb..', '...b...', '..bcb..', '.bcccb.', 'aaaaaaa'],
    { a: '#e0b47a', b: '#bfe9ff', w: '#ffe08a', c: '#ffc23a' }
  ],
  rage: [
    ['..a..a..a', '.ab.ab.ab', '.ab.ab.ab', 'ab.ab.ab.', 'ab.ab.ab.', 'b..b..b..'],
    { a: '#ffd0c0', b: '#e8283a' }
  ],
  lifesteal: [
    [
      '....a....',
      '...aba...',
      '..abbba..',
      '.abwbbba.',
      'abwbbbbba',
      'abbbbbbba',
      'abbbbbcba',
      '.abbbcba.',
      '..aaaaa..'
    ],
    { a: '#ff9a9a', b: '#c4102c', w: '#ffd6d6', c: '#80081c' }
  ],
  poison: [
    [
      '....a....',
      '...aba...',
      '..abbba..',
      '.abwbbba.',
      'abwbbcbba',
      'abbbbbbba',
      'abbcbbbba',
      '.abbbbba.',
      '..aaaaa..'
    ],
    { a: '#e2ff9a', b: '#4fae2e', w: '#ffffff', c: '#a6e85a' }
  ],
  burn: [
    [
      '....a....',
      '...ab.a..',
      '..abba.a.',
      '..abbbaa.',
      '.abbcbba.',
      '.abccbba.',
      'abccwcbba',
      'abcwwwcba',
      '.abbbbba.'
    ],
    { a: '#ff3d2b', b: '#ff8a2b', c: '#ffd463', w: '#fff7d6' }
  ],
  stun: [
    [
      '....a....',
      '....a....',
      '...aba...',
      'aaabwbaaa',
      '.abbwbba.',
      '..abbba..',
      '..ab.ba..',
      '.ab...ba.',
      '.a.....a.'
    ],
    { a: '#fff1b0', b: '#ffcc33', w: '#ffffff' }
  ],
  frost: [
    [
      '....a....',
      '..a.a.a..',
      '...aaa...',
      '.a..a..a.',
      'aaaawaaaa',
      '.a..a..a.',
      '...aaa...',
      '..a.a.a..',
      '....a....'
    ],
    { a: '#bfefff', w: '#ffffff' }
  ],
  heal: [
    [
      '...aaa...',
      '...aba...',
      '...aba...',
      'aaaabaaaa',
      'abbbbbbba',
      'aaaabaaaa',
      '...aba...',
      '...aba...',
      '...aaa...'
    ],
    { a: '#d2ffd8', b: '#33b852' }
  ],
  'heal-strong': [
    [
      '...aaa...',
      '...aba...',
      '...aba...',
      'aaaabaaaa',
      'abbbbbbba',
      'aaaabaaaa',
      '...aba...',
      '...aba...',
      '...aaa...'
    ],
    { a: '#fff1b0', b: '#33b852' }
  ],
  cleanse: [
    ['....a....', '....a....', '...aba...', 'aaabwbaaa', '...aba...', '....a....', '....a....'],
    { a: '#bfe9ff', b: '#ffffff', w: '#ffffff' }
  ],
  'trade-coin': [
    ['..aaaaa..', '.abbbbba.', 'abbwbbbca', 'abwbbbbca', 'abbbbbbca', 'abbbbbcca', '.abbbcca.', '..aaaaa..'],
    { a: '#fff0b0', b: '#ffcf4a', c: '#c4861a', w: '#ffffff' }
  ],
  generic: [
    ['....a....', '...aba...', '..abbba..', '.abbbbba.', '..abbba..', '...aba...', '....a....'],
    { a: '#ffffff', b: '#a6e2d4' }
  ]
};
const AFX_DIGITS = {
  0: ['aaa', 'a.a', 'a.a', 'a.a', 'aaa'],
  1: ['.a.', 'aa.', '.a.', '.a.', 'aaa'],
  2: ['aaa', '..a', 'aaa', 'a..', 'aaa'],
  3: ['aaa', '..a', '.aa', '..a', 'aaa'],
  4: ['a.a', 'a.a', 'aaa', '..a', '..a'],
  5: ['aaa', 'a..', 'aaa', '..a', 'aaa'],
  6: ['aaa', 'a..', 'aaa', 'a.a', 'aaa'],
  7: ['aaa', '..a', '.a.', '.a.', '.a.'],
  8: ['aaa', 'a.a', 'aaa', 'a.a', 'aaa'],
  9: ['aaa', 'a.a', 'aaa', '..a', 'aaa'],
  x: ['...', 'a.a', '.a.', 'a.a', '...'],
  '+': ['...', '.a.', 'aaa', '.a.', '...']
};
// ---- effect kinds. Fields: icon, pal (Juice palette name or colors), color (main), shape
//   (bubble | reticle | sigil | chevrons | crosses | slash | drip | flame | sparkle | coins | ring),
//   sfx (default sound name), text (default floating text), aura (status drawing on the field),
//   prio (status order, lower first), num ('charges' | 'mul' | '').
const AFX_KINDS = {
  invuln: {
    icon: 'invuln',
    color: '#ffd463',
    pal: 'holy',
    shape: 'bubble',
    sfx: 'shield-up',
    aura: 'bubble',
    prio: 0
  },
  block: {
    icon: 'block',
    color: '#79b0f2',
    pal: 'block',
    shape: 'ring',
    sfx: 'shield-up',
    prio: 1,
    num: 'charges'
  },
  absorb: {
    icon: 'absorb',
    color: '#7fe3ff',
    pal: 'frost',
    shape: 'bubble',
    sfx: 'shield-up',
    aura: 'barrier',
    prio: 2,
    num: 'charges'
  },
  mark: {
    icon: 'mark',
    color: '#ff4b3a',
    pal: 'blood',
    shape: 'reticle',
    sfx: 'hit-magic',
    aura: 'reticle',
    prio: 3,
    num: 'mul'
  },
  curse: {
    corner: 'down',
    icon: 'curse',
    color: '#b45cff',
    pal: 'shadow',
    shape: 'sigil',
    sfx: 'hit-shadow',
    aura: 'motes',
    prio: 4
  },
  disarm: {
    corner: 'down',
    icon: 'disarm',
    color: '#b45cff',
    pal: 'shadow',
    shape: 'sigil',
    sfx: 'hit-shadow',
    prio: 5
  },
  stun: {
    icon: 'stun',
    color: '#ffcc33',
    pal: 'holy',
    shape: 'sparkle',
    sfx: 'hit-magic',
    aura: 'stars',
    prio: 6
  },
  'guard-team': {
    icon: 'guard-team',
    color: '#8fe6da',
    pal: 'frost',
    shape: 'ring',
    sfx: 'shield-up',
    prio: 7
  },
  brace: { icon: 'brace', color: '#e0b47a', pal: 'wood', shape: 'ring', sfx: 'shield-up', prio: 8 },
  rage: {
    icon: 'rage',
    color: '#ff3d2b',
    pal: 'fire',
    shape: 'slash',
    sfx: 'hit-crit',
    aura: 'rage',
    prio: 9
  },
  lifesteal: { icon: 'lifesteal', color: '#e8283a', pal: 'blood', shape: 'drain', sfx: 'heal', prio: 10 },
  'buff-dmg': {
    corner: 'up',
    icon: 'buff-dmg',
    color: '#ff9a3c',
    pal: 'fire',
    shape: 'chevrons',
    sfx: 'level-ready',
    prio: 11
  },
  'buff-move': {
    corner: 'up',
    icon: 'buff-move',
    color: '#8effa0',
    pal: 'heal',
    shape: 'chevrons',
    sfx: 'level-ready',
    prio: 12
  },
  'buff-range': {
    corner: 'up',
    icon: 'buff-range',
    color: '#ffe08a',
    pal: 'holy',
    shape: 'chevrons',
    sfx: 'level-ready',
    prio: 13
  },
  'give-turn': {
    icon: 'give-turn',
    color: '#bfe9ff',
    pal: 'arcane',
    shape: 'chevrons',
    sfx: 'turn-player',
    prio: 14
  },
  poison: {
    icon: 'poison',
    color: '#8fe03a',
    pal: 'poison',
    shape: 'drip',
    sfx: 'hit-poison',
    aura: 'drip',
    prio: 15
  },
  burn: {
    icon: 'burn',
    color: '#ff8a2b',
    pal: 'fire',
    shape: 'flame',
    sfx: 'hit-fire',
    aura: 'embers',
    prio: 16
  },
  frost: { icon: 'frost', color: '#bfefff', pal: 'frost', shape: 'sparkle', sfx: 'hit-magic', prio: 17 },
  heal: { icon: 'heal', color: '#8ed996', pal: 'heal', shape: 'crosses', sfx: 'heal', prio: 30 },
  'heal-strong': {
    icon: 'heal-strong',
    color: '#8ed996',
    pal: 'heal',
    shape: 'crosses',
    sfx: 'heal',
    strong: true,
    prio: 31
  },
  cleanse: { icon: 'cleanse', color: '#d6f4ff', pal: 'soul', shape: 'cleanse', sfx: 'hit-holy', prio: 32 },
  'trade-coin': {
    icon: 'trade-coin',
    color: '#ffd463',
    pal: 'holy',
    shape: 'coins',
    sfx: 'coin-tick',
    prio: 40
  },
  generic: { icon: 'generic', color: '#a6e2d4', pal: 'mint', shape: 'sparkle', sfx: '', prio: 50 }
};
const AFX_ALIAS = {
  shield: 'block',
  aegis: 'block',
  charges: 'block',
  barrier: 'absorb',
  ward: 'absorb',
  bulwark: 'absorb',
  sanctuary: 'invuln',
  invulnerable: 'invuln',
  immune: 'invuln',
  cover: 'guard-team',
  guard: 'guard-team',
  'team-guard': 'guard-team',
  weaken: 'curse',
  hex: 'curse',
  marked: 'mark',
  empower: 'buff-dmg',
  empowered: 'buff-dmg',
  'buff-damage': 'buff-dmg',
  'buff-atk': 'buff-dmg',
  swift: 'buff-move',
  farsight: 'buff-range',
  haste: 'give-turn',
  'extra-turn': 'give-turn',
  bonusPower: 'give-turn',
  berserk: 'rage',
  rampage: 'rage',
  frenzy: 'rage',
  bloodrage: 'lifesteal',
  drain: 'lifesteal',
  siphon: 'lifesteal',
  venom: 'poison',
  plague: 'poison',
  cripple: 'poison',
  fire: 'burn',
  burning: 'burn',
  firebomb: 'burn',
  daze: 'stun',
  stunned: 'stun',
  pin: 'stun',
  frost22: 'frost',
  mend: 'heal-strong',
  rebirth: 'heal-strong',
  purge: 'cleanse',
  gold: 'trade-coin',
  income: 'trade-coin',
  coin: 'trade-coin',
  trade: 'trade-coin',
  merchant: 'trade-coin'
};
// Fighter fields read as statuses (legacy 6.1 combat). A number means remaining turns.
const AFX_FIELDS = [
  ['poison', 'poison'],
  ['curse', 'curse'],
  ['burning', 'burn'],
  ['stunned', 'stun'],
  ['frost22', 'frost'],
  ['bonusPower', 'give-turn']
];

const AbilityFx = (() => {
  const A = {
    anims: [],
    canvas: null,
    ctx: null,
    dpr: 1,
    cw: 0,
    ch: 0,
    running: false,
    cache: new Map(),
    // Team auras (an ally's guard or empower) as faded badges on every ally. Off: only the caster shows it.
    showTeam: false
  };
  const reduced = () => {
    try {
      return Juice.reduced();
    } catch (e) {
      return false;
    }
  };
  A.reduced = reduced;
  // ---- sprites
  function sprite(rows, pal, outline = AFX_INK) {
    const h = rows.length,
      w = Math.max(...rows.map(r => r.length)),
      c = document.createElement('canvas');
    c.width = w + 2;
    c.height = h + 2;
    const g = c.getContext('2d'),
      at = (i, j) => (j >= 0 && j < h && i >= 0 && i < rows[j].length ? pal[rows[j][i]] : null);
    g.fillStyle = outline;
    for (let j = -1; j <= h; j++)
      for (let i = -1; i <= w; i++) {
        if (at(i, j)) continue;
        let near = false;
        for (let dj = -1; dj <= 1 && !near; dj++)
          for (let di = -1; di <= 1; di++)
            if ((di || dj) && at(i + di, j + dj)) {
              near = true;
              break;
            }
        if (near) g.fillRect(i + 1, j + 1, 1, 1);
      }
    for (let j = 0; j < h; j++)
      for (let i = 0; i < w; i++) {
        const col = at(i, j);
        if (col) {
          g.fillStyle = col;
          g.fillRect(i + 1, j + 1, 1, 1);
        }
      }
    return c;
  }
  A.icon = kind => {
    const k = AFX_ICONS[kind] ? kind : AFX_KINDS[kindOf(kind)]?.icon || 'generic',
      key = 'i:' + k;
    let c = A.cache.get(key);
    if (!c) {
      const [rows, pal] = AFX_ICONS[k] || AFX_ICONS.generic;
      c = sprite(rows, pal);
      A.cache.set(key, c);
    }
    return c;
  };
  // Status badge: octagonal dark plate with a frame in the kind colour and the icon on top.
  // Buffs get a green up arrow in the corner, weakening statuses a red down arrow.
  A.badge = kind => {
    const k = kindOf(kind),
      key = 'B:' + k;
    let c = A.cache.get(key);
    if (c) return c;
    const def = AFX_KINDS[k] || AFX_KINDS.generic,
      ic = A.icon(k),
      N = 15;
    c = document.createElement('canvas');
    c.width = c.height = N;
    const g = c.getContext('2d');
    for (let j = 0; j < N; j++)
      for (let i = 0; i < N; i++) {
        const e = Math.min(i, N - 1 - i) + Math.min(j, N - 1 - j);
        if (e < 3) continue;
        const edge = Math.min(i, N - 1 - i, j, N - 1 - j);
        g.fillStyle =
          e === 3 || edge === 0 ? AFX_INK : e === 4 || edge === 1 ? def.frame || def.color : '#1d2436';
        g.fillRect(i, j, 1, 1);
      }
    g.drawImage(ic, (N - ic.width) >> 1, (N - ic.height) >> 1);
    const corner = def.corner;
    if (corner) {
      const up = corner === 'up';
      g.fillStyle = AFX_INK;
      g.fillRect(N - 6, 0, 6, 4);
      g.fillStyle = up ? '#8effa0' : '#ff6a6a';
      // solid 4x2 triangle, pointing up or down
      g.fillRect(N - 4, up ? 1 : 2, 2, 1);
      g.fillRect(N - 5, up ? 2 : 1, 4, 1);
    }
    A.cache.set(key, c);
    return c;
  };
  // Number badge: "3", "x2", "+12" as outlined 3x5 pixel digits.
  A.number = (str, color = '#ffffff') => {
    str = String(str).replace('×', 'x');
    const key = 'n:' + str + ':' + color;
    let c = A.cache.get(key);
    if (!c) {
      const rows = ['', '', '', '', ''];
      [...str].forEach((ch, n) => {
        const d = AFX_DIGITS[ch];
        if (!d) return;
        for (let j = 0; j < 5; j++) rows[j] += (n ? '.' : '') + d[j];
      });
      c = sprite(rows, { a: color });
      A.cache.set(key, c);
    }
    return c;
  };
  // Pixel bubble around a fighter (invulnerability gold, barrier cyan). n = diameter in art pixels.
  A.bubble = (n, tone = 'gold') => {
    n = Math.max(12, Math.min(160, Math.round(n)));
    const key = 'b:' + tone + ':' + n;
    let c = A.cache.get(key);
    if (c) return c;
    c = document.createElement('canvas');
    c.width = c.height = n;
    const g = c.getContext('2d'),
      img = g.createImageData(n, n),
      d = img.data,
      r = n / 2 - 1.5,
      gold = tone === 'gold';
    const ring = gold ? [255, 212, 99] : [127, 227, 255],
      lite = gold ? [255, 248, 214] : [230, 252, 255],
      edge = gold ? [122, 74, 18] : [20, 70, 110],
      fill = gold ? [255, 230, 150] : [140, 230, 255];
    const put = (i, rgb, a) => {
      d[i] = rgb[0];
      d[i + 1] = rgb[1];
      d[i + 2] = rgb[2];
      d[i + 3] = a;
    };
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const dx = x + 0.5 - n / 2,
          dy = y + 0.5 - n / 2,
          q = Math.hypot(dx, dy),
          i = (y * n + x) * 4,
          ang = Math.atan2(dy, dx);
        if (q > r + 1.5) continue;
        if (q > r + 0.5) put(i, edge, 150);
        else if (q > r - 1.5) put(i, dx + dy < -r * 0.6 ? lite : ring, gold ? 240 : 190);
        else if (q > r - 3.5 && q < r - 2 && ang > -2.6 && ang < -1.7) put(i, lite, 210);
        else if (((x + y) & 1) === 0 && q > r - 2.5) put(i, fill, gold ? 70 : 50);
        else put(i, fill, gold ? 26 : 18);
      }
    g.putImageData(img, 0, 0);
    A.cache.set(key, c);
    return c;
  };
  // Soft red ellipse under a raging fighter (pre-rendered once per size).
  A.glow = (n, color = [255, 61, 43]) => {
    n = Math.max(8, Math.min(140, Math.round(n)));
    const key = 'g:' + color.join(',') + ':' + n;
    let c = A.cache.get(key);
    if (c) return c;
    const hgt = Math.max(4, Math.round(n * 0.4));
    c = document.createElement('canvas');
    c.width = n;
    c.height = hgt;
    const g = c.getContext('2d'),
      img = g.createImageData(n, hgt),
      d = img.data;
    for (let y = 0; y < hgt; y++)
      for (let x = 0; x < n; x++) {
        const u = (x + 0.5) / n - 0.5,
          v = (y + 0.5) / hgt - 0.5,
          q = Math.hypot(u * 2, v * 2);
        if (q >= 1) continue;
        const i = (y * n + x) * 4,
          a = (1 - q) * (1 - q);
        // two alpha steps keep it pixel-flat instead of a smooth blur
        d[i] = color[0];
        d[i + 1] = color[1];
        d[i + 2] = color[2];
        d[i + 3] = a > 0.45 ? 120 : a > 0.12 ? 64 : 0;
      }
    g.putImageData(img, 0, 0);
    A.cache.set(key, c);
    return c;
  };
  // ---- kinds
  function kindOf(kind) {
    if (kind == null) return 'generic';
    kind = String(kind);
    if (AFX_KINDS[kind]) return kind;
    if (AFX_ALIAS[kind]) return AFX_ALIAS[kind];
    const low = kind.toLowerCase();
    if (AFX_KINDS[low]) return low;
    if (AFX_ALIAS[low]) return AFX_ALIAS[low];
    return 'generic';
  }
  A.kindOf = kindOf;
  A.kinds = () => Object.keys(AFX_KINDS);
  A.register = (kind, def) => {
    if (!kind || !def || typeof def !== 'object') return false;
    AFX_KINDS[kind] = Object.assign(
      { icon: 'generic', color: '#ffffff', pal: 'mint', shape: 'sparkle', prio: 45 },
      AFX_KINDS[kind],
      def
    );
    if (def.rows && def.palette) {
      AFX_ICONS[kind] = [def.rows, def.palette];
      AFX_KINDS[kind].icon = kind;
      A.cache.delete('i:' + kind);
    }
    return true;
  };
  A.alias = (name, kind) => {
    if (name && AFX_KINDS[kind]) AFX_ALIAS[name] = kind;
  };
  A.field = (name, kind) => {
    if (!name || !kind) return;
    const i = AFX_FIELDS.findIndex(f => f[0] === name);
    if (i >= 0) AFX_FIELDS[i][1] = kind;
    else AFX_FIELDS.push([name, kind]);
  };
  // ---- statuses
  A.statuses = (u, b) => {
    const out = [];
    if (!u || typeof u !== 'object') return out;
    const add = (kind, o) => {
      const k = kindOf(kind);
      if (k === 'generic' && !AFX_KINDS[kind]) return;
      const src = o && typeof o === 'object' ? o : {},
        e = out.find(s => s.kind === k),
        turns = Number(src.turns) || 0,
        charges = Number(src.charges) || 0,
        mul = Number(src.mul) || 0;
      if (e) {
        e.turns = Math.max(e.turns, turns);
        e.charges = Math.max(e.charges, charges);
        e.mul = Math.max(e.mul, mul);
        e.team = e.team && !!src.team;
      } else out.push({ kind: k, turns, charges, mul, team: !!src.team });
    };
    const list = u.statuses;
    if (Array.isArray(list)) {
      for (const s of list) if (s && (s.kind || s.id || s.type)) add(s.kind || s.id || s.type, s);
    } else if (list && typeof list === 'object') {
      for (const k in list) {
        const v = list[k];
        if (v) add(k, typeof v === 'object' ? v : { turns: Number(v) || 0 });
      }
    }
    for (const [f, k] of AFX_FIELDS) {
      const v = u[f];
      if (v) add(k, typeof v === 'object' ? v : { turns: typeof v === 'number' ? v : 0 });
    }
    if (b && Array.isArray(b.team) && Array.isArray(b.foes)) {
      const mine = u.foe ? b.foes : b.team;
      if (mine.includes(u))
        for (const f of mine) {
          if (!f || !(f.hp > 0) || f.out) continue;
          if (f.guard) add('guard-team', { team: f !== u });
          if (f.empowered) add('buff-dmg', { team: f !== u });
        }
    }
    out.sort((x, y) => (AFX_KINDS[x.kind].prio ?? 50) - (AFX_KINDS[y.kind].prio ?? 50));
    return out;
  };
  // ---- status drawing on the battle canvas (hot path: drawImage and fillRect only)
  function badgeNumber(s) {
    const def = AFX_KINDS[s.kind];
    if (def.num === 'mul') return 'x' + (s.mul || 2);
    if (def.num === 'charges' && (s.charges > 1 || (s.kind === 'block' && s.charges > 0)))
      return String(s.charges);
    return '';
  }
  function snap(v, R) {
    return Math.round(v * R) / R;
  }
  function px(ctx, x, y, s, R, color) {
    ctx.fillStyle = color;
    ctx.fillRect(snap(x, R), snap(y, R), s, s);
  }
  A.marks = (ctx, u, geo) => {
    if (!ctx || !u || !geo) return false;
    const list = A.statuses(u, geo.b).filter(s => A.showTeam || !s.team);
    if (!list.length) return true;
    const R = geo.R || 2,
      x = geo.x,
      h = geo.h,
      w = geo.w,
      size = geo.size || Math.min(w * 0.68, h * 0.8),
      sy = geo.sy ?? geo.y - h / 2,
      t = reduced() ? 0 : geo.clock || 0,
      still = reduced(),
      seed = (u.k || 0) * 1.37 + (u.foe ? 3.1 : 0) + (u.pos || 0) * 0.21,
      cx = x,
      cy = sy + size * 0.55;
    const unit = Math.max(1, Math.round(R)) / R; // CSS size of one art pixel (1 device px at R=1, 2 at R=2)
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    // auras first, icons on top
    for (const s of list) {
      const aura = AFX_KINDS[s.kind].aura;
      if (!aura) continue;
      if (aura === 'bubble' || aura === 'barrier') {
        const gold = aura === 'bubble',
          n = Math.round((size * (gold ? 1.02 : 0.94)) / unit),
          c = A.bubble(n, gold ? 'gold' : 'cyan'),
          sz = n * unit;
        ctx.globalAlpha = gold ? 0.82 + (still ? 0 : 0.14 * Math.sin(t * 3.2 + seed)) : 0.6;
        ctx.drawImage(c, snap(cx - sz / 2, R), snap(cy - sz / 2, R), sz, sz);
        ctx.globalAlpha = 1;
        if (gold && !still) {
          // a glint travels along the bubble
          const a = t * 1.6 + seed,
            r = sz / 2 - unit * 1.5;
          px(ctx, cx + Math.cos(a) * r - unit, cy + Math.sin(a) * r - unit, unit * 2, R, '#ffffff');
        }
      } else if (aura === 'rage') {
        const n = Math.round((size * 0.95) / unit),
          c = A.glow(n),
          gw = c.width * unit,
          gh = c.height * unit,
          foot = (geo.py ?? sy + size) - 2;
        ctx.globalAlpha = still ? 0.8 : 0.65 + 0.3 * Math.sin(t * 6 + seed);
        ctx.drawImage(c, snap(cx - gw / 2, R), snap(foot - gh / 2, R), gw, gh);
        for (let i = 0; i < 5; i++) {
          const ph = (t * 0.9 + i * 0.2 + seed) % 1,
            ex = cx + Math.sin(i * 2.4 + seed) * size * 0.34,
            ey = foot - ph * size * 0.75;
          ctx.globalAlpha = still ? 0.8 : Math.sin(Math.PI * ph);
          px(ctx, ex, ey, unit * (ph < 0.5 ? 2 : 1), R, i & 1 ? '#ffb347' : '#ff3d2b');
        }
        ctx.globalAlpha = 1;
      } else if (aura === 'reticle') {
        const half = size * 0.46 + (still ? 0 : Math.round(Math.sin(t * 4 + seed) * 1.5) * unit),
          L = Math.max(4 * unit, Math.round((size * 0.16) / unit) * unit),
          th = 2 * unit;
        for (const [sx, sy2] of [
          [-1, -1],
          [1, -1],
          [-1, 1],
          [1, 1]
        ]) {
          const ex = snap(cx + sx * half, R),
            ey = snap(cy + sy2 * half * 0.95, R),
            hx = sx < 0 ? ex : ex - L,
            vx = sx < 0 ? ex : ex - th,
            hy = sy2 < 0 ? ey : ey - th,
            vy = sy2 < 0 ? ey : ey - L;
          ctx.fillStyle = AFX_INK;
          ctx.fillRect(hx - unit, hy - unit, L + 2 * unit, th + 2 * unit);
          ctx.fillRect(vx - unit, vy - unit, th + 2 * unit, L + 2 * unit);
          ctx.fillStyle = '#ff4b3a';
          ctx.fillRect(hx, hy, L, th);
          ctx.fillRect(vx, vy, th, L);
        }
      } else if (aura === 'motes') {
        for (let i = 0; i < 3; i++) {
          const ph = (t * 0.55 + i / 3 + seed) % 1;
          ctx.globalAlpha = still ? 0.7 : Math.sin(Math.PI * ph) * 0.9;
          px(
            ctx,
            cx + Math.sin(i * 2.1 + seed + t) * size * 0.3,
            sy + size * (0.15 + ph * 0.5),
            unit * 2,
            R,
            i & 1 ? '#5d2290' : '#d18cff'
          );
        }
        ctx.globalAlpha = 1;
      } else if (aura === 'drip') {
        for (let i = 0; i < 2; i++) {
          const ph = (t * 0.7 + i * 0.5 + seed) % 1;
          ctx.globalAlpha = still ? 0.8 : 1 - ph;
          px(ctx, cx + (i ? 0.22 : -0.18) * size, sy + size * (0.45 + ph * 0.4), unit * 2, R, '#8fe03a');
        }
        ctx.globalAlpha = 1;
      } else if (aura === 'embers') {
        for (let i = 0; i < 4; i++) {
          const ph = (t * 1.1 + i * 0.25 + seed) % 1;
          ctx.globalAlpha = still ? 0.8 : 1 - ph;
          px(
            ctx,
            cx + Math.sin(i * 1.9 + seed + ph * 3) * size * 0.28,
            sy + size * (0.75 - ph * 0.6),
            unit * (ph < 0.4 ? 2 : 1),
            R,
            i & 1 ? '#ffd463' : '#ff6a2b'
          );
        }
        ctx.globalAlpha = 1;
      } else if (aura === 'stars') {
        for (let i = 0; i < 3; i++) {
          const a = t * 2.4 + (i * Math.PI * 2) / 3,
            sx = cx + Math.cos(a) * size * 0.26,
            sy2 = sy + size * 0.08 + Math.sin(a) * size * 0.07;
          px(ctx, sx - unit, sy2, unit * 3, R, '#ffcc33');
          px(ctx, sx, sy2 - unit, unit, R, '#fff1b0');
          px(ctx, sx, sy2 + unit, unit, R, '#fff1b0');
        }
      }
    }
    // badge column at the left of the sprite, bottom up; the skill icon stays at the right and
    // the active unit pointer (battle/163-active-mark.js) stays above the head
    const icons = list.slice(0, list.length > 3 ? 2 : 3),
      target = Math.max(10, Math.min(16, h * 0.17)),
      k = Math.max(Math.ceil((11 * R) / 15), Math.round((target * R) / 15)),
      bs = (15 * k) / R,
      step = bs - unit,
      left = x - w * 0.36,
      base = geo.y + h * 0.08;
    for (let i = 0; i < icons.length; i++) {
      const s = icons[i],
        c = A.badge(s.kind),
        ix = snap(left - bs / 2, R),
        iy = snap(base - i * step - bs / 2, R);
      ctx.globalAlpha = s.team ? 0.78 : 1;
      ctx.drawImage(c, ix, iy, bs, bs);
      ctx.globalAlpha = 1;
      const n = badgeNumber(s);
      if (n) {
        const d = A.number(n, AFX_KINDS[s.kind].num === 'mul' ? '#ffd0c0' : '#ffffff'),
          kk = k,
          dw = (d.width * kk) / R,
          dh = (d.height * kk) / R;
        ctx.drawImage(d, snap(ix + bs - dw * 0.6, R), snap(iy + bs - dh * 0.7, R), dw, dh);
      }
    }
    if (list.length > icons.length) {
      const d = A.number('+' + (list.length - icons.length)),
        dw = (d.width * k) / R,
        dh = (d.height * k) / R;
      ctx.drawImage(d, snap(left - dw / 2, R), snap(base - icons.length * step - dh / 2 + unit, R), dw, dh);
    }
    ctx.restore();
    return true;
  };
  // ---- overlay canvas for one-shot effects
  function ensure() {
    const app = document.getElementById('app');
    if (!app) return false;
    if (!A.canvas || !A.canvas.isConnected) {
      A.canvas = document.createElement('canvas');
      A.canvas.id = 'abilityfx';
      A.canvas.setAttribute('aria-hidden', 'true');
      A.canvas.style.cssText =
        'position:absolute;left:0;top:0;pointer-events:none;z-index:12;image-rendering:pixelated';
      app.appendChild(A.canvas);
      A.ctx = A.canvas.getContext('2d');
      A.cw = A.ch = 0;
    }
    const w = app.clientWidth,
      h = app.clientHeight,
      r = Math.min(2, Math.max(1, Math.round(window.devicePixelRatio || 1)));
    if (w !== A.cw || h !== A.ch || r !== A.dpr) {
      A.cw = w;
      A.ch = h;
      A.dpr = r;
      A.canvas.width = w * r;
      A.canvas.height = h * r;
      A.canvas.style.width = w + 'px';
      A.canvas.style.height = h + 'px';
    }
    return true;
  }
  // Target -> {x, y (sprite centre), w, h, foot} in #app pixels.
  function point(t) {
    try {
      if (t == null) return null;
      if (typeof t === 'number') return hex(t);
      if (t.nodeType === 1) {
        const r = Juice.rel(t);
        return { x: r.cx, y: r.cy, w: r.w, h: r.h, foot: r.y + r.h };
      }
      if (typeof t.x === 'number' && typeof t.y === 'number')
        return { x: t.x, y: t.y, w: t.w || 48, h: t.h || 48, foot: t.y + (t.h || 48) * 0.4 };
      // fighters only in the battle on screen: simulate() and hidden battles use other objects
      if (typeof t.pos === 'number') {
        if (typeof B === 'undefined' || !B || !(B.team.includes(t) || B.foes.includes(t))) return null;
        return hex(t.pos);
      }
    } catch (e) {}
    return null;
  }
  function hex(pos) {
    if (typeof juicePoint21 !== 'function' || typeof hexGeom !== 'function') return null;
    const arena = document.getElementById('arena'),
      battle = document.getElementById('battle');
    if (!arena || !battle || battle.hidden || !arena.clientWidth) return null;
    const p = juicePoint21(pos);
    return { x: p.x, y: p.y - p.h * 0.16, w: p.w, h: p.h, foot: p.y + p.h * 0.28 };
  }
  A.point = point;
  function loop(now) {
    if (!A.anims.length) {
      A.running = false;
      if (A.ctx) A.ctx.clearRect(0, 0, A.canvas.width, A.canvas.height);
      return;
    }
    requestAnimationFrame(loop);
    if (!ensure()) return;
    const g = A.ctx;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, A.canvas.width, A.canvas.height);
    g.imageSmoothingEnabled = false;
    A.anims = A.anims.filter(an => {
      const t = (now - an.t0) / an.ms;
      if (t < 0) return true;
      if (t >= 1) {
        if (an.done)
          try {
            an.done();
          } catch (e) {}
        return false;
      }
      try {
        draw(g, an, t, now);
      } catch (e) {
        return false;
      }
      return true;
    });
    g.globalAlpha = 1;
  }
  function start() {
    if (A.running) return;
    A.running = true;
    requestAnimationFrame(loop);
  }
  function add(an) {
    an.t0 = performance.now() + (an.delay || 0);
    A.anims.push(an);
    if (A.anims.length > 80) A.anims.shift();
    start();
    return an;
  }
  A.add = add;
  // Device pixel helpers on the overlay.
  function dx(v) {
    return Math.round(v * A.dpr);
  }
  function blit(g, c, x, y, k, alpha = 1) {
    if (alpha <= 0.01) return;
    g.globalAlpha = Math.min(1, alpha);
    const w = c.width * k,
      h = c.height * k;
    g.drawImage(c, dx(x) - (w >> 1), dx(y) - (h >> 1), w, h);
  }
  function rect(g, x, y, w, h, color, alpha = 1) {
    if (alpha <= 0.01) return;
    g.globalAlpha = Math.min(1, alpha);
    g.fillStyle = color;
    g.fillRect(dx(x), dx(y), Math.max(1, Math.round(w)), Math.max(1, Math.round(h)));
  }
  // Pixel circle of squares (no arc stroke, keeps the pixel look).
  function pixRing(g, x, y, r, color, alpha, s) {
    const n = Math.max(12, Math.ceil((2 * Math.PI * r * A.dpr) / (s * 1.2)));
    g.globalAlpha = Math.min(1, alpha);
    g.fillStyle = color;
    const X = dx(x),
      Y = dx(y),
      rr = r * A.dpr;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      g.fillRect(Math.round(X + Math.cos(a) * rr - s / 2), Math.round(Y + Math.sin(a) * rr - s / 2), s, s);
    }
  }
  function chevron(g, x, y, s, color, alpha) {
    // ^ shape of 5x3 art pixels with ink outline
    const P = s * A.dpr,
      X = dx(x),
      Y = dx(y),
      cells = [
        [2, 0],
        [1, 1],
        [3, 1],
        [0, 2],
        [4, 2]
      ];
    g.globalAlpha = alpha;
    g.fillStyle = AFX_INK;
    for (const [i, j] of cells)
      g.fillRect(Math.round(X + (i - 2.5) * P - P / 2), Math.round(Y + (j - 1.5) * P - P / 2), P * 2, P * 2);
    g.fillStyle = color;
    for (const [i, j] of cells)
      g.fillRect(Math.round(X + (i - 2.5) * P), Math.round(Y + (j - 1.5) * P), P, P);
  }
  function plus(g, x, y, s, color, alpha) {
    const P = Math.max(1, Math.round(s * A.dpr)),
      X = dx(x),
      Y = dx(y);
    g.globalAlpha = alpha;
    g.fillStyle = AFX_INK;
    g.fillRect(X - P * 1.5 - 1, Y - P / 2 - 1, P * 3 + 2, P + 2);
    g.fillRect(X - P / 2 - 1, Y - P * 1.5 - 1, P + 2, P * 3 + 2);
    g.fillStyle = color;
    g.fillRect(X - P * 1.5, Y - P / 2, P * 3, P);
    g.fillRect(X - P / 2, Y - P * 1.5, P, P * 3);
  }
  function draw(g, an, t, now) {
    const p = an.p,
      K = Math.max(1, Math.round(A.dpr * (an.small ? 1 : 1.5))), // device px per badge pixel
      fade = t > 0.7 ? 1 - (t - 0.7) / 0.3 : 1;
    switch (an.type) {
      case 'pop': {
        // icon pops in integer scale steps, rises and fades
        const steps = t < 0.06 ? Math.max(1, K - 1) : t < 0.13 ? K + 1 : K,
          rise = an.still ? 0 : Ease.outCubic(Math.min(1, t / 0.5)) * 14;
        const y = p.y - p.h * 0.42 - rise;
        blit(g, an.icon, p.x, y, steps, fade);
        if (an.num) {
          const d = an.num,
            kk = Math.max(1, steps - 1);
          void kk;
          blit(
            g,
            d,
            p.x + (an.icon.width * steps) / A.dpr / 2.4,
            y + (an.icon.height * steps) / A.dpr / 2.6,
            steps,
            fade
          );
        }
        break;
      }
      case 'bubble': {
        const r0 = p.w * (an.small ? 0.28 : 0.36),
          r = r0 * (t < 0.3 ? Ease.outBack(t / 0.3, 2) : 1),
          a = t < 0.3 ? 1 : fade;
        pixRing(g, p.x, p.y, r + 1, AFX_INK, a * 0.6, Math.max(2, A.dpr * 2));
        pixRing(g, p.x, p.y, r, an.color, a, Math.max(2, A.dpr * 2));
        if (t > 0.25) pixRing(g, p.x, p.y, r * 0.86, an.color, a * 0.35, A.dpr);
        break;
      }
      case 'reticle': {
        const half = p.w * 0.3 * (1 + 1.4 * (1 - Ease.outCubic(Math.min(1, t / 0.35)))),
          L = Math.max(4, Math.round(p.w * 0.1)),
          th = 2,
          blink = t > 0.4 && t < 0.6 && Math.floor(t * 30) % 2 === 0 ? 0.35 : 1;
        for (const [sx, sy] of [
          [-1, -1],
          [1, -1],
          [-1, 1],
          [1, 1]
        ]) {
          const ex = p.x + sx * half,
            ey = p.y + sy * half,
            hx = sx < 0 ? ex : ex - L,
            vx = sx < 0 ? ex : ex - th,
            hy = sy < 0 ? ey : ey - th,
            vy = sy < 0 ? ey : ey - L;
          rect(g, hx - 1, hy - 1, (L + 2) * A.dpr, (th + 2) * A.dpr, AFX_INK, fade * blink);
          rect(g, vx - 1, vy - 1, (th + 2) * A.dpr, (L + 2) * A.dpr, AFX_INK, fade * blink);
          rect(g, hx, hy, L * A.dpr, th * A.dpr, an.color, fade * blink);
          rect(g, vx, vy, th * A.dpr, L * A.dpr, an.color, fade * blink);
        }
        if (t > 0.3) rect(g, p.x - 1, p.y - 1, 2 * A.dpr, 2 * A.dpr, '#ffffff', fade);
        break;
      }
      case 'chevrons': {
        for (let i = 0; i < 3; i++) {
          const q = (t - i * 0.12) / 0.6;
          if (q < 0 || q > 1) continue;
          const y = p.foot - q * p.h * 0.75;
          chevron(g, p.x + (i - 1) * p.w * 0.18, y, an.small ? 1 : 2, an.color, Math.sin(Math.PI * q));
        }
        break;
      }
      case 'crosses': {
        const n = an.strong ? 6 : 4;
        for (let i = 0; i < n; i++) {
          const q = (t - (i * 0.5) / n) / 0.55;
          if (q < 0 || q > 1) continue;
          const ox = Math.sin(i * 2.3 + an.seed) * p.w * 0.3;
          plus(
            g,
            p.x + ox,
            p.foot - q * p.h * 0.7,
            an.strong && i % 2 ? 3 : 2,
            i % 3 === 2 && an.strong ? '#ffe08a' : an.color,
            Math.sin(Math.PI * q)
          );
        }
        break;
      }
      case 'coins': {
        for (let i = 0; i < an.n; i++) {
          const q = (t - i * 0.08) / 0.7;
          if (q < 0 || q > 1) continue;
          const side = (i % 2 ? 1 : -1) * (0.5 + 0.35 * (i >> 1)),
            x = p.x + side * 22 * q,
            y = p.y - Math.sin(Math.PI * Math.min(1, q * 1.15)) * (16 + 3 * (i % 3)) + q * 6;
          g.globalAlpha = q > 0.75 ? (1 - q) / 0.25 : 1;
          g.save();
          g.setTransform(A.dpr, 0, 0, A.dpr, 0, 0);
          Juice.drawCoin(g, Math.round(x), Math.round(y), 3, q * 2 + i);
          g.restore();
        }
        break;
      }
      case 'trail': {
        // a short comet of squares flies from the caster to the target
        const q = Ease.inOutSine(Math.min(1, t)),
          a = an.from,
          b = p;
        for (let i = 0; i < 6; i++) {
          const qq = Math.max(0, q - i * 0.05),
            x = a.x + (b.x - a.x) * qq,
            y = a.y + (b.y - a.y) * qq - Math.sin(Math.PI * qq) * 18;
          rect(
            g,
            x - 1.5,
            y - 1.5,
            (i ? 2 : 3) * A.dpr,
            (i ? 2 : 3) * A.dpr,
            i ? an.color : '#ffffff',
            1 - i * 0.15
          );
        }
        break;
      }
      case 'drain': {
        // red motes spiral into the fighter
        for (let i = 0; i < 6; i++) {
          const q = (t - i * 0.07) / 0.6;
          if (q < 0 || q > 1) continue;
          const ang = i * 1.05 + q * 3,
            r = p.w * 0.45 * (1 - q);
          rect(
            g,
            p.x + Math.cos(ang) * r,
            p.y + Math.sin(ang) * r * 0.7,
            2 * A.dpr,
            2 * A.dpr,
            i % 2 ? '#ff6a6a' : an.color,
            1 - q * 0.5
          );
        }
        break;
      }
    }
    void now;
  }
  // ---- abilityFx
  function playOne(kind, target, o) {
    const k = kindOf(kind),
      def = AFX_KINDS[k],
      p = point(target);
    if (!p || !def) return false;
    const pal = Array.isArray(def.pal)
        ? def.pal
        : (typeof juicePalettes21 !== 'undefined' && juicePalettes21[def.pal]) || [def.color, '#ffffff'],
      still = reduced(),
      small = !!o.small,
      delay = Math.max(0, Number(o.delay) || 0),
      seed = (Juice.rnd ? Juice.rnd() : Math.random()) * 6;
    let lag = 0;
    const from = o.from != null ? point(o.from) : null;
    if (from && Math.hypot(from.x - p.x, from.y - p.y) > 8) {
      lag = still ? 120 : 260;
      add({ type: 'trail', p, from, ms: lag, delay, color: def.color });
    }
    const at = delay + lag,
      later = fn => (at > 0 ? Juice.later(at, fn) : fn());
    // icon pop with an optional number
    const numVal =
      def.num === 'charges' ? Number(o.charges) || 0 : def.num === 'mul' ? Number(o.mul) || 2 : 0;
    add({
      type: 'pop',
      p,
      ms: still ? 700 : 1000,
      delay: at,
      icon: A.badge(k),
      num:
        numVal && (def.num === 'mul' || numVal > 1 || k === 'block')
          ? A.number(def.num === 'mul' ? 'x' + numVal : numVal, def.num === 'mul' ? '#ffd0c0' : '#ffffff')
          : null,
      small,
      still
    });
    const shape = def.shape;
    if (shape === 'bubble')
      add({ type: 'bubble', p, ms: still ? 600 : 900, delay: at, color: def.color, small });
    if (shape === 'reticle') add({ type: 'reticle', p, ms: 900, delay: at, color: def.color, small });
    if (shape === 'chevrons') add({ type: 'chevrons', p, ms: 900, delay: at, color: def.color, small });
    if (shape === 'crosses')
      add({
        type: 'crosses',
        p,
        ms: def.strong ? 1100 : 900,
        delay: at,
        color: def.color,
        strong: !!def.strong,
        seed
      });
    if (shape === 'drain') add({ type: 'drain', p, ms: 700, delay: at, color: def.color });
    if (shape === 'coins')
      add({
        type: 'coins',
        p,
        ms: 900,
        delay: at,
        n: Math.max(2, Math.min(5, Math.round((Number(o.value) || 6) / 4)))
      });
    later(() => {
      const n = small ? 6 : 12,
        cy = p.y,
        foot = p.foot;
      switch (shape) {
        case 'bubble':
          Juice.burst(p.x, cy, n, { colors: pal, kind: 'star', speed: 90, g: -40, size: 2.5, life: 700 });
          break;
        case 'ring':
          Juice.ring(p.x, cy, 6, { color: def.color, grow: p.w * 0.32, life: 380, width: 3 });
          Juice.burst(p.x, cy, n, { colors: pal, kind: 'star', speed: 80, g: -30, size: 2.5, life: 650 });
          break;
        case 'reticle':
          Juice.burst(p.x, cy, Math.round(n / 2), { colors: pal, speed: 70, g: 60, size: 2, life: 420 });
          break;
        case 'sigil':
          Juice.ring(p.x, cy, p.w * 0.34, { color: '#5d2290', grow: -p.w * 0.26, life: 460, width: 3 });
          Juice.burst(p.x, cy - 6, n, {
            colors: pal,
            speed: 60,
            g: 90,
            drag: 2,
            size: 2.5,
            life: 700,
            dir: Math.PI / 2,
            spread: 2.4
          });
          break;
        case 'chevrons':
          Juice.burst(p.x, foot, Math.round(n / 2), {
            colors: pal,
            kind: 'star',
            dir: -Math.PI / 2,
            spread: 1,
            speed: 80,
            g: -60,
            size: 2,
            life: 700
          });
          break;
        case 'slash':
          Juice.ring(p.x, foot - 4, 8, { color: '#ff3d2b', grow: p.w * 0.3, life: 360, width: 3 });
          Juice.burst(p.x, foot, n + 4, {
            colors: pal,
            dir: -Math.PI / 2,
            spread: 1.4,
            speed: 130,
            g: -80,
            size: 2.5,
            life: 650
          });
          break;
        case 'drip':
          Juice.burst(p.x, cy, n, {
            colors: pal,
            dir: -Math.PI / 2,
            spread: 2,
            speed: 60,
            g: 140,
            size: 2.5,
            life: 800
          });
          break;
        case 'flame':
          Juice.burst(p.x, foot - 2, n + 2, {
            colors: pal,
            dir: -Math.PI / 2,
            spread: 1.2,
            speed: 90,
            g: -90,
            size: 3,
            grow: -1,
            life: 650
          });
          break;
        case 'crosses':
          if (def.strong)
            Juice.ring(p.x, foot - 4, 8, { color: '#ffe08a', grow: p.w * 0.3, life: 420, width: 2 });
          break;
        case 'cleanse':
          Juice.ring(p.x, cy, 6, { color: '#ffffff', grow: p.w * 0.34, life: 380, width: 2 });
          Juice.burst(p.x, cy, n, { colors: pal, kind: 'star', speed: 110, g: -20, size: 2.5, life: 650 });
          Juice.burst(p.x, cy, Math.round(n / 2), {
            colors: ['#5d2290', '#4fae2e', '#2a2a33'],
            speed: 50,
            g: 260,
            size: 2,
            life: 600
          });
          break;
        case 'coins':
          Juice.burst(p.x, p.y - 6, Math.round(n / 2), {
            colors: ['#fff3b8', '#ffd463', '#ffffff'],
            kind: 'star',
            speed: 70,
            g: -20,
            size: 2,
            life: 600,
            real: true
          });
          break;
        default:
          Juice.burst(p.x, cy, n, { colors: pal, kind: 'star', speed: 90, g: -30, size: 2.5, life: 650 });
      }
      let text = o.text != null ? String(o.text) : '';
      if (!text && o.value != null && Number(o.value)) {
        const v = Math.round(Number(o.value));
        text = (v > 0 ? '+' : '') + v;
      }
      if (text)
        Juice.text(p.x + p.w * 0.22, p.y - p.h * 0.1, text, {
          size: small ? 18 : 22,
          color: def.color,
          vy: -90,
          g: 120,
          life: 950,
          pop: 1.25
        });
      const s = o.sfx === true ? def.sfx : typeof o.sfx === 'string' ? o.sfx : '';
      if (s) Juice.sfx(s, { kind: k });
    });
    return true;
  }
  A.play = (kind, target, opts) => {
    try {
      const o = opts && typeof opts === 'object' ? opts : {};
      if (Array.isArray(target)) {
        let any = false;
        target.forEach((t, i) => {
          any = playOne(kind, t, Object.assign({}, o, { delay: (Number(o.delay) || 0) + i * 70 })) || any;
        });
        return any;
      }
      return playOne(kind, target, o);
    } catch (e) {
      console.warn('abilityFx', kind, e && e.message);
      return false;
    }
  };
  return A;
})();
function abilityFx(kind, target, opts) {
  return AbilityFx.play(kind, target, opts);
}
function statusMarks(ctx, u, geo) {
  try {
    return AbilityFx.marks(ctx, u, geo);
  } catch (e) {
    return false;
  }
}
function unitStatuses(u, b) {
  try {
    return AbilityFx.statuses(u, b);
  } catch (e) {
    return [];
  }
}
window.abilityFx = abilityFx;
window.statusMarks = statusMarks;
window.AbilityFx = AbilityFx;
