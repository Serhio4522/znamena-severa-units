// Game shell: splash, animated title screen, about, pause menu, dialog transitions,
// Android back button, language switch at any time.
// Entry point: shellBoot() from main/390-boot.js. The campaign itself starts through enterCampaign().
const shellVersion = 'v6.2.0';
const shell = {
  booted: false, // the campaign was entered at least once since launch
  title: false, // title screen is on top
  splash: false,
  pause: false, // pause menu froze the game clock
  openedAt: 0, // time the overlay was opened (guards backdrop double taps)
  ghostAt: 0
};

// ---------- pixel font for the logo (7x9 cells, 2 rows above for diacritics) ----------
const pixelGlyphs = (() => {
  const g = {
    А: '..###..|.##.##.|##...##|##...##|#######|##...##|##...##|##...##|##...##',
    В: '######.|##...##|##...##|######.|##...##|##...##|##...##|##...##|######.',
    Е: '#######|##.....|##.....|######.|##.....|##.....|##.....|##.....|#######',
    З: '.#####.|##...##|.....##|..####.|.....##|.....##|.....##|##...##|.#####.',
    М: '##...##|###.###|#######|##.#.##|##...##|##...##|##...##|##...##|##...##',
    Н: '##...##|##...##|##...##|#######|##...##|##...##|##...##|##...##|##...##',
    Р: '######.|##...##|##...##|##...##|######.|##.....|##.....|##.....|##.....',
    С: '.#####.|##...##|##.....|##.....|##.....|##.....|##.....|##...##|.#####.',
    О: '.#####.|##...##|##...##|##...##|##...##|##...##|##...##|##...##|.#####.',
    Т: '#######|..###..|..###..|..###..|..###..|..###..|..###..|..###..|..###..',
    F: '#######|##.....|##.....|######.|##.....|##.....|##.....|##.....|##.....',
    N: '##...##|###..##|####.##|##.####|##..###|##...##|##...##|##...##|##...##',
    R: '######.|##...##|##...##|##...##|######.|##.##..|##..##.|##...##|##...##',
    S: '.#####.|##...##|##.....|###....|.#####.|....###|.....##|##...##|.#####.',
    V: '##...##|##...##|##...##|##...##|##...##|.##.##.|.##.##.|..###..|...#...'
  };
  const out = {};
  for (const [k, v] of Object.entries(g)) out[k] = ['.......', '.......', ...v.split('|')];
  out.Ё = ['.##.##.', '.......', ...g.Е.split('|')];
  Object.assign(out, {
    A: out.А,
    B: out.В,
    E: out.Е,
    H: out.Н,
    P: out.Р,
    C: out.С,
    O: out.О,
    T: out.Т,
    M: out.М
  });
  return out;
})();
function logoLines(text) {
  const t = String(text).toUpperCase().trim();
  if (t.length <= 9 || !t.includes(' ')) return [t];
  let best = -1;
  for (let i = 0; i < t.length; i++)
    if (t[i] === ' ' && (best < 0 || Math.abs(i - t.length / 2) < Math.abs(best - t.length / 2))) best = i;
  return [t.slice(0, best), t.slice(best + 1)];
}
// Draws the logo at 1 px per pixel. CSS scales it by an integer with image-rendering: pixelated.
function pixelLogo(text) {
  const lines = logoLines(text),
    rowH = 11,
    gap = 2,
    pad = 2;
  const width = s => [...s].reduce((w, ch) => w + (ch === ' ' ? 4 : 8), 0) - 1;
  const cw = Math.max(...lines.map(width)) + pad * 2,
    ch = lines.length * rowH + (lines.length - 1) * gap + pad * 2 + 2;
  const mask = new Uint8Array(cw * ch),
    tone = new Uint8Array(cw * ch);
  lines.forEach((line, li) => {
    let x = pad + Math.floor((cw - pad * 2 - width(line)) / 2);
    const y0 = pad + li * (rowH + gap);
    for (const c of line) {
      const glyph = pixelGlyphs[c];
      if (glyph)
        glyph.forEach((row, ry) => {
          for (let rx = 0; rx < 7; rx++)
            if (row[rx] === '#') {
              mask[(y0 + ry) * cw + x + rx] = 1;
              tone[(y0 + ry) * cw + x + rx] = ry;
            }
        });
      x += c === ' ' ? 4 : 8;
    }
  });
  const cv = document.createElement('canvas');
  cv.width = cw;
  cv.height = ch;
  const c = cv.getContext('2d');
  const near = (x, y, dy = 0) => {
    for (let j = -1; j <= 1; j++)
      for (let i = -1; i <= 1; i++) {
        const xx = x + i,
          yy = y + j - dy;
        if (xx >= 0 && yy >= 0 && xx < cw && yy < ch && mask[yy * cw + xx]) return true;
      }
    return false;
  };
  for (let y = 0; y < ch; y++)
    for (let x = 0; x < cw; x++) {
      if (mask[y * cw + x]) {
        const r = tone[y * cw + x];
        c.fillStyle = r <= 3 ? '#f1fbf8' : r <= 6 ? '#bfe9de' : r <= 8 ? '#8fd8c7' : '#72cebd';
      } else if (near(x, y)) c.fillStyle = '#142039';
      else if (near(x, y, 2)) c.fillStyle = '#070d1a';
      else continue;
      c.fillRect(x, y, 1, 1);
    }
  return cv;
}
// Heraldic banner on a pole, redrawn with a cloth wave.
function drawBanner(cv, t, look) {
  const c = cv.getContext('2d'),
    w = cv.width,
    h = cv.height;
  c.clearRect(0, 0, w, h);
  const px = (x, y, col) => {
    c.fillStyle = col;
    c.fillRect(x, y, 1, 1);
  };
  c.fillStyle = '#3b2a1c';
  c.fillRect(2, 2, 2, h - 2);
  c.fillStyle = '#6b4a2b';
  c.fillRect(2, 2, 1, h - 2);
  c.fillStyle = '#d6edeb';
  c.fillRect(1, 0, 4, 2);
  c.fillStyle = '#3b2a1c';
  c.fillRect(2, 3, w - 3, 2);
  const x0 = 5,
    cw = w - 7,
    top = 5,
    len = h - 12;
  for (let x = 0; x < cw; x++) {
    const dy = reducedMotion() ? 0 : Math.round(1.3 * Math.sin(t * 2.2 - x * 0.5) * (x / cw));
    const cut = Math.abs(x - (cw - 1) / 2) < 3.2 ? 5 - Math.round(Math.abs(x - (cw - 1) / 2) * 1.4) : 0;
    for (let y = 0; y < len - cut; y++) {
      const edge = x === 0 || x === cw - 1 || y >= len - cut - 1;
      const band = y >= 3 && y <= 4;
      let col = edge ? look.dark : band ? look.trim : look.cloth;
      if (!edge && x === 1) col = look.light;
      px(x0 + x, top + y + dy, col);
    }
    const ey = top + 9 + dy;
    for (const [ex, eyy] of look.sigil) if (ex === x) px(x0 + x, ey + eyy, look.trim);
  }
}
const bannerLooks = [
  {
    cloth: '#2c5d75',
    dark: '#142039',
    light: '#4c8ca3',
    trim: '#d6edeb',
    sigil: [
      [6, 0],
      [6, 1],
      [6, 2],
      [6, 3],
      [6, 4],
      [6, 5],
      [6, 6],
      [4, 2],
      [5, 2],
      [7, 2],
      [8, 2],
      [5, 5],
      [7, 5],
      [4, 6],
      [8, 6],
      [5, 1],
      [7, 1]
    ]
  },
  {
    cloth: '#8e3a3d',
    dark: '#2a1222',
    light: '#b8585a',
    trim: '#f6c98a',
    sigil: [
      [3, 2],
      [9, 2],
      [3, 3],
      [6, 3],
      [9, 3],
      [3, 4],
      [4, 4],
      [5, 4],
      [6, 4],
      [7, 4],
      [8, 4],
      [9, 4],
      [3, 5],
      [4, 5],
      [5, 5],
      [6, 5],
      [7, 5],
      [8, 5],
      [9, 5],
      [4, 1],
      [6, 1],
      [8, 1]
    ]
  }
];
// Seeded randomness for shell effects. Never touches Math.random (the smoke test seeds it).
let shellSeed = 7177;
const shellRand = () => (shellSeed = (Math.imul(shellSeed, 1103515245) + 12345) >>> 0) / 4294967296;

