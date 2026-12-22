// Initiative rail: the acting fighter is always in the centre, those who already
// acted this round sit dimmed on the left, the next ones on the right.
// Card sizes live in css/425-turn-rail.css (--done, --gap, --now).
let railShown22 = null;
function turnOrder() {
  let ids = all(B),
    cards = [],
    now = 0;
  B.queue.forEach((idx, n) => {
    let u = ids[idx];
    if (!onField(u)) return;
    if (n === B.turn) now = cards.length;
    let state = n < B.turn ? 'done' : n === B.turn ? 'now' : 'next';
    cards.push(
      '<button data-fighter="' +
        idx +
        '" class="tcard ' +
        state +
        (u.foe ? ' foe' : ' ally') +
        (state === 'next' && !stepsLeft(u) ? ' tired' : '') +
        '" onclick="focusTurn(' +
        idx +
        ')" aria-label="' +
        (u.foe ? 'Враги' : 'Союзники') +
        ' · ' +
        rankName(u) +
        '">' +
        avatar(u, 30) +
        '<b>' +
        u.roll +
        '</b></button>'
    );
  });
  return '<div class="tline"><div class="ttrack" style="--i:' + now + '">' + cards.join('') + '</div></div>';
}
// Called after #orders is rebuilt. Replays the step from the previous turn so the
// rail slides one card to the left instead of jumping.
function slideTurnRail() {
  let track = $('orders').querySelector('.ttrack');
  if (!track) return;
  let cards = track.children,
    i = Number(track.style.getPropertyValue('--i')) || 0,
    was = railShown22,
    turnKey = B.round + ':' + B.turn;
  railShown22 = { b: B, round: B.round, turn: B.turn, i, key: turnKey };
  if (!was || was.b !== B || was.round !== B.round || was.key === turnKey || reducedMotion()) return;
  let from = was.i;
  if (from === i || from < 0 || from >= cards.length) return;
  let to = cards[i];
  track.classList.add('still');
  track.style.setProperty('--i', from);
  to.classList.replace('now', 'next');
  for (let k = from; k < i; k++) cards[k].classList.replace('done', k === from ? 'now' : 'next');
  void track.offsetWidth;
  track.classList.remove('still');
  track.style.setProperty('--i', i);
  to.classList.replace('next', 'now');
  for (let k = from; k < i; k++) cards[k].classList.replace(k === from ? 'now' : 'next', 'done');
}
