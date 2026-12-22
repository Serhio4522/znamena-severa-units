// Field marker for the fighter whose turn it is: a glowing outline of its hex with a
// soft ripple, a warm glow behind the figure and a small bobbing pointer above the
// head. Drawn by paintBattle on the live layer. Reduced motion keeps it still.
function activeHex22(c, x, y, w, h, foe, t) {
  let calm = reducedMotion(),
    beat = calm ? 0.5 : 0.5 + 0.5 * Math.sin(t * 4.2),
    hot = foe ? '#ff7d5a' : '#ffe27a',
    corners = [
      [-2, 0],
      [-1, -1],
      [1, -1],
      [2, 0],
      [1, 1],
      [-1, 1]
    ];
  let outline = k => {
    c.beginPath();
    for (let [u, v] of corners) c.lineTo(x + (u * w * k) / 4, y + (v * h * k) / 2);
    c.closePath();
  };
  c.save();
  c.lineJoin = 'round';
  if (!calm) {
    let k = (t / 1.5) % 1;
    outline(0.94 + 0.16 * k);
    c.globalAlpha = 0.7 * (1 - k);
    c.lineWidth = 2;
    c.strokeStyle = hot;
    c.stroke();
    c.globalAlpha = 1;
  }
  outline(0.92);
  c.fillStyle = foe
    ? 'rgba(255,110,80,' + (0.22 + 0.14 * beat) + ')'
    : 'rgba(255,222,120,' + (0.26 + 0.16 * beat) + ')';
  c.fill();
  c.lineWidth = 4.5;
  c.strokeStyle = foe ? '#5a0a14cc' : '#4a2e00cc';
  c.stroke();
  c.shadowColor = hot;
  c.shadowBlur = 6 + 8 * beat;
  c.lineWidth = 3;
  c.strokeStyle = hot;
  c.stroke();
  c.restore();
}
function activePointer22(c, x, y, foe, t) {
  let bob = reducedMotion() ? 0 : Math.sin(t * 3.4) * 2.2,
    s = 9;
  y += bob;
  c.save();
  c.lineJoin = 'round';
  c.beginPath();
  c.moveTo(x - s, y - s * 1.1);
  c.lineTo(x + s, y - s * 1.1);
  c.lineTo(x, y + s * 0.5);
  c.closePath();
  c.lineWidth = 4;
  c.strokeStyle = '#0b1424';
  c.stroke();
  c.shadowColor = foe ? '#ff5a3c' : '#ffd84a';
  c.shadowBlur = 7;
  c.fillStyle = foe ? '#ff8a62' : '#ffe680';
  c.fill();
  c.shadowBlur = 0;
  c.lineWidth = 1.2;
  c.strokeStyle = foe ? '#ffd6c8' : '#fff8d8';
  c.stroke();
  c.restore();
}
// Warm glow behind the sprite, between the stand and the figure.
function activeGlow22(c, x, cy, size, foe, t) {
  let beat = reducedMotion() ? 0.5 : 0.5 + 0.5 * Math.sin(t * 4.2),
    r = size * 0.62;
  c.save();
  c.translate(x, cy);
  c.scale(0.85, 1.25);
  let g = c.createRadialGradient(0, 0, 0, 0, 0, r);
  let tone = foe ? '255,110,80' : '255,222,120';
  g.addColorStop(0, 'rgba(' + tone + ',' + (0.42 + 0.18 * beat) + ')');
  g.addColorStop(0.55, 'rgba(' + tone + ',' + (0.2 + 0.1 * beat) + ')');
  g.addColorStop(1, 'rgba(' + tone + ',0)');
  c.fillStyle = g;
  c.fillRect(-r, -r, 2 * r, 2 * r);
  c.restore();
}
