// Renders an episode's frames. Usage:
//   node render.mjs lines  EP OUT_LINES.json
//   node render.mjs frames EP TIMING.json OUT_DIR [workers]
//   node render.mjs stills EP TIMING.json OUT_DIR t1,t2,...   ("shots" = middle of every shot)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const [, , mode, ep, a3, a4, a5] = process.argv, dir = path.dirname(fileURLToPath(import.meta.url));
const epFile = `./episodes/${ep}.js`;
if (mode === 'lines') { const m = await import(epFile); fs.writeFileSync(a3, JSON.stringify(m.default.lines)); process.exit(0); }
const { chromium } = createRequire(import.meta.url)('playwright');
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const p = path.join(dir, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(dir) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': MIME[path.extname(p)] ?? 'application/octet-stream' }); fs.createReadStream(p).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const url = `http://127.0.0.1:${srv.address().port}/index.html`;
// software rendering runs on one core per browser process, so every worker gets its own browser
const brs = [], launch = async () => { const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); brs.push(b); return b; };
fs.mkdirSync(a4, { recursive: true }); const timing = JSON.parse(fs.readFileSync(a3));
async function open() { const p = await (await launch()).newPage(); p.on('pageerror', e => { console.error('PAGE', e.message, e.stack?.split('\n')[1]); process.exitCode = 1; }); p.on('console', m => { if (m.type() === 'error') console.error(m.text()); }); await p.goto(url); await p.waitForFunction('window.TS'); p.info = await p.evaluate(async ([f, t]) => { const m = await import(f); return TS.load(m.default, t); }, [epFile, timing]); return p; }
const save = (b, f) => fs.writeFileSync(f, Buffer.from(b.slice(23), 'base64'));
const first = await open(), info = first.info; fs.writeFileSync(path.join(a4, 'info.json'), JSON.stringify(info)); const t0 = Date.now();
if (mode === 'stills') {
  const fr = a5 === 'shots' ? info.shots.map(([a, b]) => Math.floor(a + (b - a) * .62)) : a5.split(',').map(t => Math.min(info.frames - 1, Math.round(+t * 30)));
  const pages = [first, ...await Promise.all([open(), open(), open()])]; let k = 0;
  await Promise.all(pages.map(async p => { while (k < fr.length) { const i = k++; save(await p.evaluate(f => TS.frame(f), fr[i]), path.join(a4, `s${String(i).padStart(2, '0')}.jpg`)); } }));
} else {
  const n = +(a5 ?? 4), pages = [first]; pages.push(...await Promise.all(Array.from({ length: n - 1 }, open)));
  // longest shots first so the workers finish together
  const jobs = info.shots.map((s, i) => i).sort((a, b) => (info.shots[b][1] - info.shots[b][0]) - (info.shots[a][1] - info.shots[a][0])); let done = 0;
  await Promise.all(pages.map(async p => { while (jobs.length) { const [a, b] = info.shots[jobs.shift()]; for (let f = a; f < b; f++) { save(await p.evaluate(f => TS.frame(f), f), path.join(a4, `${String(f).padStart(5, '0')}.jpg`)); if (++done % 300 === 0) console.log(`${done}/${info.frames} ${((Date.now() - t0) / 1000).toFixed(0)}s`); } } }));
}
console.log(`${mode} done in ${((Date.now() - t0) / 1000).toFixed(0)}s, ${info.frames} frames`); await Promise.all(brs.map(b => b.close())); srv.close();
