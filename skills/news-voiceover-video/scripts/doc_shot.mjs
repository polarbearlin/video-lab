// node doc_shot.mjs <out.png> <url> <width> <phrase1> [phrase2 ...]
// 截取包含所有短语的那一段页面（上下各留 300px），输出图片和每个短语在图里的方框（图片像素，2 倍图）
import { createRequire } from 'node:module';
import fs from 'node:fs';
const req = createRequire(import.meta.url);
const pw = req('/opt/node-tools/node_modules/playwright/index.js');
const [out, url, width, ...phrases] = process.argv.slice(2);
const b = await pw.chromium.launch();
const pg = await b.newPage({ viewport: { width: Number(width), height: 1400 }, deviceScaleFactor: 2, userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36' });
await pg.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
await pg.waitForTimeout(4000);
const boxes = await pg.evaluate(ps => {
  const res = [];
  for (const p of ps) {
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n, hit = null;
    while ((n = walker.nextNode())) { const i = n.textContent.indexOf(p); if (i >= 0) { hit = [n, i]; break; } }
    if (!hit) { res.push(null); continue; }
    const r = document.createRange(); r.setStart(hit[0], hit[1]); r.setEnd(hit[0], hit[1] + p.length);
    const rects = [...r.getClientRects()].map(q => [q.left + scrollX, q.top + scrollY, q.width, q.height]);
    res.push(rects);
  }
  return res;
}, phrases);
const all = boxes.flat().filter(Boolean).flat ? boxes.filter(Boolean).flat() : [];
if (!all.length) { console.log('NOFOUND', JSON.stringify(boxes)); process.exit(1); }
const y0 = Math.max(0, Math.min(...all.map(q => q[1])) - 300), y1 = Math.max(...all.map(q => q[1] + q[3])) + 300;
const col = await pg.evaluate(() => { const a = document.querySelector('article, .article, #artibody, .main-content, .content, .pages_content') || document.body; const r = a.getBoundingClientRect(); return [r.left + scrollX, r.width]; });
const x0 = Math.max(0, col[0] - 30), w = Math.min(Number(width) - x0, col[1] + 60);
await pg.screenshot({ path: out, clip: { x: x0, y: y0, width: w, height: y1 - y0 }, fullPage: true });
const rel = boxes.map(bs => bs && bs.map(q => [Math.round((q[0] - x0) * 2), Math.round((q[1] - y0) * 2), Math.round(q[2] * 2), Math.round(q[3] * 2)]));
fs.writeFileSync(out.replace(/\.png$/, '.json'), JSON.stringify({ phrases, boxes: rel, size: [Math.round(w * 2), Math.round((y1 - y0) * 2)] }));
console.log('ok', out, JSON.stringify(rel));
await b.close();
