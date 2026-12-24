// 《渔船没事，村子没了》海啸科普 · 每一帧都是时间 t 的纯函数
const C = document.getElementById('c'), X = C.getContext('2d'), W = 1080, H = 1920, DUR = 68;
const INK = '#050b14', LINE = '#cfe8ff', AMB = '#ffc47d', PALE = '#e8eef5', DIM = 'rgba(207,226,245,.62)';
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, k) => a + (b - a) * k;
const E = (t, a, b) => { const k = cl((t - a) / (b - a)); return k * k * (3 - 2 * k); };
const F = (t, a, b, i = .35, o = .35) => cl((t - a) / i) * cl((b - t) / o);
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const nz = (x, s = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return mix(rnd(i + s * 57), rnd(i + 1 + s * 57), u); };

// ---------- 字幕：【】里是琥珀色关键词，| 换行
const CARDS = [
  [0, 2.5, '渔民在海上，|一夜【平静】。', 1], [2.5, 5.4, '回港时，|村子【没了】。', 1],
  [5.6, 9.1, '记住这条【船】的位置。'], [9.4, 13, '海啸刚从船底经过，|为什么【没人发现】？'],
  [13.5, 17.1, '在这里，|它只高出约【40 厘米】。'], [17.5, 21.4, '可它推动的，是从海面|【到海底】的整片水。'],
  [21.8, 25.4, '水越【深】，它跑得越快。'], [25.7, 29.8, '水越【浅】，它就越慢。'],
  [30.2, 34, '就像前车一刹，|后车全【挤上来】。'], [34.4, 38.2, '前面减速，后面还在追，|浪就越挤越【高】。'],
  [38.6, 42, '同一道浪，|换两种【海岸】。'], [42.3, 46.6, '海湾越收越窄，|水只能【往上】走。'],
  [46.9, 50.5, '只改了海湾的宽窄，|爬高就成了【2.2 倍】。'], [50.8, 55, '等它冲进海湾，|可能就成了一堵【墙】。'],
  [55.3, 59.2, '1896 年的三陆，|海水最高爬到【38 米】。'], [59.6, 63.2, '而在海上，|它只轻轻【托起】一条船。'],
  [63.6, 67.6, '日语管它叫“【津波】”：|港口里的浪。']];
function rich(s, x, y, size, fam = 'Song', w = 800, sh = true) {
  X.font = `${w} ${size}px ${fam}`; X.textAlign = 'left'; X.textBaseline = 'alphabetic'; if (sh) { X.shadowColor = 'rgba(0,4,12,.9)'; X.shadowBlur = 18; X.shadowOffsetY = 2; }
  let on = false; for (const p of s.split(/([【】])/)) { if (p === '【') on = true; else if (p === '】') on = false; else { X.fillStyle = on ? AMB : '#fbfcff'; X.fillText(p, x, y); x += X.measureText(p).width; } }
  X.shadowBlur = 0; X.shadowOffsetY = 0;
}
function cards(t) {
  for (const [a, b, s, big] of CARDS) if (t >= a && t < b) {
    X.save(); X.globalAlpha = (a === 0 ? 1 : cl((t - a) / .28)) * cl((b - t) / .25); const L = s.split('|'), z = big ? 82 : 66, lh = z * 1.36, y = 1392 - (L.length - 1) * lh;
    L.forEach((q, i) => rich(q, 78, y + i * lh, z)); if (big) rich('1896 年 · 日本三陆海岸', 80, y - z * 1.35, 34, 'Hei', 500); X.restore();
  }
}
function txt(s, x, y, size = 32, col = PALE, al = 'left', w = 600, fam = 'Hei') { X.font = `${w} ${size}px ${fam}`; X.textAlign = al; X.textBaseline = 'alphabetic'; X.shadowColor = 'rgba(0,4,12,.95)'; X.shadowBlur = 10; X.fillStyle = col; X.fillText(s, x, y); X.shadowBlur = 0; }
function glowPath(path, col, w = 4, g = 1) { X.save(); X.globalCompositeOperation = 'lighter'; X.lineJoin = X.lineCap = 'round'; X.strokeStyle = col; for (const [k, a] of [[9, .05], [4.6, .10], [2.2, .22], [1, .95]]) { X.globalAlpha = a * g; X.lineWidth = w * k; X.stroke(path); } X.restore(); }
function arrow(x0, y0, x1, y1, col, w = 5, p = 1) { const x = mix(x0, x1, p), y = mix(y0, y1, p), a = Math.atan2(y1 - y0, x1 - x0); X.save(); X.strokeStyle = col; X.lineWidth = w; X.lineCap = 'round'; X.beginPath(); X.moveTo(x0, y0); X.lineTo(x, y); for (const s of [-1, 1]) { X.moveTo(x, y); X.lineTo(x - Math.cos(a + s * .5) * 17, y - Math.sin(a + s * .5) * 17); } X.stroke(); X.restore(); }
function leader(x, y, dx, dy, s, sub, a, col = AMB) { X.save(); X.globalAlpha *= a; X.strokeStyle = col; X.lineWidth = 3; X.beginPath(); X.moveTo(x, y); X.lineTo(x + dx * a, y + dy * a); const ex = x + dx + Math.sign(dx) * 218; X.lineTo(mix(x + dx, ex, a), y + dy); X.stroke(); const al = dx > 0 ? 'right' : 'left'; txt(s, ex, y + dy - 14, 34, '#fff', al, 700); if (sub) txt(sub, ex, y + dy + 42, 29, col, al, 600); X.restore(); }
const note = (s, a) => { X.save(); X.globalAlpha *= a; txt(s, 1002, 150, 27, DIM, 'right', 400); X.restore(); };
const dash = (x0, y0, x1, y1, col = 'rgba(220,235,250,.7)', w = 2.5) => { X.save(); X.setLineDash([14, 12]); X.strokeStyle = col; X.lineWidth = w; X.beginPath(); X.moveTo(x0, y0); X.lineTo(x1, y1); X.stroke(); X.restore(); };

