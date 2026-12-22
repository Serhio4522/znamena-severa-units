// Settings screen (spec: docs/analysis/visuals-ui.md 4.5). Values live in SETTINGS (core/002-settings.js).
// openSettings(from): from = 'title' | 'pause' | 'map' decides where «Назад» leads.
let settingsFrom = 'map';
function fmtTimes(v) {
  return (gameLang === 'en' ? String(v) : String(v).replace('.', ',')) + '×';
}
function setSlider(k, title) {
  return (
    '<div class="setRow slider"><label for="set_' +
    k +
    '">' +
    title +
    '</label><b class="setVal">' +
    SETTINGS[k] +
    '%</b><input id="set_' +
    k +
    '" type="range" min="0" max="100" step="5" value="' +
    SETTINGS[k] +
    '" style="--v:' +
    SETTINGS[k] +
    '%" oninput="settingSlide(\'' +
    k +
    '\',this)" onchange="settingSlid(\'' +
    k +
    '\')"></div>'
  );
}
function setSwitch(k, title, hint = '', on = SETTINGS[k]) {
  return (
    '<div class="setRow"><span class="setText">' +
    title +
    (hint ? '<small>' + hint + '</small>' : '') +
    '</span><button class="switch" role="switch" aria-label="' +
    title +
    '" aria-checked="' +
    !!on +
    '" onclick="flipSetting(\'' +
    k +
    '\',this)"><i></i></button></div>'
  );
}
function setSegment(k, title, options) {
  return (
    '<div class="setRow column"><span class="setText">' +
    title +
    '</span><div class="seg" role="group" aria-label="' +
    title +
    '">' +
    options
      .map(
        ([v, label]) =>
          '<button aria-pressed="' +
          (SETTINGS[k] === v) +
          '" onclick="pickSetting(\'' +
          k +
          "'," +
          JSON.stringify(v) +
          ',this)">' +
          label +
          '</button>'
      )
      .join('') +
    '</div></div>'
  );
}
function openSettings(from = settingsFrom, keepScroll = false) {
  settingsFrom = from;
  const y = keepScroll && !overlay.hidden ? $('sheet').scrollTop : 0;
  const langs =
    '<div class="setRow column"><span class="setText">Язык</span><div class="seg langSeg" role="group">' +
    Object.keys(languageLabels)
      .map(
        code =>
          '<button lang="' +
          code +
          '" aria-pressed="' +
          (code === gameLang) +
          '" onclick="setSeveraLanguage(this.lang)">' +
          code.toUpperCase() +
          '</button>'
      )
      .join('') +
    '</div></div>';
  dialog(
    'Настройки',
    '<div class="settingsPage"><button class="setBack" data-back onclick="settingsBack()" aria-label="Назад"><i>‹</i> Назад</button>' +
      '<h3 class="setHead">Звук</h3><div class="setGroup">' +
      setSlider('master', 'Общая громкость') +
      setSlider('music', 'Музыка') +
      setSlider('sfx', 'Эффекты') +
      setSlider('ambient', 'Окружение') +
      '</div><h3 class="setHead">Отклик</h3><div class="setGroup">' +
      setSwitch('vibration', 'Вибрация') +
      setSwitch('flashes', 'Вспышки на экране') +
      setSwitch('reducedMotion', 'Меньше движения', 'По умолчанию как в системе', reducedMotion()) +
      '</div><h3 class="setHead">Игра</h3><div class="setGroup">' +
      setSegment(
        'battleSpeed',
        'Скорость боя',
        [1, 1.5, 2, 3].map(v => [v, fmtTimes(v)])
      ) +
      setSegment(
        'autoSpeed',
        'Скорость автобоя',
        [1.5, 2, 3].map(v => [v, fmtTimes(v)])
      ) +
      setSegment('travelSpeed', 'Путь по карте', [
        [0.7, 'Медленно'],
        [1, 'Обычно'],
        [1.5, 'Быстро']
      ]) +
      setSwitch('confirm', 'Подтверждения', 'Спрашивать перед новым походом') +
      '</div><h3 class="setHead">Экран</h3><div class="setGroup">' +
      setSegment('textSize', 'Размер текста', [
        [0.9, 'Мелкий'],
        [1, 'Обычный'],
        [1.2, 'Крупный']
      ]) +
      langs +
      '</div><h3 class="setHead">Данные</h3><div class="setGroup">' +
      '<div class="setRow"><span class="setText">' +
      (saveOK ? 'Прогресс сохраняется автоматически' : 'Сохранение недоступно в этом браузере') +
      '</span></div>' +
      '<div class="setButtons">' +
      btn('Экспорт', 'exportSave()', 'wide') +
      btn('Импорт', 'importSave()', 'wide') +
      '</div>' +
      btn('Сбросить прогресс', 'resetProgress(1)', 'wide danger') +
      '</div></div>',
    true
  );
  $('sheet').classList.add('settingsSheet');
  $('sheet').scrollTop = y;
}
function settingsBack() {
  if (settingsFrom === 'title') hide();
  else if (settingsFrom === 'pause') pauseMenu();
  else menu();
}
function settingSlide(k, el) {
  SETTINGS[k] = +el.value;
  el.style.setProperty('--v', el.value + '%');
  el.parentNode.querySelector('.setVal').textContent = el.value + '%';
  if (k === 'master') sound = SETTINGS.master > 0;
  if (window.applyAudioSettings) applyAudioSettings(SETTINGS);
}
function settingSlid(k) {
  saveSettings();
  applySettings();
  if (window.sfx) sfx('ui-tap');
  else if (k === 'master' || k === 'sfx') chime(523);
}
function flipSetting(k, el) {
  const now = k === 'reducedMotion' ? reducedMotion() : !!SETTINGS[k];
  setSetting(k, !now);
  el.setAttribute('aria-checked', String(!now));
  if (k === 'vibration' && !now) haptic('success');
}
function pickSetting(k, v, el) {
  setSetting(k, v);
  el.parentNode.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === el)));
}

