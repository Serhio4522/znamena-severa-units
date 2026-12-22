const $ = id => document.getElementById(id),
  map = $('map'),
  land = $('land'),
  fx = $('fx'),
  field = $('field'),
  overlay = $('overlay');
let C,
  W = 1728,
  H = 2400,
  seed = 12;
const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296,
  r = n => Math.floor(rand() * n),
  pick = a => a[r(a.length)],
  floor = Math.floor;
function box(x, y, w, h, c) {
  C.fillStyle = c;
  C.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h));
}
function oval(x, y, a, b, c) {
  for (let j = -b; j <= b; j++) {
    let i = Math.round(a * Math.sqrt(1 - (j * j) / b / b));
    box(x - i, y + j, 2 * i + 1, 1, c);
  }
}
function line(x, y, a, b, c, n = 1) {
  let l = Math.max(1, Math.abs(a - x), Math.abs(b - y));
  for (let i = 0; i <= l; i++) box(x + ((a - x) * i) / l, y + ((b - y) * i) / l, n, n, c);
}
function tri(x, y, w, h, c) {
  for (let j = 0; j < h; j++) {
    let i = Math.round((w * j) / h);
    box(x - i, y + j, 1 + i * 2, 1, c);
  }
}
function stamp(x, y, rows, pal) {
  rows.split('/').forEach((row, j) =>
    [...row].forEach((v, i) => {
      if (pal[v]) box(x + i, y + j, 1, 1, pal[v]);
    })
  );
}
const ink = '#14182b',
  gold = '#83bfc0',
  cream = '#e7f2ef',
  white = '#effbfa',
  steel = '#9ab3cd',
  dim = '#566686',
  wood = '#63352b',
  oak = '#b76b3d',
  tan = '#ecac65';
function badge(type) {
  let A = {
    o: ink,
    a: gold,
    b: cream,
    c: '#b66432',
    d: wood,
    g: '#6f4235',
    s: steel,
    w: white,
    v: dim,
    u: '#409be4',
    l: '#a5e5ff',
    r: '#df4940',
    p: '#84384a'
  };
  if (type === 'coin') Object.assign(A, { a: '#c48473', b: '#ffddd0', c: '#8e524e', d: '#572f3b' });
  if (type === 'sun') Object.assign(A, { a: '#74cbbb', b: '#dbfff4' });
  if (type === 'menu') Object.assign(A, { a: '#94b1ba', b: '#d8ebef', c: '#536b7d' });
  let b = {
    tent: '.......o/......obo/.....oabao/.....oabao/....oaabaao/....oabbbbo/...oaabobbao/...obboogbao/..oabgooggbao/..obgooooggbo/.obboooooogbbo/.oboooooooogbo/oaaaaaaaaaaaaao/ooooooooooooooo',
    tree: '......ooo/.....obbao/.....obbao/......oao/...ooooaoooo/...oaaaaaaao/...oao...oao/..oobao.oobao/..obbao.obbao/...oao...oao/...oao...oao/..obbbo.obbbo/..oaaao.oaaao/...ooo...ooo',

    coin: '....oooooo/...obbbaaaco/..obbaaabbaco/.obbaaacaaacco/.obbaacbaaaaco/.obaaacbaaacco/.obaaacbaaacco/.oaacacbaaacco/.oaacaabaabcco/.ocaacaaabccdo/..occaabbccdo/...occccccdo/....odddddo/.....ooooo',
    sun: '.......a/...a...b...a/....b.....b/.....aaaaa/..a.abbbbba.a/...abbbaabba/...abbaaaaba/ab.aba:::aaa.ba/...aaa:::aaa/...aaaaaaaaa/..a.caaaaac.a/.....ccccc/....a.....a/...a...b...a/.......a',
    boot: '.....oooooooo/....obbbbaaaao/....ocaggggggo/.....oaggggdo/....ocbbbagdo/....ocgggdddo/.....oaggggdo/....oabaggddo/..ooaaggggddo/.obaggddddddo/oaaagdddooogo/ogdddddo.oooo/ooooooo',
    menu: '././.ooooooooooooo/.obbbbbbbbbbbo/.occccccccccco/.ooooooooooooo/./.ooooooooooooo/.obbbbbbbbbbbo/.occccccccccco/.ooooooooooooo/./.obbbbbbbbbbbo/.occccccccccco/.ooooooooooooo',
    shield:
      '......ooo/....oobbboo/..oobbbaaaboo/.obbluuuuuuaao/.obaluuwwuuaao/.obaluwwwwuaao/.obaluuwwuuaao/.obaluuwwuuaao/.obaluuwwuuaao/..oauuuuuuaao/..obaauuuacao/...obaaaacdo/....obaacdo/.....obaco/......ooo',
    moon: '.....ooooo/...oobbbbo/..obbbbao/.obbbaao/.obbaao/obbbbao/obbbbao.....b/obbbbaao...aba/obbbbbaao...b/.oabbbaaaoooao/.oaaabbbbaaaao/..ocaaaaaaaco/...occccccdo/.....oooooo',
    scroll:
      '...ooooooooooo/..obbbbbbbbbbao/..obaaaaaaaoaco/..obbbbbbbbooo/..obgggggbbo/..obbbbbbbbo/..obggggbbbo/..obbbbbprpo/..obbbbprrro/..obbbbbpppo/.ooooooobabo/oabbbbaobabo/ocaaaaaobbbo/.oddddddddo',
    plus: '.....oooo/.....obbo/.....obbo/.....obbo/.....obbo/oooooobbboooooo/obbbbbbbbbbbbbo/oaaaaaaaaaaaaao/ooooooaaooooooo/.....oaao/.....oaao/.....oaao/.....occo/.....oooo',
    flag: '..oo/.obaooooooo/.oabrrrppppoo/..orrprrrrpppo/..orrrrpppppo/..oppppporro/..oaoooooooo/..oa/..oa/..oa/..oa/..oa/..oa/..oo',
    sword:
      '............ooo/...........owso/..........owsvo/.........owsvo/........owsvo/..oo...owsvo/..oao.owsvo/...oaoosvo/....oaavo/....obaao/...ogooaao/..ogo..ooo/.obo/..o',
    heart:
      './..oooo...oooo/.orrrro.orrrro/orwwrrrorrrrrro/orwrrrrrrrrrrpo/orrrrrrrrrrrrpo/orrrrrrrrrrrppo/.orrrrrrrrrppo/..orrrrrrrppo/...orrrrrppo/....orrrppo/.....orppo/......opo/.......o'
  };
  stamp(0, 0, b[type], A);
}
const enemies = ['bandit', 'wolf', 'hunter', 'warlock', 'lord'];
