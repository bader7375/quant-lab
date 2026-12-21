// End-to-end checks of the ten-minute core. Run: python3 gradient/test/build.py && NODE_PATH=$(npm root -g) node gradient/test/core.js
const { chromium } = require('playwright');
const path = require('path');
const URL = 'file://' + path.join(__dirname, 'out', 'index.html');
let fails = 0;
const ok = (c, m, x) => { console.log((c ? 'PASS ' : 'FAIL ') + m + (x !== undefined ? '  ' + JSON.stringify(x).slice(0, 260) : '')); if (!c) { fails++; process.exitCode = 1; } };
const get = (p, k) => p.evaluate(k => { const v = window.__fake.store.get(k); return v ? JSON.parse(JSON.stringify(v)) : null; }, k);
async function open(b, iso, opts = {}) {
  const p = await b.newPage(Object.assign({ viewport: { width: 1280, height: 1000 }, timezoneId: 'Asia/Riyadh' }, opts.page || {}));
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') p.errs.push(m.text()); });
  if (opts.init) await p.addInitScript(opts.init);
  await p.clock.install({ time: new Date(iso) });
  await p.goto(URL); await p.clock.runFor(1500);
  return p;
}
const ADHKAR = { 'ayat-al-kursi': 1, 'al-ikhlas': 3, 'al-falaq': 3, 'an-nas': 3, 'sayyid-al-istighfar': 1, 'bismillah-alladhi-la-yadurr': 3 };

