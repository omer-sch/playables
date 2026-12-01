const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => { const [,, f, W, H, out] = process.argv; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +W, height: +H } });
 await p.goto('file://' + f); await p.waitForFunction(() => window.__qa && window.__qa.state === 'idle', null, { timeout: 20000 });
 let handSeen = 0, chipSeen = 0; for (let i = 0; i < 16; i++) { await p.waitForTimeout(500); const r = await p.evaluate(() => [!!document.querySelector('.hand.hand-on, .hand-on'), !!document.querySelector('.tap-chip.chip-on')]); if (r[0]) handSeen++; if (r[1]) chipSeen++; }
 await p.screenshot({ path: out });
 const geo = await p.evaluate(() => { const o = {}; for (const s of ['.intro-bubble', '.intro-btn', '.intro-sticker-img']) { const e = document.querySelector(s); if (e) { const r = e.getBoundingClientRect(); o[s] = [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; } } o.W = innerWidth; o.H = innerHeight; return o; });
 console.log(JSON.stringify({ f: f.split('/').pop(), W, H, handSeen, chipSeen, geo })); await b.close(); })();
