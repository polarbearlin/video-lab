// node shot_pages.mjs <out_dir> <name>=<url> ...   全页截图 + 页面内大图下载列表
import { createRequire } from 'node:module';
import fs from 'node:fs';
const req = createRequire(import.meta.url);
const pw = req('/opt/node-tools/node_modules/playwright/index.js');
const [out, ...jobs] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const b = await pw.chromium.launch();
for (const j of jobs) {
  const i = j.indexOf('='); const name = j.slice(0, i), url = j.slice(i + 1);
  const pg = await b.newPage({ viewport: { width: 1200, height: 1600 }, deviceScaleFactor: 2, userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36' });
  try {
    await pg.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await pg.waitForTimeout(4000);
    for (let y = 0; y < 12000; y += 800) { await pg.evaluate(v => window.scrollTo(0, v), y); await pg.waitForTimeout(250); }
    await pg.evaluate(() => window.scrollTo(0, 0)); await pg.waitForTimeout(800);
    await pg.screenshot({ path: `${out}/${name}.png`, fullPage: true });
    const imgs = await pg.evaluate(() => [...document.images].filter(x => x.naturalWidth >= 400).map(x => [x.currentSrc || x.src, x.naturalWidth, x.naturalHeight]));
    fs.writeFileSync(`${out}/${name}.imgs.json`, JSON.stringify(imgs, null, 1));
    console.log('ok', name, imgs.length);
  } catch (e) { console.log('FAIL', name, e.message.slice(0, 120)); }
  await pg.close();
}
await b.close();
