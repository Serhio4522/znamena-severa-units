const stampBook = $('stampBook');
stampBook.onload = () => {
  if (S) terrain();
};
function terrain() {
  C = land.getContext('2d');
  C.clearRect(0, 0, W, H);
  seed = 953;
  flags = [];
  wheels = [];
  if (stampBook.complete && stampBook.naturalWidth) {
    C.imageSmoothingEnabled = false;
    for (let [idx, [u, v, w, h, l, t]] of stampsList.entries()) {
      if (!broken20(idx)) {
        C.drawImage(stampBook, u, v, w, h, l, t, w, h);
        continue;
      }
      let [x, y] = pts[idx];
      C.save();
      C.beginPath();
      C.rect(l, t, w, y - t - 13);
      C.rect(l, y + 13, w, t + h - y - 13);
      C.clip();
      C.drawImage(stampBook, u, v, w, h, l, t, w, h);
      C.restore();
      drawRift20(x, y);
    }
  }
  drawRuins19();
  for (let i = 0; i < sites.length; i++) {
    place = i;
    let [x, y] = pts[i];
    if (kind(i) === 'mill') wheels.push([x - 7, y - 31]);
    if (S.held[i] || mapHostile(i) || remember(i) >= 0) flag(...poles[i], mapHostile(i));
  }
  place = -1;
  if (S.baron && !S.baron.defeated && S.baron.pos >= 0 && visible(S.baron.pos)) {
    let [x, y] = pts[S.baron.pos];
    oval(x - 48, y, 22, 6, '#64172b');
    oval(x - 48, y, 17, 4, '#e58e97');
    figure(x - 48, y, 'lord');
  }
  for (let p of S.packs)
    if (visible(p.pos)) {
      let [x, y] = pts[p.pos];
      if (crossings.includes(p.pos)) {
        x += 15;
        y += 29;
      } else x -= 37;
      oval(x, y, 13, 4, '#ad71df');
      box(x - 5, y - 23, 2, 24, ink);
      flags.push([x - 5, y - 22, true, -1]);
    }
  for (let [j, b] of S.bots.entries())
    if (b.pos >= 0 && visible(b.pos)) {
      let [x, y] = pts[b.pos];
      if (crossings.includes(b.pos)) y += 16;
      else x -= keeps.includes(b.pos) ? 68 : 53;
      oval(x, y, 19, 6, ink);
      oval(x, y, 16, 5, lords[j].color);
      oval(x, y, 11, 3, lords[j].fill);
      figure(x, y, rivalPic(j));
      for (let i = 0; i < 4; i++) box(x - 6 + i, y - 47 + i, 12 - i * 2, 2, lords[j].color);
    }
}
function figure(x, y, id) {
  sprite(null, 0, id);
  C.imageSmoothingEnabled = false;
  C.drawImage(portraits[id], Math.round(x - 22), Math.round(y - 41), 44, 44);
}
function fxSize() {
  let pad = 64;
  fx.width = Math.min(W, Math.ceil(scrollBox.clientWidth / viewScale) + pad * 2);
  fx.height = Math.min(H, Math.ceil(scrollBox.clientHeight / viewScale) + pad * 2);
  fx.style.width = fx.width * viewScale + 'px';
  fx.style.height = fx.height * viewScale + 'px';
}
let frame = 0;
function animate(now) {
  requestAnimationFrame(animate);
  if (B) {
    watch21(now);
    return;
  }
  if (now - frame < juiceMapGap() || document.hidden) return;
  frame = now;
  let cost0 = performance.now();
  let time = now / 1000;
  let [x, y] = standing();
  if (travel) {
    let pct = juiceTravel(now, travel);
    if (pct >= 1) {
      settle(travel.cost);
      return;
    }
    travel.elapsed = travel.cost * pct;
    let t = travel.elapsed;
    [x, y] = travelPoint(travel, t);
    const blend = Math.min(4, travel.cost / 2);
    const startWeight = 1 - Ease.inOutSine(Math.min(1, t / blend));
    const endWeight = travel.endPoint ? 1 - Ease.inOutSine(Math.min(1, (travel.cost - t) / blend)) : 0;
    x += (travel.startPoint[0] - x) * startWeight + ((travel.endPoint?.[0] ?? x) - x) * endWeight;
    y += (travel.startPoint[1] - y) * startWeight + ((travel.endPoint?.[1] ?? y) - y) * endWeight;
    // Finish at the same camera coordinates as centerOn(), including a partial road stop.
    const [cx, cy] = travel.endPoint ? pts[travel.arrival] : [x, y];
    juiceFollow(x + (cx - x) * endWeight, y + (cy - y) * endWeight - 17, pct);
    let shown = S.steps - Math.floor(t);
    if (shown !== travel.shown) {
      travel.shown = shown;
      let q = $('watch');
      if (q) q.textContent = localize(clock(shown));
      lighting(shown);
    }
  }
  let left = Math.max(0, Math.min(W - fx.width, floor(scrollBox.scrollLeft / viewScale) - 64)),
    top = Math.max(0, Math.min(H - fx.height, floor(scrollBox.scrollTop / viewScale) - 64));
  fx.style.transform = 'translate(' + left * viewScale + 'px,' + top * viewScale + 'px)';
  C = fx.getContext('2d');
  C.setTransform(1, 0, 0, 1, -left, -top);
  C.clearRect(left, top, fx.width, fx.height);
  ambient21(C, now, left, top, fx.width, fx.height);
  orbit22(C, now, left, top, fx.width, fx.height);
  juiceMapFx(C, now, x, y);
  for (let [X, Y, b, j] of flags) {
    if (X < left - 25 || X > left + fx.width || Y < top - 16 || Y > top + fx.height) continue;
    for (let i = 1; i <= 18; i++) {
      let k = Y + Math.round(1.7 * Math.sin(time * 5 - i * 0.36));
      box(X + i, k, 1, 11 - (i > 13 ? 4 : 0), j >= 0 ? lords[j].fill : b ? '#841930' : '#143a84');
      box(X + i, k, 1, i > 13 ? 4 : 8, j >= 0 ? lords[j].color : b ? '#ef5449' : '#358fff');
      if (i === 6 || i === 7) box(X + i, k + 1, 1, 5, cream);
    }
  }
  for (let [u, v] of wheels) turnSails(u, v, time * 0.61);
  for (let sh of [2, 27]) {
    let [u, v] = pts[sh];
    v += Math.round(Math.sin(time * 2) * 3) - 30;
    for (let j = -13; j <= 13; j++) {
      let w = floor((13 - Math.abs(j)) * 0.54);
      box(u - w, v + j, 2 * w + 1, 1, '#225784');
      if (w) {
        box(u - w + 1, v + j, w, 1, '#9bffff');
        box(u + 1, v + j, w - 1, 1, '#20cee5');
      }
    }
    for (let i = 0; i < 8; i++)
      box(u + Math.cos(i * 8) * 16, v + 15 - ((time * 9 + i * 7) % 34), 2, 2, white);
  }
  if (travel) {
    for (let t = travel.elapsed + 2; t < travel.cost; t += 2.6) {
      let [u, v] = travelPoint(travel, t),
        [a, b] = travelPoint(travel, Math.min(travel.cost, t + 1));
      C.save();
      C.translate(u, v);
      C.rotate(Math.atan2(b - v, a - u));
      C.lineCap = C.lineJoin = 'round';
      C.beginPath();
      C.moveTo(-3, -5);
      C.lineTo(3, 0);
      C.lineTo(-3, 5);
      C.strokeStyle = '#15372ec9';
      C.lineWidth = 4;
      C.stroke();
      C.strokeStyle = '#cbffe8';
      C.lineWidth = 2;
      C.stroke();
      C.restore();
    }
  }
  if (!S.army.length || S.end === -2) return;
  oval(x, y, 18, 5, '#193d34');
  oval(x, y, 16, 4, '#a5ffe2');
  oval(x, y, 14, 3, '#327254');
  march21(C, x, y, S.army[0], now);
  let v = y - 54 + Math.round(Math.sin(time * 4) * 1.5);
  for (let j = 0; j < 7; j++) {
    box(x - 7 + j, v + j, 15 - j * 2, 2, ink);
    box(x - 6 + j, v + j, 13 - j * 2, 1, j < 2 ? '#f6fff1' : '#99fdd4');
  }
  JM.cost = JM.cost * 0.9 + (performance.now() - cost0) * 0.1;
}
function turnSails(x, y, a) {
  C.save();
  C.translate(x, y);
  C.rotate(a);
  let fill = (x, y, w, h, color) => {
    C.fillStyle = color;
    C.fillRect(x, y, w, h);
  };
  for (let j = 0; j < 4; j++) {
    C.rotate(Math.PI / 2);
    fill(-1, -33, 2, 34, '#382823');
    fill(0, -33, 1, 32, '#be9b64');
    C.beginPath();
    C.moveTo(1, -32);
    C.lineTo(8, -32);
    C.lineTo(5, -9);
    C.lineTo(1, -9);
    C.closePath();
    C.fillStyle = '#ffedc9';
    C.fill();
    C.strokeStyle = '#724a2c';
    C.lineWidth = 0.85;
    C.stroke();
    for (let k = 0; k < 6; k++) fill(1, -31 + 4 * k, 6 - 0.45 * k, 0.95, '#a1825c');
  }
  for (let [r, col] of [
    [4, '#352822'],
    [2.8, '#bf986b'],
    [1, '#ffecb4']
  ]) {
    C.beginPath();
    C.arc(0, 0, r, 0, Math.PI * 2);
    C.fillStyle = col;
    C.fill();
  }
  C.restore();
}