// ---------- splash ----------
function shellBoot() {
  installShell();
  applySettings();
  freezeGame(true);
  const sp = $('splash');
  if (!sp) {
    showTitle();
    return;
  }
  shell.splash = true;
  const logo = pixelLogo(localize('Знамёна Севера'));
  logo.className = 'pixelLogo';
  sp.querySelector('.splashLogo').replaceChildren(logo);
  sizeLogo(logo, 0.78, 150);
  sp.querySelector('.splashTap').textContent = localize('Коснитесь, чтобы начать');
  sp.classList.add('ready');
  sp.onclick = () => {
    if (!shell.splash) return;
    shell.splash = false;
    unlockAudio();
    haptic('tap');
    showTitle();
    sp.classList.add('gone');
    realTimeout(() => sp.remove(), 420);
  };
}
function unlockAudio() {
  try {
    AUDIO.unlock();
  } catch (e) {}
  if (window.applyAudioSettings) applyAudioSettings(SETTINGS);
}
function sizeLogo(cv, share, maxH) {
  const room = Math.min(innerWidth, $('app').clientWidth || innerWidth) * share;
  const k = Math.max(2, Math.min(Math.floor(room / cv.width), Math.floor(maxH / cv.height)));
  cv.style.width = cv.width * k + 'px';
  cv.style.height = cv.height * k + 'px';
  return k;
}

