const portraits = {};
function sprite(x, y, id) {
  if (!portraits[id]) {
    let tmp = C,
      can = document.createElement('canvas');
    can.width = can.height = 64;
    C = can.getContext('2d');
    character(0, 0, id);
    C = tmp;
    portraits[id] = can;
    icons['unit_' + id] = can.toDataURL();
  }
  if (x !== null) C.drawImage(portraits[id], x, y, 26, 26);
}

function avatar(u, n, cl = '') {
  sprite(null, 0, u.id);
  return (
    '<img class="' + cl + '" alt="" width="' + n + '" height="' + n + '" src="' + icons['unit_' + u.id] + '">'
  );
}
function playerArt(t, n, cl = '', path = 0, rank = 0) {
  let code = t + '_' + path + '_' + rank;
  if (!icons[code]) {
    let tmp = C,
      can = document.createElement('canvas'),
      isChar = jobs[t] || t === 'horse';
    can.width = can.height = isChar ? 26 : 15;
    C = can.getContext('2d');
    if (isChar) person(0, 0, t, rank ? path : -1, rank);
    else badge(t);
    icons[code] = can.toDataURL();
    C = tmp;
  }
  return '<img class="' + cl + '" alt="" width="' + n + '" height="' + n + '" src="' + icons[code] + '">';
}
function icon(t, n = 26, cl = '') {
  return jobs[t] ? avatar({ id: t }, n, cl) : playerArt(t, n, cl);
}
