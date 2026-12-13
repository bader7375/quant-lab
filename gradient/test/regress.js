// Regression checks for the features around the ten-minute core: extras, the Pharmacy extra and its links,
// Teach me, likes, the eye-contact and breathing trainers, brain games, the Spirit extra, exams, Recall, Update,
// midnight rollover, malformed stored data and phone layout. core.js covers the core itself.
// Run: python3 gradient/test/build.py && NODE_PATH=$(npm root -g) node gradient/test/regress.js [name ...]
// With names (e.g. `spirit eye`), only the matching sections run.
const { chromium } = require('playwright');
const path = require('path');
const URL = 'file://' + path.join(__dirname, 'out', 'index.html');
const DATA = n => require(path.join(__dirname, '..', 'data', n + '.json'));
const ADHKAR = DATA('adhkar').items, AYAT = DATA('ayat').items, TECHS = DATA('presence').techniques, CHARISMA = DATA('charisma');

let fails = 0, passes = 0, section = '';
const failed = [];
const ok = (c, m, x) => {
  console.log((c ? 'PASS ' : 'FAIL ') + m + (x !== undefined ? '  ' + JSON.stringify(x).slice(0, 300) : ''));
  if (c) passes++; else { fails++; failed.push(section + ': ' + m); process.exitCode = 1; }
};
const get = (p, k) => p.evaluate(k => { const v = window.__fake.store.get(k); return v ? JSON.parse(JSON.stringify(v)) : null; }, k);
const keys = (p, prefix) => p.evaluate(pre => [...window.__fake.store.keys()].filter(k => k.startsWith(pre)), prefix);
const tick = (p, ms = 300) => p.clock.runFor(ms);
const TODAY = '2026-12-06', D1 = '2026-12-06T04:30:00Z';   // Sunday 07:30 in Riyadh
const PHONE = { viewport: { width: 360, height: 800 } };

/* Seeding: docs replace store entries after the build's seed; patch deep-merges into existing ones;
   ls presets localStorage; Math.random is seeded so games and practice exams repeat exactly. */
function initScript({ docs = {}, patch = {}, ls = {} } = {}) {
  return [({ docs, patch, ls }) => {
    let s = 20261206 >>> 0;
    Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    try { for (const [k, v] of Object.entries(ls)) localStorage.setItem(k, v); } catch (e) {}
    const isObj = v => v && typeof v === 'object' && !Array.isArray(v);
    const deep = (a, b) => { const o = Object.assign({}, a); for (const [k, v] of Object.entries(b)) o[k] = isObj(v) && isObj(a[k]) ? deep(a[k], v) : v; return o; };
    window.__extraSeed = () => {
      for (const [k, v] of Object.entries(docs)) window.__fake.seed(k, v);
      for (const [k, v] of Object.entries(patch)) window.__fake.seed(k, deep(window.__fake.store.get(k) || {}, v));
    };
  }, { docs, patch, ls }];
}
async function open(b, iso, opts = {}) {
  const p = await b.newPage(Object.assign({ viewport: { width: 1280, height: 1000 }, timezoneId: 'Asia/Riyadh' }, opts.page || {}));
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') p.errs.push(m.text()); });
  const [fn, arg] = initScript(opts.seed); await p.addInitScript(fn, arg);
  await p.clock.install({ time: new Date(iso) });
  await p.clock.pauseAt(new Date(Date.parse(iso) + 1000));   // time moves only when a test says so
  await p.goto(URL); await tick(p, 1500);
  return p;
}
const toggle = async (p, k) => { await p.locator(`#st-${k} [data-act="toggleSt"]`).click(); await tick(p, 200); };
const shut = async (p, k) => (await p.locator(`#st-${k}.shut`).count()) === 1;
const lsOpen = p => p.evaluate(() => JSON.parse(localStorage.getItem('gradient.open') || '{}'));
const overlayHidden = p => p.$eval('#gameOverlay', e => e.hidden);
const active = p => p.evaluate(() => { const a = document.activeElement; return a ? { id: a.id, tag: a.tagName, act: a.dataset && a.dataset.act, core: !!a.closest('#core'), st: (a.closest('.station') || {}).id || null, overlay: !!a.closest('#gameOverlay') } : null; });
const calls = p => p.evaluate(() => window.__fake.sampleCalls.length);
const lastCall = p => p.evaluate(() => { const c = window.__fake.sampleCalls.at(-1); return c ? (typeof c.input === 'string' ? c.input : JSON.stringify(c.input)) : ''; });
const notShown = p => p.locator('.empty', { hasText: 'could not be shown' }).count();
/* Horizontal overflow, with the elements that stick out (right edge past the viewport, or left of 0 in RTL blocks). */
const overflow = p => p.evaluate(() => {
  const W = document.documentElement.clientWidth, bad = [];
  for (const el of document.querySelectorAll('.wrap *')) {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    // content inside a scroll/clip box that itself fits is fine (e.g. .math, the map)
    let clip = false; for (let a = el.parentElement; a && a !== document.body; a = a.parentElement) { if (getComputedStyle(a).overflowX !== 'visible') { const ar = a.getBoundingClientRect(); if (ar.right <= W + 1 && ar.left >= -1) { clip = true; break; } } }
    if (!clip && (r.right > W + 1 || r.left < -1)) bad.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '') + ' [' + Math.round(r.left) + ',' + Math.round(r.right) + ']');
  }
  return { scroll: document.documentElement.scrollWidth > innerWidth, sw: document.documentElement.scrollWidth, w: innerWidth, bad: bad.slice(0, 6) };
});
const noOverflow = async (p, what) => { const o = await overflow(p); ok(!o.scroll && !o.bad.length, 'no horizontal overflow at 360px: ' + what, o.scroll || o.bad.length ? o : undefined); };

const mcq = (id, q, answer, topic) => ({ id, q, options: ['A1', 'B1', 'C1', 'D1'], answer, explanation: 'Because ' + id + '.', topic });
/* A past morning with five section questions and a case, every question text unique to its date. */
function pastMorning(date) {
  return { date, source: 'page', createdAt: date + 'T04:00:00.000Z', core: { lesson: 'pharmacy', drill: 'body' },
    career: { chapter: { chapterId: 'ch02', chapterTitle: 'Past chapter', section: 1, sectionTitle: 'Past section ' + date, minutes: 8, body: 'Body ' + date + '.\n\nMore.', pearls: ['p'], sources: [],
      mcqs: [1, 2, 3, 4, 5].map(i => mcq('x' + i, `Exam ${date} question ${i}?`, i % 4, i % 2 ? 'Heart failure' : 'Sepsis')) } },
    mind: { case: { stem: `Case ${date}?`, options: ['a', 'b', 'c', 'd'], answer: 2, explanation: 'e', seconds: 90, topic: 'Case' } } };
}
const Q = i => `${TODAY}_chapter_c${i}`;           // qids of the backlog section's questions (answer = i % 4)
const KEY = { 1: 1, 2: 2, 3: 3, 4: 0, 5: 1 };

