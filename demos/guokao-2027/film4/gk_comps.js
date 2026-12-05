  // ======== 国考专用组件 ========
  // 历年过审人数柱状图：最后一根回落，红箭头
  trend(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:70px'), cv = canvas(r), sr = css(el('div', 'src', p.src, r), '');
    const st = css(el('div', 'stamp', p.stamp, r), 'left:1240px;top:150px;font-size:70px');
    return u => { const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); set(t, eOut(seg(u, 0, .3))); set(sr, eOut(seg(u, .3, .3)));
      const n = p.data.length, mx = Math.max(...p.data.map(x => x[1])), X = i => 200 + i * (1560 / n), bw = 1560 / n * .62, base = 930;
      p.data.forEach(([lab, v], i) => { const k = eOut(seg(u, .2 + i * .12, .5)), last = i === n - 1, h = 600 * v / mx * k;
        g.fillStyle = last ? '#E8341F' : (i === n - 2 ? '#F3B35A' : '#8D8270'); g.fillRect(X(i), base - h, bw, h);
        g.font = '500 34px Oswald'; g.fillStyle = 'rgba(240,230,210,.75)'; g.textAlign = 'center'; g.fillText(lab, X(i) + bw / 2, base + 46);
        if (k > .9) { g.font = `500 ${last || i === n - 2 ? 44 : 34}px Oswald`; g.fillStyle = last ? '#FF6A50' : '#F2E6CE'; g.fillText(v, X(i) + bw / 2, base - h - 16); } g.textAlign = 'left'; });
      const a = .2 + n * .12 + .3, k = eInOut(seg(u, a, .6)); if (k > 0) { const x0 = X(n - 2) + bw / 2, y0 = base - 600 * p.data[n - 2][1] / mx - 70, x1 = X(n - 1) + bw / 2, y1 = base - 600 * p.data[n - 1][1] / mx - 70;
        g.strokeStyle = '#E8341F'; g.lineWidth = 9; g.beginPath(); g.moveTo(x0, y0 - 30); g.lineTo(lerp(x0, x1, k), lerp(y0 - 30, y1 - 20, k)); g.stroke(); }
      slam(st, u, a + .5, -5); }; },
  // 1 个岗位 vs 几千人：点阵铺满，一把亮色椅子
  onevs(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:60px;font-size:64px'), cv = canvas(r);
    const a = css(el('div', 'tag', p.a, r), 'left:96px;top:900px'), b = css(el('div', 'big', '', r), 'right:110px;top:845px;font:400 120px Display;color:#F3B35A');
    const pts = [], rr = rng(11); for (let i = 0; i < p.n; i++) pts.push([170 + rr() * 1580, 200 + rr() * 610, rr()]);
    return u => { const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); set(t, eOut(seg(u, 0, .3))); const d = DUR_SHOT(r), k = eOut(seg(u, .5, Math.min(2.2, d * .55)));
      g.fillStyle = 'rgba(240,230,210,.55)'; for (const [x, y, q] of pts) if (q < k) { g.beginPath(); g.arc(x, y, 4.2, 0, 7); g.fill(); }
      const s = eBack(seg(u, .1, .5)); g.fillStyle = '#E8341F'; g.beginPath(); g.arc(960, 505, 34 * s, 0, 7); g.fill(); g.strokeStyle = '#F2E6CE'; g.lineWidth = 6; g.stroke();
      pop(a, u, .3, 'rotate(-1deg)'); b.innerHTML = `${Math.round(p.count * k).toLocaleString()}<span class="serif" style="font-size:54px"> ${p.unit}</span>`; set(b, eOut(seg(u, .5, .3))); }; },
  // 两个比值并排：左旧右新
  ratio2(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:0;right:0;text-align:center;top:110px;font-size:72px');
    const mk = (lab, v, x, hot) => { const c = css(el('div', 'L', `<div style="font:900 52px Sans;color:${hot ? '#F3B35A' : 'rgba(240,230,210,.7)'}">${lab}</div><div style="font:400 230px Display;color:${hot ? '#F3B35A' : '#F2E6CE'};line-height:1.1">${v}</div>`, r), `left:${x}px;top:330px;width:700px;text-align:center`); return c; };
    const A = mk(p.la, p.a, 160, false), B = mk(p.lb, p.b, 1060, true), ar = css(el('div', 'big', '→', r), 'left:900px;top:430px;font:400 140px Display;color:#E07A3F');
    const nt = p.note ? css(el('div', 'stamp', p.note, r), 'left:50%;top:800px;font-size:64px') : null, sr = p.src ? css(el('div', 'src', p.src, r), '') : null;
    return u => { set(t, eOut(seg(u, 0, .3))); pop(A, u, .2); set(ar, eOut(seg(u, (p.at || 1.0) - .3, .3))); pop(B, u, p.at || 1.0); if (nt) { const s = seg(u, (p.at || 1.0) + .6, .2); set(nt, s > 0 ? 1 : 0, `translateX(-50%) rotate(-4deg) scale(${lerp(2.2, 1, eOut(s))})`); } if (sr) set(sr, eOut(seg(u, .3, .3))); }; },
  // 分子 / 分母：两年并排
  fraction(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:0;right:0;text-align:center;top:90px;font-size:68px');
    const cols = p.cols.map(([yr, top, bot, res], j) => { const x = 230 + j * 820, hot = j === 1;
      return { yr: css(el('div', 'big serif', yr, r), `left:${x}px;width:640px;text-align:center;top:260px;font-size:58px;color:${hot ? '#F3B35A' : '#F2E6CE'}`),
        top: css(el('div', 'big', top, r), `left:${x}px;width:640px;text-align:center;top:350px;font:400 120px Display`),
        bar: css(el('div', 'L', '', r), `left:${x + 60}px;width:520px;top:520px;height:10px;background:#F2E6CE`),
        bot: css(el('div', 'big', bot, r), `left:${x}px;width:640px;text-align:center;top:550px;font:400 120px Display`),
        res: css(el('div', 'stamp', res, r), `left:${x + 320}px;top:760px;font-size:80px;${hot ? '' : 'color:#CFC3AE;border-color:#CFC3AE'}`) }; });
    const lt = css(el('div', 'tag small', '过审人数', r), 'left:40px;top:390px'), lb = css(el('div', 'tag small', '招录名额', r), 'left:40px;top:590px');
    return u => { set(t, eOut(seg(u, 0, .3))); set(lt, eOut(seg(u, .3, .3))); set(lb, eOut(seg(u, .6, .3)));
      cols.forEach((c, j) => { const a = .3 + j * (p.at || 1.2); set(c.yr, eOut(seg(u, a, .3))); set(c.top, eOut(seg(u, a + .15, .3))); c.bar.style.transform = `scaleX(${eOut(seg(u, a + .2, .4))})`; set(c.bot, eOut(seg(u, a + .4, .3)));
        const s = seg(u, a + .9, .2); set(c.res, s > 0 ? 1 : 0, `translateX(-50%) rotate(-4deg) scale(${lerp(2.2, 1, eOut(s))})`); }); }; },
  // 参考率：半圆表，指针从去年走到今年
  gauge(r, p) { const cv = canvas(r), t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:70px'), n = css(el('div', 'big', '', r), 'left:0;right:0;text-align:center;top:560px;font:400 170px Display;color:#F3B35A');
    const s = css(el('div', 'tag', p.sub, r), 'left:50%;top:800px'), sr = css(el('div', 'src', p.src, r), '');
    return u => { const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); set(t, eOut(seg(u, 0, .3))); set(sr, eOut(seg(u, .3, .3)));
      const cx = 960, cy = 620, R = 380, A = v => Math.PI * (1 + (v - 80) / 15); g.lineWidth = 46; g.strokeStyle = '#3A2E26'; g.beginPath(); g.arc(cx, cy, R, Math.PI, 2 * Math.PI); g.stroke();
      g.font = '500 38px Oswald'; g.fillStyle = 'rgba(240,230,210,.6)'; g.textAlign = 'center'; for (const v of [80, 85, 90, 95]) { const a = A(v); g.fillText(v + '%', cx + (R + 70) * Math.cos(a), cy + (R + 70) * Math.sin(a) + 12); }
      const v0 = p.from, v1 = p.to, k = eInOut(seg(u, p.at || 1.2, .9)), v = lerp(v0, v1, k), k0 = eOut(seg(u, .2, .8));
      g.strokeStyle = '#8D8270'; g.beginPath(); g.arc(cx, cy, R, Math.PI, A(lerp(80, v0, k0))); g.stroke(); if (k > 0) { g.strokeStyle = '#E8341F'; g.beginPath(); g.arc(cx, cy, R, A(v0), A(v)); g.stroke(); }
      const a = A(k0 < 1 ? lerp(80, v0, k0) : v); g.strokeStyle = '#F2E6CE'; g.lineWidth = 10; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + (R - 70) * Math.cos(a), cy + (R - 70) * Math.sin(a)); g.stroke(); g.textAlign = 'left';
      n.innerHTML = `${(k0 < 1 ? lerp(80, v0, k0) : v).toFixed(1)}<span class="serif" style="font-size:80px">%</span>`; pop(s, u, (p.at || 1.2) + .9, 'translateX(-50%)'); }; },
  // 漏斗：一层层往下收
  funnel(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:60px;font-size:66px'), sr = css(el('div', 'src', p.src, r), '');
    const mx = p.rows[0][1], rows = p.rows.map(([lab, v, txt], i) => { const y = 200 + i * 150, w = Math.max(90, 1300 * Math.sqrt(v / mx)), hot = i === p.hot;
      return { bar: css(el('div', 'L', '', r), `left:${1020 - w / 2}px;top:${y}px;width:${w}px;height:112px;background:${hot ? '#E8341F' : (i === p.rows.length - 1 ? '#F3B35A' : '#8D8270')};transform-origin:50% 50%`),
        lab: css(el('div', 'big serif', lab, r), `left:96px;top:${y + 22}px;font-size:50px;width:330px`), num: css(el('div', 'big', `${v}<span class="serif" style="font-size:40px"> 万</span>`, r), `left:${1020 + w / 2 + 30}px;top:${y + 10}px;font:400 78px Display;color:${hot ? '#FF6A50' : '#F2E6CE'}`),
        txt: txt ? css(el('div', 'tag small', txt, r), `left:${1020 - w / 2 + 20}px;top:${y + 26}px;font-size:30px`) : null }; });
    return u => { set(t, eOut(seg(u, 0, .3))); set(sr, eOut(seg(u, .3, .3)));
      rows.forEach((w, i) => { const a = (p.ats ? p.ats[i] : .3 + i * .45), k = eOut(seg(u, a, .45)); set(w.bar, k, `scaleX(${lerp(.3, 1, k)})`); set(w.lab, k); set(w.num, eOut(seg(u, a + .2, .3))); if (w.txt) set(w.txt, eOut(seg(u, a + .4, .3))); }); }; },
  // 菜市场排假队（示意）：一排人，假的变灰打叉，真买家掉头走
  queue(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:66px'), cv = canvas(r), lb = css(el('div', 'label', '示意图', r), '');
    const stall = css(el('div', 'paper', '<div style="font:900 64px Serif;text-align:center">岗位</div>', r), 'left:120px;top:430px;width:250px;padding:40px 0');
    const tg = css(el('div', 'tag', p.tag, r), 'left:520px;top:860px');
    return u => { const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); set(t, eOut(seg(u, 0, .3))); pop(stall, u, .1, 'rotate(-2deg)');
      const d = DUR_SHOT(r), n = 11; for (let i = 0; i < n; i++) { const k = eOut(seg(u, .2 + i * .08, .3)); if (k <= 0) continue; const x = 480 + i * 115, y = 640, fake = i % 4 !== 3, rev = eOut(seg(u, d * .35 + i * .05, .3));
        g.globalAlpha = k; g.fillStyle = fake ? `rgb(${lerp(210, 110, rev)},${lerp(196, 104, rev)},${lerp(170, 96, rev)})` : '#F3B35A';
        g.beginPath(); g.arc(x, y - 150, 34, 0, 7); g.fill(); g.beginPath(); g.roundRect(x - 42, y - 108, 84, 150, 26); g.fill();
        if (fake && rev > .5) { g.strokeStyle = '#E8341F'; g.lineWidth = 9; g.beginPath(); g.moveTo(x - 34, y - 70); g.lineTo(x + 34, y + 10); g.moveTo(x + 34, y - 70); g.lineTo(x - 34, y + 10); g.stroke(); } }
      g.globalAlpha = 1; const w = eInOut(seg(u, d * .6, 1.2)); if (w > 0) { const x = 1820 + w * 300, y = 640; g.fillStyle = '#8FC7A0'; g.beginPath(); g.arc(x, y - 150, 34, 0, 7); g.fill(); g.beginPath(); g.roundRect(x - 42, y - 108, 84, 150, 26); g.fill();
        g.font = '900 40px Sans'; g.fillText('真考生：太挤了，算了', 1350, 470 - 40 * (1 - w)); }
      pop(tg, u, d * .35 + .4, 'rotate(-1.5deg)'); set(lb, 1); }; },
  // 案卷：标题 + 几行要点依次出，最后盖章
  casefile(r, p) { const pp = css(el('div', 'paper', '', r), 'left:260px;top:120px;width:1400px;height:840px'), t = css(el('div', 'L', p.title, pp), 'left:70px;top:50px;font:900 66px Serif');
    const L = p.rows.map(([k, v], i) => css(el('div', 'L', `<span style="font:400 92px Display;color:#C8371E;margin-right:26px">${k}</span><span style="font:700 46px Sans">${v}</span>`, pp), `left:70px;top:${190 + i * 140}px;white-space:nowrap`));
    const st = p.stamp ? css(el('div', 'stamp', p.stamp, pp), 'left:820px;top:560px;font-size:76px') : null, sr = css(el('div', 'src', p.src, r), '');
    return u => { set(pp, eOut(seg(u, 0, .3)), `rotate(-1.2deg) translateY(${(1 - eOut(seg(u, 0, .4))) * 60}px)`); set(sr, eOut(seg(u, .3, .3)));
      L.forEach((e, i) => { const a = p.ats ? p.ats[i] : .5 + i * .5; set(e, eOut(seg(u, a, .3)), `translateX(${(1 - eOut(seg(u, a, .3))) * 40}px)`); }); if (st) slam(st, u, p.stamp_at || 2.5, -6); }; },
  // 步骤：横向几步，依次亮起
  steps(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:66px'), n = p.items.length, cv = canvas(r);
    const C = p.items.map(([no, txt], i) => css(el('div', 'paper', `<div style="font:400 90px Display;color:#C8371E">${no}</div><div style="font:900 50px Serif;line-height:1.3">${txt}</div>`, r), `left:${110 + i * (1720 / n)}px;top:330px;width:${1720 / n - 90}px;height:420px;padding:36px;box-sizing:border-box`));
    const lb = p.label ? css(el('div', 'label', p.label, r), '') : null;
    return u => { set(t, eOut(seg(u, 0, .3))); const g = cv.getContext('2d'); g.clearRect(0, 0, W, H);
      C.forEach((c, i) => { const a = p.ats ? p.ats[i] : .3 + i * .6; pop(c, u, a, `rotate(${(i % 2 ? 1.5 : -1.5)}deg)`); if (i && u > a) { const x = 110 + i * (1720 / n) - 80; g.fillStyle = '#E07A3F'; g.beginPath(); g.moveTo(x, 520); g.lineTo(x + 50, 540); g.lineTo(x, 560); g.fill(); } });
      if (lb) set(lb, 1); }; },
  // 占比条：几行 100% 横条
  share(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:66px'), sr = css(el('div', 'src', p.src, r), '');
    const rows = p.rows.map(([lab, v, pct, txt], i) => { const y = 280 + i * 300;
      return { pct, lab: css(el('div', 'big serif', lab, r), `left:110px;top:${y}px;font-size:54px`), bg: css(el('div', 'L', '', r), `left:110px;top:${y + 90}px;width:1500px;height:90px;background:#3A2E26`),
        fg: css(el('div', 'L', '', r), `left:110px;top:${y + 90}px;width:${1500 * pct / 100}px;height:90px;background:${i ? '#F3B35A' : '#E07A3F'};transform-origin:0 0`),
        num: css(el('div', 'big', `${v}`, r), `left:${120 + 1500 * pct / 100 - 360}px;width:330px;text-align:right;top:${y + 92}px;font:400 72px Display;color:#160F0A`),
        txt: css(el('div', 'tag small', txt, r), `left:${110 + 1500 * pct / 100 + 30}px;top:${y + 100}px`) }; });
    return u => { set(t, eOut(seg(u, 0, .3))); set(sr, eOut(seg(u, .3, .3))); rows.forEach((w, i) => { const a = p.ats ? p.ats[i] : .3 + i * 1.2, k = eOut(seg(u, a, .8));
      set(w.lab, eOut(seg(u, a - .1, .3))); set(w.bg, eOut(seg(u, a - .1, .3))); w.fg.style.transform = `scaleX(${k})`; set(w.num, eOut(seg(u, a + .6, .3))); pop(w.txt, u, a + .8); }); }; },
  // 年龄轴：18 → 43，两段上限，35–38 高亮
  ages(r, p) { const t = css(el('div', 'big serif', p.title, r), 'left:96px;top:70px;font-size:66px'), cv = canvas(r), sr = css(el('div', 'src', p.src, r), '');
    const X = a => 200 + (a - 18) / (45 - 18) * 1520;
    const tags = [[38, '普通报考 · 放宽到 38 岁', 300, '#F2E6CE'], [43, '应届硕博 · 放宽到 43 岁', 420, '#F3B35A']].map(([a, s, y, c]) => css(el('div', 'tag small', s, r), `left:${X(a) - 300}px;top:${y}px`));
    const hz = css(el('div', 'tag', p.band, r), `left:${X(35) - 120}px;top:760px`);
    return u => { const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); set(t, eOut(seg(u, 0, .3))); set(sr, eOut(seg(u, .3, .3)));
      const k = eOut(seg(u, .2, .8)); g.strokeStyle = '#F2E6CE'; g.lineWidth = 8; g.beginPath(); g.moveTo(X(18), 640); g.lineTo(lerp(X(18), X(45), k), 640); g.stroke();
      g.font = '500 44px Oswald'; g.fillStyle = 'rgba(240,230,210,.8)'; g.textAlign = 'center'; for (const a of [18, 25, 30, 35, 38, 43]) if (k > (a - 18) / 27) { g.fillRect(X(a) - 3, 620, 6, 40); g.fillText(a, X(a), 710); } g.textAlign = 'left';
      [[38, 1.0, '#F2E6CE'], [43, 1.5, '#F3B35A']].forEach(([a, at, c], i) => { const q = eOut(seg(u, at, .5)); if (q <= 0) return; g.fillStyle = c; g.globalAlpha = .25 * q; g.fillRect(X(18), 380 + i * 120 + 70, (X(a) - X(18)) * q, 40); g.globalAlpha = 1; pop(tags[i], u, at + .3); });
      const b = eOut(seg(u, p.band_at || 2.4, .5)); if (b > 0) { g.fillStyle = 'rgba(232,52,31,.55)'; g.fillRect(X(35), 600, (X(38) - X(35)) * b, 80); } pop(hz, u, (p.band_at || 2.4) + .3, 'rotate(-1.5deg)'); }; },
  // 片尾
  endgk(r) { const t = css(el('div', 'big serif', '北极熊吃海豹', r), 'left:0;right:0;text-align:center;top:200px;font-size:120px'), q = css(el('div', 'tag', '考公对你来说，是上岸还是围城？评论区聊聊。', r), 'left:50%;top:400px');
    const cr = css(el('div', 'L', ['配乐：Suno 定制纯音乐', '新闻画面版权归中央广播电视总台、闪电新闻、极目新闻等原播出机构，考场画面来自抖音网友，仅作评论引用', '数据：国家公务员局、新华社、中国青年报、央视新闻（2026-10 至 11 月报道）', '排队、点阵等动画为示意图'].join('<br>'), r), 'left:80px;right:80px;top:580px;text-align:center;font:700 30px Sans;line-height:1.7;color:rgba(240,230,210,.7)');
    return u => { set(t, eOut(seg(u, 0, .4))); set(q, eOut(seg(u, .4, .3)), 'translateX(-50%)'); set(cr, eOut(seg(u, .8, .4))); }; },
