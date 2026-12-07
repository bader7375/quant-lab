// Builds the offline copy of the best-move board: ONE html file with everything inside (page, chess.js, piece images,
// app.js and Stockfish 17.1 WASM as base64), so it opens from the device's storage with no internet.
// The worker is made from a Blob URL; the engine's own loader reads the wasm location from the worker URL's #hash,
// which here is a second Blob URL holding the decoded wasm. Google Fonts are left out (system fonts offline).
//   node chess-play/build_offline.mjs  ->  chess-play/offline/chess-offline.html
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const D = path.dirname(fileURLToPath(import.meta.url)); const rd = (f) => fs.readFileSync(path.join(D, f), 'utf8');
const safe = (js) => js.replace(/<\/script/gi, '<\\/script'); // inline scripts must not close early
let page = rd('index.html');
const title = (page.match(/<title>[\s\S]*?<\/title>/) || ['<title>العب مع المحرك</title>'])[0];
page = page.replace(title, '').replace(/<meta name="claude:viewport-fit-sides"[^>]*>\s*/, '').replace(/<link rel="preconnect"[^>]*>\s*/, '').replace(/<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]*>\s*/, '');
let app = rd('app.js');
const bootA = 'try { this.w = await boot(new Worker("engines/sf17-lite.js"), 20000); this.kind = "WASM"; }\n      catch { this.w = await boot(new Worker("engines/sf17-asm.js"), 60000); this.kind = "asm.js"; }';
if (!app.includes(bootA)) throw new Error('engine boot line not found in app.js');
app = app.replace(bootA, 'this.w = await boot(await OFFLINE_ENGINE(), 30000); this.kind = "WASM, بلا إنترنت";');
// the loader gets the wasm bytes directly (Emscripten's wasmBinary), so the worker never fetches anything
const sfJs0 = fs.readFileSync(path.join(D, 'engines/sf17-lite.js'), 'utf8'); const HOOK = 'u=function(n){r={locateFile:';
if (sfJs0.split(HOOK).length !== 2) throw new Error('engine loader hook not found');
const sfJs = sfJs0.replace(HOOK, 'u=function(n){r={wasmBinary:self.SF_WASM_BIN,locateFile:');
const wasm64 = fs.readFileSync(path.join(D, 'engines/sf17-lite.wasm')).toString('base64');
const loader = `
/* The engine from inside this file: the worker's source is a prelude that decodes the wasm (base64, from this page) into
   self.SF_WASM_BIN, then Stockfish's loader, which takes the bytes from there. No fetch, so it runs from a local file. */
async function OFFLINE_ENGINE() {
  const b64 = document.getElementById("sf-wasm").textContent.trim();
  const prelude = 'self.SF_WASM_BIN=(function(s){var b=atob(s),u=new Uint8Array(b.length);for(var i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u})("' + b64 + '");';
  const url = URL.createObjectURL(new Blob([prelude, document.getElementById("sf-js").textContent], { type: "text/javascript" }));
  return new Worker(url);
}`;
const scripts = `<script type="text/plain" id="sf-js">${safe(sfJs)}</script>
<script type="text/plain" id="sf-wasm">${wasm64}</script>
<script>${safe(rd('chess.js'))}</script>
<script>${safe(rd('pieces.js'))}</script>
<script>${safe(loader)}</script>
<script>${safe(app)}</script>`;
page = page.replace(/<script src="chess\.js"><\/script>\s*<script src="pieces\.js"><\/script>\s*<script src="app\.js"><\/script>/, () => scripts);
if (!page.includes('id="sf-wasm"')) throw new Error('script tags not replaced');
page = page.replace('<p class="sub">', '<p class="sub"><span class="chip ok" style="margin-inline-end:8px">نسخة بلا إنترنت</span>');
const out = `<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">${title}</head><body>
${page}
</body></html>
`;
fs.mkdirSync(path.join(D, 'offline'), { recursive: true });
fs.writeFileSync(path.join(D, 'offline/chess-offline.html'), out);
console.log('offline/chess-offline.html', (out.length / 1048576).toFixed(1), 'MB');
