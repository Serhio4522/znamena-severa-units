// Game clock that the pause menu can freeze.
// setTimeout / clearTimeout, requestAnimationFrame / cancelAnimationFrame and performance.now are
// wrapped, so every game timer (battle turns, AI, poison ticks) and every animation loop stops while
// the game is paused and continues from the same point afterwards. Nothing in game code changes.
// Shell code that has to run during a pause (dialog transitions, title screen) uses realTimeout,
// realFrame and realNow. A 'severa:pause' event (detail.paused) is sent on every change.
const realTimeout = window.setTimeout.bind(window),
  realClear = window.clearTimeout.bind(window),
  realFrame = window.requestAnimationFrame.bind(window),
  realCancelFrame = window.cancelAnimationFrame.bind(window),
  realNow = performance.now.bind(performance);
const gameClock = { paused: false, lost: 0, at: 0, seq: 1e6, timers: new Map(), frames: new Map() };
function gameNow() {
  return (gameClock.paused ? gameClock.at : realNow()) - gameClock.lost;
}
function armTimer(id, rec, ms) {
  rec.h = realTimeout(() => {
    if (gameClock.timers.get(id) !== rec) return;
    gameClock.timers.delete(id);
    rec.fn(...rec.args);
  }, ms);
}
window.setTimeout = function (fn, ms = 0, ...args) {
  if (typeof fn !== 'function') return realTimeout(fn, ms, ...args);
  const id = ++gameClock.seq,
    rec = { fn, args, due: gameNow() + (+ms || 0), h: 0 };
  gameClock.timers.set(id, rec);
  if (!gameClock.paused) armTimer(id, rec, +ms || 0);
  return id;
};
window.clearTimeout = function (id) {
  const rec = gameClock.timers.get(id);
  if (rec) {
    realClear(rec.h);
    gameClock.timers.delete(id);
  } else realClear(id);
};
window.requestAnimationFrame = function (cb) {
  const id = ++gameClock.seq,
    rec = { cb, h: 0 };
  rec.h = realFrame(t => {
    if (gameClock.frames.get(id) !== rec) return;
    if (gameClock.paused) {
      rec.h = 0;
      return;
    }
    gameClock.frames.delete(id);
    cb(t - gameClock.lost);
  });
  gameClock.frames.set(id, rec);
  return id;
};
window.cancelAnimationFrame = function (id) {
  const rec = gameClock.frames.get(id);
  if (rec) {
    if (rec.h) realCancelFrame(rec.h);
    gameClock.frames.delete(id);
  } else realCancelFrame(id);
};
try {
  performance.now = gameNow;
} catch (e) {}
function freezeGame(on) {
  on = !!on;
  if (on === gameClock.paused) return;
  if (on) {
    gameClock.at = realNow();
    gameClock.paused = true;
    for (const rec of gameClock.timers.values()) realClear(rec.h);
  } else {
    gameClock.lost += realNow() - gameClock.at;
    gameClock.paused = false;
    const now = gameNow();
    for (const [id, rec] of gameClock.timers) armTimer(id, rec, Math.max(0, rec.due - now));
    for (const [id, rec] of gameClock.frames)
      if (!rec.h)
        rec.h = realFrame(t => {
          if (gameClock.frames.get(id) !== rec || gameClock.paused) return void (rec.h = 0);
          gameClock.frames.delete(id);
          rec.cb(t - gameClock.lost);
        });
  }
  try {
    document.dispatchEvent(new CustomEvent('severa:pause', { detail: { paused: on } }));
  } catch (e) {}
}