(async () => {
  const b = await chromium.launch();

  // ---- Day 1: Sunday 6 Dec, a pharmacy day from the backlog ----
  const p = await open(b, '2026-12-06T04:30:00Z');
  ok(await p.locator('#energy').count() === 0, 'energy selector is gone');
  const steps = await p.$$eval('#core .step', s => s.map(x => x.id));
  ok(JSON.stringify(steps) === JSON.stringify(['core-breathe', 'core-spirit', 'core-lesson', 'core-drill', 'core-questions']), 'five core steps in order', steps);
  const m1 = await get(p, 'mornings/2026-12-06');
  ok(m1 && m1.source === 'backlog' && m1.core.lesson === 'pharmacy' && m1.core.from.chapter === '2026-11-01', 'morning prepared on open from the oldest backlog section', m1 && { source: m1.source, core: m1.core });
  ok(m1.career.chapter.sectionTitle === 'Section ch03.3' && m1.career.paper && m1.mind && m1.mind.case, 'section, paper and case travel with it');
  ok(m1.presence.id === 'p13' && m1.presence.bodyLanguage.id === 'b04' && m1.presence.eyeContact.id === 'e03' && m1.core.drill === 'eye', 'next technique and drills you have not done', { t: m1.presence.id, b: m1.presence.bodyLanguage.id, e: m1.presence.eyeContact.id, d: m1.core.drill });
  ok(m1.spirit && m1.spirit.ayah && m1.spirit.ayah.text, 'verified ayah attached');
  const pr1 = await get(p, 'me/progress');
  ok(pr1.used.chapter['2026-11-01'] === '2026-12-06' && pr1.used.extras['2026-11-01'] === '2026-12-06' && pr1.lessons === 1 && pr1.ayat.length === 1, 'progress records what was used', pr1);
  ok(await p.locator('#core-breathe.cur').count() === 1, 'first step is open');
  ok(await p.locator('#stations .station.shut').count() === 6, 'all extras start closed');
  const coreTop = await p.locator('#core').boundingBox(), mapTop = await p.locator('#map').boundingBox();
  ok(coreTop.x < mapTop.x, 'core sits left of the map on desktop');

  // breathe
  await p.locator('#core [data-act="breathe"]').click(); await p.clock.runFor(200);
  ok(await p.locator('#br-go').count() === 0 && await p.locator('#br-stop').count() === 1, 'core breathing starts on the first tap'); await p.clock.runFor(61000);
  ok(await p.locator('#br-next').count() === 1, 'one-minute breathing finishes');
  await p.locator('#br-next').click(); await p.clock.runFor(400);
  ok(await p.locator('#core-breathe.done').count() === 1 && await p.locator('#core-spirit.cur').count() === 1, 'breathing done, الروح opens next');
  ok((await get(p, 'days/2026-12-06')).focus.seconds === 60, 'one minute recorded');

  // spirit: the six core adhkar
  ok(await p.locator('#core-spirit .dhikr').count() === 6, 'six core adhkar');
  for (const [id, n] of Object.entries(ADHKAR)) for (let i = 0; i < n; i++) { await p.locator(`#core-spirit .counter[data-id="${id}"]`).click(); await p.clock.runFor(40); }
  await p.clock.runFor(1600);
  ok(await p.locator('#core-spirit.done').count() === 1, 'الروح completes when the core adhkar are counted');
  const sp = await get(p, 'spirit/2026-12-06'); ok(sp && sp.counts['al-ikhlas'] === 3, 'counts saved', sp && sp.counts);

  // lesson
  ok(await p.locator('#core-lesson.cur').count() === 1, 'lesson opens next');
  const lt = await p.locator('#core-lesson').innerText();
  ok(/Section ch03\.3/.test(lt) && /Key points/i.test(lt) && /Pearl one/.test(lt), 'lesson shows title and key points');
  ok(!/Second paragraph/.test(lt), 'full text hidden until asked');
  await p.locator('#core-lesson [data-k="coreLesson"]').click(); await p.clock.runFor(200);
  ok(/Second paragraph/.test(await p.locator('#core-lesson').innerText()), 'full section on request');
  await p.locator('#core-lesson [data-act="coreMark"]').click(); await p.clock.runFor(300);
  ok(await p.locator('#core-lesson.done').count() === 1, 'Got it marks the lesson');

  // drill (eye day): use the trainer
  ok(await p.locator('#core-drill.cur').count() === 1 && /Eye contact/.test(await p.locator('#core-drill').innerText()), 'eye-contact drill opens next');
  await p.locator('#core-drill [data-act="eyeStart"]').click(); await p.clock.runFor(200);
  await p.locator('#ey-go').click(); await p.clock.runFor(100);
  const reps = await p.evaluate(() => document.querySelectorAll('.reps i').length);
  const target = await p.evaluate(() => +((document.querySelector('.eyetrain .label').textContent.match(/target ([\d.]+)/) || [])[1]));
  for (let i = 0; i < reps; i++) { await p.locator('#ey-hold').hover(); await p.mouse.down(); await p.clock.runFor(target * 1000 + 300); await p.mouse.up(); await p.clock.runFor(1000); }
  await p.locator('#ey-close').click(); await p.clock.runFor(400);
  ok(await p.locator('#core-drill.done').count() === 1, 'trainer completes the drill', { reps, target });
  const pr2 = await get(p, 'me/progress');
  ok(pr2.eye === 3 && pr2.nextDrill === 'body' && pr2.tech === 13, 'drill progress advances by completion', { eye: pr2.eye, next: pr2.nextDrill, tech: pr2.tech });

  // questions
  const qn = await p.locator('#core-questions .mcq').count(); ok(qn === 3, 'three questions', qn);
  await p.evaluate(() => { window.__sampleReply = i => /do not say which option is correct/i.test(i) ? 'METHOD only' : 'DEPTH'; });
  await p.locator('#core-questions [data-act="teach"]').first().click(); await p.clock.runFor(300);
  ok(/METHOD only/.test(await p.locator('#core-questions').innerText()), 'Teach me works inside the core');
  for (let i = 0; i < 3; i++) { await p.locator('#core-questions .mcq').nth(i).locator('button.opt').first().click(); await p.clock.runFor(300); }
  await p.clock.runFor(500);
  ok(await p.locator('#core .finish').count() === 1, 'finish card after the fifth step');
  const d1 = await get(p, 'days/2026-12-06'), log1 = await get(p, 'me/log');
  ok(d1.core && d1.core.doneAt && log1.days['2026-12-06'].core, 'core completion logged once', d1.core);

  // extras: add the quant lesson on a pharmacy day; pin a dhikr
  await p.locator('#st-quant [data-act="toggleSt"]').click(); await p.clock.runFor(200);
  await p.locator('#st-quant [data-act="addLesson"]').click(); await p.clock.runFor(600);
  const m1b = await get(p, 'mornings/2026-12-06');
  ok(m1b.quant && m1b.quant.conceptId === 'q04' && m1b.career.chapter.sectionTitle === 'Section ch03.3' && m1b.career.paper, 'quant added from the backlog without touching the section', m1b.quant && m1b.quant.conceptId);
  ok(/Quant q04/.test(await p.locator('#st-quant').innerText()), 'quant extra renders');
  await p.locator('#st-spirit [data-act="toggleSt"]').click(); await p.clock.runFor(200);
  await p.locator('#st-spirit [data-act="pinDhikr"][data-id="asbahna-wa-asbaha-al-mulk"]').click(); await p.clock.runFor(300);
  ok((await get(p, 'me/profile')).coreAdhkar.includes('asbahna-wa-asbaha-al-mulk'), 'pinned dhikr saved to the core set');
  await p.locator('#core [data-act="coreOpen"][data-k="spirit"]').click(); await p.clock.runFor(200);
  ok(await p.locator('#core-spirit .dhikr').count() === 7, 'core adhkar now seven');
  ok(p.errs.length === 0, 'no page errors on day 1', p.errs);
  const store = await p.evaluate(() => JSON.stringify([...window.__fake.store.entries()]));
  await p.close();

  // ---- Day 2 and 3: continue from the stored state ----
  const carry = s => `window.__extraSeed = () => { for (const [k, v] of ${s}) window.__fake.seed(k, v); };`;
  const p2 = await open(b, '2026-12-07T04:30:00Z', { init: carry(store) });
  const m2 = await get(p2, 'mornings/2026-12-07');
  ok(m2 && m2.core.lesson === 'pharmacy' && m2.core.from.chapter === '2026-11-02' && m2.core.drill === 'body' && m2.presence.id === 'p14', 'day 2: next section, body drill, next technique', m2 && { core: m2.core, t: m2.presence.id });
  ok(m2.spirit && m2.spirit.ayah && (m2.spirit.ayah.surahNo + ':' + m2.spirit.ayah.ayahNo) !== (m1.spirit.ayah.surahNo + ':' + m1.spirit.ayah.ayahNo), 'day 2: a different ayah');
  ok(!(await p2.locator('#core-breathe.done').count()), 'day 2 starts fresh');
  const store2 = await p2.evaluate(() => JSON.stringify([...window.__fake.store.entries()]));
  await p2.close();
  const p3 = await open(b, '2026-12-08T04:30:00Z', { init: carry(store2) });
  const m3 = await get(p3, 'mornings/2026-12-08');
  ok(m3 && m3.core.lesson === 'quant' && m3.quant.conceptId === 'q05', 'day 3: quant day uses the next unused quant lesson', m3 && m3.core);
  ok(/Quant q05/.test(await p3.locator('#core-lesson').innerText()), 'quant lesson shows in the core');
  ok(!m3.mind, 'extras are not repeated from an already-used research morning');
  await p3.close();

  // ---- Backlog empty: Claude writes the lesson ----
  const gen = await open(b, '2026-12-06T04:30:00Z', { init: () => { window.__extraSeed = () => { window.__fake.seed('me/progress', { queue: { chapter: [], quant: [] }, lessons: 0 }); window.__sampleJson = () => ({ chapterId: 'ch01', chapterTitle: 'T', section: 1, sectionTitle: 'Generated section', minutes: 6, pearls: ['p'], body: 'Para.\n\nMore.', sources: [], mcqs: [{ q: 'G1?', options: ['a', 'b', 'c', 'd'], answer: 'B', explanation: 'e', topic: 't' }, { q: 'G2?', options: ['a', 'b', 'c', 'd'], answer: 0, explanation: 'e', topic: 't' }, { q: 'G3?', options: ['a', 'b', 'c', 'd'], answer: 2, explanation: 'e', topic: 't' }] }); }; } });
  const mg = await get(gen, 'mornings/2026-12-06');
  ok(mg && mg.source === 'page' && mg.career.chapter.sectionTitle === 'Generated section' && mg.career.chapter.mcqs[0].answer === 1, 'generated lesson when the backlog is empty (letter answers normalised)', mg && mg.source);
  const prompt = await gen.evaluate(() => window.__fake.sampleCalls.at(-1).input);
  ok(/Section ch04\.1|"section":2|sectionTitle/.test(prompt) && /No web access/.test(prompt), 'prompt names the next syllabus section');
  ok(gen.errs.length === 0, 'no errors on the generated path', gen.errs);
  await gen.close();
  const fail = await open(b, '2026-12-06T04:30:00Z', { init: () => { window.__extraSeed = () => { window.__fake.seed('me/progress', { queue: { chapter: [], quant: [] }, lessons: 0 }); window.__sampleJsonFail = 'rate_limited'; }; } });
  await fail.locator('#core [data-act="coreOpen"][data-k="lesson"]').click(); await fail.clock.runFor(200);
  ok(/usage limit/i.test(await fail.locator('#core-lesson').innerText()) && await fail.locator('[data-act="retryPrep"]').count() === 1, 'failure explains and offers Try again');
  ok(await fail.locator('#core-spirit').count() === 1, 'the rest of the core still works');
  await fail.close();

  // ---- A due missed question joins the three ----
  const rc = await open(b, '2026-12-06T04:30:00Z', { init: () => { window.__extraSeed = () => window.__fake.seed('cards/m_old', { id: 'm_old', type: 'mcq', mcq: { id: 'o', q: 'Old missed question?', options: ['a', 'b', 'c', 'd'], answer: 3, explanation: 'e', topic: 'Old' }, front: 'Old', back: 'd', domain: 'career', ease: 2.5, interval: 1, reps: 0, due: '2026-12-01' }); } });
  const mr = await get(rc, 'mornings/2026-12-06'); ok(mr.core.recall === 'm_old', 'due card fixed into today');
  await rc.locator('#core [data-act="coreOpen"][data-k="questions"]').click(); await rc.clock.runFor(200);
  ok(/Old missed question/.test(await rc.locator('#core-questions').innerText()) && await rc.locator('#core-questions .mcq').count() === 3, 'two lesson questions plus the missed one');
  await rc.locator('#core-questions .mcq').nth(2).locator('button.opt[data-i="3"]').click(); await rc.clock.runFor(400);
  const card = await get(rc, 'cards/m_old'); ok(card.reps === 1 && card.due === '2026-12-09', 'answering it right reschedules the card three days out', card);
  ok(rc.errs.length === 0, 'no errors with recall', rc.errs);
  await rc.close();

  // ---- Friday: breathe, الروح, exam ----
  const fr = await open(b, '2026-12-11T05:30:00Z', { init: carry(store) });
  const fsteps = await fr.$$eval('#core .step', s => s.map(x => x.id));
  ok(JSON.stringify(fsteps) === JSON.stringify(['core-breathe', 'core-spirit', 'core-exam']), 'Friday core is three steps', fsteps);
  ok((await fr.locator('#examSlot').innerHTML()).trim() === '', 'exam lives in the core on Fridays');
  const mf = await get(fr, 'mornings/2026-12-11'); ok(mf && !mf.core.lesson, 'no lesson popped on Friday');
  await fr.locator('#core [data-act="coreOpen"][data-k="exam"]').click(); await fr.clock.runFor(200);
  await fr.locator('#core [data-act="startExam"]').click(); await fr.clock.runFor(300);
  const ex = await get(fr, 'exams/2026-12-11'); ok(ex && ex.questions.length <= 10 && ex.questions.length > 0, 'exam capped at ten', ex && ex.questions.length);
  ok(fr.errs.length === 0, 'no errors on Friday', fr.errs);
  await fr.close();

  // ---- Phone ----
  const ph = await open(b, '2026-12-06T04:30:00Z', { page: { viewport: { width: 360, height: 800 }, colorScheme: 'light' } });
  ok(!(await ph.evaluate(() => document.documentElement.scrollWidth > innerWidth)), 'no horizontal overflow at 360px');
  const c = await ph.locator('#core').boundingBox(), mp = await ph.locator('#map').boundingBox();
  ok(c.y < mp.y, 'core comes before the map on a phone');
  for (const k of ['spirit', 'lesson', 'drill', 'questions']) { await ph.locator(`#core [data-act="coreOpen"][data-k="${k}"]`).click(); await ph.clock.runFor(200);
    ok(!(await ph.evaluate(() => document.documentElement.scrollWidth > innerWidth)), 'no overflow with ' + k + ' open'); }
  await ph.screenshot({ path: path.join(__dirname, 'out', 'phone.png'), fullPage: false });
  ok(ph.errs.length === 0, 'no errors on phone', ph.errs);
  await ph.close();

  // ---- Phone: the path keeps your place ----
  const inView = (p, sel) => p.evaluate(s => { const r = document.querySelector(s); if (!r) return false; const b = r.getBoundingClientRect(); return b.top >= -2 && b.top < innerHeight - 40; }, sel);
  const pp = await open(b, '2026-12-06T04:30:00Z', { page: { viewport: { width: 390, height: 844 } } });
  await pp.locator('#core [data-act="coreMark"][data-k="breathe"]').click(); await pp.clock.runFor(400);
  for (const [id, n] of Object.entries(ADHKAR)) for (let i = 0; i < n; i++) { await pp.locator(`#core-spirit .counter[data-id="${id}"]`).click(); await pp.clock.runFor(40); }
  await pp.clock.runFor(1800);
  ok(await inView(pp, '#core-lesson'), 'after the last dhikr the lesson is in view');
  await pp.locator('#core-lesson [data-act="coreMark"]').click(); await pp.clock.runFor(600);
  ok(await inView(pp, '#core-drill'), 'after Got it the drill is in view');
  ok(!/Today's move/.test(await pp.locator('#core-drill').innerText()), 'drill step holds only the drill');
  await pp.locator('#core-drill [data-act="coreMark"]').click(); await pp.clock.runFor(600);
  for (let i = 0; i < 3; i++) { await pp.locator('#core-questions .mcq').nth(i).locator('button.opt').first().click(); await pp.clock.runFor(400); }
  await pp.clock.runFor(600);
  ok(await pp.locator('#core-questions.cur').count() === 1 && await pp.locator('#core-questions .mcq').nth(2).locator('.expl').count() === 1, 'the last answer and its explanation stay on screen');
  ok(await inView(pp, '#core-finish'), 'the finish card is in view');
  ok(pp.errs.length === 0, 'no errors keeping place', pp.errs);
  await pp.close();

  // ---- The body drill fits two minutes in the path ----
  const bd = await open(b, '2026-12-06T04:30:00Z', { init: () => { window.__extraSeed = () => { const p = JSON.parse(JSON.stringify(window.__fake.store.get('me/progress'))); p.nextDrill = 'body'; window.__fake.seed('me/progress', p); }; } });
  await bd.locator('#core [data-act="coreOpen"][data-k="drill"]').click(); await bd.clock.runFor(200);
  const drillText = await bd.locator('#core-drill').innerText();
  ok(await bd.locator('#core-drill ol.steps li').count() <= 2 && /two-minute version/i.test(drillText) && /full .*-minute drill is in Extras/.test(drillText), 'body drill shows a two-minute version', drillText.slice(0, 120));
  await bd.close();

  // ---- Freshly researched mornings live in research/ and are queued by id ----
  const fz = await open(b, '2026-12-21T04:30:00Z', { init: () => { window.__extraSeed = () => {
    const m = JSON.parse(JSON.stringify(window.__fake.store.get('mornings/2026-11-02')));
    window.__fake.seed('research/fresh-p01-ch01-5', { id: 'fresh-p01-ch01-5', date: 'fresh-p01-ch01-5', kind: 'pharmacy', source: 'fresh', career: { chapter: Object.assign(m.career.chapter, { sectionTitle: 'Fresh Ramadan section' }), paper: Object.assign(m.career.paper, { title: 'Fresh paper' }), ideas: m.career.ideas }, mind: m.mind });
    window.__fake.seed('me/progress', { queue: { chapter: ['fresh-p01-ch01-5'], quant: [] }, used: {}, lessons: 0, body: 3, eye: 2, tech: 12, nextDrill: 'body', ayat: [] }); }; } });
  const mz = await get(fz, 'mornings/2026-12-21');
  ok(mz && mz.core.from.chapter === 'fresh-p01-ch01-5' && mz.career.chapter.sectionTitle === 'Fresh Ramadan section' && mz.career.paper.title === 'Fresh paper' && mz.mind && mz.mind.case, 'fresh research doc becomes today\'s lesson with its paper and case', mz && mz.core);
  const pz = await get(fz, 'me/progress'); ok(pz.used.chapter['fresh-p01-ch01-5'] === '2026-12-21' && pz.used.extras['fresh-p01-ch01-5'] === '2026-12-21', 'fresh doc recorded as used');
  await fz.locator('#st-career [data-act="toggleSt"]').click(); await fz.clock.runFor(200);
  ok(/Paper of the day/i.test(await fz.locator('#st-career').innerText()), 'fresh paper is labelled as the paper of the day');
  ok(fz.errs.length === 0, 'no errors with fresh research', fz.errs);
  await fz.close();

  // ---- Example mode (no store) ----
  const dm = await open(b, '2026-12-06T04:30:00Z', { init: () => { window.__noClaude = true; } });
  ok(await dm.locator('.banner').count() === 1 && await dm.locator('#core .step').count() === 5, 'example mode shows the core');
  ok(dm.errs.length === 0, 'no errors in example mode', dm.errs);
  await dm.close();

  await b.close();
  console.log(fails ? `\n${fails} FAILED` : '\nall passed');
})();
