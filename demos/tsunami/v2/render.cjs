// node render.cjs --stills 1,4,8 | --from 0 --to 68 [--workers 3] [--out build/frames]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const A = process.argv.slice(2), get = (k, d) => { const i = A.indexOf(k); return i >= 0 ? A[i + 1] : d; };
const OUT = path.resolve(__dirname, get('--out', '../build/v2')), FPS = 24; fs.mkdirSync(OUT, { recursive: true });
const args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files'];
const root = path.resolve(__dirname, '../../..'), srv = require('http').createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(root + path.sep)) return r.writeHead(403).end(); fs.readFile(f, (e, b) => { if (e) return r.writeHead(404).end(); r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html; charset=utf-8' : f.endsWith('.js') ? 'text/javascript' : 'application/octet-stream' }); r.end(b); }); });
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const url = `http://127.0.0.1:${srv.address().port}/demos/tsunami/v2/index.html?w=${get('--w', 720)}&n=${get('--n', 3)}`;
  const st = get('--stills'), jobs = st ? st.split(',').map(t => ({ t: +t, name: `t${(+t).toFixed(2).padStart(5, '0')}.jpg` })) : [];
  if (!st) for (let i = Math.round(get('--from', 0) * FPS); i < Math.round(get('--to', 20) * FPS); i++) jobs.push({ t: i / FPS, name: `f${String(i).padStart(5, '0')}.jpg` });
  const todo = st ? jobs : jobs.filter(j => A.includes('--force') || !fs.existsSync(path.join(OUT, j.name))); let k = 0; const t0 = Date.now();
  await Promise.all([...Array(Math.min(+get('--workers', 3), todo.length))].map(async () => {
    const b = await chromium.launch({ args }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
    p.on('pageerror', e => { console.error('页面错误', e.message); process.exit(1); });
    await p.goto(url); await p.waitForFunction(() => window.__ready, null, { timeout: 60000 });
    while (k < todo.length) { const j = todo[k++]; const s = await p.evaluate(t => { renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', .94); }, j.t); fs.writeFileSync(path.join(OUT, j.name), Buffer.from(s.slice(23), 'base64')); if (k % 100 === 0) console.log(k, '/', todo.length, Math.round((Date.now() - t0) / 1000) + 's'); }
    await b.close(); }));
  srv.close(); console.log(`完成 ${todo.length} 帧，${((Date.now() - t0) / 1000).toFixed(1)} 秒`);
})();