// ---------- title ----------
function hasCampaign() {
  return !!(S && !S.intro && S.army && S.army.length);
}
function showTitle() {
  shell.title = true;
  freezeGame(true);
  let t = $('title');
  if (!t) {
    t = document.createElement('section');
    t.id = 'title';
    $('app').appendChild(t);
  }
  t.className = '';
  t.hidden = false;
  renderTitle();
  titleEffects(true);
  if (window.music) music('title');
}
function renderTitle() {
  const t = $('title');
  if (!t) return;
  const save = hasCampaign(),
    canTrain = save && !B && !S.end && !S.escort22 && S.attack === -1;
  const sub = save
    ? '@@PLAYER@@ · ' + titles[S.role] + ' · ' + (S.end ? 'Поход завершён' : B ? 'Идёт бой' : 'День ' + S.day)
    : '';
  const heroes = leaders
    .map((id, k) => '<span class="tHero" style="--d:' + k * 0.37 + 's">' + icon(id, 64) + '</span>')
    .join('');
  t.innerHTML = localize(
    '<div class="tValley"><img alt="" src="valley.webp"></div><div class="tShade"></div><canvas class="tSnow"></canvas>' +
      '<div class="tTop"><button class="tIcon" aria-label="Язык" onclick="cycleLanguage()"><b>' +
      gameLang.toUpperCase() +
      '</b></button><button class="tIcon" aria-label="Звук" onclick="titleSound()">' +
      speakerIcon(SETTINGS.master > 0) +
      '</button></div>' +
      '<div class="tLogo"><canvas class="tBanner" width="20" height="46"></canvas><div class="tMark"></div><canvas class="tBanner" width="20" height="46"></canvas></div>' +
      '<div class="tCrest">' +
      shieldMark() +
      '</div><div class="tGap"></div><div class="tHeroes">' +
      heroes +
      '</div><nav class="tMenu">' +
      (save
        ? '<button class="btn main tBtn" data-act="continue" onclick="titleContinue()"><span>Продолжить</span><small>' +
          sub +
          '</small></button>'
        : '') +
      '<button class="btn tBtn' +
      (save ? '' : ' main') +
      '" data-act="new" onclick="titleNew()"><span>Новый поход</span></button>' +
      (canTrain
        ? '<button class="btn tBtn" data-act="train" onclick="titleTrain()"><span>Тренировка</span></button>'
        : '') +
      '<div class="tRow"><button class="btn tBtn" data-act="settings" onclick="openSettings(\'title\')"><span>Настройки</span></button><button class="btn tBtn" data-act="about" onclick="about()"><span>Об игре</span></button></div></nav><p class="tVer">' +
      shellVersion +
      '</p>'
  );
  const logo = pixelLogo(localize('Знамёна Севера'));
  logo.className = 'pixelLogo';
  t.querySelector('.tMark').appendChild(logo);
  const k = sizeLogo(logo, 0.6, innerHeight < 700 ? 96 : 132);
  t.querySelectorAll('.tBanner').forEach(b => {
    b.style.width = b.width * Math.max(2, k - 1) + 'px';
    b.style.height = b.height * Math.max(2, k - 1) + 'px';
  });
}
function shieldMark() {
  return (
    '<svg viewBox="0 0 15 17" width="45" height="51" shape-rendering="crispEdges" aria-hidden="true">' +
    '<path fill="#142039" d="M1 0h13v1h1v9h-1v2h-1v1h-1v1h-2v1h-1v1h-1v1h-1v-1h-1v-1h-1v-1h-2v-1h-1v-1h-1v-2h-1v-9h1z"/>' +
    '<path fill="#72cebd" d="M2 1h11v9h-1v2h-1v1h-2v1h-1v1h-1v-1h-1v-1h-2v-1h-1v-2h-1z"/>' +
    '<path fill="#a6e2d4" d="M2 1h11v2h-11z"/>' +
    '<path fill="#142039" d="M4 3h2v4h1v2h1v-2h1v-4h2v4h-1v2h-1v2h-3v-2h-1v-2h-1z"/>' +
    '</svg>'
  );
}
function speakerIcon(on) {
  return (
    '<svg viewBox="0 0 12 12" width="24" height="24" shape-rendering="crispEdges" aria-hidden="true"><path fill="#d6edeb" d="M1 4h2v4h-2zM3 4h1v-1h1v-1h1v8h-1v-1h-1v-1h-1z"/>' +
    (on
      ? '<path fill="#72cebd" d="M8 3h1v1h1v4h-1v1h-1v-1h1v-4h-1zM7 5h1v2h-1z"/>'
      : '<path fill="#ff9f8f" d="M7 4h1v1h1v-1h1v1h-1v1h1v1h-1v-1h-1v1h-1v-1h1v-1h-1z"/>') +
    '</svg>'
  );
}
let titleLoop = 0;
function titleEffects(on) {
  titleLoop++;
  if (!on) return;
  const run = titleLoop,
    t = $('title');
  const snow = t.querySelector('.tSnow'),
    flakes = [];
  let last = 0,
    wave = 0;
  function fit() {
    snow.width = Math.ceil(t.clientWidth / 3);
    snow.height = Math.ceil(t.clientHeight / 3);
  }
  fit();
  const count = reducedMotion() ? 0 : Math.round((snow.width * snow.height) / 260);
  for (let i = 0; i < count; i++)
    flakes.push({
      x: shellRand() * snow.width,
      y: shellRand() * snow.height,
      v: 3 + shellRand() * 7,
      s: shellRand() * 6.28,
      big: shellRand() < 0.18
    });
  function frame(now) {
    if (run !== titleLoop || !shell.title) return;
    const dt = Math.min(0.1, (now - last) / 1000 || 0);
    if (now - last > 33) {
      last = now;
      if (snow.width !== Math.ceil(t.clientWidth / 3)) fit();
      const c = snow.getContext('2d');
      c.clearRect(0, 0, snow.width, snow.height);
      for (const f of flakes) {
        f.y += f.v * dt * (f.big ? 1.6 : 1);
        f.s += dt;
        f.x += Math.sin(f.s * 0.9) * dt * 3 + dt * 1.5;
        if (f.y > snow.height) {
          f.y = -2;
          f.x = shellRand() * snow.width;
        }
        if (f.x > snow.width) f.x = 0;
        c.fillStyle = f.big ? '#eaf6f4' : '#a9c8cf';
        c.fillRect(Math.round(f.x), Math.round(f.y), f.big ? 2 : 1, f.big ? 2 : 1);
      }
      wave += dt;
      t.querySelectorAll('.tBanner').forEach((b, k) => drawBanner(b, wave + k * 1.7, bannerLooks[k]));
    }
    realFrame(frame);
  }
  t.querySelectorAll('.tBanner').forEach((b, k) => drawBanner(b, k * 1.7, bannerLooks[k]));
  realFrame(frame);
}
function closeTitle() {
  const t = $('title');
  shell.title = false;
  titleEffects(false);
  if (t) {
    t.classList.add('leaving');
    realTimeout(
      () => {
        if (!shell.title) t.hidden = true;
      },
      reducedMotion() ? 0 : 380
    );
  }
  freezeGame(false);
  if (window.music) music(B ? 'battle' : 'map');
}
function titleContinue() {
  if (!hasCampaign()) return;
  closeTitle();
  if (!shell.booted) {
    shell.booted = true;
    enterCampaign();
  } else resumeBattleAfterPause();
}
function titleNew() {
  if (hasCampaign() && !S.end && SETTINGS.confirm) {
    dialog(
      'Новый поход?',
      '<p class="center">Текущий поход будет потерян.</p><p class="center hint">@@PLAYER@@ · ' +
        titles[S.role] +
        ' · День ' +
        S.day +
        '</p>' +
        btn('Начать заново', 'beginNewCampaign()', 'wide danger') +
        btn('Отмена', 'hide()', 'wide'),
      true
    );
    return;
  }
  beginNewCampaign();
}
function beginNewCampaign() {
  restart();
}
function titleTrain() {
  if (!hasCampaign() || B) return;
  dropBattleTimers();
  closeTitle();
  shell.booted = true;
  redraw();
  book22();
}
// Stops everything a frozen battle left pending (used before another battle or campaign replaces it).
function dropBattleTimers() {
  clearTimeout(timer);
  hexSeq++;
  pendingCard = null;
}
function titleSound() {
  toggleSound();
  hide();
  renderTitle();
  titleEffects(true);
}
function cycleLanguage() {
  const codes = Object.keys(languageLabels);
  setSeveraLanguage(codes[(codes.indexOf(gameLang) + 1) % codes.length]);
}
function toTitle() {
  if (B && !$('battle').hidden) freezeGame(true);
  shell.title = true;
  hide();
  if (!shell.booted) shell.booted = true;
  showTitle();
}

