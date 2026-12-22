function info(idx) {
  if (!B || locked) return;
  if (!overlay.hidden) return;
  let u = all(B)[idx];
  if (!u || !onField(u)) return;
  clearTimeout(timer);
  let rows = B.log
    .slice(-5)
    .reverse()
    .map(x => '<small>' + x + '</small>')
    .join('');
  let roll =
    u.roll != null
      ? '<p class="hint center">Инициатива ' +
        u.ini +
        ' + ' +
        (u.roll - u.ini) +
        ' = <b class="gold">' +
        u.roll +
        '</b></p>'
      : '';
  let line =
    B.started && !actor().foe && u.foe && alive(u) && attackPlan(B, actor(), u, skill)
      ? previewLine(B, actor(), u, skill ? actor().skill : '')
      : '';
  dialog(
    rankName(u),
    profileCard(u, B, 78, false) +
      (u.equipped?.length
        ? '<div class="center">' +
          u.equipped
            .map(id => '<img alt="' + relics[id][0] + '" width="38" src="' + relicArt(id).toDataURL() + '">')
            .join('') +
          '</div>'
        : '') +
      tacticNote(u) +
      line +
      dangerView20(B, u) +
      roll +
      (rows ? '<div class="panel journal">' + rows + '</div>' : '') +
      btn('Вернуться', 'resume()'),
    false
  );
}
function special() {
  if (!ready()) return;
  let a = actor(),
    s = a.skill;
  if (!s || a.cd) return;
  if (selfSkill(s)) {
    play(null, true);
    return;
  }
  if (!skill && !turnTargets(B, a, true).length) {
    toast(
      allySkill(s)
        ? 'Нет доступных союзников'
        : s === 'rush'
          ? 'Нужна прямая линия для разгона'
          : 'Сначала подойдите к цели'
    );
    return;
  }
  skill = !skill;
  renderBattle();
}
function tapUnit(n) {
  if (!ready()) return;
  let u = all(B)[n];
  if (!u || !onField(u)) return;
  if (skill && allySkill(actor().skill)) {
    if (allyTargets(B, actor()).includes(u)) play(u, true);
    else
      toast(actor().skill === 'haste' ? 'Выберите союзника для дополнительного хода' : 'Выберите союзника');
    return;
  }
  if (!u.foe) {
    swapWithFighter(n);
    return;
  }
  let a = actor(),
    armed = !!(skill && a.skill && !a.cd);
  if (a.reload) {
    toast('Перезарядка · можно только двигаться');
    return;
  }
  let plan = attackPlan(B, a, u, armed);
  if (!plan) {
    if (gridDist(a.pos, u.pos) <= rangeHere(B, a) && !sight(B, a, u)) {
      toast('Обзор закрыт');
      return;
    }
    toast(
      armed && a.skill === 'rush'
        ? 'Нужна прямая линия для разгона'
        : a.skill === 'rush' && !a.cd && rushSteps(B, a, u)
          ? 'Клин · выберите умение для разгона'
          : 'Цель вне досягаемости'
    );
    return;
  }
  play(u, armed, plan.move);
}
function focusTurn(idx) {
  if (!B || locked || !overlay.hidden) return;
  let node = $('u' + idx);
  if (!node) return;
  node.classList.add('pointed');
  setTimeout(() => {
    if (node.classList.remove) node.classList.remove('pointed');
  }, 600);
}
let hintTimer = 0,
  peekClose = 0,
  gesture = null,
  ignoreTap = 0,
  pendingCard = null;