/* ======================================================================================= */
const TESTS = {
  /* Extras open and close, and remember that across reloads. */
  async extras(b) {
    for (const [label, page] of [['desktop', {}], ['phone', PHONE]]) {
      const p = await open(b, D1, { page });
      ok(await p.locator('#stations .station.shut').count() === 6, `${label}: all six extras start closed`);
      await toggle(p, 'career');
      const btn = p.locator('#st-career [data-act="toggleSt"]');
      ok(!(await shut(p, 'career')) && await p.locator('#st-career > .body').isVisible(), `${label}: Pharmacy opens`);
      ok(await btn.getAttribute('aria-expanded') === 'true' && (await btn.innerText()).trim() === 'Close', `${label}: its button reads Close, aria-expanded true`);
      const sb = p.locator('#st-spirit [data-act="toggleSt"]'), shutLabel = (await sb.innerText()).trim();
      await toggle(p, 'spirit');
      const openLabel = (await sb.innerText()).trim();   // wording-independent: Arabic, and different from the closed label
      ok(await sb.getAttribute('aria-expanded') === 'true' && /^[؀-ۿ\s]+$/.test(openLabel) && /^[؀-ۿ\s]+$/.test(shutLabel) && openLabel !== shutLabel, `${label}: الروح opens, its toggle stays Arabic and changes label`, { shutLabel, openLabel });
      let ls = await lsOpen(p);
      ok(ls.career === true && ls.spirit === true, `${label}: open state saved to gradient.open`, ls);
      await p.reload(); await tick(p, 1500);
      const after = await p.$$eval('#stations .station', s => s.map(x => x.id + ':' + (x.classList.contains('shut') ? 'shut' : 'open')));
      ok(JSON.stringify(after) === JSON.stringify(['st-career:open', 'st-quant:shut', 'st-presence:shut', 'st-mind:shut', 'st-spirit:open', 'st-focus:shut']), `${label}: reload keeps Pharmacy and الروح open, the rest closed`, after);
      await toggle(p, 'career');
      ls = await lsOpen(p);
      ok(await shut(p, 'career') && ls.career === false && await p.locator('#st-career > .body').count() === 0, `${label}: closing hides the body and saves false`, ls);
      await p.reload(); await tick(p, 1500);
      ok(await shut(p, 'career') && !(await shut(p, 'spirit')), `${label}: closed state survives reload`);
      if (label === 'desktop') {
        await toggle(p, 'spirit');
        await p.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await tick(p, 200);
        await p.locator('#core-spirit [data-act="openSt"][data-k="spirit"]').click(); await tick(p, 200);
        ok(!(await shut(p, 'spirit')) && (await lsOpen(p)).spirit === true, 'the core link "كل أذكار الصباح" opens الروح and remembers it');
      }
      ok(p.errs.length === 0, `${label}: no page errors`, p.errs);
      await p.close();
    }
  },

  /* Pharmacy: section exam, a missed one becomes a card, paper link, Discuss. */
  async pharmacy(b) {
    const p = await open(b, D1);
    await toggle(p, 'career');
    const st = p.locator('#st-career');
    const text = await st.innerText();
    ok(/Paper 2026-11-01/.test(text) && /Bottom line/.test(text) && /moderate evidence/i.test(text), 'paper block renders');
    const link = st.locator('a', { hasText: 'open ↗' });
    ok(await link.count() === 1 && await link.getAttribute('href') === 'https://example.org/p' && await link.getAttribute('target') === '_blank' && /noopener/.test(await link.getAttribute('rel') || ''), 'paper link is its https URL, new tab, noopener');
    ok(/Section exam · 5 questions/i.test(text) && /Opening paragraph for ch03\.3/.test(text) && /Pearl one/.test(text), 'full section, pearls and section exam render');
    ok(await st.locator(`button.opt[data-qid^="${TODAY}_chapter_"]`).count() === 20, 'five section questions, four options each');
    await st.locator(`button.opt[data-qid="${Q(1)}"][data-i="0"]`).click(); await tick(p);
    for (let i = 2; i <= 5; i++) { await st.locator(`button.opt[data-qid="${Q(i)}"][data-i="${KEY[i]}"]`).click(); await tick(p); }
    ok(await st.locator(`button.opt[data-qid^="${TODAY}_chapter_"]:not([disabled])`).count() === 0, 'every answered question locks');
    const secBlock = st.locator('.mcqs', { hasText: 'Section exam' });
    ok((await secBlock.locator('.score').innerText()).trim() === '4/5', 'section exam scores 4/5', await secBlock.locator('.score').innerText());
    ok(/Not quite\.[\s\S]*Added to Recall/.test(await st.locator('.mcq', { has: p.locator(`[data-qid="${Q(1)}"]`) }).innerText()), 'the miss says it went to Recall');
    const card = await get(p, `cards/m_${Q(1)}`);
    ok(card && card.type === 'mcq' && card.mcq.q === 'C question 1?' && card.mcq.answer === 1 && card.due === '2026-12-07' && card.domain === 'career', 'missed question saved as cards/m_<qid>, due tomorrow', card);
    ok((await keys(p, 'cards/')).length === 1, 'only the missed one becomes a card', await keys(p, 'cards/'));
    const ans = await get(p, 'answers/' + TODAY);
    ok(ans && Object.keys(ans.items).length === 5 && ans.items[Q(1)].correct === false && ans.items[Q(2)].correct === true, 'answers saved to answers/<date>');
    await st.locator(`button.opt[data-qid="${TODAY}_paper_paper1"][data-i="1"]`).click(); await tick(p);
    ok(/Correct\./.test(await st.locator('.mcq', { has: p.locator(`[data-qid="${TODAY}_paper_paper1"]`) }).innerText()), 'paper question answerable');
    // Discuss with Claude
    await st.locator('[data-act="discuss"][data-topic="chapter"]').click(); await tick(p);
    ok(await p.locator('#tabs [data-tab="spar"][aria-selected="true"]').count() === 1, 'Discuss moves to the Spar tab');
    const seedText = await p.locator('#spar-in').inputValue();
    ok(/^Today's section: Chapter ch03, §3 Section ch03\.3\./.test(seedText) && /Key pearls: Pearl one\. \| Pearl two\. \| Pearl three\./.test(seedText) && /My question: $/.test(seedText), 'Spar box is seeded with the section', seedText);
    ok((await p.locator('#panel .modes .btn.on').innerText()).trim() === 'Case discussion', 'Spar mode switches to Case discussion');
    ok((await active(p)).id === 'spar-in', 'focus lands in the Spar box');
    await p.locator('#panel [data-act="send"]').click(); await tick(p);
    ok(await p.locator('#chat .msg.ai').count() === 1 && await p.locator('#chat .msg.me').count() === 1, 'Spar conversation works after Discuss');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();

    // A javascript: URL in a seeded paper (and in a source and the ayah) never becomes a link.
    const bad = await open(b, D1, { seed: { patch: { 'mornings/2026-11-01': { career: { paper: { url: 'javascript:alert(document.domain)' }, chapter: { sources: [{ name: 'Evil source', url: ' JavaScript:alert(2)' }, { name: 'Good source', url: 'https://example.org/g' }] } }, spirit: { ayah: { url: 'javascript:alert(3)' } } } }, ls: { 'gradient.open': JSON.stringify({ career: true, spirit: true }) } } });
    await bad.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await tick(bad, 200);
    const hrefs = await bad.$$eval('a[href]', as => as.map(a => a.getAttribute('href')));
    ok(hrefs.length > 0 && hrefs.every(h => /^https:\/\//.test(h)), 'every link on the page is https', hrefs);
    ok(await bad.locator('#st-career h3', { hasText: 'Paper 2026-11-01' }).count() === 1 && await bad.locator('#st-career a', { hasText: 'open ↗' }).count() === 0, 'paper still renders, without a link');
    ok(/Evil source/.test(await bad.locator('#st-career').innerText()) && await bad.locator('#st-career a', { hasText: 'Evil source' }).count() === 0 && await bad.locator('#st-career a', { hasText: 'Good source' }).count() === 1, 'javascript: source stays plain text, https source is a link');
    ok(await bad.locator('a', { hasText: 'quran.com' }).count() === 0, 'javascript: ayah URL is not linked');
    ok(bad.errs.length === 0, 'no page errors with unsafe URLs', bad.errs);
    await bad.close();
  },

  /* Teach me: no key before answering, the key after, focus, one at a time. */
  async teach(b) {
    const p = await open(b, D1);
    await p.evaluate(() => { window.__sampleReply = i => /do not say which option is correct/i.test(i) ? 'METHOD: find what the stem tests.' : 'DEPTH: why the key is right.'; });
    await toggle(p, 'career');
    const st = p.locator('#st-career'), n0 = await calls(p);
    await st.locator(`[data-act="teach"][data-qid="${Q(2)}"]`).click();      // clock paused: the reply is still streaming
    const pre = await lastCall(p);
    ok(await calls(p) === n0 + 1 && /do not say which option is correct/i.test(pre), 'before answering the prompt forbids naming the key');
    ok(!/keyed answer|Keyed explanation|they were (right|wrong)|Because c 2/i.test(pre), 'before answering the prompt carries neither the key nor the explanation', pre.slice(0, 200));
    ok((await active(p)).id === 'teach-' + Q(2), 'focus moves to the teaching text', await active(p));
    const other = st.locator(`[data-act="teach"][data-qid="${Q(3)}"]`);
    ok(await other.isDisabled(), 'a second Teach button is disabled while one streams');
    await other.evaluate(e => e.click());
    ok(await calls(p) === n0 + 1, 'pressing it anyway sends nothing');
    await tick(p, 300);
    ok(/METHOD: find what the stem tests/.test(await st.innerText()), 'the method streams into the question');
    ok((await active(p)).id === 'teach-' + Q(2), 'focus stays on the teaching text after it finishes');
    ok(!(await other.isDisabled()), 'other Teach buttons come back');
    // after answering: the key is named
    await st.locator(`button.opt[data-qid="${Q(2)}"][data-i="2"]`).click(); await tick(p);
    const after = st.locator(`[data-act="teach"][data-qid="${Q(2)}"]`);
    ok(/Teach me how to answer this/.test(await after.innerText()) && await after.getAttribute('data-chosen') === '2', 'after answering the button offers the full explanation');
    await after.click();
    const post = await lastCall(p);
    ok(/The learner chose C/.test(post) && /the keyed answer is C/.test(post) && /they were right/.test(post) && /Keyed explanation: Because c 2\./.test(post), 'after answering the prompt names the key and the choice', post.slice(0, 220));
    ok((await active(p)).id === 'teachA-' + Q(2), 'focus moves to the explanation');
    await tick(p, 300);
    ok(/DEPTH: why the key is right/.test(await st.innerText()) && /METHOD/.test(await st.innerText()), 'both teaching texts stay');
    await st.locator(`button.opt[data-qid="${Q(3)}"][data-i="0"]`).click(); await tick(p);
    await st.locator(`[data-act="teach"][data-qid="${Q(3)}"]`).click();
    const wrong = await lastCall(p); await tick(p, 300);
    ok(/The learner chose A/.test(wrong) && /the keyed answer is D/.test(wrong) && /they were wrong/.test(wrong), 'a wrong answer is named as wrong with the key');
    // the same question open in the core and in the extra: focus must go to the copy that was pressed
    await p.locator('#core [data-act="coreOpen"][data-k="questions"]').click(); await tick(p, 200);
    ok(await p.locator(`#core [data-act="teach"][data-qid="${Q(1)}"]`).count() === 1, 'question 1 also shows in the core');
    await st.locator(`[data-act="teach"][data-qid="${Q(1)}"]`).click();
    const a1 = await active(p);
    ok(a1.id === 'teach-' + Q(1) && a1.st === 'st-career', 'Teach pressed in the extra focuses the extra\'s copy, not the core\'s', a1);
    await tick(p, 300);
    const a2 = await active(p);
    ok(a2.st === 'st-career', '...and keeps it there after the reply', a2);
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Likes: ♥ / Less saved per day, toggling clears, Model tab summary. */
  async likes(b) {
    const p = await open(b, D1);
    await toggle(p, 'career');
    const up = p.locator('#st-career .likes button.up[data-kind="chapter"]'), down = p.locator('#st-career .likes button.down[data-kind="chapter"]');
    const item = async (k) => { const d = await get(p, 'likes/' + TODAY); return d && d.items && d.items[k]; };
    await up.click(); await tick(p);
    let it = await item('chapter_ch03_3');
    ok(it && it.v === 1 && it.kind === 'chapter' && it.ref === 'ch03.3' && it.title === 'Chapter ch03 · Section ch03.3', '♥ saved to likes/<date>', it);
    ok(await up.getAttribute('aria-pressed') === 'true' && await down.getAttribute('aria-pressed') === 'false', '♥ shows pressed');
    ok(/more like this/i.test(await p.locator('#status').innerText()), 'status confirms');
    await up.click(); await tick(p);
    it = await item('chapter_ch03_3');
    ok(it && it.v === 0 && await up.getAttribute('aria-pressed') === 'false', 'pressing ♥ again clears it', it);
    await down.click(); await tick(p);
    it = await item('chapter_ch03_3');
    ok(it && it.v === -1 && await down.getAttribute('aria-pressed') === 'true' && await up.getAttribute('aria-pressed') === 'false', 'Less saved as -1', it);
    await p.locator('#st-career .likes button.up[data-kind="paper"]').click(); await tick(p);
    ok((await item('paper_https___example_org_p') || {}).v === 1, 'paper ♥ saved under its URL key');
    await toggle(p, 'presence');
    const tech = p.locator('#st-presence .likes button.up[data-kind="presence"]');
    await tech.click(); await tick(p); await tech.click(); await tick(p);
    await p.locator('#tabs [data-tab="model"]').click(); await tick(p);
    const panel = await p.locator('#panel').innerText();
    ok(/What you like/.test(panel) && /Papers\s*♥ Paper 2026-11-01/i.test(panel), 'Model tab lists the liked paper', panel.slice(panel.indexOf('What you like'), panel.indexOf('What you like') + 300));
    ok(/Chapter sections\s*Less: Chapter ch03 · Section ch03\.3/i.test(panel), 'Model tab lists the section under Less');
    ok(!/Presence techniques/i.test(panel), 'a cleared like does not show');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    // the fake store lives in the page, so "reopening" carries it into a fresh page, as the real store would
    const docs = Object.fromEntries(await p.evaluate(() => JSON.parse(JSON.stringify([...window.__fake.store.entries()]))));
    await p.close();
    const p2 = await open(b, D1, { seed: { docs, ls: { 'gradient.open': JSON.stringify({ career: true }) } } });
    ok(await p2.locator('#st-career .likes button.down[data-kind="chapter"][aria-pressed="true"]').count() === 1 && await p2.locator('#st-career .likes button.up[data-kind="paper"][aria-pressed="true"]').count() === 1, 'likes come back from the store when the page is reopened');
    ok(p2.errs.length === 0, 'no page errors on reopen', p2.errs);
    await p2.close();
  },

  /* Eye-contact trainer: Space key in the Presence extra, pointer in the core, Respect mode, phone. */
  async eye(b) {
    const holdSpace = async (p, ms) => { await p.keyboard.down('Space'); await tick(p, ms); await p.keyboard.up('Space'); await tick(p, 1000); };
    const holdPointer = async (p, ms) => { await p.locator('#ey-hold').hover(); await p.mouse.down(); await tick(p, ms); await p.mouse.up(); await tick(p, 1000); };
    const RESPECT_HOLDS = [3300, 4500, 2000, 3300, 3300, 3300];   // target 3 s: hit, too long (> 4 s), too short, hit, hit, hit

    // A: Presence extra, e13 (4 s), Respect switched on in the trainer, Space bar
    const a = await open(b, D1, { seed: { patch: { 'me/progress': { eye: 12 } } } });
    await toggle(a, 'presence');
    ok(/Eye contact · daily · 6 holds of 4 s/i.test(await a.locator('#st-presence').innerText()), 'Presence extra: e13 asks for 4 s holds');
    await a.locator('#st-presence [data-act="eyeStart"]').click(); await tick(a, 200);
    ok(!(await overlayHidden(a)) && /6 holds of 4\.0 s/i.test(await a.locator('#gameMount').innerText()), 'trainer opens with a 4 s target');
    await a.locator('#ey-respect').click(); await tick(a, 100);
    ok(/6 holds of 3\.0 s/i.test(await a.locator('#gameMount').innerText()) && await a.locator('#ey-respect').getAttribute('aria-pressed') === 'true', 'Respect mode caps the target at 3 s');
    ok(await a.evaluate(() => localStorage.getItem('gradient.respect')) === '1', 'Respect mode is remembered');
    await a.locator('#ey-go').click(); await tick(a, 100);
    ok(/target 3\.0 s · respect mode/i.test(await a.locator('#gameMount').innerText()) && (await active(a)).id === 'ey-hold', 'hold stage shows the capped target, hold button focused');
    await holdSpace(a, RESPECT_HOLDS[0]);
    await holdSpace(a, RESPECT_HOLDS[1]);
    ok(await a.locator('.reps i.hit').count() === 1 && await a.locator('.reps i.miss').count() === 1 && /too long for Respect mode/.test(await a.locator('#ey-msg').innerText()), 'Space bar holds count; 4.5 s is a miss in Respect mode', await a.locator('#ey-msg').innerText());
    for (const ms of RESPECT_HOLDS.slice(2)) await holdSpace(a, ms);
    ok(/4 of 6 holds between 3\.0 and 4\.0 s/.test(await a.locator('#gameMount').innerText()), 'result: 4 of 6 in the Respect window', await a.locator('#gameMount .say').innerText().catch(() => ''));
    let eye = (await get(a, 'days/' + TODAY) || {}).eye;
    ok(eye && eye.id === 'e13' && eye.hits === 4 && eye.reps === 6 && eye.target === 3 && eye.respect === true && Math.abs(eye.best - 4.5) < .05, 'saved to days/<date>.eye', eye);
    await a.locator('#ey-close').click(); await tick(a, 300);
    ok(await overlayHidden(a) && /6 holds of 3 s · respect mode/i.test(await a.locator('#st-presence').innerText()) && /Today: 4\/6 holds/.test(await a.locator('#st-presence').innerText()), 'extra shows the Respect target and today\'s result');
    ok(a.errs.length === 0, 'A: no page errors', a.errs);
    await a.close();

    // B: core drill with Respect already on, pointer holds
    const c = await open(b, D1, { seed: { patch: { 'me/progress': { eye: 12 } }, ls: { 'gradient.respect': '1' } } });
    await c.locator('#core [data-act="coreOpen"][data-k="drill"]').click(); await tick(c, 200);
    ok(/Eye contact · 6 holds of 3 s/i.test(await c.locator('#core-drill').innerText()), 'core drill shows the 3 s Respect cap');
    await c.locator('#core [data-act="eyeStart"]').click(); await tick(c, 200);
    ok(/Respect mode: on/.test(await c.locator('#gameMount').innerText()), 'trainer starts in Respect mode');
    await c.locator('#ey-go').click(); await tick(c, 100);
    for (const ms of RESPECT_HOLDS) await holdPointer(c, ms);
    eye = (await get(c, 'days/' + TODAY) || {}).eye;
    ok(eye && eye.hits === 4 && eye.target === 3 && eye.respect === true, 'core: pointer holds scored the same way', eye);
    await c.locator('#ey-close').click(); await tick(c, 300);
    ok(await c.locator('#core-drill.done').count() === 1, 'core drill step done');
    ok(c.errs.length === 0, 'B: no page errors', c.errs);
    await c.close();

    // C: phone, Presence extra, normal mode (e03, 2.5 s), pointer
    const ph = await open(b, D1, { page: PHONE });
    await toggle(ph, 'presence');
    await ph.locator('#st-presence [data-act="eyeStart"]').click(); await tick(ph, 200);
    await ph.locator('#ey-go').click(); await tick(ph, 100);
    ok(await ph.$eval('#gameOverlay .inner', e => e.scrollWidth <= e.clientWidth + 1), 'phone: trainer fits the overlay');
    for (const ms of [1000, 2800, 2800, 2800, 7000, 2800]) await holdPointer(ph, ms);   // too short, 3 hits, 7 s (> 2.5 + 4), hit
    eye = (await get(ph, 'days/' + TODAY) || {}).eye;
    ok(eye && eye.id === 'e03' && eye.hits === 4 && eye.reps === 6 && eye.target === 2.5 && eye.respect === false, 'phone: normal mode scores 4 of 6 (short and over-long holds miss)', eye);
    ok(ph.errs.length === 0, 'C: no page errors', ph.errs);
    await ph.close();
  },

  /* Breathing in the Focus extra. */
  async breathing(b) {
    const p = await open(b, D1);
    await toggle(p, 'focus');
    const st = p.locator('#st-focus');
    ok(await st.locator('[data-act="breathPattern"]').count() === 3 && await st.locator('[data-act="breathLen"]').count() === 4, 'three patterns and four lengths');
    ok(await st.locator('[data-act="breathLen"][data-v="180"][aria-pressed="true"]').count() === 1 && await st.locator('[data-act="breathPattern"][data-v="sigh"][aria-pressed="true"]').count() === 1, 'defaults: cyclic sighing, 3 min');
    await st.locator('[data-act="breathPattern"][data-v="box"]').click(); await tick(p, 100);
    await st.locator('[data-act="breathLen"][data-v="120"]').click(); await tick(p, 100);
    ok(await st.locator('[data-act="breathPattern"][data-v="box"][aria-pressed="true"]').count() === 1 && /Box breathing/.test(await st.locator('h3').innerText()), 'pattern button selects box breathing');
    ok(await st.locator('[data-act="breathLen"][data-v="120"][aria-pressed="true"]').count() === 1 && /Arrive · 2 minutes/i.test(await st.innerText()), 'length button selects 2 min');
    ok(await p.evaluate(() => localStorage.getItem('gradient.breath')) === 'box', 'pattern remembered');
    // Escape closes without saving
    await st.locator('[data-act="breathe"]').click(); await tick(p, 200);
    ok(!(await overlayHidden(p)) && (await p.locator('#gameTitle').textContent()) === 'Focus · Box breathing', 'session opens in the overlay');
    await p.locator('#br-go').click(); await tick(p, 20000);
    await p.keyboard.press('Escape'); await tick(p, 200);
    ok(await overlayHidden(p) && (await p.locator('#gameMount').innerHTML()) === '', 'Escape closes the session');
    ok(!((await get(p, 'days/' + TODAY)) || {}).focus, 'nothing saved after Escape');
    ok((await active(p)).act === 'breathe' && (await active(p)).st === 'st-focus', 'focus returns to Begin');
    await tick(p, 130000);
    ok(!((await get(p, 'days/' + TODAY)) || {}).focus, 'the closed session never saves later');
    // a full session
    await st.locator('[data-act="breathe"]').click(); await tick(p, 200);
    await p.locator('#br-go').click(); await tick(p, 140000);
    ok(await p.locator('#br-next').count() === 1, 'session finishes');
    const f = ((await get(p, 'days/' + TODAY)) || {}).focus;
    ok(f && f.pattern === 'box', 'one session saves days/<date>.focus', f);
    ok(f && f.seconds > 0 && f.seconds <= 120, 'saved seconds <= the chosen 2 minutes', f && f.seconds);
    await p.locator('#br-next').click(); await tick(p, 300);
    ok(await overlayHidden(p) && /Done today/.test(await st.innerText()) && await p.locator('#core-breathe.done').count() === 1, 'extra shows it done; core breathing counts as done');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Brain games from the Mind extra. */
  async games(b) {
    for (const [label, page] of [['desktop', {}], ['phone', PHONE]]) {
      const p = await open(b, D1, { page });
      await toggle(p, 'mind');
      const ids = await p.$$eval('#st-mind .game', g => g.map(x => x.dataset.id));
      ok(ids.length === 5 && ['nback', 'span', 'stroop', 'reaction', 'calcsteps'].every(i => ids.includes(i)), `${label}: five games listed`, ids);
      await p.locator('#st-mind .game[data-id="reaction"]').click(); await tick(p, 200);
      ok(!(await overlayHidden(p)) && await p.locator('#gameMount .gg[data-gg="reaction"]').count() === 1 && await p.evaluate(() => document.querySelector('.wrap').inert), `${label}: a game opens in the overlay, page behind is inert`);
      await p.locator('#gameMount button', { hasText: 'Start' }).click(); await tick(p, 500);
      await p.keyboard.press('Escape'); await tick(p, 200);
      ok(await overlayHidden(p) && (await p.locator('#gameMount').innerHTML()) === '' && !(await p.evaluate(() => document.querySelector('.wrap').inert)), `${label}: Escape closes a running game`);
      ok((await p.evaluate(() => document.activeElement && document.activeElement.dataset.id)) === 'reaction', `${label}: focus returns to the game tile`);
      await p.locator('#st-mind .game[data-id="calcsteps"]').click(); await tick(p, 200);
      ok(await p.locator('#gameTitle').textContent() === 'Dosing math, step by step' && await p.locator('#gameMount .gg-how strong', { hasText: 'Teach me how' }).count() === 1, `${label}: calculations intro mentions Teach me how`);
      await p.locator('#gameMount button', { hasText: 'Start' }).click(); await tick(p, 300);
      const teachBtn = p.locator('#gameMount button', { hasText: 'Teach me how' });
      ok(await teachBtn.count() === 1 && await teachBtn.isVisible(), `${label}: untimed calculation shows a Teach me how button`);
      await teachBtn.click(); await tick(p, 100);
      ok(await p.locator('#gameMount ol.gg-teach').isVisible() && await p.locator('#gameMount ol.gg-teach li').count() >= 2, `${label}: Teach me how shows the steps`);
      if (label === 'phone') ok(await p.$eval('#gameOverlay .inner', e => e.scrollWidth <= e.clientWidth + 1), 'phone: calculation game fits the overlay');
      await p.keyboard.press('Escape'); await tick(p, 200);
      ok(await overlayHidden(p), `${label}: Escape closes calculations`);
      ok(p.errs.length === 0, `${label}: no page errors`, p.errs);
      await p.close();
    }
  },

  /* الروح extra: every dhikr, counters stop at target, free tasbih, reset, debounced save. */
  async spirit(b) {
    const p = await open(b, D1);
    await toggle(p, 'spirit');
    const st = p.locator('#st-spirit');
    const ids = await st.locator('.adhkar .counter').evaluateAll(cs => cs.map(c => c.dataset.id));
    ok(JSON.stringify(ids) === JSON.stringify(ADHKAR.map(x => x.id)), `all ${ADHKAR.length} adhkar listed in order`, ids.length);
    ok(/0\/24/.test(await st.innerText()), 'counter summary starts at 0/24');
    const c = id => st.locator(`.adhkar .counter[data-id="${id}"]`);
    for (let i = 0; i < 5; i++) { await c('al-ikhlas').click(); await tick(p, 40); }
    for (let i = 0; i < 9; i++) { await c('hasbiyallah').click(); await tick(p, 40); }
    await c('asbahtu-ushhiduk').click(); await tick(p, 40);
    ok((await c('al-ikhlas').locator('b').innerText()) === '✓' && await c('al-ikhlas').getAttribute('aria-label') === 'عدّاد: 3 من 3', 'al-ikhlas stops at 3');
    ok((await c('hasbiyallah').getAttribute('aria-label')) === 'عدّاد: 7 من 7', 'hasbiyallah stops at 7');
    ok((await c('asbahtu-ushhiduk').locator('b').innerText()) === '1', 'a partial count shows its number');
    await tick(p, 500);
    ok(!(await get(p, 'spirit/' + TODAY)), 'not saved before the debounce');
    await tick(p, 1200);
    let doc = await get(p, 'spirit/' + TODAY);
    ok(doc && doc.counts['al-ikhlas'] === 3 && doc.counts.hasbiyallah === 7 && doc.counts['asbahtu-ushhiduk'] === 1, 'counts saved to spirit/<date> after the debounce', doc);
    ok(((await get(p, 'me/log')) || { days: {} }).days[TODAY].dhikr === true, 'dhikr logged for the day');
    ok(/2\/24/.test(await st.innerText()), 'summary shows 2/24 done');
    // free tasbih
    const free = st.locator('.counter[data-free="1"]');
    for (let i = 0; i < 34; i++) { await free.click(); await tick(p, 20); }
    ok((await st.locator('#cnt-free_0').innerText()) === '34' && (await free.getAttribute('aria-label')) === 'المسبحة: 34', 'free tasbih counts past 33');
    await st.locator('[data-act="phrase"][data-i="2"]').click(); await tick(p, 100);
    ok((await st.locator('.tasbih .phr').innerText()).trim() === 'اللَّهُ أَكْبَرُ' && (await st.locator('#cnt-free_2').innerText()) === '0', 'another phrase has its own count');
    for (let i = 0; i < 3; i++) { await st.locator('.counter[data-free="1"]').click(); await tick(p, 20); }
    await st.locator('[data-act="freeTarget"][data-v="100"]').click(); await tick(p, 100);
    ok(/\/ 100/.test(await st.locator('.tasbih').innerText()) && (await st.locator('#cnt-free_2').innerText()) === '3', 'target switches to 100, count kept');
    await tick(p, 1500);
    doc = await get(p, 'spirit/' + TODAY);
    ok(doc && doc.counts.free_0 === 34 && doc.counts.free_2 === 3, 'free counts saved', doc && doc.counts);
    // reset
    await st.locator('[data-act="resetAdhkar"]').click(); await tick(p, 300);
    doc = await get(p, 'spirit/' + TODAY);
    ok(doc && doc.counts['al-ikhlas'] === 0 && doc.counts.hasbiyallah === 0 && doc.counts['asbahtu-ushhiduk'] === 0, 'reset zeroes the adhkar in the store', doc && doc.counts);
    ok(doc && doc.counts.free_0 === 34 && doc.counts.free_2 === 3, 'reset keeps the free tasbih counts');
    ok((await c('al-ikhlas').locator('b').innerText()) === '0' && /0\/24/.test(await st.innerText()), 'reset shows zero');
    await c('al-ikhlas').click(); await tick(p, 1700);
    ok((await get(p, 'spirit/' + TODAY)).counts['al-ikhlas'] === 1, 'counting restarts from zero after reset');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Missed Friday exam on Sunday, practice exam, finish, Recall. */
  async exam(b) {
    const docs = {}; for (const d of ['2026-12-01', '2026-12-02', '2026-12-03']) docs['mornings/' + d] = pastMorning(d);
    const p = await open(b, D1, { seed: { docs } });
    const slot = await p.locator('#examSlot').innerText();
    ok(/You missed Friday's exam\. It's still open · week ending 2026-12-04/i.test(slot) && /10 questions/.test(slot), 'Sunday: examSlot offers the missed Friday exam', slot.slice(0, 160));
    ok(await p.locator('#core .step').count() === 5, 'the core stays the five-step weekday core');
    await p.locator('#examSlot [data-act="startExam"][data-key="2026-12-04"]').click(); await tick(p);
    const ex = await get(p, 'exams/2026-12-04');
    ok(ex && ex.questions.length === 10 && ex.questions.every(q => /^2026-12-0[123]_/.test(q.qid)) && !ex.done, 'exam saved with ten questions from that week', ex && ex.questions.map(q => q.qid));
    const missed = [];
    for (let i = 0; i < ex.questions.length; i++) {
      const q = ex.questions[i], k = i < 2 ? (q.m.answer + 1) % 4 : q.m.answer; if (i < 2) missed.push(q.qid);
      await p.locator(`#examSlot [data-act="examAnswer"][data-key="2026-12-04"][data-i="${i}"][data-k="${k}"]`).click(); await tick(p, 200);
      if (i < ex.questions.length - 1) { await p.locator(`#examSlot [data-act="examNav"][data-to="${i + 1}"]`).click(); await tick(p, 100); }
    }
    ok((await p.locator('#examSlot [data-act="finishExam"]').innerText()).trim() === 'Finish and score', 'all answered: Finish is offered');
    ok(Object.keys((await get(p, 'exams/2026-12-04')).answers).length === 10, 'answers saved as you go');
    await p.locator('#examSlot [data-act="finishExam"]').click(); await tick(p, 500);
    const done = await get(p, 'exams/2026-12-04');
    ok(done.done === true && done.score === 8 && done.total === 10, 'finish scores 8/10 and saves it', { done: done.done, score: done.score, total: done.total });
    const cards = await keys(p, 'cards/');
    ok(missed.every(q => cards.includes('cards/m_' + q)) && cards.length === 2, 'the two missed questions go to Recall', { missed, cards });
    const mc = await get(p, 'cards/m_' + missed[0]);
    ok(mc && mc.type === 'mcq' && mc.due === '2026-12-07' && mc.reps === 0, 'missed card due tomorrow', mc);
    ok(((await get(p, 'me/log')) || { days: {} }).days[TODAY].exam === true, 'exam logged');
    const shown = await p.locator('#examSlot').innerText();
    ok(/8 \/ 10 · 80%/.test(shown), 'the score is shown where the exam was taken', shown.slice(0, 120) || { examSlot: '(empty)', focus: (await active(p)).tag });
    await p.locator('#tabs [data-tab="exams"]').click(); await tick(p);
    ok(/Week ending 2026-12-04\s*8\/10 · 80%/.test(await p.locator('#panel').innerText()), 'Exams tab lists the result');
    // practice exam
    const pr = p.locator('#panel [data-act="practiceExam"]');
    ok(await pr.isEnabled(), 'practice exam available');
    await pr.click(); await tick(p);
    const P = await p.evaluate(() => JSON.parse(JSON.stringify(S.practice)));
    ok(P && P.questions.length >= 5 && /^practice-2026-12-06$/.test(P.key), 'practice exam starts in the Exams tab', P && P.questions.length);
    const pmissed = [];
    for (let i = 0; i < P.questions.length; i++) {
      const q = P.questions[i], k = i < 2 ? (q.m.answer + 1) % q.m.options.length : q.m.answer; if (i < 2) pmissed.push(q.qid);
      await p.locator(`#panel [data-act="examAnswer"][data-key="${P.key}"][data-i="${i}"][data-k="${k}"]`).click(); await tick(p, 150);
      if (i < P.questions.length - 1) { await p.locator(`#panel [data-act="examNav"][data-to="${i + 1}"]`).click(); await tick(p, 80); }
    }
    await p.locator('#panel [data-act="finishExam"]').click(); await tick(p, 500);
    const N = P.questions.length;
    ok(new RegExp(`${N - 2} / ${N} · ${Math.round(100 * (N - 2) / N)}%`).test(await p.locator('#panel .exam').innerText()), `practice scores ${N - 2}/${N}`);
    ok(!(await keys(p, 'exams/')).some(k => /practice/.test(k)), 'practice is not saved as a weekly exam');
    const ids2 = await keys(p, 'cards/');
    ok(pmissed.every(q => ids2.includes('cards/' + (q.startsWith('card_') ? q.slice(5) : 'm_' + q))), 'practice misses go to Recall too', { pmissed, ids2 });
    await p.locator('#tabs [data-tab="recall"]').click(); await tick(p);
    ok(new RegExp(`${ids2.length} cards in total, ${ids2.length} of them missed questions`).test(await p.locator('#panel').innerText()), 'Recall counts the missed questions');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Recall grading moves the due date. */
  async recall(b) {
    const docs = {
      'cards/m_old': { id: 'm_old', type: 'mcq', mcq: { id: 'o', q: 'Old missed question?', options: ['a', 'b', 'c', 'd'], answer: 3, explanation: 'Old explanation.', topic: 'Old' }, front: 'Old missed question?', back: 'd', domain: 'career', ease: 2.5, interval: 1, reps: 0, due: '2026-12-01' },
      'cards/own1': { id: 'own1', front: 'Own front one?', back: 'Own back one.', domain: 'health', ease: 2.5, interval: 3, reps: 2, due: '2026-12-05' },
      'cards/own2': { id: 'own2', front: 'Own front two?', back: 'Own back two.', domain: 'career', ease: 2.5, interval: 8, reps: 3, due: '2026-12-06' },
      'cards/later': { id: 'later', front: 'Not due?', back: 'x', domain: 'career', ease: 2.5, interval: 3, reps: 1, due: '2026-12-09' },
    };
    const p = await open(b, D1, { seed: { docs } });
    ok((await p.locator('#tabs [data-tab="recall"] .count').innerText()) === '3', 'Recall tab badge counts three due');
    await p.locator('#tabs [data-tab="recall"]').click(); await tick(p);
    ok(/3 due today/.test(await p.locator('#panel').innerText()) && /Old missed question\?/.test(await p.locator('#panel .card-face').innerText()), 'oldest due card first');
    await p.locator('#panel [data-act="recallPick"][data-k="3"]').click(); await tick(p);
    ok(/Old explanation/.test(await p.locator('#panel .card-face').innerText()), 'picking shows the explanation');
    await p.locator('#panel [data-act="grade"][data-id="m_old"]').click(); await tick(p);
    let c = await get(p, 'cards/m_old');
    ok(c.reps === 1 && c.interval === 3 && c.due === '2026-12-09' && c.lastReviewed === TODAY, 'right MCQ (first success): due in 3 days', c);
    ok(/Own front one\?/.test(await p.locator('#panel .card-face').innerText()), 'next due card shows');
    await p.locator('#panel [data-act="reveal"]').click(); await tick(p, 100);
    await p.locator('#panel [data-act="grade"][data-id="own1"][data-q="4"]').click(); await tick(p);
    c = await get(p, 'cards/own1');
    ok(c.reps === 3 && c.interval === 8 && c.due === '2026-12-14', 'Good on a 3-day card: due in 8 days', c);
    await p.locator('#panel [data-act="reveal"]').click(); await tick(p, 100);
    await p.locator('#panel [data-act="grade"][data-id="own2"][data-q="1"]').click(); await tick(p);
    c = await get(p, 'cards/own2');
    ok(c.reps === 0 && c.interval === 1 && c.due === '2026-12-07' && c.ease < 2.5, 'Forgot: back to tomorrow, ease drops', c);
    ok(/Nothing due/.test(await p.locator('#panel').innerText()) && /All caught up/.test(await p.locator('#panel').innerText()) && await p.locator('#tabs [data-tab="recall"] .count').count() === 0, 'all caught up, badge gone');
    ok((await get(p, 'cards/later')).due === '2026-12-09', 'a card not due is untouched');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Update: headline in the core, focus, review questions in Pharmacy. */
  async update(b) {
    const p = await open(b, D1);
    await p.evaluate(() => { window.__sampleJson = () => ({ headline: 'Regress headline: anticoagulation first.', focus: { domain: 'finance', why: 'Quant accuracy lags pharmacy.' }, model: { hypotheses: [], coupling: [] },
      review: { topic: 'Anticoagulation', mcqs: [
        { id: 'a', q: 'Review one: warfarin?', options: ['a', 'b', 'c', 'd'], answer: 1, explanation: 'e1', topic: 'Anticoagulation' },
        { id: 'b', q: 'Review two: apixaban?', options: ['a', 'b', 'c', 'd'], answer: 'C', explanation: 'e2', topic: 'Anticoagulation' },
        { id: 'c', q: 'Review three: heparin?', options: ['a', 'b', 'c', 'd'], answer: 0, explanation: 'e3', topic: 'Anticoagulation' }] }, memo: 'Likes cases.' }); });
    ok(await p.locator('#recompute').isEnabled(), 'Update is available');
    await p.locator('#recompute').click();            // clock paused: Claude's reply has not arrived yet
    ok(await p.locator('#recompute[aria-busy="true"]').count() === 1 && /Reconsidering/.test(await p.locator('#recompute').innerText()), 'Update shows it is working');
    const prompt = await lastCall(p);
    ok(/Progress pack:/.test(prompt) && /"today":"2026-12-06"/.test(prompt), 'Update sends the progress pack');
    await tick(p, 800);
    ok((await p.locator('#core .headline').innerText()).trim() === 'Regress headline: anticoagulation first.', 'headline appears in the core');
    ok(/Claude's focus for today, Quant: Quant accuracy lags pharmacy\./.test(await p.locator('#core').innerText()), 'focus line appears in the core');
    const day = await get(p, 'days/' + TODAY), model = await get(p, 'me/model');
    ok(day && day.update && day.update.review.mcqs.length === 3 && day.update.review.mcqs[1].answer === 2 && model && model.leverage.domain === 'finance' && model.notes.at(-1).text === 'Likes cases.', 'update and model saved (letter answer normalised)', day && day.update);
    await toggle(p, 'career');
    const st = p.locator('#st-career'), t = await st.innerText();
    ok(/Review · your weakest topic: Anticoagulation/i.test(t) && /Review one: warfarin\?/.test(t) && /Review two: apixaban\?/.test(t) && /Review three: heparin\?/.test(t), 'review questions appear in the Pharmacy extra');
    const rq = st.locator(`button.opt[data-qid^="${TODAY}_review_"]`);
    ok(await rq.count() === 12, 'three review questions with four options');
    const first = await rq.first().getAttribute('data-qid');
    await st.locator(`button.opt[data-qid="${first}"][data-i="0"]`).click(); await tick(p);
    ok(!!(await get(p, 'cards/m_' + first)), 'a missed review question goes to Recall');
    ok(/Updated/.test(await p.locator('#status').innerText()) && !(await p.locator('#recompute').isDisabled()), 'status confirms, button free again');
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },

  /* Midnight with the page open. */
  async rollover(b) {
    const p = await open(b, '2026-12-06T20:50:00Z');   // 23:50 in Riyadh
    ok(!!(await get(p, 'mornings/2026-12-06')), 'evening: today\'s morning exists');
    await p.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await tick(p, 200);
    const tap = async (id, n) => { for (let i = 0; i < n; i++) { await p.locator(`#core-spirit .counter[data-id="${id}"]`).click(); await tick(p, 40); } };
    await tap('al-ikhlas', 3); await tap('an-nas', 2); await tick(p, 1600);
    await tap('al-falaq', 1);                       // still waiting for its debounce at midnight
    await p.clock.fastForward(15 * 60 * 1000); await tick(p, 31000); await tick(p, 1500);
    ok(await p.evaluate(() => new Date().getDate()) === 7, 'clock is past midnight');
    const m2 = await get(p, 'mornings/2026-12-07');
    ok(m2 && m2.core && m2.core.lesson === 'pharmacy' && m2.core.from && m2.core.from.chapter === '2026-11-02', 'a new morning is prepared for the new day', m2 && m2.core);
    ok(/^Monday/i.test(await p.locator('#core .label').first().innerText()) && /Monday/.test(await p.locator('#dateLine').innerText()), 'core and header show Monday');
    ok(/Section ch03\.4/.test(await p.locator('#core').innerText()), 'core shows the new lesson');
    const y = await get(p, 'spirit/2026-12-06');
    ok(y && y.counts['al-ikhlas'] === 3 && y.counts['an-nas'] === 2 && y.counts['al-falaq'] === 1, 'yesterday\'s counts (including the pending tap) stay on yesterday', y && y.counts);
    await p.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await tick(p, 200);
    ok((await p.locator('#core-spirit .counter[data-id="al-ikhlas"] b').innerText()) === '0' && /0\/6/.test(await p.locator('#core-spirit').innerText()), 'core adhkar start fresh');
    ok(!(await get(p, 'spirit/2026-12-07')), 'nothing written for the new day yet');
    await p.locator('#core-spirit .counter[data-id="an-nas"]').click(); await tick(p, 1700);
    const t = await get(p, 'spirit/2026-12-07');
    ok(t && JSON.stringify(t.counts) === JSON.stringify({ 'an-nas': 1 }), 'new day saves only its own counts, nothing copied from yesterday', t && t.counts);
    await toggle(p, 'spirit');
    ok(/1\/24|0\/24/.test(await p.locator('#st-spirit').innerText()) && (await p.locator('#st-spirit .adhkar .counter[data-id="al-ikhlas"] b').innerText()) === '0', 'full adhkar list starts fresh too');
    ok(await p.locator('#core-breathe.done').count() === 0, 'new day\'s core is not marked done');
    ok(p.errs.length === 0, 'no page errors across midnight', p.errs);
    await p.close();
  },

  /* Wrong types in a stored morning do not blank the page. */
  async malformed(b) {
    const ay = AYAT[4], tech = TECHS[3];
    const morning = { date: TODAY, source: 'agent', headline: 'x', core: { lesson: 'pharmacy', drill: 'body' },
      career: { paper: { title: 'Odd paper', journal: 'J', published: '2026', url: 'https://example.org/odd', kind: 'trial', strength: 'low', bottom_line: 'BL.', mcqs: [{ id: 'p1', q: 'Paper with object options?', options: { a: 'x', b: 'y' }, answer: 0 }] },
        chapter: { chapterId: 'ch05', chapterTitle: 'Malformed chapter', section: 2, sectionTitle: 'Odd section', minutes: 8, body: 'Para one.\n\nPara two.', pearls: 'Pearls as one string.', sources: [],
          mcqs: [{ id: 'bad', q: 'Options object?', options: { A: 'a', B: 'b', C: 'c', D: 'd' }, answer: 0, explanation: 'e' }, mcq('g1', 'Good one?', 1, 'T'), mcq('g2', 'Good two?', 2, 'T'), mcq('g3', 'Good three?', 3, 'T')] } },
      presence: Object.assign({}, tech, { bodyLanguage: CHARISMA.bodyLanguage[0], eyeContact: CHARISMA.eyeContact[0] }),
      mind: { case: { q: 'Case stem via q?', options: ['a', 'b', 'c', 'd'], answer: 1, explanation: 'Case explained.', seconds: 60 }, puzzle: { prompt: 'Puzzle?', answer: 'A', explanation: 'E' } },
      spirit: { ayah: { surah: 'سورة ' + ay.surah, surahNo: ay.surahNo, ayahNo: ay.ayahNo, text: ay.text, url: ay.url }, tafsir: ay.tafsir, faida: ['فائدة أولى.', 'فائدة ثانية.'] } };
    const ALL = JSON.stringify({ career: true, quant: true, presence: true, mind: true, spirit: true, focus: true });
    for (const [label, page] of [['desktop', {}], ['phone', PHONE]]) {
      const p = await open(b, D1, { page, seed: { docs: { ['mornings/' + TODAY]: morning }, ls: { 'gradient.open': ALL } } });
      ok(await p.locator('#core .step').count() === 5 && await p.locator('#stations .station:not(.shut)').count() === 6, `${label}: core and all extras render`);
      for (const k of ['breathe', 'spirit', 'lesson', 'drill', 'questions']) {
        const sh = p.locator(`#core [data-act="coreOpen"][data-k="${k}"]`);
        if (await sh.getAttribute('aria-expanded') !== 'true') { await sh.click(); await tick(p, 150); }   // breathe starts open
        ok(await p.locator(`#core-${k} .sb`).count() === 1 && !/could not be shown/.test(await p.locator(`#core-${k}`).innerText()), `${label}: core ${k} renders`);
      }
      await p.locator('#core [data-act="coreOpen"][data-k="lesson"]').click(); await tick(p, 150);
      ok(/Pearls as one string\./.test(await p.locator('#core-lesson').innerText()), `${label}: string pearls shown as one key point`);
      await p.locator('#core [data-act="coreOpen"][data-k="questions"]').click(); await tick(p, 150);
      ok(await p.locator('#core-questions .mcq').count() === 3 && !/Options object/.test(await p.locator('#core-questions').innerText()), `${label}: the object-options question is dropped, three remain`);
      await p.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await tick(p, 150);
      const sp = await p.locator('#core-spirit').innerText();
      ok(sp.includes('سورة ' + ay.surah) && !/سورة\s+سورة/.test(sp), `${label}: surah not doubled in the core`);
      ok(/فائدة أولى\. فائدة ثانية\./.test(sp), `${label}: array faida joined`);
      const ex = await p.locator('#st-spirit').innerText();
      ok(!/سورة\s+سورة/.test(ex) && /فائدة أولى\. فائدة ثانية\./.test(ex), `${label}: الروح extra handles both too`);
      ok(/Section exam/i.test(await p.locator('#st-career').innerText()) && await p.locator(`#st-career button.opt[data-qid^="${TODAY}_chapter_"]`).count() === 12 && !/Paper with object options/.test(await p.locator('#st-career').innerText()), `${label}: Pharmacy extra shows the three valid questions only`);
      await p.locator('#st-mind [data-act="startCase"]').click(); await tick(p, 200);
      ok(/Case stem via q\?/.test(await p.locator('#st-mind').innerText()), `${label}: case written with q instead of stem shows`);
      await p.locator(`#st-mind button.opt[data-qid="${TODAY}_case_case"][data-i="1"]`).click(); await tick(p, 300);
      ok(/Correct\./.test(await p.locator('#st-mind').innerText()), `${label}: the case is answerable`);
      ok(await notShown(p) === 0, `${label}: no "could not be shown" fallbacks`);
      if (label === 'phone') await noOverflow(p, 'malformed morning, everything open');
      ok(p.errs.length === 0, `${label}: no uncaught errors`, p.errs);
      await p.close();
    }
  },

  /* Phone layout with every extra open (and the content they can grow). */
  async overflow(b) {
    const ALL = JSON.stringify({ career: true, quant: true, presence: true, mind: true, spirit: true, focus: true });
    const p = await open(b, D1, { page: PHONE, seed: { docs: { 'mornings/2026-12-04': pastMorning('2026-12-04') }, ls: { 'gradient.open': ALL } } });
    ok(await p.locator('#stations .station:not(.shut)').count() === 6, 'every extra open');
    await noOverflow(p, 'every extra open');
    await p.locator('#st-quant [data-act="addLesson"]').click(); await tick(p, 600);
    ok(/Quant q04/.test(await p.locator('#st-quant').innerText()), 'quant lesson added');
    await p.locator('#st-quant [data-act="showAll"][data-k="quantBody"]').click().catch(() => {}); await tick(p, 200);
    await noOverflow(p, 'quant lesson in full');
    await p.locator('#st-mind [data-act="startCase"]').click(); await tick(p, 200);
    await p.locator('#st-mind [data-act="puzzle"]').click(); await tick(p, 200);
    await noOverflow(p, 'case open, puzzle answer shown');
    await p.locator('#st-career [data-act="catchup"][data-date="2026-12-04"]').click(); await tick(p, 200);
    ok(/Catching up · 2026-12-04/i.test(await p.locator('#st-career').innerText()), 'catch-up open');
    await noOverflow(p, 'catch-up section open');
    await p.evaluate(() => { window.__sampleJson = () => ({ headline: 'H', focus: { domain: 'health', why: 'W' }, model: { hypotheses: [{ id: 'h1', text: 'Hypothesis text that is fairly long to wrap on a phone screen.', domain: 'health', confidence: .6, evidence: 'E' }], coupling: [] }, review: { topic: 'T', mcqs: [{ id: 'r', q: 'R?', options: ['a', 'b', 'c', 'd'], answer: 1, explanation: 'e', topic: 'T' }] }, memo: 'M' }); });
    await p.locator('#recompute').click(); await tick(p, 800);
    await noOverflow(p, 'after Update (review block)');
    for (const t of ['exams', 'recall', 'curriculum', 'pulse', 'forecasts', 'experiments', 'model', 'dispatches', 'spar']) {
      await p.locator(`#tabs [data-tab="${t}"]`).click(); await tick(p, 150);
      await noOverflow(p, 'Lab tab ' + t);
    }
    ok(p.errs.length === 0, 'no page errors', p.errs);
    await p.close();
  },
};

(async () => {
  const want = process.argv.slice(2);
  const b = await chromium.launch();
  for (const [name, fn] of Object.entries(TESTS)) {
    if (want.length && !want.some(w => name.includes(w))) continue;
    section = name; console.log(`\n---- ${name} ----`);
    const t0 = Date.now();
    try { await fn(b); } catch (e) { ok(false, 'section threw: ' + (e && e.message || e).split('\n')[0]); }
    console.log(`(${name}: ${((Date.now() - t0) / 1000).toFixed(1)} s)`);
  }
  await b.close();
  console.log(`\n${passes} passed, ${fails} failed`);
  if (fails) console.log('Failed:\n  ' + failed.join('\n  '));
})();