// ---------- about ----------
function about() {
  dialog(
    'Об игре',
    '<div class="aboutHead">' +
      icon(leaders[0], 48) +
      '<div><b>Знамёна Севера V</b><small>' +
      shellVersion +
      ' · Пошаговая стратегия</small></div></div>' +
      '<p>Соберите отряд и победите барона. Срок не ограничен.</p>' +
      btn('Как играть', 'how()', 'wide') +
      '<h3 class="setHead">Авторы и лицензии</h3><div class="panel credits"><p><b>Спрайты магических эффектов</b><br><small>SpritePilot · CC0 1.0 · spritepilot.com</small></p></div>' +
      '<h3 class="setHead">Музыка и звук</h3><div class="panel credits" id="audioLicenses">' +
      (typeof audioLicenses === 'function'
        ? audioLicenses()
        : '<p><small>Список лицензий на музыку и звуки появится здесь.</small></p>') +
      '</div>' +
      btn('Назад', 'aboutBack()', 'wide')
  );
}
function aboutBack() {
  if (shell.title) hide();
  else pauseMenu();
}

// ---------- pause ----------
function pauseGame() {
  if (shell.title || travel) return;
  if (B && !$('battle').hidden) {
    freezeGame(true);
    shell.pause = true;
  }
  haptic('tap');
  pauseMenu();
}
function pauseMenu() {
  if (B && !$('battle').hidden) {
    if (!gameClock.paused) freezeGame(true);
    shell.pause = true;
    dialog(
      'Пауза',
      '<p class="center hint">' +
        home(B.i) +
        ' · Раунд ' +
        B.round +
        '</p>' +
        btn('Продолжить', 'closePause()') +
        btn('Справка по тактике', 'pauseHelp()', 'wide') +
        btn('Настройки', "openSettings('pause')", 'wide') +
        (B.mode === 'arena' ? btn('Завершить тренировку', 'closePause();leave22()', 'wide') : '') +
        btn('Главное меню', 'askTitle()', 'wide'),
      false
    );
    return;
  }
  menu();
}
function closePause() {
  hide();
}
function pauseHelp() {
  if (!B) return pauseMenu();
  dialog(
    'Тактика',
    tacticRules() +
      swapJournal(B) +
      (!canWithdraw(B) ? '<p class="dangerText">Нет безопасной земли для отступления.</p>' : '') +
      btn('Назад', 'pauseMenu()'),
    false
  );
}
function askTitle() {
  dialog(
    'Главное меню',
    '<p class="center">Прогресс сохранён. Поход можно продолжить с главного экрана.</p>' +
      btn('Выйти в меню', 'toTitle()', 'wide danger') +
      btn('Остаться', 'pauseMenu()', 'wide'),
    false
  );
}
// After a pause or the title: bring the battle loop back if nothing else holds it.
function resumeBattleAfterPause() {
  shell.pause = false;
  if (gameClock.paused && !shell.title) freezeGame(false);
  if (B && B.started && !$('battle').hidden && !locked && overlay.hidden) {
    renderBattle();
    schedule();
  }
}