// ---------- 渔船（剪影 + 灯）
function boat(x, y, s, rot = 0, lamp = 1, side = false) {
  X.save(); X.translate(x, y); X.rotate(rot); X.scale(s, s);
  const hull = new Path2D('M-120 -26 C-96 -6 -70 6 -30 8 L52 8 C86 6 112 -14 132 -46 L122 -48 C104 -28 80 -20 40 -19 L-84 -19 C-100 -20 -112 -24 -120 -26Z');
  X.fillStyle = side ? '#0a121c' : '#04070c'; X.fill(hull); X.strokeStyle = 'rgba(170,205,235,.35)'; X.lineWidth = 2; X.stroke(new Path2D('M-120 -26 C-112 -24 -100 -20 -84 -19 L40 -19 C80 -20 104 -28 122 -48'));
  X.fillStyle = '#04070c'; X.fill(new Path2D('M-52 -18 C-54 -44 -48 -62 -36 -64 C-24 -62 -18 -44 -18 -18Z')); X.beginPath(); X.ellipse(-35, -72, 10, 11, 0, 0, 7); X.fill(); X.fill(new Path2D('M-58 -74 L-35 -92 L-12 -74Z'));
  X.lineWidth = 4; X.strokeStyle = '#04070c'; X.beginPath(); X.moveTo(-26, -48); X.lineTo(6, -30); X.moveTo(-104, 22); X.lineTo(8, -40); X.moveTo(56, -18); X.lineTo(56, -92); X.lineTo(80, -92); X.stroke();
  if (lamp > 0) { X.globalCompositeOperation = 'lighter'; const g = (r, a, c) => { const q = X.createRadialGradient(80, -72, 0, 80, -72, r); q.addColorStop(0, c.replace('A', a * lamp)); q.addColorStop(1, c.replace('A', 0)); X.fillStyle = q; X.beginPath(); X.arc(80, -72, r, 0, 7); X.fill(); }; g(230, .30, 'rgba(255,150,60,A)'); g(80, .55, 'rgba(255,190,110,A)'); g(17, 1, 'rgba(255,240,205,A)'); }
  X.restore();
}
function lampPath(x, y, s, a, t, len = 420) { X.save(); X.globalCompositeOperation = 'lighter'; for (let i = 0; i < 34; i++) { const k = i / 34, w = (18 + 70 * k) * s * (.5 + .7 * nz(i * 1.7 + t * 2.2, 3)), ox = (nz(i * .9 + t * 1.5, 7) - .5) * 60 * k * s; X.fillStyle = `rgba(255,${170 - 40 * k | 0},${90 - 40 * k | 0},${a * .30 * (1 - k) ** 1.4 * (.4 + .9 * nz(i * 2.3 + t * 3, 5))})`; X.beginPath(); X.ellipse(x + ox, y + k * len * s, w, 4.5 * s * (1 + k), 0, 0, 7); X.fill(); } X.restore(); }
// 远山：三陆的锯齿海岸
function ridges(y, layers, cols, amp, sc, ox = 0) { layers.forEach((o, j) => { X.beginPath(); X.moveTo(0, y + 6); for (let x = 0; x <= W; x += 6) { const u = (x + ox * (1 + j * .3)) * sc * (1 + j * .35); X.lineTo(x, y + o - amp * (1 - j * .18) * (.75 * nz(u, j + 1) + .3 * nz(u * 2.7, j + 9) + .12 * nz(u * 8, j + 20))); } X.lineTo(W, y + 6); X.closePath(); X.fillStyle = cols[j]; X.fill(); }); }
function shade(a0 = .0, a1 = .82) { const g = X.createLinearGradient(0, 1000, 0, 1500); g.addColorStop(0, `rgba(3,8,16,${a0})`); g.addColorStop(1, `rgba(3,8,16,${a1})`); X.fillStyle = g; X.fillRect(0, 1000, W, 920); }
const sea = (look, o, t) => { X.imageSmoothingQuality = 'high'; X.drawImage(Sea.draw(look, o, t), 0, 0, W, H); };

