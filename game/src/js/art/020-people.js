function person(x, y, t, path = -1, rank = 0) {
  C.save();
  C.translate(x, y);
  if (t === 'shade' || t === 'prelate') {
    royal(t, path, rank);
    C.restore();
    return;
  }
  if (t === 'woods') {
    person(0, 0, 'bow', 1, Math.max(1, rank));
    line(6, 7, 3, 1, ink, 2);
    line(7, 7, 4, 1, '#f58d76', 2);
    box(2, 1, 3, 2, '#fa7050');
    box(9, 12, 6, 2, '#96412d');
    box(11, 12, 2, 2, cream);
    if (rank > 1) box(7, 6, 9, 1, gold);
    C.restore();
    return;
  }
  if (['dead', 'spirit', 'horse'].includes(t)) {
    exotic(t, path, rank);
    C.restore();
    return;
  }
  let bad = enemies.includes(t),
    caster = t == 'mage' || t == 'warlock',
    bow = t == 'bow' || t == 'hunter',
    hood = caster || bow || t == 'bandit' || t == 'peasant',
    king = t == 'lord',
    hero = t == 'hero';
  let [a, b, c] =
    t == 'peasant'
      ? ['#724128', '#b27437', '#eabea2']
      : hero
        ? ['#263962', '#2555c1', '#60baff']
        : king
          ? ['#541c38', '#b62d3e', '#ff6d46']
          : t == 'bow'
            ? ['#173e41', '#278051', '#8dd064']
            : t == 'mage'
              ? ['#372765', '#7150b7', '#c599ff']
              : bad
                ? ['#4d2335', '#9f3540', '#ea5940']
                : ['#21446a', '#3279ab', '#60d1dd'];
  if (rank > 0 && !bad) {
    let palettes = {
      hero: [
        ['#244571', '#367fb4', '#96dcff'],
        ['#492338', '#a63729', '#f89772']
      ],
      guard: [
        ['#113854', '#237488', '#76d8e2'],
        ['#5d3524', '#aa6238', '#e6ac89']
      ],
      bow: [
        ['#25384b', '#486484', '#a5d6ef'],
        ['#2a4027', '#559438', '#b6ec6f']
      ],
      peasant: [
        ['#293555', '#3a6491', '#91bbd4'],
        ['#522f4e', '#985068', '#ffc18f']
      ],
      mage: [
        ['#164454', '#228978', '#9af2ca'],
        ['#441f67', '#934fc2', '#ffaeff']
      ]
    };
    [a, b, c] = palettes[t][path];
  }
  let m = king ? '#34334b' : dim,
    s = king ? '#626082' : steel,
    w = king ? '#b4b8cc' : white;
  let p = {
    o: ink,
    a,
    b,
    c,
    s,
    m,
    w,
    g: gold,
    y: cream,
    f: '#f9c387',
    d: '#99604b',
    h: '#7e3929',
    k: '#452938',
    r: '#d57336'
  };
  stamp(
    0,
    0,
    '////////////////......oooooooooooo/.....ocbbaswssmabao/....ocbbbaswssmabao/....obbaaoggyggobao/...obbaaommsmsmmoaao/...obaaookkkookkkoao/..obaaoodddoodddooao/..oaao.ohhho.ohhhooo/.oooo.oooooo.oooooo',
    p
  );
  stamp(
    4,
    12,
    '..oooooooooooo/.owwwobcbboswso/owsssobbbbosssmo/ommmmogygsommmmo/.ooooswsssmoooo/.ommmobbbaoommmo/.odffogyygoddffo/..oooohddhooooo',
    p
  );
  if (hood) {
    stamp(
      4,
      3,
      '......oooo/....oocccboo/...occccbbbao/..occcbbbbbao/.occcbbbbbbaao/.ocbbboooooaao/.ocbbohfffdoao/.obbohfwwwfodo/.oboohfoffofdo/.obaohffffddoo/..oaaooffdooao/..oobbboooobo/...oocccbbbbo/.....ooooooo',
      p
    );
    if (t == 'bow') {
      stamp(4, 10, '..ohr/..ohr/..ohr/..ohhr/..okhr/...okh/....o', p);
    }
    if (caster) stamp(10, 12, 'wsssss/owwwwm/.owwmo/..oso/...o', p);
    if (t == 'bandit') box(10, 12, 6, 2, b);
  } else {
    stamp(
      4,
      4,
      '.....ooooo/...oowyygsoo/..owwsygssmmo/.owwssygsssmmo/.owsssygsssmmo/.oyyygyggggggo/.osooooooooomo/.owmssoyossmmo/.owmssoyossmmo/.osmssoyosmmmo/..ommmsysmmmo/...ooommmooo/......ooo',
      p
    );
    if (hero || king)
      stamp(2, 0, '...ooooooo/..occccccboo/.occcbbbbbbbo/ocbbooaaabbbo/obbo..oooaao/oao.....ooo/oo', p);
    if (king) stamp(6, 3, 'oyoo..oyo..oyo/ogyo.oygo.oygo/oggyyygyyygggo/.oggggrgggggo', p);
  }
  if (t === 'peasant' && path === 1) {
    line(21, 10, 20, 19, wood, 2);
    line(21, 10, 24, 5, tan);
    line(21, 10, 18, 6, tan);
    line(18, 6, 24, 5, wood, 2);
    oval(21, 5, 2, 1, steel);
  } else if (t === 'peasant') {
    oval(12, 7, 9, 2, wood);
    oval(12, 6, 9, 1, tan);
    box(8, 3, 9, 3, gold);
    box(9, 3, 6, 1, cream);
    box(8, 5, 9, 1, wood);
    line(21, 8, 21, 24, wood, 2);
    line(21, 8, 21, 23, tan);
    box(18, 9, 7, 2, wood);
    for (let f of [18, 21, 24]) {
      box(f, 4, 1, 6, ink);
      box(f, 4, 1, 4, white);
    }
    box(11, 14, 4, 5, tan);
    box(11, 15, 4, 1, wood);
  } else if (caster) {
    line(20, 8, 21, 24, ink, 2);
    line(20, 9, 21, 23, oak);
    stamp(18, 3, '..oo/.oyyo/oyccyo/ogbcgo/.oggo/..oo', p);
  } else if (bow) {
    stamp(
      17,
      7,
      '.oo/.ogo/..ogo/..oso/...oso/...ogo/....ogo/....ogo/....ogo/....ogo/...ogo/...ogo/..oso/..ogo/.ogo/ogo/oo',
      p
    );
    line(18, 9, 18, 21, '#e6cc98');
  } else {
    stamp(
      18,
      5,
      '....o/...owo/..owso/..owso/..owso/..owso/..owso/.owsmo/.owsmo/.owsmo/.owsmo/oygggo/.ogo/.oho/.ogo/..o',
      p
    );
    stamp(
      0,
      13,
      '....ooo/..ooyyyoo/.oyccbbago/oyccbbbaago/ogcbbybaago/ogcbyyyabgo/ogbbbybaago/.ogbbybaao/.ogbbbabo/..ogbaago/...ogago/....ooo',
      p
    );
  }
  if (rank) {
    box(9, 16, 6, 2, gold);
    box(11, 15, 2, 4, cream);
    box(11, 16, 2, 2, c);
    if (rank >= 2) {
      for (let i of [4, 16]) {
        box(i, 13, 5, 2, wood);
        box(i, 12, 5, 2, gold);
        box(i + 1, 12, 3, 1, cream);
      }
      box(8, 6, 9, 1, gold);
      box(11, 5, 3, 3, cream);
      box(12, 6, 1, 1, b);
    }
  }
  C.restore();
}
function royal(t, path, rank) {
  let p = {
    o: ink,
    a: '#46315c',
    b: '#903973',
    c: '#d75b6d',
    g: gold,
    y: cream,
    w: white,
    s: '#b8d3e2',
    f: '#f9c88b',
    h: '#9d563b',
    v: '#735896',
    d: '#124461',
    l: '#56caba',
    t: '#a0ffe1',
    m: '#6d87fa'
  };
  if (t === 'prelate') {
    if (path === 1) {
      p.b = '#2c5fad';
      p.c = '#588cca';
    }
    stamp(
      2,
      0,
      '.........o/........ogo/.......ogygo/......ogwywgo/......owwywwo/......ogggggo/......oyyygyo/......offffho/......ofoffoo/......osfffso/.....oowswwoo/....ogbwwwbgo/....oybgwgbyo/....oaabybaao/....obogygoobo/...ocbogygobco/...obboygyobbo/..ocbaoygyoabco/..obbaowgwoabbo/..oaawwwywwwaao/.oagggggggggggao/.ooooooooooooooo',
      p
    );
    stamp(
      17,
      2,
      '...o/..ogo/.ogwgo/..ogo/...o/..ogo/...go/...go/...go/...go/..offo/..ohho/...go/...go/...go/...go/...go/...go/...go/...o',
      p
    );
    stamp(2, 12, 'oooooo/oggggo/oyyyyo/ogbago/ogbago/oooooo', p);
    if (rank > 1) {
      box(6, 4, 2, 1, cream);
      box(17, 4, 2, 1, cream);
      box(11, 13, 3, 2, '#83ecff');
    }
  } else {
    oval(12, 13, 11, 10, '#724fe26c');
    if (path === 1) {
      p.l = '#a580ff';
      p.t = '#f0d7ff';
      p.m = '#db6ceb';
    }
    stamp(
      1,
      0,
      '.....g...g...g/.....yg.gyg.gy/.....gygggygyg/.....ogggggggo/....ltmmmmmmmtl/....tmdddddddmtl/...ltddoooooodtl/...tldoottootodt/..ltldoooooooodtl/..tlddoooooooddlt/.ttlmdoodddoodmltt/.tldvmmltttlmmvdlt/ttmdvvtmgagmtvvdmtt/tmldvvtmygymtvvdlmt/ldtlvvtmgagmtvvltdl/l.tlmvtmvvvmtvmlt.l/..ltlmtmmvmmtmltl/...tlmvtmmmtvmlt/..ltmvvttttvvmml/..tmmvtt..ttvvmml/.tmvttt....tttvmml/.tltl.........tltl/ltl.............tl',
      p
    );
    for (let [x, y] of [
      [2, 6],
      [20, 5],
      [21, 17],
      [3, 19]
    ]) {
      box(x, y, 1, 2, p.t);
      if (rank > 1) box(x - 1, y, 3, 1, p.t);
    }
  }
}
const icons = {};
function exotic(t, path, rank) {
  let p = {
    o: ink,
    a: '#293958',
    b: '#34669b',
    c: '#62b5f8',
    y: cream,
    g: gold,
    s: steel,
    w: white,
    v: dim,
    d: wood,
    h: oak,
    l: tan,
    r: '#d94b47',
    p: '#995be4',
    t: '#42d9d3'
  };
  if (t === 'horse') {
    if (path === 1) {
      p.b = '#963443';
      p.c = '#ff7853';
    }
    stamp(
      0,
      0,
      '//.......oooooo/......occcccbo/.....oboowwsoo/.....ooowsggso/.......ogggggo/.......osooovo/.......owssvvo/......oboovvo/.....ocbbgboo..o..o/....ocbswbbsbo.odoloo/....obossboooooohhhlho/...obbooboollhhlhlwhho/..oodhhooohhhhhdhhlhho/.ohhhhhhdohhhhdddhhlhlo/oddohhhdohhhhddodhddhlo/od.ohhddohhhddoo.ooooo/o..ohdddooodhho/..ohdo....odhoho/..odoo....odooho/..ooo.....ooo.oo',
      p
    );
    stamp(5, 12, '..ooo/.oyyyo/oycccyo/ogcbcyo/.ogbgo/..ogo/...o', p);
    if (rank > 1) {
      box(7, 4, 5, 1, gold);
      box(9, 3, 2, 2, cream);
    }
  } else if (t === 'spirit') {
    oval(12, 13, 10, 10, '#7857cb85');
    stamp(
      2,
      1,
      '........tt/......twwwt/.....twwwwtt/....twwtttttt/...twwtaaaaatt/..ttwtaoooooatt/..twwtoowowoottt/..twttaoooooattr/.ttwtttaaaattttt/.twtptttttttpttt/ttwpptwtwtttppptt/twptptwwtwttptppt/ttt.tpwwttttp.pttt/t...tpwtttptp...tt/....tpwtptptt..../....pttptptt../...ptwpttpt.../..pttt.ptp/..tt..pt.../..t...t',
      p
    );
  } else {
    stamp(
      1,
      1,
      '.......ooooo/......owwwwso/.....owwwwwsso/.....owwssssso/.....osooosooso/.....osoroorsso/.....osooosooso/......ossossso/......oossssoo/.......owosoo/....ooooosoooooo/...ovvpovssopvvvo/...ovsoswwssosvvo/..oso.ovvssoo.osso/..oso.owwssso..oso/..oso.ovvssoo..oso/..owo.oppgppo..owo/..ooo.ossossso.ooo/......oso..oso/.....oso....oso/.....oso....oso/....owso....oswo/....oooo....oooo',
      p
    );
    if (t === 'dead') box(7, 12, 2, 3, '#87cc59');
  }
}
const sigils = {
  move: [
    '#20474b',
    '#72bcba',
    '#ddffeb',
    '......yy/.....yywy/....yywwyy/...yywwwwyy/..yyyywwyyyy/.....ywwy/.....ywwy/.....ywwy/.....ywwy/.....ywwy/.....yyyy'
  ],
  sight: [
    '#1b4755',
    '#54c1b6',
    '#bcf4e5',
    '.....cc/..cccccccc/.ccyyyyyycc/ccyyccccyycc/cyyccwwccyyc/cyycwwcccyyc/cyyccccccyyc/ccyyccccyycc/.ccyyyyyycc/..cccccccc/.....cc'
  ],
  strike: [
    '#712832',
    '#ff753c',
    '#ffc0ad',
    '.........y/...c....yy/..cy...yy/..cyy.yyc/...yyyyc..cc/..cywwyyyyy/...ywwyyyc/..cyyyycc/...yy.cy/..yy..c/.yc'
  ],
  cover: [
    '#183867',
    '#489cff',
    '#93f8ff',
    '.....y/...yywyy/.yywwwwwyy/.ywccyccwy/.ycccycccy/.ycywwwycy/.ycccycccy/..yccyccy/..yccyccy/...ycwcy/....ywy/.....y'
  ],
  volley: [
    '#264c39',
    '#79be64',
    '#c6ffdd',
    '.....y....y/....yy...yy/...yyy..yyy/..y.y..y.y./.y..y.yy.y./.....y...c./....y...c.y/...y...c.yy/..y...c.yyy/.y...c.y.y./y...c.y..y./...c.y'
  ],
  heal: [
    '#105348',
    '#3db379',
    '#8affac',
    '....cccc/....cyyc/.w..cwwc/....cwwc/ccccywwycccc/cywwwwwwwwyc/cywwwwwwwwyc/ccccywwycccc/....cwwc/....cwwc..w/....cyyc/....cccc'
  ],
  venom: [
    '#34441b',
    '#84bc32',
    '#bcffab',
    '....yyyy/...ywwwwy/....c..c/....c..c/...c....c/..c......c/.cyyyyyyyyc/.ywyyyyycyc/.ywcycycyyc/.yccycycyyc/.cyyyyyyyyc/..cccccccc'
  ],
  curse: [
    '#461f5a',
    '#b267fa',
    '#ffb3fb',
    '..y......y/..cyyyyyyc/...cyyyyc/..cy....yc/.cy..yy..yc/cy..ywwy..yc/.cy..yy..yc/..cy....yc/...cyyyyc/..yc.yc.cy/.c...yc...c/.....c'
  ],
  purge: [
    '#1b4964',
    '#56cedf',
    '#c6eeff',
    '.....ww/.....ww/...y.yw.y/..y..yw..y/.y..cywc..y/.yycywwycyy/...cywwyc/....cywc/..c..yw..c/.c...yw...c/.....ww/.....ww'
  ],
  rush: [
    '#633124',
    '#fa723c',
    '#ffd0ae',
    '..y...y/..yy..yy/..cyy.cyy/...cyy.cyy/....cyy.cyy/.cc..cwy.cwy/....cyy.cyy/...cyy.cyy/..cyy.cyy/..yy..yy/..y...y'
  ],
  drain: [
    '#5c1634',
    '#d81f57',
    '#ff617d',
    '.....y/....yy/....ycy/...yyccy/...ywccy/..ywccccy/.cywcccccy/.cywcccccy/.cyycccccy/..cyyyyyy/...ccccc'
  ],
  basic: [
    '#2e3b58',
    '#7994b8',
    '#eefaff',
    '.........yyy/........ywwy/.......ywwyc/......ywwyc/.....ywwyc/..c.ywwyc/..cywwyc/...cyyc/...ccycc/..c...cc/.c/yy'
  ]
};
// The same silhouettes appear on the cast buttons and on the battlefield.
// 'c' is the middle shade, 'y' the bright edge and 'w' the white glint.
function loadSigils22() {
  const cut = (dark, middle, light, ...pixels) => [dark, middle, light, pixels.join('/')];
  Object.assign(sigils, {
    inferno: cut(
      '#42182b',
      '#f04532',
      '#ffb531',
      '......y.....',
      '.....yyc....',
      '....cyyc....',
      '..c.cyycc...',
      '..ycccyyc.y.',
      '.cyyccyyc.y.',
      '.cyyywyycyyc',
      'cyyywwyccyyc',
      'ccywwwyyyccc',
      '.ccywwyyccc.',
      '..ccyyyccc..',
      '....cccc....'
    ),
    blizzard: cut(
      '#102e54',
      '#4aaff8',
      '#96f4ff',
      '.....wy.....',
      '.yc..yy..cy.',
      '.cyc.cy.cyc.',
      '..cy.ww.yc..',
      '....ywwy....',
      'yycywwwwycyy',
      'wyywwwwwwyyw',
      '....ywwy....',
      '..cy.ww.yc..',
      '.cyc.cy.cyc.',
      '.yc..yy..cy.',
      '.....yw.....'
    ),
    miasma: cut(
      '#261b35',
      '#67ae2a',
      '#cdf045',
      '......yyy...',
      '..y..ywwyc..',
      '.....yw.cc..',
      '.yyy.y..cc..',
      'ywwyc.ycc...',
      'yw.cc....yy.',
      'y..cc..yywyc',
      '.ycc..yw..yc',
      '...yy.y...cc',
      '..ywyc.yccc.',
      '..y.cc......',
      '...cc....y..'
    ),
    quake: cut(
      '#281a3b',
      '#925dc4',
      '#efa1fc',
      '....yyyy....',
      '...ywyyyc...',
      '...ycyccc...',
      'c..ycwccc..c',
      'y..ywwwyc..y',
      'yc.cywycc.cy',
      'cy.ccwycc.yc',
      '.c.ccwccc.c.',
      '..cycccccc..',
      'ccycc..cyycc',
      '.c..cyyc..c.',
      'y..c....c..y'
    ),
    rebirth: cut(
      '#4d2020',
      '#f47627',
      '#ffda64',
      'y....y.....y',
      'wy..yw....yw',
      'cyy..ywc.yyc',
      '.cyy.yy.yyc.',
      'y.cyywwyyc.y',
      '.yccywwyccy.',
      '..cyywwyyc..',
      '...ccyycc...',
      '....cyyc....',
      '...cywyyc...',
      '...yy..yy...',
      '..c......c..'
    ),
    talon: cut(
      '#182949',
      '#388dda',
      '#ffcb59',
      'y...y...y...',
      'yw..yw..yw..',
      '.wc..wc..wc.',
      '.wy..wy..wy.',
      '.cw..cw..cw.',
      '..wy..wy..wy',
      '..wy..wy..wy',
      '.cw..cw..cw.',
      '.yw..yw..yw.',
      '.wc..wc..wc.',
      'yc..yc..yc..',
      'c...c...c...'
    ),
    strike: cut(
      '#4b182d',
      '#e75438',
      '#ffbd6d',
      '.........yyy',
      '..y.....ywwy',
      '..yc...ywwyc',
      'c..c..ywwyc.',
      'cyc..ywwyc..',
      '....ywwyc..y',
      '..ycywyc.cc.',
      '..cywyy.....',
      '...yc.cy..yc',
      '..yc...yc..y',
      '.yy....c....',
      'yw..........'
    ),
    cover: cut(
      '#132d4f',
      '#3a87d7',
      '#98dfff',
      '.....yw.....',
      '...yywwyy...',
      '.yywwwwwwyy.',
      '.ywccyycccy.',
      '.ycccyycccy.',
      '.ycywwwwycy.',
      '.ycccyycccy.',
      '..yccyyccy..',
      '..yccyyccy..',
      '...yccccy...',
      '....yccy....',
      '.....yy.....'
    ),
    volley: cut(
      '#163e36',
      '#4bbc7c',
      '#dbffbf',
      '.....y......',
      '....ywy.....',
      '...yywyy....',
      '.y...y...y..',
      'ywy..y..ywy.',
      '.yy..y..yy..',
      '..y..y..y...',
      '..yc.y.cy...',
      '...y.y.y....',
      '...ycycy....',
      '...ccycc....',
      '.....c......'
    ),
    heal: cut(
      '#10413c',
      '#2bd495',
      '#a7ffcf',
      '....cccc....',
      '.y..cyyc....',
      'ywy.cwwc....',
      '.y..cwwc....',
      'ccccywwycccc',
      'cywwwwwwwwyc',
      'cywwwwwwwwyc',
      'ccccywwycccc',
      '....cwwc..y.',
      '....cwwc.ywy',
      '....cyyc..y.',
      '....cccc....'
    ),
    venom: cut(
      '#143429',
      '#63b94b',
      '#a5fa96',
      '....yyyy....',
      '...ywwwwy...',
      '....y..y....',
      '.w..y..c....',
      '...yc..cc.y.',
      '..yc....cc..',
      '.yyccyyycyc.',
      '.ywyyccyyyc.',
      '.ywyccycyyc.',
      '.yyccyycycc.',
      '..ycccyccc..',
      '...cccccc...'
    ),
    curse: cut(
      '#3a143a',
      '#d74898',
      '#ff9ed6',
      '.c........c.',
      '.yc.yyyy.cy.',
      '.cyywwwyyyc.',
      '..ywwyyyyc..',
      '.yycyyyccyc.',
      '.yc..yy..yc.',
      '.yc..yy..cc.',
      '.cyyyccyycc.',
      '..ccyyyycc..',
      '...ycyycy...',
      '...c.cc.c...',
      '............'
    ),
    purge: cut(
      '#173c51',
      '#3697cb',
      '#acf4ff',
      '.....w......',
      '.y..ywy..y..',
      '...ywwcy....',
      '..ywwyccy...',
      '..ywycccy...',
      'y.ywccccy.y.',
      'cyywcccyyyc.',
      '.cyycccyyc..',
      '..cycccyc...',
      '...cycyc....',
      '....cyc..w..',
      '.....c......'
    ),
    rush: cut(
      '#442523',
      '#d86734',
      '#ffcd8b',
      '..c....c....',
      '..yc...yc...',
      '..wyc..wyc..',
      '...wyc..wyc.',
      '....wyc..wyc',
      'cyyyywy...yw',
      'cyyyywy...yw',
      '....wyc..wyc',
      '...wyc..wyc.',
      '..wyc..wyc..',
      '..yc...yc...',
      '..c....c....'
    ),
    drain: cut(
      '#471630',
      '#e12956',
      '#ff8285',
      '.....yy.....',
      '.....wy.....',
      '....ywyc....',
      '....yycc....',
      '...yycccc...',
      '..ywyccccc..',
      '..ywyccycc..',
      '.ywycccyycc.',
      '.yycccywwyc.',
      '..cccccyyc..',
      '...cyyyyy...',
      '....cccc....'
    )
  });
}
loadSigils22();
function glyph(key, n = 22) {
  if (!sigils[key]) return '';
  let ref = 'sigil_' + key;
  if (!icons[ref]) {
    let can = document.createElement('canvas'),
      tmp = C;
    can.width = can.height = 16;
    C = can.getContext('2d');
    let [bg, c, y, shape] = sigils[key];
    box(1, 0, 14, 16, ink);
    box(0, 1, 16, 14, ink);
    box(1, 1, 14, 14, c);
    box(2, 2, 12, 12, bg);
    stamp(2, 3, shape, { w: ink, y: ink, c: ink });
    stamp(2, 2, shape, { w: white, c, y });
    for (let i of [1, 13]) for (let j of [1, 13]) box(i, j, 2, 1, y);
    icons[ref] = can.toDataURL();
    hexIcons[key] = can;
    C = tmp;
  }
  return '<img class="sigil" width="' + n + '" height="' + n + '" src="' + icons[ref] + '" alt="">';
}
function namedSkill(s) {
  return '<span class="skillLabel" data-ability="' + s + '">' + glyph(s) + ' ' + skillName(s) + '</span>';
}
const insignia = {
  hero: 'blue plain',
  capt: 'ice feather',
  blade: 'red mask',
  lordling: 'purple crown',
  marshal: 'red banner',
  rage: 'fire horn',
  iron: 'iron tower',
  king: 'sun crown',
  falcon: 'ice wing',
  storm: 'purple wing',
  peasant: 'earth plain',
  bow: 'green plain',
  guard: 'ice plain',
  mage: 'purple plain',
  rider: 'blue plain',
  militia: 'red cap',
  scout: 'ice scarf',
  cross: 'earth crossbow',
  spear: 'red spear',
  shield: 'green tower',
  student: 'ice hat',
  herbal: 'green leaves',
  horseman: 'green plume',
  runner: 'fire scarf',
  sniper: 'red crossbow',
  ranger: 'green leaves',
  viper: 'lime mask',
  bastion: 'blue tower',
  veteran: 'red wing',
  knight: 'sun plume',
  lancer: 'purple spear',
  healer: 'jade cross',
  hex: 'purple moon',
  eagle: 'sun wing',
  shadow: 'purple mask',
  wall: 'iron crown',
  giant: 'earth horn',
  champ: 'sun crown',
  abbot: 'sun mitre',
  oracle: 'ice moon',
  bandit: 'red mask',
  wolf: 'earth horn',
  hunter: 'red scarf',
  warlock: 'fire hat',
  lord: 'red plain',
  dead: 'lime plain',
  spirit: 'jade plain',
  wight: 'red fangs',
  raider: 'red horn',
  merc: 'iron spear',
  marks: 'fire crossbow',
  acolyte: 'red cross',
  prelate: 'red plain',
  dean: 'jade cross',
  judge: 'iron mask',
  saint: 'ice halo',
  inquisitor: 'fire horn',
  legate: 'purple tower',
  patriarch: 'sun halo',
  dawn: 'fire wing',
  shade: 'jade plain',
  veil: 'ice scarf',
  echo: 'purple moon',
  hollow: 'iron fangs',
  banshee: 'red horn',
  night: 'blue moon',
  eclipse: 'purple halo',
  tempest: 'ice wing',
  bones: 'ice cap',
  wisp: 'fire plain',
  dust: 'earth rags',
  grave: 'purple shovel',
  shroud: 'iron scarf',
  revenant: 'red tower',
  rot: 'lime fumes',
  polter: 'purple horn',
  fog: 'blue mask',
  lich: 'fire crown',
  boneking: 'sun crown',
  rKnight: 'red feather',
  rPriest: 'purple cross',
  rShade: 'red moon',
  woods: 'green plain',
  stalker: 'jade scarf',
  falconer: 'earth bird',
  hawkeye: 'sun mask',
  fang: 'lime fangs',
  wind: 'ice feather',
  hunterking: 'sun bird',
  silent: 'iron crossbow',
  rWoods: 'red leaves'
};
const heraldry = {
  blue: ['#213a73', '#3373df', '#8ed8ff'],
  ice: ['#26467d', '#489dd0', '#d3fdff'],
  red: ['#651f37', '#c73c43', '#ff9481'],
  purple: ['#412564', '#9352cf', '#ffabfd'],
  fire: ['#882837', '#ec5934', '#ffad8b'],
  iron: ['#212337', '#4b5574', '#a3ccdd'],
  sun: ['#914119', '#b36273', '#ffcfda'],
  earth: ['#5e3222', '#98623a', '#ebbea2'],
  green: ['#154239', '#308857', '#b8e271'],
  jade: ['#095456', '#1dbca8', '#9effd0'],
  lime: ['#365637', '#83b134', '#b1ffb5']
};
// Northland field sprites. Pixel contours are rasterized before compositing,
// so a blade keeps a crisp edge when the hand turns or the rider leans.