// ---------- transitions ----------
function installShell() {
  if (installShell.done) return;
  installShell.done = true;
  const baseDialog = dialog,
    baseHide = hide,
    baseStart = start,
    baseCancel = cancelSetup,
    baseToggle = toggleSound;
  dialog = function (title, content, canClose = true) {
    const wasOpen = !overlay.hidden,
      same = wasOpen && lastSheet && lastSheet[0] === title,
      ghostNow = realNow() - shell.ghostAt < 60;
    baseDialog(title, content, canClose);
    const sheet = $('sheet');
    if (ghostNow) dropGhosts();
    if (!wasOpen && !ghostNow) {
      shell.openedAt = realNow();
      animateOnce(overlay, 'shellIn');
      animateOnce(sheet, 'sheetIn');
    } else if (!same) animateOnce(sheet, 'sheetSwap');
  };
  hide = function () {
    const open = !overlay.hidden;
    if (open) shell.closedAt = realNow();
    if (open && !reducedMotion()) ghostSheet();
    baseHide();
    if (shell.pause && !shell.title) resumeBattleAfterPause();
  };
  start = function (...a) {
    const oldBattle = B;
    baseStart(...a);
    if (oldBattle && !B) {
      dropBattleTimers();
      auto = locked = skill = shell.pause = false;
      $('battle').hidden = true;
    }
    if (shell.title && !S.intro) {
      shell.booted = true;
      closeTitle();
    }
  };
  cancelSetup = function () {
    if (shell.title) {
      gameLang = draft ? draft.origin : gameLang;
      hud();
      pins();
      dropGhosts();
      draft = null;
      pageLanguage();
      hide();
      renderTitle();
      titleEffects(true);
      return;
    }
    baseCancel();
  };
  toggleSound = function () {
    baseToggle();
    SETTINGS.master = sound ? SETTINGS.master || settingsDefaults.master : 0;
    saveSettings();
    if (window.applyAudioSettings) applyAudioSettings(SETTINGS);
  };
  setSeveraLanguage = shellLanguage;
  const backdrop = overlay.onclick;
  overlay.onclick = e => {
    if (realNow() - shell.openedAt < 350) return;
    backdrop(e);
  };
  // toast: animate in, and animate out with a short-lived copy
  const tst = $('toast');
  new MutationObserver(() => {
    if (!tst.hidden) animateOnce(tst, 'toastIn');
    else if (tst.textContent && !reducedMotion()) {
      const g = tst.cloneNode(true);
      g.removeAttribute('id');
      g.hidden = false;
      g.className = 'toastGhost';
      tst.after(g);
      realTimeout(() => g.remove(), 200);
    }
  }).observe(tst, { attributes: true, attributeFilter: ['hidden'] });
  document.addEventListener(
    'click',
    e => {
      if (
        e.isTrusted &&
        e.detail &&
        realNow() - shell.closedAt < 280 &&
        overlay.hidden &&
        !shell.title &&
        e.target.closest('#map, #dock, #hud') &&
        !e.target.closest('#halt')
      ) {
        e.preventDefault();
        e.stopImmediatePropagation();
        return;
      }
      if (e.target.closest && e.target.closest('button')) haptic('tap');
    },
    true
  );
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && B && !$('battle').hidden && !shell.title && overlay.hidden) pauseGame();
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') backAction();
  });
  try {
    matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', applyDisplaySettings);
  } catch (e) {}
  const app = capPlugin('App');
  if (app && app.addListener) app.addListener('backButton', backAction);
}
function animateOnce(el, cls) {
  if (!el || reducedMotion()) return;
  el.classList.remove(cls);
  void el.offsetWidth;
  el.classList.add(cls);
  realTimeout(() => el.classList.remove(cls), 320);
}
// The real overlay closes at once (game code checks overlay.hidden right after hide()).
// A copy of the sheet plays the closing animation and swallows taps meanwhile.
function ghostSheet() {
  const sheet = $('sheet');
  if (!sheet) return;
  const g = document.createElement('div');
  g.className = 'overlayGhost';
  g.dataset.muster = overlay.dataset.muster || '0';
  const fresh = document.createElement('section');
  fresh.className = sheet.className;
  fresh.id = 'sheet';
  fresh.setAttribute('role', 'dialog');
  sheet.removeAttribute('id');
  sheet.querySelectorAll('[id]').forEach(n => n.removeAttribute('id'));
  sheet.querySelectorAll('[onclick]').forEach(n => n.removeAttribute('onclick'));
  sheet.replaceWith(fresh);
  g.appendChild(sheet);
  g.addEventListener('click', e => e.stopPropagation(), true);
  overlay.after(g);
  shell.ghostAt = realNow();
  realTimeout(() => g.remove(), 200);
}
function dropGhosts() {
  document.querySelectorAll('.overlayGhost').forEach(g => g.remove());
}