// ---------- 场景
function nightBoat(t) { // 0–2.5 夜海
  const o = { ro: [0, 2.0, t * .25], ang: [-.20, 0], fov: .95, amp: .62, fog: 120, rough: 190 }; sea('night', { ...o, mD: [-.165, .155, .974] }, t * .8 + 4);
  const h = Sea.proj([0, 2.0, 4000], o).y; ridges(h, [0, 4], ['#0a1624', '#07101b'], 70, .004, 300); const p = Sea.proj([.05, .0, 10.5], o), b = Math.sin(t * 1.5) * 6;
  lampPath(p.x + 140, p.y + 12 + b, 1.7, 1.1, t); boat(p.x, p.y + b, 1.75, Math.sin(t * 1.2 + .5) * .022); shade();
}
function dawnShore(t) { // 2.5–5.5 清晨，村子没了
  const u = t - 2.5, o = { ro: [0, 2.5, -u * .5], ang: [-.10, 0], fov: 1, amp: .30, fog: 46, cloud: .9, rough: 90 }; sea('dawn', o, t * .5);
  const h = Sea.proj([0, 2.5, 4000], o).y; ridges(h + 2, [-46, -14, 6], ['rgba(120,126,130,.55)', 'rgba(82,90,96,.8)', '#3d464c'], 270, .0034, u * 14 + 40);
  const g = X.createLinearGradient(0, h - 210, 0, h + 130); g.addColorStop(0, 'rgba(178,174,166,0)'); g.addColorStop(.6, 'rgba(186,181,172,.62)'); g.addColorStop(1, 'rgba(178,174,166,0)'); X.fillStyle = g; X.fillRect(0, h - 210, W, 340);
  for (let i = 0; i < 74; i++) { // 漂浮的梁和木板
    const z = 4.2 + 34 * rnd(i + 5) ** 1.6, p = Sea.proj([(rnd(i) - .5) * z * .95, .02, z], o); if (p.y > 1500) continue; const l = p.k * (.35 + 1.25 * rnd(i + 40)), a = (rnd(i + 80) - .5) * .5 + Math.sin(t + i) * .02, w = Math.max(2, p.k * .06);
    X.save(); X.translate(p.x, p.y + Math.sin(t * 1.1 + i) * p.k * .012); X.rotate(a); X.fillStyle = `rgba(${22 + z * 2.6 | 0},${24 + z * 2.7 | 0},${27 + z * 2.8 | 0},.95)`; X.fillRect(-l / 2, -w / 2, l, w); if (i % 9 === 0) { X.fillRect(-l * .2, -w * 3.4, w * .8, w * 3.4); X.fillRect(l * .18, -w * 2.2, w * .7, w * 2.2); } X.restore(); }
  const p = Sea.proj([1.5, 0, 11], o); X.save(); X.translate(p.x, p.y); X.rotate(.10); X.fillStyle = '#14181c'; const s = p.k; X.fillRect(-s * .95, -s * 2.0, s * .15, s * 2.1); X.fillRect(s * .75, -s * 1.8, s * .15, s * 1.9); X.fillRect(-s * 1.3, -s * 2.12, s * 2.6, s * .16); X.fillRect(-s * 1.0, -s * 1.62, s * 1.95, s * .11); X.restore();
  shade(0, .72);
}
const topCam = t => { const k = E(t, 5.5, 9.4), q = E(t, 12.7, 13.6); return { ro: [0, mix(15, 74, k) * (1 - q * .55), mix(-8.6, -41, k)], ang: [mix(-1.12, -1.10, k) + q * .5, 0], fov: .9, amp: .42, fog: 1500, foam: 0, rough: 26, cloud: 0, band: mix(150, -66, cl((t - 9.2) / 4.2)), bandA: .55 * F(t, 9.2, 13.6, .5, .4) }; };
function topView(t) { // 5.5–13.6 俯视，船被钉住
  const o = topCam(t); sea('top', o, t * .9 + 10); const g = X.createRadialGradient(540, 760, 300, 540, 820, 1200); g.addColorStop(0, 'rgba(2,8,18,0)'); g.addColorStop(1, 'rgba(2,8,18,.80)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  const p = Sea.proj([0, 0, 0], o), s = p.k / 19, a = 1 - E(t, 12.7, 13.2);
  X.save(); X.translate(p.x, p.y); X.rotate(-.5); X.scale(s, s); X.fillStyle = 'rgba(0,4,10,.5)'; X.beginPath(); X.ellipse(6, 8, 74, 21, 0, 0, 7); X.fill(); X.fillStyle = '#2b2a27'; X.beginPath(); X.moveTo(-70, -13); X.quadraticCurveTo(30, -25, 80, 0); X.quadraticCurveTo(30, 25, -70, 13); X.closePath(); X.fill(); X.fillStyle = '#6a5f50'; X.beginPath(); X.moveTo(-62, -8); X.quadraticCurveTo(28, -17, 62, 0); X.quadraticCurveTo(28, 17, -62, 8); X.closePath(); X.fill(); X.fillStyle = '#231f1b'; for (const q of [-34, -4, 26]) X.fillRect(q, -14, 6, 28); X.fillStyle = '#12100e'; X.beginPath(); X.ellipse(-18, 0, 11, 13, 0, 0, 7); X.fill(); X.fillStyle = '#8b7a58'; X.beginPath(); X.arc(-18, 0, 9.5, 0, 7); X.fill(); X.fillStyle = '#6d5f44'; X.beginPath(); X.arc(-18, 0, 3.5, 0, 7); X.fill(); X.restore();
  X.save(); X.globalCompositeOperation = 'lighter'; const lg = X.createRadialGradient(p.x, p.y, 0, p.x, p.y, 95 * s + 40); lg.addColorStop(0, 'rgba(255,190,110,.75)'); lg.addColorStop(.25, 'rgba(255,150,70,.28)'); lg.addColorStop(1, 'rgba(255,130,50,0)'); X.fillStyle = lg; X.beginPath(); X.arc(p.x, p.y, 95 * s + 40, 0, 7); X.fill(); X.restore();
  const r = 78 + 42 * s, q = E(t, 6.6, 7.3) * a; X.save(); X.globalAlpha = q; X.strokeStyle = AMB; X.lineWidth = 4; for (let i = 0; i < 3; i++) { X.beginPath(); X.arc(p.x, p.y, r * (1.5 - .5 * q), i * 2.094 + t * .25, i * 2.094 + t * .25 + 1.55); X.stroke(); } X.restore();
  leader(p.x + r * .72, p.y - r * .72, 84, -130, '渔船', '离岸约 30 公里', E(t, 7, 7.7) * a);
  if (t > 9.2) { const b = Sea.proj([0, 0, o.band], o), v = F(t, 9.4, 12.9, .4, .3); if (b.y > 60 && b.y < 1130) { X.save(); X.globalAlpha = v; dash(70, b.y, 330, b.y, LINE, 3); txt('海啸波峰', 70, b.y - 20, 32, '#fff', 'left', 700); arrow(200, b.y + 24, 200, b.y + 84, LINE, 4); X.restore(); }
    const h = cl((p.y - b.y) / -60 + .2) * cl(1 - (b.y - p.y) / 520) * (b.y > p.y - 12 ? 1 : 0); if (h > 0) { X.save(); X.globalAlpha = h * .7; X.strokeStyle = LINE; X.lineWidth = 2.5; X.beginPath(); X.arc(p.x, p.y, r + (b.y - p.y) * .45, 0, 7); X.stroke(); X.restore(); } }
  note('示意 · 未按比例', F(t, 9.4, 12.9)); shade(0, .7);
}
// ---------- 横截面水体
const bgDeep = () => { const g = X.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#071320'); g.addColorStop(.45, '#081a2a'); g.addColorStop(1, '#040a12'); X.fillStyle = g; X.fillRect(0, 0, W, H); };
function water({ x0 = 0, x1 = W, surf, bed, t, line = LINE, top: ct = '#2f86bd', mid = '#134a78', low = '#071c33', sheet = 1, seed = 1, n = 260, disp = () => 0, glow = 1, lw = 4 }) {
  const S = 6, P = new Path2D(), B = new Path2D(); let mn = 1e9, mx = 0; for (let x = x0; x <= x1; x += S) { const y = Math.min(surf(x), bed(x)); x === x0 ? P.moveTo(x, y) : P.lineTo(x, y); mn = Math.min(mn, y); mx = Math.max(mx, bed(x)); }
  B.addPath(P); for (let x = x1; x >= x0; x -= S) B.lineTo(x, bed(x)); B.closePath();
  if (sheet) { X.save(); X.beginPath(); X.rect(x0, 0, x1 - x0, H); X.clip(); X.lineWidth = 1.5; for (let j = 1; j < 26; j++) { let pen = 0; X.beginPath(); for (let x = x0; x <= x1; x += 9) { const y = surf(x + j * 5) - j * 4.6 * sheet - (nz(x * .035 + j * 3.1 + t * .7, j) - .5) * 11; if (surf(x) >= bed(x) - 1 || surf(x + j * 5) >= bed(x + j * 5) - 1) { pen = 0; continue; } pen ? X.lineTo(x, y) : X.moveTo(x, y); pen = 1; } const w = Math.exp(-(((j - 5) / 5) ** 2)); X.strokeStyle = `rgba(${110 + 110 * w | 0},${165 + 30 * w | 0},${205 - 25 * w | 0},${.34 * (1 - j / 26) ** 1.3})`; X.stroke(); } X.restore(); }
  X.save(); X.clip(B); const g = X.createLinearGradient(0, mn, 0, mx); g.addColorStop(0, ct); g.addColorStop(.22, mid); g.addColorStop(1, low); X.fillStyle = g; X.fillRect(x0, mn - 5, x1 - x0, mx - mn + 10);
  X.globalCompositeOperation = 'lighter'; for (let i = 0; i < 46; i++) { const x = x0 + (x1 - x0) * rnd(i * 3.3 + seed), y = surf(x), l = (mx - y) * (.3 + .6 * rnd(i + 9)), w = 5 + 24 * rnd(i + 31), a = .10 * (.4 + .6 * nz(t * .5 + i * 7, 4)); const q = X.createLinearGradient(0, y, 0, y + l); q.addColorStop(0, `rgba(150,215,255,${a})`); q.addColorStop(1, 'rgba(120,190,240,0)'); X.fillStyle = q; X.beginPath(); X.moveTo(x, y - 8); X.lineTo(x + w, y - 8); X.lineTo(x + w - l * .16, y + l); X.lineTo(x - l * .16, y + l); X.fill(); }
  for (let i = 0; i < n; i++) { const x = x0 + ((rnd(i + seed * 91) * (x1 - x0 + 80) + t * 3 * rnd(i + 4)) % (x1 - x0 + 80)) - 40, y0 = surf(x), y1 = bed(x); if (y1 - y0 < 14) continue; const y = y0 + 8 + (y1 - y0 - 12) * rnd(i + seed * 13), d = disp(x), r = .8 + 1.7 * rnd(i + 77) ** 3; X.fillStyle = `rgba(205,232,255,${.25 + .6 * rnd(i + 55)})`; if (Math.abs(d) > 1.5) { X.fillRect(x + d - Math.abs(d) * .5, y - r * .6, Math.abs(d), r * 1.2); } else { X.beginPath(); X.arc(x + d, y, r, 0, 7); X.fill(); } } X.restore();
  const Q = new Path2D(); let first = true; for (let x = x0; x <= x1; x += 4) { const a = surf(x), b = bed(x); if (a >= b - 1) { first = true; continue; } first ? Q.moveTo(x, a) : Q.lineTo(x, a); first = false; } glowPath(Q, line, lw, glow);
  // 海底
  X.save(); X.beginPath(); X.moveTo(x0, bed(x0)); for (let x = x0; x <= x1; x += S) X.lineTo(x, bed(x) + 3 * (nz(x * .12, 2) - .5)); X.lineTo(x1, H); X.lineTo(x0, H); X.closePath(); X.clip(); const by = Math.min(bed(x0), bed(x1)); const e = X.createLinearGradient(0, by, 0, mx + 90); e.addColorStop(0, '#5b5248'); e.addColorStop(.35, '#2c2a29'); e.addColorStop(1, 'rgba(8,14,22,0)'); X.fillStyle = e; X.fillRect(x0, by - 6, x1 - x0, mx - by + 100);
  for (let i = 0; i < 240; i++) { const x = x0 + (x1 - x0) * rnd(i + seed * 7), y = bed(x) + 3 + 34 * rnd(i + 3) ** 2; X.fillStyle = `rgba(${rnd(i) > .5 ? '190,175,150' : '10,10,12'},.35)`; X.fillRect(x, y, 6 + 26 * rnd(i + 8), 2.2); } X.restore();
  X.save(); X.lineWidth = 7; X.lineJoin = 'round'; for (let k = 0; k < 13; k++) { X.beginPath(); for (let x = x0; x <= x1; x += S) { const y = bed(x) + 3 + k * 6 + 3 * (nz(x * .12 + k, 2) - .5); x === x0 ? X.moveTo(x, y) : X.lineTo(x, y); } X.strokeStyle = `rgba(${112 - k * 5},${100 - k * 4},${86 - k * 3},${.42 * (1 - k / 13) ** 1.5})`; X.stroke(); } X.restore();
}
function deepBoat(t) { // 13.2–21.6 横截面 → 普通海浪 / 海啸 对比
  bgDeep(); const sp = E(t, 17.1, 17.9), rise = 34 * E(t, 13.9, 15.6), Y = 640, bedY = 1130; const wavy = x => Math.sin(x * .021 - t * 2.1) * 6 + Math.sin(x * .049 + t * 1.6) * 3;
  if (sp < 1) { X.save(); X.globalAlpha = 1 - sp; water({ surf: x => Y + wavy(x) - rise * (1 - .12 * Math.cos(x / 540 - 1)), bed: x => bedY + 16 * Math.sin(x * .004), t, n: 320 }); const by = Y - rise + wavy(540);
    lampPath(700, by + 14, 1.2, .35, t, 200); boat(540, by + 4, 1.5, Math.sin(t * 1.3) * .02, 1, true); const a = E(t, 14.4, 15.1);
    X.globalAlpha = (1 - sp) * a; dash(60, Y, 1020, Y); txt('原来的海面', 62, Y + 44, 28, DIM, 'left', 500); X.strokeStyle = AMB; X.lineWidth = 4; X.beginPath(); X.moveTo(890, Y); X.lineTo(890, Y - rise); X.moveTo(872, Y); X.lineTo(908, Y); X.moveTo(872, Y - rise); X.lineTo(908, Y - rise); X.stroke(); txt('约 40 厘米', 1010, Y - rise - 28, 44, AMB, 'right', 800); X.globalAlpha = (1 - sp) * E(t, 15.3, 16); txt('要好几分钟，才慢慢抬这么高', 78, 300, 36, PALE, 'left', 600); X.restore(); note('示意 · 起伏已放大', (1 - sp) * a); }
  if (sp > 0) { X.save(); X.globalAlpha = sp; const T = t - 17.2, y0 = 470, y1 = 1130, w = 2.1;
    [[0, 520, '普通海浪', '只搅动表层', LINE], [560, 1080, '海啸', '从海面推到海底', AMB]].forEach(([a, b, n, m, col], j) => {
      X.save(); X.beginPath(); X.rect(a, 0, b - a, H); X.clip(); const sf = j ? x => y0 - 15 * Math.sin(T * w) : x => y0 + Math.sin(x * .034 - T * w * 1.5) * 24; water({ x0: a, x1: b, surf: sf, bed: () => y1, t, n: 60, seed: j + 3, sheet: .6 });
      for (let c = 0; c < 6; c++) for (let r = 0; r < 10; r++) { const x = a + 56 + c * 82, d = r / 9.3, y = y0 + 40 + d * (y1 - y0 - 70), k = j ? 1 : Math.exp(-d * 4.2), R = j ? 34 : 26, ph = j ? T * w : T * w * 1.5 - x * .034, ry = j ? 8 * (1 - d) : R * k; const px = x + R * k * (j ? Math.sin(ph) : Math.cos(ph)), py = y - ry * (j ? Math.cos(ph) : Math.sin(-ph)) * (j ? 0 : 1);
          X.strokeStyle = `rgba(200,225,250,${.12 + .2 * k})`; X.lineWidth = 2; X.beginPath(); X.ellipse(x, y, Math.max(.5, R * k), Math.max(.5, j ? 1 : ry), 0, 0, 7); X.stroke(); X.save(); X.globalCompositeOperation = 'lighter'; X.fillStyle = col; X.globalAlpha = sp * (.35 + .65 * k); X.beginPath(); X.arc(px, py, 5.6, 0, 7); X.fill(); X.globalAlpha *= .22; X.beginPath(); X.arc(px, py, 14, 0, 7); X.fill(); X.restore(); }
      X.restore(); const q = E(t, 17.7 + j * .7, 18.3 + j * .7); X.globalAlpha = sp * q; txt(n, a + (j ? 10 : 78), 318, 46, col === AMB ? AMB : '#fff', 'left', 800); txt(m, a + (j ? 10 : 78), 368, 31, DIM, 'left', 500); X.globalAlpha = sp; });
    X.fillStyle = '#071320'; X.fillRect(520, 380, 40, 860); X.restore(); note('示意 · 幅度已放大', sp); }
}
const DEP = s => s < .3 ? 4000 : s < .62 ? mix(4000, 200, E(s, .3, .62)) : s < .8 ? mix(200, 60, (s - .62) / .18) : mix(60, 10, cl((s - .8) / .14)), yD = d => 640 + 470 * (d / 4000) ** .42;
function runDeep(t) { // 21.4–30 深→浅，速度读数
  bgDeep(); const k = (t - 21.4) / 8.4, s = cl(.10 + .86 * (1 - (1 - cl(k)) ** 1.75)), PX = 5200, cam = s * PX - 560, d = DEP(s), v = Math.sqrt(9.81 * d) * 3.6, A = 24 * (4000 / d) ** .27, wd = 130 + 330 * (d / 4000) ** .42;
  const hump = x => A * Math.exp(-(((x + cam - s * PX) / wd) ** 2)); water({ surf: x => 640 - hump(x) + Math.sin(x * .03 + cam * .03 + t * 2) * 2.4, bed: x => yD(DEP((x + cam) / PX)), t, n: 300, seed: 5, disp: x => 26 * hump(x) / A * (v / 713 + .15), glow: 1 });
  const cx = 560, a = E(t, 21.7, 22.3); X.save(); X.globalAlpha = a; arrow(cx - 60, 640 - A - 60, cx - 60 + 50 + 170 * v / 713, 640 - A - 60, AMB, 6); dash(cx, 640, cx, yD(d) - 6, 'rgba(220,235,250,.5)');
  txt(d >= 1000 ? `水深 ${Math.round(d / 10) * 10} 米` : `水深 ${Math.round(d)} 米`, cx + 20, (640 + yD(d)) / 2 + 12, 34, '#fff', 'left', 700); txt('时速', 78, 236, 36, DIM, 'left', 600); txt(`${Math.round(v)}`, 160, 246, 118, AMB, 'left', 800); X.font = '800 118px Hei'; const nw = X.measureText(`${Math.round(v)}`).width; txt('公里', 176 + nw, 244, 40, '#fff', 'left', 700);
  X.fillStyle = 'rgba(200,225,250,.16)'; X.fillRect(78, 292, 924, 8); X.fillStyle = AMB; X.fillRect(78, 292, 924 * v / 800, 8); const mk = (kmh, n) => { const x = 78 + 924 * kmh / 800; X.fillStyle = 'rgba(230,240,250,.8)'; X.fillRect(x - 1.5, 286, 3, 22); txt(n, x, 342, 28, PALE, kmh > 700 ? 'right' : 'center', 600); }; mk(40, '市区汽车'); mk(300, '高铁'); mk(760, '客机'); X.restore(); note('按水深计算 · 竖直方向已放大', a * 0 + 0); X.save(); X.globalAlpha = a; txt('速度按水深计算 · 起伏已放大', 1002, 1218, 27, DIM, 'right', 400); X.restore();
}
function cars(t) { // 29.8–34.4 车流 → 堆成浪
  bgDeep(); const u = t - 29.8, m = E(t, 33.3, 34.4), N = 17, brake = E(u, .9, 1.6); X.save(); const g = X.createLinearGradient(0, 520, 0, 900); g.addColorStop(0, 'rgba(20,34,50,0)'); g.addColorStop(.5, 'rgba(24,40,58,.9)'); g.addColorStop(1, 'rgba(20,34,50,0)'); X.globalAlpha = 1 - m; X.fillStyle = g; X.fillRect(0, 520, W, 380); for (let i = 0; i < 4; i++) { X.save(); X.setLineDash([46, 38]); X.lineDashOffset = 0; X.strokeStyle = `rgba(200,220,240,${i % 3 ? .22 : .5})`; if (i % 3 === 0) X.setLineDash([]); X.lineWidth = 3; X.beginPath(); X.moveTo(0, 560 + i * 95); X.lineTo(W, 560 + i * 95); X.stroke(); X.restore(); } X.restore();
  const pos = tau => { let x = tau * 430; const z = 640; if (x > z) x = z + (x - z) * mix(1, .44, brake); return x; };
  X.save(); X.globalCompositeOperation = 'lighter'; for (let L = 0; L < 3; L++) for (let i = 0; i < N; i++) { const tau = u * .95 + 2.6 - i * .44 - L * .13, x = pos(tau) - 40; if (x < -60 || x > 1200) continue; const y = 608 + L * 95, sl = x > 600 && brake > .2, q = E(t, 33.3 + .4 * rnd(i + L * 40), 34.3), tx = x, ty = mix(y, 640 - (x > 560 ? 150 * Math.exp(-(((x - 800) / 170) ** 2)) : 10) + (L * 34 + 14 * rnd(i)), q);
    X.save(); X.globalAlpha = 1 - q * .55; if (q < .5) { X.globalCompositeOperation = 'source-over'; X.fillStyle = '#16222f'; X.beginPath(); X.roundRect(tx - 36, ty - 17, 72, 34, 10); X.fill(); X.fillStyle = '#26394c'; X.beginPath(); X.roundRect(tx - 16, ty - 13, 32, 26, 6); X.fill(); X.globalCompositeOperation = 'lighter'; }
    const hd = X.createLinearGradient(tx + 34, 0, tx + 130, 0); hd.addColorStop(0, 'rgba(255,240,205,.40)'); hd.addColorStop(1, 'rgba(255,240,205,0)'); if (q < .6) { X.fillStyle = hd; X.beginPath(); X.moveTo(tx + 34, ty - 8); X.lineTo(tx + 130, ty - 26); X.lineTo(tx + 130, ty + 26); X.lineTo(tx + 34, ty + 8); X.fill(); }
    const c = sl ? '255,70,45' : '200,48,38', R = sl ? 46 : 24, rg = X.createRadialGradient(tx - 36, ty, 0, tx - 36, ty, R); rg.addColorStop(0, `rgba(${q > .5 ? '205,232,255' : c},.95)`); rg.addColorStop(1, `rgba(${q > .5 ? '120,190,240' : c},0)`); X.fillStyle = rg; X.beginPath(); X.arc(tx - 36, ty, R, 0, 7); X.fill(); X.restore(); } X.restore();
  const a = E(u, .9, 1.4) * (1 - m); X.save(); X.globalAlpha = a; txt('前车减速', 830, 480, 38, AMB, 'left', 700); arrow(960, 500, 960, 548, AMB, 4); txt('后车还在按原速开', 78, 480, 38, '#fff', 'left', 700); arrow(80, 512, 300, 512, LINE, 5); X.restore();
}
// ---------- 模拟数据
const SX = SIM.x, sdx = SX[1] - SX[0], at = (row, x) => { const i = cl((x - SX[0]) / sdx, 0, SX.length - 1.001), k = i | 0, a = row[k], b = row[k + 1]; return a == null || b == null ? null : mix(a, b, i - k); }, bedAt = x => at(SIM.z, x), rowT = (k, s) => { const i = cl(s / SIM.dt, 0, SIM[k].length - 1.001), a = SIM[k][i | 0], b = SIM[k][(i | 0) + 1], f = i % 1; return x => { const p = at(a, x), q = at(b, x); return p == null ? (q == null ? null : q) : q == null ? p : mix(p, q, f); }; };
const TM = {}; for (const k of ['flat', 'bay']) { let m = -9, w = 0; SIM[k].forEach((r, i) => SX.forEach((x, j) => { if (x > SIM.L && r[j] != null && r[j] > m) { m = r[j]; w = i; } })); TM[k] = w * SIM.dt; }
const peak = (f, a = 8000, b = 33000) => { let m = 0, p = a; for (let x = a; x < b; x += 100) { const v = f(x); if (v != null && v > m) { m = v; p = x; } } return [m, p]; };
function shoal(t) { // 34.2–38.5 模拟：前沿慢、后部追
  bgDeep(); const a = E(t, 34, 34.5), s = mix(640, 1500, E(t, 34.1, 38.3) * .55 + .45 * cl((t - 34.1) / 4.2)), f = rowT('flat', s), [m, px] = peak(f), xa = 12500, xb = 35200, sx = x => (x - xa) / (xb - xa) * W, ix = p => xa + p / W * (xb - xa), Y = 720, V = 185; const sf = x => { const v = f(ix(x)); return v == null ? 9999 : Y - v * V; }, bd = x => { const z = bedAt(ix(x)); return Y + (z < 0 ? 370 * (-z / 145) ** .62 : -Math.min(z * V, 26 + 190 * (1 - Math.exp(-(ix(x) - SIM.L) / 1300)))); };
  X.save(); X.globalAlpha = a; water({ surf: sf, bed: bd, t, n: 300, seed: 8, disp: x => 14 * cl((Y - sf(x)) / V) });
  const hf = m / 2; let xf = px, xr = px; while (xf < 33000 && (f(xf) ?? 0) > hf) xf += 40; while (xr > 0 && (f(xr) ?? 0) > hf) xr -= 40; const q = E(t, 34.7, 35.2) * a; X.globalAlpha = q; const y = Y - hf * V, yb = Y - m * V - 74; for (const [x, c] of [[xr, AMB], [xf, LINE]]) { X.strokeStyle = 'rgba(230,240,250,.75)'; X.lineWidth = 2.5; X.beginPath(); X.moveTo(sx(x), y); X.lineTo(sx(x), yb); X.stroke(); X.fillStyle = c; X.beginPath(); X.arc(sx(x), y, 10, 0, 7); X.fill(); X.strokeStyle = '#04101c'; X.lineWidth = 3; X.stroke(); } X.strokeStyle = 'rgba(230,240,250,.75)'; X.beginPath(); X.moveTo(sx(xr), yb); X.lineTo(sx(xf), yb); X.stroke();
  const mid = cl((sx(xr) + sx(xf)) / 2, 170, 900); txt(`前后相距 ${((xf - xr) / 1000).toFixed(1)} 公里`, mid, yb - 22, 36, '#fff', 'center', 700); txt('海岸', 1000, Y - 215, 30, PALE, 'center', 600); txt('浪高', 78, 236, 36, DIM, 'left', 600); txt(m.toFixed(1), 160, 246, 118, AMB, 'left', 800); txt('米', 350, 244, 40, '#fff', 'left', 700); txt('本次模拟 · 竖直方向已放大', 1002, 1218, 27, DIM, 'right', 400); X.restore();
}
function coasts(t) { // 38.4–50.7 同一道浪，两种海岸
  bgDeep(); const a = E(t, 38.3, 38.9), sg = t < 42.2 ? mix(760, 1120, cl((t - 38.8) / 3.4)) : mix(1120, 1640, cl((t - 42.2) / 4.2)), xa = 20500, xb = 32640, ix = p => xa + p / W * (xb - xa), sx = x => (x - xa) / (xb - xa) * W;
  [['flat', '平直海岸', 176, LINE], ['bay', '收窄的海湾', 692, AMB]].forEach(([k, n, y0, col], j) => {
    const q = E(t, 38.4 + j * .5, 39 + j * .5); X.save(); X.globalAlpha = q; X.translate(0, (1 - q) * 60); const f = rowT(k, Math.min(sg, TM[k])), mid = y0 + 108, hw = 74, wid = x => j ? at(SIM.b, x) : 1;
    // 俯视图
    X.save(); X.beginPath(); X.rect(0, y0 + 32, W, 152); X.clip(); X.fillStyle = '#2a2c2c'; X.fillRect(0, y0 + 32, W, 152); for (let i = 0; i < 260; i++) { X.fillStyle = `rgba(${rnd(i) > .5 ? '120,130,118' : '8,12,14'},.20)`; X.beginPath(); X.ellipse(rnd(i + 2) * W, y0 + 32 + rnd(i + 5) * 152, 8 + 26 * rnd(i + 7), 4 + 9 * rnd(i + 9), .3, 0, 7); X.fill(); }
    const cw = 5, edge = x => j ? hw * wid(ix(x)) : 80; const cp = new Path2D(); const lim = sx(SIM.L); cp.moveTo(0, mid - edge(0)); for (let x = 0; x <= lim; x += 8) cp.lineTo(x, mid - edge(x) - 3 * (nz(x * .05, j) - .5)); for (let x = lim; x >= 0; x -= 8) cp.lineTo(x, mid + edge(x) + 3 * (nz(x * .05, j + 4) - .5)); cp.closePath(); X.save(); X.clip(cp); for (let x = 0; x < lim; x += cw) { const v = f(ix(x) + 0) ?? 0, b = cl(v / 1.5) ** .7; X.fillStyle = `rgb(${mix(14, 175, b) | 0},${mix(58, 222, b) | 0},${mix(98, 250, b) | 0})`; X.fillRect(x, y0, cw + 1, 260); } X.restore(); X.strokeStyle = 'rgba(215,205,180,.75)'; X.lineWidth = 3; X.stroke(cp); X.restore();
    txt('从上往下看', 78, y0 + 74, 26, 'rgba(230,240,250,.75)', 'left', 500); txt('从侧面看', 78, y0 + 234, 26, 'rgba(230,240,250,.75)', 'left', 500);
    // 剖面
    const Y = y0 + 398, V = 47; X.save(); X.beginPath(); X.rect(0, y0 + 186, W, 290); X.clip(); water({ surf: x => { const v = f(ix(x)); return v == null ? 9999 : Y - v * V; }, bed: x => { const z = bedAt(ix(x)); return Y + (z < 0 ? 62 * (-z / 75) ** .7 : -Math.min(z * V, 14 + 90 * (1 - Math.exp(-(ix(x) - SIM.L) / 500)))); }, t, n: 120, seed: 11 + j, sheet: .35, line: col, lw: 3.4 }); X.restore();
    txt(n, 78, y0 + 8, 42, j ? AMB : '#fff', 'left', 800); const done = E(t, 46.5, 47), [m] = peak(f, xa, 32640); txt(done > .5 ? '最高爬到' : '浪高', 800, y0 + 6, 30, DIM, 'right', 600); txt((done > .5 ? SIM.run[k] : m).toFixed(1) + ' 米', 1002, y0 + 10, 58, j ? AMB : '#fff', 'right', 800);
    X.restore(); });
  X.save(); X.globalAlpha = E(t, 40, 40.6) * a; txt('本次模拟：水深、来浪完全相同，只改海湾宽度', 1002, 1212, 27, DIM, 'right', 400); X.restore();
}
function wallShot(t) { // 50.6–55.2 站在岸上看
  const u = t - 50.6, o = { ro: [0, 2.1, 0], ang: [mix(.02, .20, E(u, .4, 4.6)), 0], fov: 1.05, amp: .7, fog: 170, foam: .5, wz: mix(88, 21, cl(u / 4.6) ** 1.1), wh: mix(17, 21, cl(u / 4.6)), ww: 9, rough: 120, cloud: .9, moonS: 1.2 }; sea('night', { ...o, skH: [.050, .085, .13], scat: [.03, .15, .21], mD: (() => { const v = [-.20, .50, 1], l = Math.hypot(...v); return v.map(k => k / l); })() }, t * .9);
  X.save(); X.globalCompositeOperation = 'lighter'; const k = cl(u / 4.6), cy = Sea.proj([0, o.wh, o.wz + o.ww], o).y; // 浪尖飞沫
  for (let i = 0; i < 420; i++) { const life = (t * (.35 + .4 * rnd(i + 2)) + rnd(i)) % 1, x = rnd(i + 11 + Math.floor(t * (.35 + .4 * rnd(i + 2)) + rnd(i)) * 3) * (W + 120) - 60 - life * 60, y = cy + 30 - Math.sin(life * 3.14) * (50 + 150 * rnd(i + 5)) * (.45 + k) + life * 70, z = (.8 + 2.4 * rnd(i + 7) ** 3) * (.6 + .7 * k); X.fillStyle = `rgba(190,212,228,${.24 * Math.sin(life * 3.14) * rnd(i + 8)})`; X.beginPath(); X.arc(x, y, z, 0, 7); X.fill(); }
  X.restore(); shade(.0, .8); // 屋顶剪影
  X.fillStyle = '#03060b'; const by = 1920; for (const [x, w, h] of [[-90, 520, 560], [360, 330, 440], [650, 560, 610]]) { const y = by - h; X.beginPath(); X.moveTo(x - 40, y + 130); X.quadraticCurveTo(x + w * .18, y + 90, x + w * .3, y); X.lineTo(x + w * .7, y); X.quadraticCurveTo(x + w * .82, y + 90, x + w + 40, y + 130); X.lineTo(x + w, y + 150); X.lineTo(x + w, by); X.lineTo(x, by); X.lineTo(x, y + 150); X.closePath(); X.fill(); }
  X.save(); X.globalCompositeOperation = 'lighter'; const wx = 846, wy = 1530, fl = .85 + .15 * nz(t * 6, 3), g = X.createRadialGradient(wx, wy, 0, wx, wy, 210); g.addColorStop(0, `rgba(255,170,85,${.42 * fl})`); g.addColorStop(1, 'rgba(255,130,50,0)'); X.fillStyle = g; X.fillRect(wx - 210, wy - 210, 420, 420); X.restore();
  X.fillStyle = `rgba(255,${190 * fl + 20 | 0},120,.95)`; X.fillRect(wx - 42, wy - 34, 84, 68); X.fillStyle = '#03060b'; for (const q of [-15, 13]) X.fillRect(wx + q, wy - 34, 4, 68); X.fillRect(wx - 42, wy - 3, 84, 4);
}
function climb(t) { // 55–59.4 水沿山坡爬到 38.2 米
  bgDeep(); const u = E(t, 55.2, 58), M = 15.2, Y = 960, hm = 38.2 * u, sl = .98, hill = x => Y + 160 - Math.max(0, x - 60) * mix(.55, 1.16, cl((x - 60) / 640)), shore = (() => { let x = 0; while (x < W && hill(x) > Y - hm * M) x += 2; return x; })();
  const surf = x => Y - hm * M * (.36 + .64 * cl(x / shore) ** 2.2) + Math.sin(x * .03 - t * 4) * 5 * (1 - .5 * u), rough = x => hill(x) + 9 * (nz(x * .035, 6) - .5);
  X.save(); const hg = X.createLinearGradient(0, 300, 0, 1230); hg.addColorStop(0, '#26292b'); hg.addColorStop(.7, '#171c22'); hg.addColorStop(1, 'rgba(6,12,20,0)'); X.fillStyle = hg; X.beginPath(); X.moveTo(0, rough(0)); for (let x = 0; x <= W; x += 6) X.lineTo(x, rough(x)); X.lineTo(W, H); X.lineTo(0, H); X.closePath(); X.fill(); X.restore();
  water({ surf, bed: x => Math.min(1130, rough(x)), t, n: 240, seed: 21, sheet: .8, disp: x => 16 * (1 - u) });
  const a = E(t, 55.6, 56.2), bx = 800; X.save(); X.globalAlpha = a; for (let f = 0; f < 13; f++) { const on = hm >= (f + 1) * 3 - 1.5; for (let c = 0; c < 4; c++) { X.fillStyle = on ? `rgba(255,205,140,${.5 + .4 * rnd(f * 4 + c)})` : 'rgba(180,205,230,.14)'; X.fillRect(bx + 14 + c * 36, Y - (f + 1) * 3 * M + 12, 24, 22); } } X.strokeStyle = 'rgba(200,220,240,.55)'; X.lineWidth = 3; X.strokeRect(bx, Y - 39 * M, 160, 39 * M);
  dash(60, Y, 1020, Y); txt('平时的海面', 1016, Y + 42, 27, DIM, 'right', 500); dash(shore, Y - hm * M, bx, Y - hm * M, AMB, 3); arrow(bx - 34, Y, bx - 34, Y - hm * M + 6, AMB, 5); txt(hm.toFixed(1), 78, 246, 118, AMB, 'left', 800); X.font = '800 118px Hei'; const w = X.measureText(hm.toFixed(1)).width; txt('米', 94 + w, 244, 40, '#fff', 'left', 700); X.globalAlpha = E(t, 57.6, 58.1); txt('约 13 层楼高', 78, 312, 38, PALE, 'left', 700);
  X.globalAlpha = a; txt('绫里湾 · 爬高实测记录', 1002, 190, 32, PALE, 'right', 600); txt('地形为示意', 1002, 234, 27, DIM, 'right', 400); X.restore();
}
function endSea(t) { // 59.4–68 回到那条船
  const u = t - 59.4, k = E(u, 0, 8.6), o = { ro: [0, mix(5.6, 2.3, k), mix(-9, -1.5, k)], ang: [mix(-.16, -.075, k), 0], fov: .95, amp: .55, fog: 120, rough: 190 }; sea('night', o, t * .7 + 40); const h = Sea.proj([0, o.ro[1], 6000], o).y; ridges(h, [0, 5], ['#0b1928', '#07111c'], 92, .0036, 620);
  X.save(); X.globalCompositeOperation = 'lighter'; for (let i = 0; i < 26; i++) { const off = 1 - E(t, 60.6 + 2.0 * rnd(i + 3), 60.75 + 2.0 * rnd(i + 3)), x = 560 + 400 * rnd(i + 60), y = h - 4 - 13 * rnd(i + 90); if (off <= 0) continue; const g = X.createRadialGradient(x, y, 0, x, y, 15); g.addColorStop(0, `rgba(255,205,130,${.95 * off})`); g.addColorStop(.25, `rgba(255,170,90,${.4 * off})`); g.addColorStop(1, 'rgba(255,140,60,0)'); X.fillStyle = g; X.fillRect(x - 15, y - 15, 30, 30); X.fillStyle = `rgba(255,170,90,${.12 * off})`; X.fillRect(x - 1.5, h + 4, 3, 46); } X.restore();
  const p = Sea.proj([-.9, 0, 10.5], o), lift = -p.k * .32 * Math.exp(-(((t - 61.4) / .95) ** 2)), b = Math.sin(t * 1.2) * 4 + lift, s = p.k / 82; lampPath(p.x + 80 * s, p.y + 10 + b, s, 1, t); boat(p.x, p.y + b, s, Math.sin(t + .5) * .02 - .03 * Math.exp(-(((t - 60.9) / .5) ** 2)) + .03 * Math.exp(-(((t - 61.9) / .5) ** 2))); shade();
  const e = E(t, 67.2, 67.95); if (e) { X.fillStyle = `rgba(2,5,10,${e})`; X.fillRect(0, 0, W, H); X.save(); X.globalAlpha = e; X.translate(0, 0); X.globalCompositeOperation = 'lighter'; const lx = p.x + 80 * s, ly = p.y + b - 72 * s, g = X.createRadialGradient(lx, ly, 0, lx, ly, 60); g.addColorStop(0, 'rgba(255,225,170,.95)'); g.addColorStop(.3, 'rgba(255,160,80,.4)'); g.addColorStop(1, 'rgba(255,140,60,0)'); X.fillStyle = g; X.fillRect(lx - 60, ly - 60, 120, 120); X.restore(); }
}
// ---------- 剪辑表 [开始, 场景, 与上一场叠化秒数]
const CUT = [[0, nightBoat, 0], [2.5, dawnShore, 0], [5.5, topView, 0], [13.15, deepBoat, .45], [21.45, runDeep, .4], [29.8, cars, .35], [34.05, shoal, .5], [38.4, coasts, .35], [50.6, wallShot, 0], [55.1, climb, 0], [59.4, endSea, 0]];
const NOISE = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const q = c.getContext('2d'), d = q.createImageData(512, 512); for (let i = 0; i < d.data.length; i += 4) { const v = rnd(i * .37) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } q.putImageData(d, 0, 0); return c; })();
const TMP = document.createElement('canvas'); TMP.width = W; TMP.height = H; const TX = TMP.getContext('2d');
window.renderAt = t => {
  X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; let i = CUT.length - 1; while (CUT[i][0] > t) i--; const [a, fn, x] = CUT[i];
  if (x && t < a + x) { fn(t); TX.drawImage(C, 0, 0); X.globalAlpha = 1; CUT[i - 1][1](t); X.globalAlpha = E(t, a, a + x); X.drawImage(TMP, 0, 0); X.globalAlpha = 1; } else fn(t);
  const g = X.createRadialGradient(540, 860, 620, 540, 900, 1250); g.addColorStop(0, 'rgba(0,3,10,0)'); g.addColorStop(1, 'rgba(0,3,10,.50)'); X.fillStyle = g; X.fillRect(0, 0, W, H);
  X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = .085; const f = Math.round(t * 24), ox = -(rnd(f) * 512 | 0), oy = -(rnd(f + 9) * 512 | 0); for (let y = oy; y < H; y += 512) for (let q = ox; q < W; q += 512) X.drawImage(NOISE, q, y); X.restore();
  cards(t);
};
Promise.all(['800 66px Song', '500 34px Hei', '600 34px Hei', '700 34px Hei', '800 118px Hei', '400 27px Hei'].map(f => document.fonts.load(f, '海啸 0123'))).then(() => { window.__ready = true; });
