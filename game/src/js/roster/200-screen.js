function rosterScreen() {
  if (!active() || !S.army.length) return;
  let slots = rosterSlots(),
    fort = slots.length > 16,
    bag = gearSlot >= 0;
  if (!rosterFocus || !slots.includes(rosterFocus)) rosterFocus = S.army[0];
  let u = rosterFocus;
  pickedPlace = slots.indexOf(u);
  let d = D(u),
    v = fighter(u, 0),
    props = traits(v),
    gear = belongings(u),
    pack = stash();
  clearCardDrag();
  overlay.dataset.muster = '1';
  overlay.hidden = false;
  let width = overlay.clientWidth || window.innerWidth || 360,
    height = overlay.clientHeight || window.innerHeight || 720;
  let W = 360,
    H = Math.min(980, Math.max(526, Math.round((height / width) * W)));
  let clicks = [],
    pic = document.createElement('canvas');
  pic.width = W * 3;
  pic.height = H * 3;
  let c = pic.getContext('2d', { willReadFrequently: true });
  c.scale(3, 3);
  c.imageSmoothingEnabled = false;
  const ivory = '#f3f5ea',
    frost = '#c1d9dc',
    mint = '#99edd4',
    dim = '#90adba',
    base = '#0b1c25',
    line = '#34505b';
  const compact = H < 655;
  function grad(x, y, h, a, b) {
    let g = c.createLinearGradient(x, y, x, y + h);
    g.addColorStop(0, a);
    g.addColorStop(1, b);
    return g;
  }
  function box(x, y, w, h, r, border, fill, n = 1) {
    r = Math.min(w / 2, h / 2, r);
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
    if (fill) {
      c.fillStyle = fill;
      c.fill();
    }
    if (border) {
      c.strokeStyle = border;
      c.lineWidth = n;
      c.stroke();
    }
  }
  function stroke(pts, color, t = 1) {
    c.beginPath();
    pts.forEach(([x, y], j) => (j ? c.lineTo(x, y) : c.moveTo(x, y)));
    c.strokeStyle = color;
    c.lineWidth = t;
    c.lineCap = c.lineJoin = 'round';
    c.stroke();
  }
  function tx(t, x, y, size, color = ivory, max = 340, align = 'left', bold = true, font = 'sans-serif') {
    let s = String(localize(String(t)));
    c.font = (bold ? 'bold ' : '') + size + 'px ' + font;
    c.textAlign = align;
    c.textBaseline = 'middle';
    c.fillStyle = color;
    if (c.measureText(s).width > max * 1.28) {
      while (s.length && c.measureText(s + '…').width > max * 1.24) s = s.slice(0, -1);
      s += '…';
    }
    c.fillText(s, x, y + 0.5, max);
  }
  function hit(x, y, w, h, label, fn, extra = '') {
    clicks.push(
      '<button ' +
        extra +
        ' style="left:' +
        (x / W) * 100 +
        '%;top:' +
        (y / H) * 100 +
        '%;width:' +
        (w / W) * 100 +
        '%;height:' +
        (h / H) * 100 +
        '%" aria-label="' +
        label +
        '" onclick="' +
        fn +
        '"></button>'
    );
  }
  function actorPic(a, x, y, n) {
    sprite(null, 0, a.id);
    c.imageSmoothingEnabled = false;
    c.drawImage(portraits[a.id], Math.round(x - n / 2), Math.round(y - n / 2), n, n);
  }
  function ico(key, x, y, n = 15) {
    glyph(key);
    if (hexIcons[key]) c.drawImage(hexIcons[key], x - n / 2, y - n / 2, n, n);
  }
  function rhombus(x, y, r, col) {
    c.beginPath();
    c.moveTo(x - r, y);
    c.lineTo(x, y - r);
    c.lineTo(x + r, y);
    c.lineTo(x, y + r);
    c.closePath();
    c.fillStyle = col;
    c.fill();
  }
  function relic(id, x, y, n) {
    if (!relics[id]) return;
    c.save();
    c.imageSmoothingEnabled = false;
    c.shadowBlur = 5;
    c.shadowColor = '#030b1bcc';
    c.shadowOffsetY = 2;
    c.drawImage(relicArt(id), x - n / 2, y - n / 2, n, n);
    c.restore();
  }
  let itemPatches = {};
  function stashPatch(key, x, y, w, h) {
    let x0 = Math.floor(x * 3),
      y0 = Math.floor(y * 3);
    itemPatches[key] = {
      x: x0,
      y: y0,
      pixels: c.getImageData(x0, y0, Math.ceil(w * 3) + 1, Math.ceil(h * 3) + 1)
    };
  }
  function rowMark(i, x, y, s, alpha = 0.29) {
    c.save();
    c.translate(x, y);
    c.scale(s / 32, s / 32);
    c.globalAlpha = alpha;
    let color = i < 2 ? '#b4d7f0' : i < 4 ? '#9dddd1' : '#c8c0ea';
    let l = (...a) => stroke(a, color, 2.1);
    if (i === 0) {
      for (let q of [-1, 1]) {
        c.save();
        c.scale(q, 1);
        l([-12, 12], [-5, 5], [9, -11], [13, -13], [11, -8], [-5, 6]);
        l([-12, 3], [-3, 12]);
        l([-13, 11], [-11, 13]);
        c.restore();
      }
    } else if (i === 1) {
      l([-12, -8], [-4, -11], [4, -8], [4, 2], [2, 7], [-4, 12], [-10, 7], [-12, 2], [-12, -8]);
      l([-4, -7], [-4, 7]);
      for (let a of [7, 12]) {
        l([a - 1, 8], [a + 1, -11]);
        l([a - 1, -7], [a + 1, -11], [a + 3, -6]);
        l([a - 3, 4], [a - 1, 8], [a + 1, 5]);
      }
    } else if (i < 4) {
      l([-14, 10], [3, -13]);
      l([14, 10], [-3, -13]);
      l([-14, 10], [14, 10]);
      l([-5, 10], [0, -1], [5, 10]);
    } else {
      l(
        [-11, 11],
        [-11, -11],
        [-6, -11],
        [-6, -6],
        [-2, -6],
        [-2, -11],
        [2, -11],
        [2, -6],
        [6, -6],
        [6, -11],
        [11, -11],
        [11, 11],
        [-11, 11]
      );
      l([-3, 11], [-3, 5], [0, 2], [3, 5], [3, 11]);
    }
    c.restore();
  }
  function health(a, x, y, w, h = 4) {
    box(x, y, w, h, h / 2, null, '#071720');
    let f = a.hp / maxhp(a);
    if (f > 0) box(x, y, Math.max(2, w * f), h, h / 2, null, f < 0.28 ? '#ea9085' : '#73d3b1');
  }
  function section(str, right, y, col = mint) {
    let n = localize(str);
    tx(str, 12, y, 12.5, col, 151);
    let end = Math.min(170, 20 + c.measureText(n).width);
    tx(right, 348, y, 11.8, frost, 145, 'right');
    let edge = Math.max(192, 339 - c.measureText(localize(String(right))).width);
    stroke(
      [
        [end, y],
        [edge, y]
      ],
      line
    );
    rhombus(end + 1, y, 2.3, col);
  }
  const cut = Math.max(269, Math.round(H * 0.435)),
    split = 209,
    mid = 105,
    R = 281,
    top = 43;
  let rects = [];
  box(0, 0, W, H, 0, null, grad(0, 0, H, '#162f3a', '#0b1c25'));
  box(0, 0, W, top, 0, null, '#0e242e');
  tx('Отряд', 12, 21, 22, ivory, 76, 'left', true, 'serif');
  if (hasInfirmary()) {
    let hurt = slots.some(wounds);
    box(94, 5, 83, 33, 7, hurt ? '#74cdb2' : '#486671', hurt ? '#214f49' : '#1a3740');
    stroke(
      [
        [101, 21],
        [111, 21]
      ],
      mint,
      2.4
    );
    stroke(
      [
        [106, 16],
        [106, 26]
      ],
      mint,
      2.4
    );
    tx('Лечение', 143, 21, 12, hurt ? mint : frost, 56, 'center');
    hit(92, 1, 87, 41, 'Лечение', 'infirmary()');
  } else tx(where(), 100, 21, 11.8, frost, 70, 'left', false);
  tx(S.gold + ' м.', 231, 21, 12.2, ivory, 51, 'right');
  tx(sign(net()), 236, 21, 11.6, net() < 0 ? '#f6a195' : mint, 32);
  for (let j = 0; j < 3; j++) box(283 + j * 6, 19, 3.8, 3.8, 2, null, frost);
  hit(269, 0, 45, 42, 'Действия', 'squadTools()');
  stroke(
    [
      [329, 15],
      [341, 27]
    ],
    frost,
    2
  );
  stroke(
    [
      [341, 15],
      [329, 27]
    ],
    frost,
    2
  );
  hit(315, 0, 45, 42, 'Закрыть', 'hide()');
  stroke(
    [
      [0, top],
      [W, top]
    ],
    line
  );
  box(0, top + 1, split, cut - top - 1, 0, null, grad(0, top, cut - top, '#1a3943', '#102731'));
  stroke(
    [
      [split, top],
      [split, cut]
    ],
    '#395a61',
    1
  );
  let tabH = 41;
  let offer = recruitsHere().length;
  if (offerId && !recruitsHere().includes(offerId)) offerId = null;
  let recruiting = !!offerId;
  let tabs = offer
    ? [
        ['Наём', 'hire()', 56, recruiting],
        ['Развитие', 'showParty()', 74, !bag && !recruiting],
        ['Инвентарь', 'openBag()', 79, bag]
      ]
    : [
        ['Развитие', 'showParty()', 101, !bag],
        ['Инвентарь', 'openBag()', 107, bag]
      ];
  let left = 0;
  for (let [tab, act, w, on] of tabs) {
    let cx = left + w / 2;
    tx(tab, cx, top + tabH / 2, offer ? 11.8 : 13.3, on ? mint : dim, w - 6, 'center');
    if (on) {
      box(left + 2, top + 3, w - 4, tabH - 5, 6, null, '#83decd11');
      stroke(
        [
          [left + 6, top + tabH - 2],
          [left + w - 6, top + tabH - 2]
        ],
        mint,
        1.9
      );
      rhombus(cx, top + tabH - 2, 3, mint);
    }
    hit(left, top + 1, w, tabH - 1, tab, act, 'aria-pressed="' + on + '"');
    left += w;
  }
  let y0 = top + tabH + 6,
    bottom = cut - 7,
    space = bottom - y0;
  function radiance(x, y, r, inner) {
    let g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, inner);
    g.addColorStop(1, '#73ffe000');
    c.fillStyle = g;
    c.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  let window22 = null;
  function portrait() {
    let showItem =
      bag && bagChoice < 16 && (bagChoice === -2 ? !!relics[gear[gearSlot]] : !!relics[bagChoice]);
    const cx = R + 3,
      sy = top + 13,
      by = cut - (showItem ? 76 : 40),
      statY = by - 12,
      py = statY - 20;
    box(split + 1, top + 1, 150, cut - top - 1, 0, null, grad(split, top, cut - top, '#244551', '#122833'));
    c.save();
    c.clip();
    radiance(cx, (sy + py) / 2, 80, '#8bdac155');
    let foot = py - 7;
    for (let n = 0; n < 3; n++) {
      c.fillStyle = ['#365861', '#294955', '#183847'][n];
      for (let j = 0; j < 6; j++) {
        let x = split + j * 33 + 8 * n;
        c.beginPath();
        c.moveTo(x - 45, foot);
        c.lineTo(x, foot - (foot - sy) * (0.47 - 0.12 * n + 0.055 * ((n + j * 7) % 4)));
        c.lineTo(x + 53, foot);
        c.fill();
      }
    }
    for (let j = 0; j < 14; j++) {
      let x = split + 6 + j * 11,
        s = (5 + ((j * 7) % 12)) * (0.68 + Math.abs(cx - x) / 104);
      c.fillStyle = '#122e39';
      for (let k = 0; k < 3; k++) {
        let y = foot - k * s * 0.48;
        c.beginPath();
        c.moveTo(x - s * 0.56, y);
        c.lineTo(x, y - s * 1.35);
        c.lineTo(x + s * 0.56, y);
        c.fill();
      }
    }
    c.restore();
    tx(rankName(u), cx, sy, 16, ivory, 136, 'center', true, 'serif');
    tx(
      (d.lead ? d.name + ' · ' : '') + u.xp + ' оп. · ' + upkeep(u) + ' м/д',
      cx,
      sy + 17,
      10.8,
      frost,
      136,
      'center',
      false
    );
    let size = Math.min(gear.some(i => relics[i]) ? 96 : 116, foot - sy - 24);
    let center = foot - size / 2 - Math.max(0, foot - sy - 24 - size) * 0.34;
    c.save();
    c.beginPath();
    c.ellipse(cx, center + size * 0.43, size * 0.43, 5, 0, 0, Math.PI * 2);
    c.fillStyle = '#06182099';
    c.fill();
    c.restore();
    if (size > 0 && !rosterPrompt) {
      let x = Math.floor(3 * (cx - size / 2 - 3)),
        y = Math.floor(3 * Math.max(sy + 24, center - size / 2 - 5));
      let w = Math.ceil(3 * (size + 6)),
        h = Math.max(1, Math.floor(3 * Math.min(foot - 6, center + size / 2 + 3)) - y);
      let back = document.createElement('canvas');
      back.width = w;
      back.height = h;
      back.getContext('2d').drawImage(pic, x, y, w, h, 0, 0, w, h);
      window22 = { back, x, y, w, h, cx, center, size, masks: [] };
      if (d.skill && !relics[gear[1]]) window22.masks.push([331, sy + 32, 20, 20]);
    }
    actorPic(u, cx, center, size);
    if (d.skill && !relics[gear[1]]) ico(d.skill, 341, sy + 42, 18);
    box(232, py - 13, 104, 15, 7, null, '#0d2029d9');
    tx(u.hp + ' / ' + maxhp(u), cx, py - 6, 11.4, ivory, 98, 'center');
    health(u, 222, py + 4, 124, 4);
    let gearLabel = gear.filter(k => relics[k]).length + '/4';
    let stats = [
      [damageClass(v), v.atk],
      ['plate', v.armor],
      ['ward', props.ward],
      ['speed', v.ini]
    ];
    stats.forEach(([key, num], j) => {
      let x = 215 + j * 35;
      ico(key, x + 7, statY, 14);
      tx(num, x + 15, statY, 11.5, brewBoost(u, [1, 2, 4, 3][j]) ? mint : ivory, 19);
    });
    let bounds = by - top - 1;
    hit(
      211,
      top,
      149,
      bounds,
      'Сведения · ' + rankName(u),
      'partyInfo(' + pickedPlace + ')',
      'data-gear-target="portrait" class="heroDrop"'
    );
    let edge = compact ? 28 : 32,
      start = sy + 27,
      last = foot - edge + 2;
    for (let i = 0; i < 4; i++) {
      let id = gear[i];
      if (!relics[id]) continue;
      let x = i % 2 ? 356 - edge : 214,
        y = i > 1 ? Math.max(start + edge + 1, last) : start;
      let key = 'w' + i;
      if (window22) window22.masks.push([x - 1, y - 1, edge + 2, edge + 2]);
      stashPatch(key, x - 1, y - 1, edge + 2, edge + 2);
      box(x, y, edge, edge, 7, bag && bagChoice === -2 && gearSlot === i ? mint : '#627c88', '#0c2032ed');
      relic(id, x + edge / 2, y + edge / 2, edge - 3);
      hit(
        x,
        y,
        edge,
        edge,
        relics[id][0] + ' · Надето',
        'wornInfo(' + i + ')',
        'class="packToken" data-item="' + id + '" data-worn="' + i + '" data-gear-target="portrait"'
      );
    }
    if (bag && bagChoice !== -2 && [17, 18, 19].some(i => infused(u, i)) && !showItem) {
      let activeIds = [17, 18, 19].filter(i => infused(u, i));
      if (activeIds.length) {
        tx('До рассвета', 218, by + 10, 11.5, mint, 79);
        activeIds.forEach((a, i) => relic(a, 346 - 18 * i, by + 10, 18));
      } else tx('Перетащите на бойца', cx, by + 10, 11.5, mint, 136, 'center');
    } else if (showItem) {
      let id = bagChoice === -2 ? gear[gearSlot] : bagChoice,
        r = relics[id],
        equipped = bagChoice === -2;
      let can = equipped || (!gear.includes(id) && gear.includes(null)),
        label = equipped
          ? 'Снять'
          : gear.includes(id)
            ? 'Такой предмет уже надет'
            : can
              ? 'Надеть'
              : 'Сначала снимите предмет';
      tx(r[0], cx, by + 7, 12.4, ivory, 137, 'center');
      let bonuses = r
        .slice(1, 5)
        .map((n, j) => [n, stats[[0, 1, 3, 2][j]][0]])
        .filter(([n]) => n);
      bonuses.forEach(([n, k], j) => {
        let x = cx - 17 + (j - (bonuses.length - 1) / 2) * 42;
        ico(k, x + 6, by + 23, 12);
        tx('+' + n, x + 14, by + 23, 11, mint, 21);
      });
      box(216, by + 33, 137, cut - by - 38, 6, can ? mint : line, can ? '#88dec6' : '#203745');
      tx(label, cx, by + 33 + (cut - by - 38) / 2, can ? 13 : 11, can ? base : frost, 131, 'center');
      if (can)
        hit(215, by + 31, 139, cut - by - 32, label, equipped ? 'setGear(null)' : 'takeFromPack(' + id + ')');
    } else {
      tx(
        bag && !gear.some(id => relics[id]) ? 'Перетащите на бойца' : 'Снаряжение · ' + gearLabel,
        cx,
        by + 18,
        11.8,
        mint,
        136,
        'center'
      );
      hit(211, by, 149, cut - by, 'Инвентарь', 'openBag()');
    }
  }
  portrait();
  if (recruiting) {
    let pool = recruitsHere(),
      id = offerId,
      draftUnit = unit(id),
      z = jobs[id],
      cost = stock[id],
      ok = roomForRecruit() && S.gold >= cost;
    let gap = 5,
      cw = Math.min(91, (194 - (pool.length - 1) * gap) / pool.length),
      bh = Math.max(54, Math.min(96, space * 0.448));
    pool.forEach((key, j) => {
      let cx = mid + (j - (pool.length - 1) / 2) * (cw + gap),
        x = cx - cw / 2,
        chosen = key === id;
      box(
        x,
        y0,
        cw,
        bh,
        7,
        chosen ? mint : line,
        grad(x, y0, bh, chosen ? '#27594f' : '#274654', '#112735'),
        chosen ? 1.6 : 1
      );
      let h = Math.min(cw - 4, bh - 19);
      actorPic(jobs[key], cx, y0 + (bh - 18) / 2, h);
      tx(
        jobs[key].name,
        cx,
        y0 + bh - 11,
        pool.length === 3 ? 10.6 : 12,
        chosen ? mint : ivory,
        cw - 5,
        'center'
      );
      hit(x, y0, cw, bh, jobs[key].name, "hire('" + key + "')", 'aria-pressed="' + chosen + '"');
    });
    let ah = compact ? 33 : 39,
      ay = bottom - ah,
      cy = (ay + y0 + bh) / 2;
    let stats = [
      ['health', draftUnit.hp],
      [damageClass(draftUnit), z.pow],
      ['plate', z.def],
      ['speed', z.ini],
      ['scope', reachLabel(z)]
    ];
    stats.forEach(([key, num], j) => {
      let x = 10 + j * 39;
      ico(key, x + 7, cy - 8, 14);
      tx(num, x + 17, cy - 8, 11.5, ivory, 21);
    });
    tx(
      (S.army.length < 8 ? 'В строй' : 'В резерв') +
        ' · ' +
        z.wage +
        ' м/д' +
        (z.trade ? ' · Торговля +' + z.trade : ''),
      mid,
      cy + 9,
      11.6,
      frost,
      186,
      'center',
      false
    );
    box(10, ay, 189, ah, 7, ok ? mint : line, ok ? '#87dfc6' : '#17313a');
    let label = (ok ? 'Нанять' : roomForRecruit() ? 'Не хватает монет' : 'Нет мест') + ' · ' + cost + ' м.';
    tx(label, mid, ay + ah / 2, 13.7, ok ? base : dim, 177, 'center');
    if (ok) hit(10, ay, 189, ah, label, "buy('" + id + "')");
  } else if (!bag && branchFocus?.u === u && d.next[branchFocus.j]) {
    let j = branchFocus.j,
      e = d.next[j],
      z = jobs[e.to],
      future = { ...u, id: e.to, hp: afterPromotion(u, e.to) },
      next = fighter(future, 0),
      stats = traits(next);
    let ok = u.xp >= e.xp && suits(S.role, e.to),
      hh = Math.min(78, Math.round(space * 0.3)),
      cy = y0 + hh / 2;
    radiance(39, cy, hh * 0.55, '#8bdac155');
    actorPic(z, 39, cy, Math.min(69, hh));
    tx(z.name, 71, cy - 16, 14, ivory, 129);
    tx(future.hp + ' / ' + maxhp(future) + ' ОЗ', 71, cy, 12, mint, 128);
    tx(upkeep(u, z) + ' м/д · ' + sign(net() + upkeep(u) - upkeep(u, z)), 71, cy + 16, 11.7, frost, 127);
    let row = y0 + hh + 11;
    [
      [damageClass(next), next.atk],
      ['plate', next.armor],
      ['ward', stats.ward],
      ['speed', next.ini],
      ['scope', reachLabel(z)]
    ].forEach(([key, num], i) => {
      let x = 9 + i * 39;
      ico(key, x + 7, row, 14);
      tx(num, x + 16, row, 12, ivory, 21);
    });
    let ay = bottom - 32;
    if (z.skill) ico(z.skill, 20, row + 22, 17);
    tx(skillName(z.skill), z.skill ? 34 : 10, row + 22, 12.5, mint, 161);
    let desc = z.skill ? abilities[z.skill][1] : '',
      lines = [],
      s = '';
    c.font = '11px sans-serif';
    for (let w of localize(desc).split(' ')) {
      if (c.measureText(s + ' ' + w).width > 188) {
        lines.push(s);
        s = '';
      }
      s += (s ? ' ' : '') + w;
    }
    if (s) lines.push(s);
    let availableH = ay - 19 - (row + 34),
      lh = Math.min(13, availableH / Math.max(1, lines.length));
    if (lh >= 9)
      lines.forEach((v, i) => tx(v, 10, row + 34 + lh * (i + 0.47), lh * 0.88, frost, 188, 'left', false));
    else if (z.skill) tx(briefSkill[z.skill], 10, row + 41, 11.3, frost, 188, 'left', false);
    tx(u.xp + ' / ' + e.xp + ' оп.', 10, ay - 10, 11.7, u.xp >= e.xp ? mint : '#ff9d93', 89);
    tx('+30% ОЗ', 200, ay - 10, 11.7, mint, 103, 'right');
    box(8, ay, 63, 32, 6, line, '#27424c');
    tx('Назад', 39, ay + 16, 12, ivory, 58, 'center');
    hit(7, ay, 65, 33, 'Назад', 'showParty()');
    let action = ok ? 'Улучшить' : u.xp < e.xp ? 'Не хватает опыта' : 'Недоступно';
    box(76, ay, 125, 32, 6, ok ? mint : line, ok ? mint : '#19313a');
    tx(action, 138, ay + 16, 12.5, ok ? base : dim, 118, 'center');
    if (ok) hit(75, ay, 127, 33, action, 'upgrade(' + (100 + pickedPlace) + ',' + j + ')');
  } else if (!bag) {
    let edges = u.study ? [{ to: u.study.to }] : d.next,
      nn = edges.length;
    let bh = Math.min(125, Math.floor(space * 0.522)),
      bw = nn === 1 ? 98 : nn === 2 ? 86 : 62;
    let rootSize = Math.min(64, Math.floor(space * 0.252)),
      origin = bottom - 17 - rootSize / 2;
    let branchEnd = y0 + bh,
      rootY = origin - rootSize / 2;
    if (!nn) {
      tx(u.mastery ? 'Мастерство достигнуто' : 'Мастерство', mid, y0 + space * 0.22, 14, mint, 187, 'center');
      rhombus(mid, y0 + space * 0.37, 4, '#649a95');
      stroke(
        [
          [48, y0 + space * 0.37],
          [92, y0 + space * 0.37]
        ],
        line
      );
      stroke(
        [
          [118, y0 + space * 0.37],
          [162, y0 + space * 0.37]
        ],
        line
      );
    }
    edges.forEach((e, j) => {
      let cx = mid + (j - (nn - 1) / 2) * (bw + (nn === 3 ? 5 : 10)),
        x = cx - bw / 2,
        z = jobs[e.to],
        ok = !u.study && suits(S.role, e.to) && e.xp <= u.xp;
      let color = ok ? mint : '#82a6b0',
        baseY = rootY - 2,
        tip = branchEnd + 4;
      if (cx === mid)
        stroke(
          [
            [mid, baseY],
            [mid, tip]
          ],
          color,
          1.6
        );
      else {
        c.beginPath();
        c.moveTo(mid, baseY);
        c.bezierCurveTo(mid, baseY - (baseY - tip) * 0.55, cx, tip + (baseY - tip) * 0.65, cx, tip);
        c.strokeStyle = color;
        c.lineWidth = 1.65;
        c.stroke();
      }
      stroke(
        [
          [cx - 3.6, tip + 4],
          [cx, tip],
          [cx + 3.6, tip + 4]
        ],
        color,
        1.7
      );
      box(
        x,
        y0,
        bw,
        bh,
        7,
        ok ? '#73d3ac' : '#4b6a78',
        grad(x, y0, bh, ok ? '#285b51' : '#274654', '#112735'),
        ok ? 1.5 : 1
      );
      let h = Math.min(bw - 4, bh - 45);
      actorPic(z, cx, y0 + (bh - 44) / 2, h);
      let nx = fighter({ ...u, id: z.id }, 0),
        sy = branchEnd - 35;
      if (z.skill) ico(z.skill, x + 10, y0 + 11, 15);
      ico(damageClass(nx), cx - 22, sy, 12);
      tx(nx.atk, cx - 15, sy, 11.4, ivory, 16);
      ico('scope', cx + 9, sy, 12);
      tx(reachLabel(z), cx + 16, sy, 11.4, mint, 13);
      if (ok) rhombus(x + bw - 6, y0 + 6, 3, mint);
      tx(z.name, cx, branchEnd - 21, nn === 3 ? 10.4 : 11.8, ivory, bw - 5, 'center');
      tx(
        u.study ? 'До дня ' + u.study.ready : e.xp + ' оп.',
        cx,
        branchEnd - 8,
        nn === 3 ? 9.5 : 10.8,
        ok ? mint : frost,
        bw - 4,
        'center',
        false
      );
      if (!u.study) hit(x, y0, bw, bh, z.name + ' · ' + e.xp + ' оп.', 'viewBranch(' + j + ')');
    });
    radiance(mid, origin, rootSize * 0.75, '#80dbc737');
    box(
      mid - rootSize / 2,
      rootY,
      rootSize,
      rootSize,
      8,
      '#75bca8',
      grad(mid, rootY, rootSize, '#224947', '#112d33'),
      1.3
    );
    actorPic(u, mid, origin, rootSize - 3);
    box(4, origin - 16, 65, 32, 6, line, '#27424c');
    tx(nn ? 'Ветки развития' : 'Мастерство', 36, origin, 11, mint, 61, 'center');
    hit(4, origin - 16, 65, 32, 'Ветки развития', 'branches(' + (100 + pickedPlace) + ')');
    tx(u.study ? 'Обучение идёт' : d.name, mid, bottom - 5, 11.9, mint, 188, 'center');
    hit(
      mid - rootSize / 2,
      rootY,
      rootSize,
      rootSize + 14,
      'Сведения · ' + d.name,
      'partyInfo(' + pickedPlace + ')'
    );
  } else {
    let switchY = bottom - 30,
      items = layoutPack();

    let id0 = bagChoice === -2 ? gear[gearSlot] : bagChoice;
    let focus = relics[id0],
      potion = id0 >= 16;
    let toss = focus && bagChoice >= 0;
    let centerLabel = toss ? 84 : mid;
    tx(
      focus ? focus[0] : 'Перетащите на бойца',
      centerLabel,
      switchY + (potion ? 7 : 15),
      13,
      focus ? focus[5] : frost,
      toss ? 150 : 190,
      'center'
    );
    if (potion)
      tx(
        uses18[id0 - 16] + (id0 === 16 ? '' : ' · До рассвета'),
        centerLabel,
        switchY + 22,
        10.8,
        ivory,
        toss ? 150 : 193,
        'center',
        false
      );
    if (toss) {
      box(163, switchY, 38, 30, 6, '#935f60', '#392d36');
      stroke(
        [
          [175, switchY + 11],
          [176, switchY + 23],
          [188, switchY + 23],
          [189, switchY + 11]
        ],
        '#ffb6a8',
        1.6
      );
      stroke(
        [
          [173, switchY + 8],
          [191, switchY + 8]
        ],
        '#ffb6a8',
        1.6
      );
      stroke(
        [
          [179, switchY + 5],
          [185, switchY + 5]
        ],
        '#ffb6a8',
        1.6
      );
      hit(162, switchY, 40, 31, 'Выбросить', 'inspectDiscard(' + id0 + ')');
    }
    let usable = space - 33;
    let dy = Math.min(52, usable / 4),
      dx = 49,
      sz = Math.min(dy - 5, 44),
      yy = y0 + (usable - 4 * dy) / 2;

    for (let j = 0; j < 16; j++) {
      let cell = j,
        id = items[cell],
        rd = relics[id],
        x = 9 + (j % 4) * dx,
        y = yy + (j >> 2) * dy,
        cy = y + (dy - 4) / 2,
        on = bagChoice === id;
      box(x, y, 44, dy - 4, 6, '#35505a', '#0d232e');
      if (!rd) {
        rhombus(x + 22, cy, 2.1, '#29414c');
        hit(
          x - 2,
          y,
          48,
          dy,
          'Свободно · ' + (j + 1),
          'openBag()',
          'class="bagDrop" data-gear-target="pack" data-cell="' + cell + '"'
        );
        continue;
      }
      stashPatch('b' + id, x - 1, y - 1, 46, dy - 2);
      box(x, y, 44, dy - 4, 6, on ? mint : '#456272', grad(x, y, dy, rd[5] + '44', '#112535'), on ? 1.8 : 1);
      relic(id, x + 22, cy, sz);
      let count = id >= 16 ? flasks()[id - 16] : pack.filter(t => t === id).length;
      if (count > 1) {
        box(x + 28, y + dy - 18, 15, 13, 4, null, base);
        tx(count, x + 35, y + dy - 11, 10, mint, 14, 'center');
      }
      hit(
        x - 2,
        y,
        48,
        dy,
        rd[0],
        'pickRelic(' + id + ')',
        'class="packToken" data-item="' +
          id +
          '" data-worn="-1" data-cell="' +
          cell +
          '" data-gear-target="pack" aria-pressed="' +
          on +
          '"'
      );
    }
  }
  stroke(
    [
      [0, cut],
      [W, cut]
    ],
    '#476571'
  );
  let sections = fort ? 3 : 2,
    head = compact ? 19 : 24,
    y = cut + 1,
    step = (H - y - 6 - sections * head) / (2 * sections);
  function seatAt(i, x, y, w, h, t) {
    let row = i >> 2,
      sel = !!t && i === pickedPlace;
    box(
      x,
      y,
      w,
      h,
      7,
      sel ? mint : t ? '#496673' : '#2c4955',
      sel ? '#27554f' : t ? grad(x, y, h, '#274553', '#182e3c') : '#0d222c',
      sel ? 1.9 : 0.9
    );
    if (!t) {
      rowMark(row, x + w / 2, y + h / 2, Math.min(30, h * 0.56), 0.17);
      return;
    }
    let names = h >= 61,
      sz = Math.min(74, h - (names ? 20 : 8));
    actorPic(t, x + w / 2, y + (h - (names ? 17 : 5)) / 2, sz);
    if (names) tx(rankName(t), x + w / 2, y + h - 15, 11.6, sel ? mint : ivory, w - 6, 'center');
    health(t, x + 6, y + h - 6, w - 12, 3);
    if (D(t).skill) ico(D(t).skill, x + w - 10, y + 10, 14);
    if (t.study || available(t)) tx(t.study ? '◷' : '↑', x + 9, y + 10, 14, mint, 14, 'center');
  }
  for (let j = 0; j < sections; j++) {
    let group = groups()[j],
      label = ['В строю', 'Лагерь', 'Гарнизон'][j];
    section(
      label + ' · ' + group.length + '/8',
      j === 2 ? home(S.pos) : '',
      y + head / 2,
      j === 2 ? '#c1bee9' : j === 0 ? '#b8dafa' : mint
    );
    y += head;
    for (let m = 0; m < 2; m++) {
      for (let k = 0; k < 4; k++) {
        let i = j * 8 + m * 4 + k,
          t = slots[i],
          x = 9 + 87 * k,
          w = 81,
          h = step - 4,
          sel = i === pickedPlace;
        rects[i] = [x, y, w, h];
        seatAt(i, x, y, w, h, t);
        let tag =
          'class="seat ' +
          (t ? 'filled' : 'vacant') +
          (sel ? ' chosen' : '') +
          '" data-place="' +
          i +
          '" aria-pressed="' +
          sel +
          '"';
        hit(
          x,
          y,
          w,
          h,
          (t ? rankName(t) + ' ' + t.hp + '/' + maxhp(t) : 'Свободное место') +
            ' · ' +
            label +
            ' ' +
            (m + 1) +
            ' · ' +
            (k + 1),
          'tapPlace(' + i + ')',
          tag
        );
      }
      y += step;
    }
  }
  if (rosterPrompt) {
    let { u: t, p } = rosterPrompt,
      hero = t === S.army[0],
      x = 26,
      y = Math.round(H * 0.5) - 107;
    clicks.length = 0;
    box(0, 0, W, H, 0, null, '#03141cd9');
    box(x, y, 308, 214, 13, '#689097', grad(x, y, 214, '#223f4b', '#112a35'), 1.2);
    actorPic(t, 79, y + 46, 70);
    tx(rankName(t), 125, y + 29, 20, ivory, 194, 'left', true, 'serif');
    tx(D(t).name + ' · ' + t.xp + ' оп.', 125, y + 52, 13, frost, 186);
    health(t, 125, y + 68, 178, 4);
    tx(
      hero ? 'Герой остаётся в отряде' : 'Боец может перейти к врагу',
      180,
      y + 104,
      14,
      ivory,
      279,
      'center'
    );
    if (!hero) tx('Предметы вернутся в инвентарь', 180, y + 126, 12.5, frost, 278, 'center', false);
    box(40, y + 151, 134, 48, 8, line, '#264553');
    tx('Назад', 107, y + 175, 15, ivory, 116, 'center');
    hit(40, y + 151, 134, 48, 'Назад', 'closeUnitPrompt()');
    box(185, y + 151, 134, 48, 8, hero ? line : '#de8887', hero ? '#1a323d' : '#7a3845');
    tx('Распустить', 252, y + 175, 14, hero ? dim : '#ffedee', 122, 'center');
    if (!hero) hit(185, y + 151, 134, 48, 'Распустить', 'releaseHeld()');
  }
  dialog('Отряд', '<div class="rollBoard"><canvas id="rosterCanvas"></canvas>' + clicks.join('') + '</div>');
  let sheet = $('sheet');
  sheet.className = 'sheet muster';
  let out = $('rosterCanvas');
  out.width = pic.width;
  out.height = pic.height;
  let ctx = out.getContext('2d');
  ctx.drawImage(pic, 0, 0);
  animatePortrait22(out, u.id, window22);
  // Lift the actual painted card, and keep a clean snapshot until drop or cancellation.
  liftGear = g => {
    let key = g.worn >= 0 ? 'w' + g.worn : 'b' + g.item,
      patch = itemPatches[key];
    if (!patch) return;
    let ghost = document.createElement('canvas');
    ghost.width = ghost.height = 144;
    ghost.className = 'carrySeat';
    ghost.getContext('2d').drawImage(relicArt(g.item), 0, 0);
    ghost.style.width = ghost.style.height = '54px';
    ctx.putImageData(patch.pixels, patch.x, patch.y);
    return {
      ghost,
      dx: 27,
      dy: 45,
      restore() {
        ctx.drawImage(pic, 0, 0);
      }
    };
  };
  liftSeat = i => {
    if (!slots[i] || !rects[i]) return null;
    let [x, y, w, h] = rects[i],
      sx = Math.floor(3 * x) - 4,
      sy = Math.floor(3 * y) - 4,
      sw = Math.ceil(3 * w) + 9,
      sh = Math.ceil(3 * h) + 9;
    let ghost = document.createElement('canvas');
    ghost.className = 'carrySeat';
    ghost.width = sw;
    ghost.height = sh;
    ghost.getContext('2d').drawImage(pic, sx, sy, sw, sh, 0, 0, sw, sh);
    let dx = ((sw / 3) * width) / W,
      dy = ((sh / 3) * height) / H;
    ghost.style.width = dx + 'px';
    ghost.style.height = dy + 'px';
    c = ctx;
    c.save();
    c.scale(3, 3);
    c.fillStyle = grad(0, 0, H, '#162f3a', '#0b1c25');
    c.fillRect(sx / 3, sy / 3, sw / 3, sh / 3);
    seatAt(i, x, y, w, h, null);
    c.restore();
    return {
      ghost,
      dx: dx / 2,
      dy: dy * 0.77,
      restore() {
        ctx.drawImage(pic, sx, sy, sw, sh, sx, sy, sw, sh);
      }
    };
  };
}

