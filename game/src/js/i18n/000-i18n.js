const languageLabels = { ru: 'Русский', bg: 'Български', en: 'English' },
  langKey = 'zn_severa_lang_V';
const wordPairs = __INLINE_JSON__('data/i18n/word-pairs.json');
const matchWords = new RegExp(
  '(?:' +
    Object.keys(wordPairs)
      .sort((a, b) => b.length - a.length)
      .map(x => x.replace(/[.*+?^$()|{}[\]\\]/g, '\\$&'))
      .join('|') +
    ')(?![а-яА-ЯёЁ])',
  'g'
);
let gameLang = 'ru',
  lastSheet = null;
function validLang(code) {
  return Object.prototype.hasOwnProperty.call(languageLabels, code);
}
try {
  const device = (navigator.language || 'ru').slice(0, 2).toLowerCase();
  if (validLang(device)) gameLang = device;
} catch (e) {}
try {
  const remembered = localStorage.getItem(langKey) || localStorage.getItem('zn_severa_ui_language');
  if (validLang(remembered)) gameLang = remembered;
} catch (e) {}
try {
  if (window.parent && window.parent !== window && window.parent.getSeveraLanguage)
    gameLang = window.parent.getSeveraLanguage();
} catch (e) {}
function restoredLanguage() {
  if (validLang(S.lang)) return S.lang;
  try {
    let old = localStorage.getItem('zn_severa_ui_language');
    if (validLang(old)) return old;
  } catch (e) {}
  return gameLang;
}
function cleanName(s) {
  return Array.from(
    String(s || '')
      .replace(/[<>&"'\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/g, '')
      .trim()
      .replace(/\s+/g, ' ')
  )
    .slice(0, 16)
    .join('');
}
function localize(s) {
  let t = translateText(s);
  return typeof t === 'string' && t.includes('@@PLAYER@@')
    ? t.replace(/@@PLAYER@@/g, () => cleanName(S.nick) || translateText('Герой'))
    : t;
}
function translateText(s) {
  if (gameLang === 'ru' || typeof s !== 'string' || !/[а-яА-ЯёЁ]/.test(s)) return s;
  const en = gameLang === 'en';
  s = s.replace(/Вернётся на (\d+)-й день/g, 'Вернётся на $1');
  if (en) s = s.replace(/(\d+) (оп|дн|м)\./g, '$1 $2');
  return s
    .replace(matchWords, x => wordPairs[x][en ? 1 : 0])
    .replace(/«/g, en ? '“' : '„')
    .replace(/»/g, en ? '”' : '“');
}
function langBar() {
  return (
    '<div class="langs" role="group" aria-label="' +
    { ru: 'Язык', en: 'Language', bg: 'Език' }[gameLang] +
    '">' +
    Object.keys(languageLabels)
      .map(
        code =>
          '<button type="button" lang="' +
          code +
          '" aria-pressed="' +
          (code === gameLang) +
          '" onclick="setSeveraLanguage(this.lang)">' +
          languageLabels[code] +
          '</button>'
      )
      .join('') +
    '</div>'
  );
}
function localizeSheet(markup) {
  const translated = localize(markup);
  if (inSetup()) return translated.replace('</h1>', '</h1>' + langBar());
  return translated;
}
function pageLanguage() {
  if (document.documentElement) document.documentElement.lang = gameLang;
  document.title = localize('Знамёна Севера V');
}
function inSetup() {
  return !!(
    lastSheet &&
    !overlay.hidden &&
    (lastSheet[1].includes('class="startPane"') || lastSheet[1].includes('onclick="start(false)"'))
  );
}
function persistLanguage() {
  try {
    localStorage.setItem(langKey, gameLang);
  } catch (e) {}
}
function setSeveraLanguage(code) {
  if (!validLang(code) || !inSetup()) return;
  gameLang = code;
  pageLanguage();
  if (typeof draft !== 'undefined' && draft) {
    refreshPage();
    return;
  }
  let y = $('sheet').scrollTop;
  dialog(...lastSheet);
  $('sheet').scrollTop = y;
}
pageLanguage();