function closePeek() {
  clearTimeout(peekClose);
  $('inspectTip').hidden = true;
}
function getSubject(t) {
  if (!t || !t.closest) return null;
  return t.closest('[data-ability]') || t.closest('[data-stat]') || t.closest('[data-fighter]');
}
function showPeek(el, cy, linger = false) {
  if (!el) return;
  let markup = '';
  if (el.dataset.stat) {
    let key = el.dataset.stat;
    markup =
      '<div class="line">' +
      glyph(key, 25) +
      '<b class="gold">' +
      el.getAttribute('aria-label') +
      '</b></div>' +
      (key === 'phase'
        ? '<p class="statTip">Снижает урон от оружия и стрел. От заклинаний спасает только защита от магии.</p>'
        : '');
  } else if (el.dataset.ability) {
    let key = el.dataset.ability;
    if (!sigils[key] || (!abilities[key] && key !== 'basic')) return;
    const owner = el.closest('[data-fighter]');
    const u = B && (owner ? all(B)[Number(owner.dataset.fighter)] : actor());
    markup = abilityText(key, 0, u?.skill === key ? u : null);
  }
  if (!markup) return;
  clearTimeout(peekClose);
  let tip = $('inspectTip');
  tip.innerHTML = localize(markup);
  tip.className = cy < window.innerHeight / 2 ? 'below' : 'above';
  tip.hidden = false;
  if (linger) peekClose = setTimeout(closePeek, 3400);
}
function endGesture(cancel = false) {
  let g = gesture;
  if (!g) return;
  clearTimeout(hintTimer);
  gesture = null;
  if (g.shown || cancel || g.wasLocked) ignoreTap = Date.now() + 700;
  if (cancel) closePeek();
  if (g.freeze && g.battle === B && B && overlay.hidden && !locked) schedule();
}
document.addEventListener('pointerover', e => {
  if (e.pointerType !== 'mouse' || e.buttons || gesture) return;
  let t = getSubject(e.target);
  if (t && getSubject(e.relatedTarget) !== t) showPeek(t, e.clientY);
});
document.addEventListener('pointerout', e => {
  if (e.pointerType === 'mouse' && !gesture && getSubject(e.target) !== getSubject(e.relatedTarget))
    closePeek();
});
document.addEventListener(
  'pointerdown',
  e => {
    if (e.isPrimary === false || e.button > 0) return;
    if (gesture) endGesture(true);
    closePeek();
    ignoreTap = 0;
    let t = getSubject(e.target);
    if (!t) return;
    let fighter = e.target.closest('[data-fighter]');
    let field = fighter && B && overlay.hidden;
    let g = (gesture = {
      x: e.clientX,
      y: e.clientY,
      id: e.pointerId,
      freeze: !!field,
      battle: B,
      shown: false,
      wasLocked: !!field && locked
    });
    if (field && !locked) clearTimeout(timer);
    hintTimer = setTimeout(() => {
      if (gesture !== g) return;
      g.shown = true;
      if (field) {
        if (B === g.battle && overlay.hidden) {
          let idx = Number(fighter.dataset.fighter);
          if (locked) pendingCard = { battle: B, idx };
          else info(idx);
        }
      } else showPeek(t, g.y);
    }, 300);
  },
  true
);
document.addEventListener(
  'pointermove',
  e => {
    if (
      gesture &&
      e.pointerId === gesture.id &&
      !gesture.shown &&
      Math.hypot(e.clientX - gesture.x, e.clientY - gesture.y) > 12
    )
      endGesture(true);
  },
  true
);
document.addEventListener(
  'pointerup',
  e => {
    if (gesture && gesture.id === e.pointerId) endGesture();
  },
  true
);
document.addEventListener(
  'pointercancel',
  e => {
    if (gesture && gesture.id === e.pointerId) endGesture(true);
  },
  true
);
window.addEventListener('blur', () => endGesture(true));
document.addEventListener(
  'contextmenu',
  e => {
    if (getSubject(e.target)) e.preventDefault();
  },
  true
);
document.addEventListener(
  'click',
  e => {
    if (Date.now() < ignoreTap) {
      ignoreTap = 0;
      e.preventDefault();
      e.stopImmediatePropagation();
      return;
    }
    let t = getSubject(e.target);
    if (
      t &&
      (t.dataset.ability || t.dataset.stat) &&
      !t.closest('#orders') &&
      !t.closest('.branchCard') &&
      !t.closest('[data-fighter]')
    ) {
      e.preventDefault();
      e.stopImmediatePropagation();
      showPeek(t, e.clientY, true);
    } else closePeek();
  },
  true
);