function clearCardDrag() {
  let g = cardDrag;
  cardDrag = null;
  if (!g) return;
  clearTimeout(g.hold);
  if (g.ghost) g.ghost.remove();
  if (g.restore) g.restore();
  if (g.over) g.over.classList.remove('landing');
  g.el.classList.remove('lifting');
}
function cardUnder(x, y) {
  let el = document.elementFromPoint(x, y);
  return el && el.closest('.seat');
}
document.addEventListener(
  'pointerdown',
  e => {
    if (e.isPrimary === false || e.button > 0 || !active() || overlay.hidden) return;
    heldRosterPointer = null;
    blockedDrop = 0;
    let el =
      e.target.closest('.packToken') || e.target.closest('.seat.filled') || e.target.closest('.heroDrop');
    if (!el || rosterPrompt) return;
    clearCardDrag();
    cardDrag = {
      el,
      from: el.dataset.gearTarget === 'portrait' ? pickedPlace : Number(el.dataset.place),
      x: e.clientX,
      y: e.clientY,
      id: e.pointerId
    };
    let g = cardDrag;
    if (el.dataset.item != null) {
      Object.assign(g, { item: Number(el.dataset.item), worn: Number(el.dataset.worn), owner: rosterFocus });
    } else g.hold = setTimeout(() => rosterHold(g), 480);
    if (el.setPointerCapture)
      try {
        el.setPointerCapture(e.pointerId);
      } catch (_) {}
  },
  true
);
document.addEventListener(
  'pointermove',
  e => {
    let g = cardDrag;
    if (!g || g.id !== e.pointerId) return;
    let x = e.clientX,
      y = e.clientY;
    if (!g.ghost) {
      if (Math.hypot(x - g.x, y - g.y) < 8) return;
      clearTimeout(g.hold);
      if (g.item == null && g.el.dataset.gearTarget === 'portrait') {
        clearCardDrag();
        blockedDrop = Date.now() + 500;
        return;
      }
      if (!liftSeat) return;
      let card = g.item != null ? liftGear(g) : liftSeat(g.from);
      if (!card) return;
      Object.assign(g, card);
      document.body.appendChild(g.ghost);
      g.el.classList.add('lifting');
      closePeek();
    }
    g.ghost.style.transform = 'translate3d(' + (x - g.dx) + 'px,' + (y - g.dy) + 'px,0)';
    let over = g.item != null ? gearLanding(x, y) : cardUnder(x, y);
    if (g.over !== over) {
      if (g.over) g.over.classList.remove('landing');
      g.over = over;
      if (over) over.classList.add('landing');
    }
    if (e.cancelable) e.preventDefault();
  },
  { capture: true, passive: false }
);
document.addEventListener(
  'pointerup',
  e => {
    if (heldRosterPointer === e.pointerId) {
      heldRosterPointer = null;
      blockedDrop = Date.now() + 520;
      if (e.cancelable) e.preventDefault();
      return;
    }
    let g = cardDrag;
    if (!g || e.pointerId !== g.id) return;
    let over =
      g.ghost && (g.item != null ? gearLanding(e.clientX, e.clientY) : cardUnder(e.clientX, e.clientY));
    clearCardDrag();
    if (!g.ghost) return;
    blockedDrop = Date.now() + 550;
    if (e.cancelable) e.preventDefault();
    if (g.item != null) {
      endGearDrag(g, over);
      return;
    }
    if (over && over !== g.el && !overlay.hidden && active()) placeCard(g.from, Number(over.dataset.place));
  },
  true
);
document.addEventListener(
  'click',
  e => {
    if (Date.now() < blockedDrop && e.detail !== 0) {
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  },
  true
);
document.addEventListener(
  'pointercancel',
  e => {
    if (heldRosterPointer === e.pointerId) heldRosterPointer = null;
    if (cardDrag && e.pointerId === cardDrag.id) clearCardDrag();
  },
  true
);
window.addEventListener('blur', clearCardDrag);
document.addEventListener(
  'lostpointercapture',
  e => {
    if (cardDrag && cardDrag.id === e.pointerId) clearCardDrag();
  },
  true
);
document.addEventListener('visibilitychange', () => {
  if (document.hidden) clearCardDrag();
});
document.addEventListener(
  'contextmenu',
  e => {
    if (e.target.closest('.seat') || e.target.closest('.packToken') || e.target.closest('.heroDrop'))
      e.preventDefault();
  },
  true
);
function growthLinks(n) {
  let fingers = Array.from({ length: n }, (_, i) => '<span class="twig"><i></i></span>').join('');
  return '<div class="growthLinks" aria-hidden="true">' + fingers + '</div>';
}
function forkCards(k, u, d) {
  let choices = u.study ? [{ to: u.study.to }] : d.next;
  if (!choices.length) return '<div class="peak"><b>Мастерство достигнуто</b></div>';
  let count = choices.length;
  let cards = choices
    .map((e, n) => {
      let z = jobs[e.to],
        ok = e.xp <= u.xp && suits(S.role, e.to);
      let iconType = arcane(z) ? 'arc' : z.ranged ? 'reach' : 'basic';
      let stats =
        smallStat('health', maxhp({ id: z.id })) +
        smallStat(iconType, z.pow) +
        (phasing(z) ? smallStat('phase', phasing(z) + '%') : smallStat('plate', z.def)) +
        smallStat('speed', z.ini) +
        smallStat('scope', reachLabel(z));
      let cost = u.study
        ? '<div class="training">Обучение · до дня ' + u.study.ready + '</div>'
        : '<div class="tuition"><span class="' +
          (u.xp < e.xp ? 'shortfall' : '') +
          '">' +
          e.xp +
          ' оп.</span><span>' +
          '+30% ОЗ' +
          '</span><span>' +
          upkeep(u, z) +
          ' м/д</span></div><b class="look">Подробнее <i>›</i></b>';
      let body =
        avatar({ id: z.id }, 74) +
        '<strong>' +
        z.name +
        '</strong><div class="growthStats">' +
        stats +
        '</div>' +
        (z.skill
          ? '<div class="treeSkill">' +
            familyTag(z.id) +
            namedSkill(z.skill) +
            '<small class="brief">' +
            (briefSkill[z.skill] || '') +
            '</small></div>'
          : '') +
        cost;
      if (u.study) return '<div class="branchCard studying">' + body + '</div>';
      return (
        '<button class="branchCard ' +
        (ok ? 'can' : '') +
        '" onclick="learn(' +
        k +
        ',' +
        n +
        ')">' +
        body +
        '</button>'
      );
    })
    .join('');
  let label = u.study
    ? 'Обучение идёт'
    : new Set(choices.map(e => familyOf(e.to))).size > 1
      ? 'Выберите семью умений'
      : count > 1
        ? 'Выберите одну ветку'
        : 'Следующее улучшение';
  return (
    '<div class="growthLabel">' +
    label +
    '</div><div class="growthGraph count' +
    count +
    '" style="--paths:' +
    count +
    '"><div class="growthCards">' +
    cards +
    '</div>' +
    growthLinks(count) +
    '</div>'
  );
}
function tree(k = -1) {
  if (!active() || !S.army.length) return;
  if (k < 0 || !S.army[k]) k = Math.max(0, S.army.findIndex(available));
  let u = S.army[k],
    d = D(u),
    n = S.army.length;
  let tabs = S.army
    .map(
      (v, j) =>
        '<button aria-label="' +
        rankName(v) +
        ' · ' +
        v.xp +
        ' оп." aria-pressed="' +
        (k === j) +
        '" onclick="tree(' +
        j +
        ')">' +
        avatar(v, 38) +
        (available(v) ? '<b>↑</b>' : '') +
        '</button>'
    )
    .join('');
  let row = n > 6 ? 4 : n;
  let rail =
    n > 1
      ? '<div class="growthTabs ' +
        (n > 6 ? 'many' : '') +
        '" style="--slots:' +
        n +
        ';--narrow:' +
        row +
        '">' +
        tabs +
        '</div>'
      : '';
  let root =
    '<div class="growthRoot"><button class="origin" onclick="army()" aria-label="К отряду">' +
    avatar(u, 84) +
    '<div class="originText"><h2>' +
    d.name +
    '</h2>' +
    (d.lead ? '<div class="playerName">' + rankName(u) + '</div>' : '') +
    '<div class="resources"><b>' +
    u.xp +
    ' оп.</b></div></div></button><div class="rootStats">' +
    smallStat('health', u.hp + '/' + maxhp(u)) +
    shortStats(d) +
    '</div>' +
    (d.skill ? familyTag(d.id) + namedSkill(d.skill) : '') +
    '<div class="payLine">Жалованье за день · ' +
    upkeep(u) +
    '</div></div>';
  dialog(
    'Развитие',
    '<section class="growth">' +
      rail +
      '<div class="growthScene">' +
      forkCards(k, u, d) +
      root +
      '</div>' +
      btn('Ветки развития', 'branches(' + k + ')', 'wide') +
      '</section>'
  );
}