// ---------- save transfer ----------
function saveCode() {
  if (!saveOK) return '';
  const raw = localStorage.getItem(key);
  if (!raw) return '';
  return 'SEVERA5:' + btoa(unescape(encodeURIComponent(raw)));
}
function exportSave() {
  save();
  const code = saveCode();
  dialog(
    'Экспорт',
    (code
      ? '<p>Сохраните этот код. Его можно загрузить на другом устройстве через «Импорт».</p><textarea id="saveCode" class="saveCode" readonly>' +
        code +
        '</textarea>' +
        '<div class="setButtons">' +
        btn('Копировать', 'copySave()', 'main wide') +
        btn('Скачать файл', 'downloadSave()', 'wide') +
        '</div>'
      : '<p>Сохранения пока нет.</p>') + btn('Назад', 'openSettings()', 'wide'),
    true
  );
}
function copySave() {
  const t = $('saveCode');
  if (!t) return;
  const done = () => toast('Код скопирован');
  try {
    if (navigator.clipboard && navigator.clipboard.writeText)
      return navigator.clipboard.writeText(t.value).then(done, () => legacyCopy(t, done));
  } catch (e) {}
  legacyCopy(t, done);
}
function legacyCopy(t, done) {
  t.removeAttribute('readonly');
  t.select();
  try {
    document.execCommand('copy');
    done();
  } catch (e) {
    toast('Выделите код и скопируйте вручную');
  }
  t.setAttribute('readonly', '');
}
function downloadSave() {
  const code = saveCode();
  if (!code) return;
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([code], { type: 'text/plain' }));
  a.download = 'severa-save-day' + S.day + '.txt';
  document.body.appendChild(a);
  a.click();
  realTimeout(() => {
    URL.revokeObjectURL(a.href);
    a.remove();
  }, 1000);
}
function importSave() {
  dialog(
    'Импорт',
    '<p>Вставьте код сохранения. Текущий поход будет заменён.</p><textarea id="saveCode" class="saveCode" placeholder="SEVERA5:…"></textarea><div id="validation" role="alert"></div>' +
      btn('Загрузить', 'loadSaveCode()', 'main wide') +
      btn('Назад', 'openSettings()', 'wide'),
    true
  );
}
function parseSaveCode(text) {
  let s = String(text || '').trim();
  if (s.startsWith('SEVERA5:')) s = decodeURIComponent(escape(atob(s.slice(8).replace(/\s+/g, ''))));
  const data = JSON.parse(s);
  validateCampaign(data);
  return JSON.stringify(data);
}
function loadSaveCode() {
  let raw;
  try {
    raw = parseSaveCode($('saveCode').value);
  } catch (e) {
    $('validation').textContent = localize('Код не подходит. Проверьте, что он скопирован целиком.');
    return;
  }
  try {
    localStorage.setItem(key, raw);
  } catch (e) {
    $('validation').textContent = localize('Сохранение недоступно в этом браузере');
    return;
  }
  location.reload();
}
function resetProgress(step) {
  if (step === 1)
    dialog(
      'Сбросить прогресс?',
      '<p class="center">Текущий поход будет удалён. Настройки останутся.</p>' +
        btn('Сбросить', 'resetProgress(2)', 'wide danger') +
        btn('Отмена', 'openSettings()', 'wide'),
      true
    );
  else if (step === 2)
    dialog(
      'Точно сбросить?',
      '<p class="center dangerText">Это нельзя отменить.</p>' +
        btn('Удалить поход навсегда', 'resetProgress(3)', 'wide danger') +
        btn('Отмена', 'openSettings()', 'wide'),
      true
    );
  else {
    try {
      localStorage.removeItem(key);
    } catch (e) {}
    location.reload();
  }
}
