// usage: node crop.cjs <page.html> <outPrefix> <light|dark> <W> <H> step step ...   steps: tap=<selector>  shot=<selector>@<name>  slide=<sessions back>  wait=<ms>  full=<name>  key=<store key>:<value>  eval=<js>
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), http = require('http');
const [,, page_, prefix, theme, W, H, ...steps] = process.argv;
const store = path.resolve(process.env.STORE || 'store'), dpr = +(process.env.DPR || 1);
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') { let h = fs.readFileSync(page_, 'utf8'); r.setHeader('content-type', 'text/html; charset=utf-8'); const stub = fs.readFileSync(path.join(__dirname, 'stub.js'), 'utf8');
    h = h.replace('<head>', '<head><script>' + stub + '</script>').replace('<html lang="en">', '<html lang="en" data-theme="' + theme + '">'); r.end(h); return; }
  if (u.startsWith('/doc/')) { const f = path.join(store, u.slice(5) + '.json'); if (fs.existsSync(f)) { r.setHeader('content-type', 'application/json'); const go = () => r.end(fs.readFileSync(f)); process.env.SLOW && u.includes('uschart') ? setTimeout(go, +process.env.SLOW) : go(); } else { r.statusCode = 404; r.end('{}'); } return; }
  if (u.startsWith('/coll/')) { const d = path.join(store, u.slice(6)); const o = fs.existsSync(d) ? fs.readdirSync(d).map(x => ({ id: x.replace(/\.json$/, ''), data: JSON.parse(fs.readFileSync(path.join(d, x))) })) : []; r.setHeader('content-type', 'application/json'); r.end(JSON.stringify(o)); return; }
  r.statusCode = 404; r.end(); });
srv.listen(0, async () => { const port = srv.address().port, b = await chromium.launch(); const phone = +W < 700;
  const ctx = await b.newContext({ viewport: { width: +W, height: +H }, deviceScaleFactor: dpr, hasTouch: phone, isMobile: phone, colorScheme: theme, reducedMotion: 'reduce' });
  const p = await ctx.newPage(), errs = []; if (process.env.CLOCK !== '') await p.clock.setFixedTime(new Date(process.env.CLOCK || '2026-12-25T12:00:00Z')); p.on('pageerror', e => errs.push('PAGEERR ' + e.message)); p.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) errs.push('CONSOLE ' + m.text()); }); p.on('requestfailed', q => { if (!q.url().includes('127.0.0.1')) errs.push('NET ' + q.url().slice(0, 90) + ' ' + (q.failure() || {}).errorText); });
  await p.goto('http://127.0.0.1:' + port + '/#' + (process.env.VIEW || 'stocks')); await p.waitForTimeout(+(process.env.WAIT || 1200));
  if (!process.env.SA) { await p.locator('text="US 200"').first().click(); await p.waitForTimeout(+(process.env.WAIT2 || 1500)); }
  for (const s of steps) { const i = s.indexOf('='), k = s.slice(0, i), v = s.slice(i + 1);
    try {
      if (k === 'tap') { await p.locator(v).first().click({ timeout: 2500 }); await p.waitForTimeout(450); }
      else if (k === 'wait') await p.waitForTimeout(+v);
      else if (k === 'eval') console.log('eval', JSON.stringify(await p.evaluate(v)));
      else if (k === 'slide') { await p.evaluate(n => { const s = document.querySelector('#mt'); s.value = +s.max - n; s.dispatchEvent(new Event('input', { bubbles: true })); }, +v); await p.waitForTimeout(700); }
      else if (k === 'at') { const [sel, x, y] = v.split('@'); const bb = await p.locator(sel).first().boundingBox(); await p.mouse.click(bb.x + bb.width * +x, bb.y + bb.height * +y); await p.waitForTimeout(450); }
      else if (k === 'shot') { const [sel, name] = v.split('@'); await p.evaluate(() => { const t = document.querySelector('#tabs'); if (t && innerWidth < 900) t.style.visibility = 'hidden'; }); await p.locator(sel).first().screenshot({ path: prefix + '_' + name + '.png' }); }
      else if (k === 'view') await p.screenshot({ path: prefix + '_' + v + '.png' });
      else if (k === 'full') await p.screenshot({ path: prefix + '_' + v + '.png', fullPage: true });
    } catch (e) { errs.push('STEP ' + s + ' ' + e.message.split('\n')[0]); } }
  const m = await p.evaluate(() => { const W = document.documentElement.clientWidth, wide = [...document.querySelectorAll('#main *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.right > W + 1 && !e.closest('.seg,.scroll,svg,.uscards,[data-wide]'); }).slice(0, 4).map(e => e.tagName + '.' + e.className + ' ' + Math.round(e.getBoundingClientRect().right));
    const small = [...document.querySelectorAll('#main *, header *')].filter(e => e.childNodes.length && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && parseFloat(getComputedStyle(e).fontSize) < 13).slice(0, 5).map(e => e.textContent.slice(0, 30));
    const low = [...document.querySelectorAll('#main button, #main a, #main summary, #main select, #main input')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height < 40 && !e.classList.contains('term'); }).slice(0, 8).map(e => (e.textContent || e.id).trim().slice(0, 24) + ' ' + Math.round(e.getBoundingClientRect().height));
    const svgw = [...document.querySelectorAll('#main svg[viewBox] text')].filter(t => { const r = t.getBoundingClientRect(); return r.width > 0 && (r.right > W + 1 || r.left < -1); }).slice(0, 5).map(t => t.textContent); return { h: document.documentElement.scrollHeight, w: document.documentElement.scrollWidth, wide, small, low, svgw, font: document.fonts.check('16px "Readex Pro"') }; });
  console.log(JSON.stringify(m)); console.log(errs.length ? [...new Set(errs)].slice(0, 12).join('\n') : 'no errors'); await b.close(); srv.close(); });