// ---------- back button ----------
function backAction() {
  if (shell.splash) return $('splash').onclick();
  if (!overlay.hidden) {
    const sheet = $('sheet'),
      act =
        sheet.querySelector('[data-back]') ||
        sheet.querySelector('.close') ||
        sheet.querySelector('.growthTop button');
    if (act) return act.click();
    if (draft) return cancelSetup();
    if (shell.pause) return closePause();
    const last = [...sheet.querySelectorAll('button.btn')].pop();
    if (last && /hide\(\)|resume\(\)|Назад|Back/.test(last.outerHTML + last.textContent)) return last.click();
    return;
  }
  if (shell.title) {
    dialog(
      'Выйти из игры?',
      '<p class="center">Прогресс сохранён.</p>' +
        btn('Выйти', 'exitApp()', 'wide danger') +
        btn('Остаться', 'hide()', 'wide'),
      true
    );
    return;
  }
  if (travel) return;
  pauseGame();
}
function exitApp() {
  const app = capPlugin('App');
  if (app && app.exitApp) app.exitApp();
  else hide();
}

// ---------- language at any time ----------
function shellLanguage(code) {
  if (!validLang(code)) return;
  gameLang = code;
  dropGhosts();
  pageLanguage();
  if (shell.title) (renderTitle(), titleEffects(true));
  if (typeof draft !== 'undefined' && draft) {
    hud();
    pins();
    if (!overlay.hidden) refreshPage();
    return;
  }
  persistLanguage();
  if (S && !S.intro) {
    S.lang = code;
    save();
  }
  if (S && S.army) {
    hud();
    pins();
  }
  if (B && !$('battle').hidden && !locked) renderBattle();
  if (overlay.hidden) return;
  if ($('sheet').querySelector('.settingsPage')) return openSettings(settingsFrom, true);
  if (lastSheet && !$('sheet').querySelector('canvas')) {
    const y = $('sheet').scrollTop;
    dialog(...lastSheet);
    $('sheet').scrollTop = y;
  }
}
