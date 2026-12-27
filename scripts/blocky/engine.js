// Shot player: turns an episode file (lines + shots) into frames. Deterministic, stepped by the renderer.
import * as THREE from 'three';
import { Actor, CASTING, citizen, rng, rbox, SPROUTS } from './actors.js';
import { SETS, LIGHTS, textPlane } from './sets.js';

// Four-tap bilinear shadows: smooth edges at a quarter of the software-rendering cost of the default 17 taps.
{
  const k = 'shadowmap_pars_fragment', src = THREE.ShaderChunk[k], a = src.indexOf('float dx0'), b = src.indexOf('( 1.0 / 17.0 );') + 15;
  if (a < 0 || b < 15) throw new Error('three.js shadow shader changed');
  THREE.ShaderChunk[k] = src.slice(0, a) + `vec2 f = fract( shadowCoord.xy * shadowMapSize - 0.5 ); vec2 uv = shadowCoord.xy - f * texelSize;
    shadow = mix( mix( texture2DCompare( shadowMap, uv, shadowCoord.z ), texture2DCompare( shadowMap, uv + vec2( texelSize.x, 0.0 ), shadowCoord.z ), f.x ),
      mix( texture2DCompare( shadowMap, uv + vec2( 0.0, texelSize.y ), shadowCoord.z ), texture2DCompare( shadowMap, uv + texelSize, shadowCoord.z ), f.x ), f.y );` + src.slice(b);
}
const W = 1080, H = 1920, FPS = 30, DT = 1 / FPS;
const out = document.getElementById('out'), g2 = out.getContext('2d');
const R = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(40, W / H, .1, 400);
const hemi = new THREE.HemisphereLight(0xffffff, 0x888888, 1), sun = new THREE.DirectionalLight(0xffffff, 2); scene.add(hemi, sun, sun.target);
sun.castShadow = true; sun.shadow.mapSize.set(1536, 1536); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03;
const point = new THREE.PointLight(0x7dff5a, 0, 14, 1.4); scene.add(point);

const sets = {}, actors = {}, crowdPool = [];
const getSet = n => { if (!sets[n]) { sets[n] = SETS[n](); sets[n].visible = false; scene.add(sets[n]); } return sets[n]; };
const actor = n => { if (!actors[n]) { actors[n] = new Actor(CASTING[n]); scene.add(actors[n].root); } return actors[n]; };
const crowdA = i => { if (!crowdPool[i]) { crowdPool[i] = citizen(i); scene.add(crowdPool[i].root); } return crowdPool[i]; };

const stars = (() => { const r = rng(4), p = []; for (let i = 0; i < 260; i++) { const a = r() * 6.283, y = 8 + r() * 110; p.push(Math.sin(a) * 130, y, Math.cos(a) * 130); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); const m = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 5, sizeAttenuation: false, fog: false })); scene.add(m); return m; })();
const skies = {};
function sky(cs) { const k = cs.join(); if (!skies[k]) { const c = document.createElement('canvas'); c.width = 8; c.height = 512; const g = c.getContext('2d'), l = g.createLinearGradient(0, 0, 0, 512); l.addColorStop(0, cs[0]); l.addColorStop(.75, cs[1]); g.fillStyle = l; g.fillRect(0, 0, 8, 512); skies[k] = new THREE.CanvasTexture(c); skies[k].colorSpace = THREE.SRGBColorSpace; } return skies[k]; }

/* ---------- particles ---------- */
let parts = []; const pmat = {}; const pm = (c, e) => pmat[c + '_' + e] ??= new THREE.MeshLambertMaterial({ color: c, emissive: c, emissiveIntensity: e });
let pr = rng(1);
const KINDS = {
  confetti: { c: [0xff5f7a, 0xffd34d, 0x4fc3ff, 0x7bd35c, 0xb77bff], s: [.14, .14, .03], v: 5, up: 6, g: 7, life: 2.4, e: .3, drag: 1.4 },
  leaf: { c: [0x6fe04a, 0x4caf3f, 0xa8e05a], s: [.16, .03, .1], v: 3, up: 3, g: 3, life: 1.6, e: .25, drag: 1 },
  poof: { c: [0xffffff, 0xe8f6ff, 0xfff3d8], s: [.24, .24, .24], v: 2.6, up: 1, g: -1, life: .65, e: .5, drag: 4, shrink: 1 },
  spark: { c: [0xffe14d, 0xffffff, 0xffb52e], s: [.09, .09, .09], v: 6, up: 2, g: 3, life: .7, e: 1, drag: 2, shrink: 1 },
  magic: { c: [0x8affc8, 0x7dff5a, 0xe8fff2], s: [.1, .1, .1], v: 2, up: 2.4, g: -1, life: 1.3, e: 1, drag: 1.4, shrink: 1 },
  dust: { c: [0xd9c4a4, 0xc4a882, 0xe8dcc4], s: [.2, .2, .2], v: 3.4, up: 1.4, g: .5, life: .9, e: .1, drag: 3, shrink: 1 },
  fire: { c: [0xff5a1f, 0xffb52e, 0xffe14d], s: [.3, .3, .3], v: 1.4, up: 0, g: -2.5, life: .6, e: 1, drag: 1, shrink: 1 },
  spores: { c: [0xffffff, 0xf4f4ff], s: [.07, .07, .07], v: 1.6, up: 1, g: .2, life: 2, e: .5, drag: 1.5 },
  petals: { c: [0xffffff, 0xffe9f2, 0xffd0e4], s: [.15, .03, .1], v: 2.5, up: 2.5, g: 2, life: 1.8, e: .3, drag: 1.4 },
  tear: { c: [0x6ec8ff], s: [.07, .12, .07], v: .7, up: 1, g: 9, life: .6, e: .4, drag: .5 },
  snow: { c: [0xffffff, 0xe8f2ff], s: [.09, .09, .09], v: .8, up: -1.4, g: .8, life: 3.2, e: .6, drag: .8 },
  heart: { c: [0xff5f9a, 0xff8fc4], s: [.16, .16, .08], v: 1.4, up: 2.2, g: -.6, life: 1.4, e: .6, drag: 1.2, shrink: 1 },
};
function burst(kind, p, n = 24, o = {}) {
  const k = KINDS[kind], sc = o.scale ?? 1;
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(rbox(...k.s, Math.min(...k.s) * .3, 1), pm(k.c[Math.floor(pr() * k.c.length)], k.e)); const a = pr() * 6.283, u = pr() * 2 - 1, q = Math.sqrt(1 - u * u), v = k.v * (.35 + pr() * .8) * sc;
    m.position.set(p[0] + (pr() - .5) * (o.spread ?? .2), p[1] + (pr() - .5) * (o.spreadY ?? o.spread ?? .2), p[2] + (pr() - .5) * (o.spread ?? .2)); m.scale.setScalar(sc * (.6 + pr() * .8)); m.rotation.set(pr() * 6, pr() * 6, pr() * 6);
    const d = o.dir ?? [0, 0, 0];
    m.userData = { k, vx: Math.cos(a) * q * v + d[0], vy: u * v * .6 + k.up * sc * (.5 + pr() * .5) + d[1], vz: Math.sin(a) * q * v + d[2], t: 0, life: k.life * (.6 + pr() * .6), s: m.scale.x, r: pr() * 8 - 4, sc }; scene.add(m); parts.push(m);
  }
}
function stepParts(dt) {
  parts = parts.filter(m => {
    const u = m.userData, k = u.k; u.t += dt; if (u.t > u.life) { scene.remove(m); return false; }
    const f = Math.exp(-k.drag * dt); u.vx *= f; u.vz *= f; u.vy = u.vy * f - k.g * u.sc * dt; m.position.x += u.vx * dt; m.position.y = Math.max(.03, m.position.y + u.vy * dt); m.position.z += u.vz * dt; m.rotation.x += u.r * dt; m.rotation.y += u.r * .8 * dt;
    const q = u.t / u.life; m.scale.setScalar(u.s * (k.shrink ? Math.sin(Math.min(1, q * 6) * 1.57) * (1 - q * q) + .001 : Math.min(1, (1 - q) * 5) + .001)); return true;
  });
}

/* ---------- captions ---------- */
const COL = { ash: '#ffb070', moe: '#d9b8ff', dot: '#ffb0d4', pip: '#ffffff', brick: '#ff8f7a', mayor: '#dca6ff', juno: '#7df3e6', wren: '#9fe6ff', mom: '#ffb3d1', giant: '#a6ff8a', crowd: '#ffd9a0' };
let CH = [];
function chunk(timing) {
  CH = []; timing.lines.forEach((l, li) => {
    let cur = []; const push = () => { if (cur.length) CH.push({ v: l.v, li, ws: cur, s: cur[0].s }); cur = []; };
    for (const w of l.words) { const len = cur.reduce((a, x) => a + x.w.length + 1, 0) + w.w.length; if (cur.length === 3 || (cur.length && len > 14)) push(); cur.push(w); if (/[.,!?…:]$/.test(w.w)) push(); } push();
  });
  CH.forEach((c, i) => { const n = CH[i + 1]; c.e = Math.min(n ? n.s : 1e9, c.ws.at(-1).e + .35); });
}
const clean = w => w.replace(/[.,:…]+$/, '').toUpperCase();
function caption(T, y) {
  const nar = EP.narr ?? 'pip', c = CH.find(c => T >= c.s - .02 && T < c.e - .001); if (!c) return;
  let size = 112; g2.font = `${size}px "Lilita One"`; const txt = c.ws.map(w => clean(w.w)), sp = () => g2.measureText(' ').width; let tw = txt.reduce((a, w) => a + g2.measureText(w).width, 0) + sp() * (txt.length - 1);
  if (tw > 900) { size *= 900 / tw; g2.font = `${size}px "Lilita One"`; tw = 900; }
  const pop = Math.min(1, (T - c.s + .04) / .09), sc = .82 + .18 * (1 - Math.pow(1 - pop, 3)) + Math.sin(pop * Math.PI) * .05;
  g2.save(); g2.translate(W / 2, y); g2.scale(sc, sc); g2.textAlign = 'left'; g2.textBaseline = 'middle'; g2.lineJoin = 'round'; let x = -tw / 2; const s = sp();
  const pos = txt.map(w => { const p = x; x += g2.measureText(w).width + s; return p; });
  g2.strokeStyle = '#17101f'; g2.lineWidth = 26; txt.forEach((w, i) => g2.strokeText(w, pos[i], 0)); g2.fillStyle = '#17101f'; txt.forEach((w, i) => g2.fillText(w, pos[i], 9));
  txt.forEach((w, i) => { const a = T >= c.ws[i].s - .02 && T < (c.ws[i + 1]?.s ?? c.e) - .02; g2.fillStyle = a ? '#ffdf2b' : c.v === nar ? '#ffffff' : c.v === 'pip' ? '#ffe39a' : COL[c.v]; g2.fillText(w, pos[i], 0); }); g2.restore();
}
function badge(ep, T, a) {
  // first moments double as the cover frame: series name + episode title
  const k = Math.min(1, a); g2.save(); g2.globalAlpha = k; g2.textAlign = 'center'; g2.textBaseline = 'middle'; g2.lineJoin = 'round';
  const ls = ep.title.split('\n'); g2.font = '150px "Lilita One"'; const mw = Math.max(...ls.map(l => g2.measureText(l).width)), sz = Math.min(150, 150 * 900 / mw);
  const y0 = 330;
  ls.forEach((l, i) => { g2.font = `${sz}px "Lilita One"`; const y = y0 + i * sz * .98; g2.strokeStyle = '#17101f'; g2.lineWidth = 32; g2.strokeText(l, W / 2, y); g2.fillStyle = '#17101f'; g2.fillText(l, W / 2, y + 12); const gr = g2.createLinearGradient(0, y - sz / 2, 0, y + sz / 2); gr.addColorStop(0, '#fff27a'); gr.addColorStop(1, '#ffb01f'); g2.fillStyle = gr; g2.fillText(l, W / 2, y); });
  const y = y0 + ls.length * sz * .98 + 6; g2.fillStyle = '#e8332f'; g2.strokeStyle = '#17101f'; g2.lineWidth = 10; g2.beginPath(); g2.roundRect(W / 2 - 220, y - 46, 440, 92, 46); g2.stroke(); g2.fill(); g2.fillStyle = '#fff'; g2.font = '62px "Lilita One"'; g2.fillText('SPROUT TOWN', W / 2, y + 4); g2.restore();
}

/* ---------- shots ---------- */
let EP, TM, SHOTS, cur = null, props = [], hidden = [];
const E = { lin: x => x, io: x => x * x * (3 - 2 * x), out: x => 1 - Math.pow(1 - x, 3), in: x => x * x * x, snap: x => 1 - Math.pow(1 - Math.min(1, x * 2.2), 4) };
export const lerp = (a, b, k) => a + (b - a) * k;
const V = new THREE.Vector3();
function wordT(l, w = 0) { const L = TM.lines[l]; return w < 0 ? L.words.at(w).e : w === 'end' ? L.end : L.words[w].s; }
export async function load(ep, timing) {
  EP = ep; TM = timing; chunk(timing); await document.fonts.load('100px "Lilita One"'); await document.fonts.ready;
  const st = ep.shots.map(s => Array.isArray(s.at) ? wordT(...s.at) + (s.at[2] ?? 0) - .04 : s.at === 0 ? 0 : wordT(s.at) - .06); st[0] = 0;
  const end = timing.dur + (ep.tail ?? .5); SHOTS = ep.shots.map((s, i) => ({ s, f0: Math.round(st[i] * FPS), f1: Math.round((st[i + 1] ?? end) * FPS) }));
  const cues = []; SHOTS.forEach((x, i) => { (x.s.sfx ?? []).forEach(([n, d, v]) => cues.push({ n, t: x.f0 / FPS + (Array.isArray(d) ? wordT(...d) - x.f0 / FPS + (d[2] ?? 0) : d), v: v ?? 1 })); });
  return { frames: Math.round(end * FPS), shots: SHOTS.map(x => [x.f0, x.f1]), cues };
}
function begin(i) {
  const { s, f0, f1 } = SHOTS[i]; parts.forEach(m => scene.remove(m)); parts = []; props.forEach(m => m.parent?.remove(m)); props = []; pr = rng(i * 17 + 5);
  for (const k in sets) sets[k].visible = false; Object.values(actors).forEach(a => { a.reset(); a.root.visible = false; }); crowdPool.forEach(a => { if (a) { a.reset(); a.root.visible = false; } });
  const set = getSet(s.set); set.visible = true; const L = LIGHTS[s.light ?? 'day']; if (set.bunting) set.bunting.visible = !s.clear;
  scene.background = sky(L.sky); scene.fog = L.fog ? new THREE.Fog(...L.fog) : null; hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2]; sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; stars.visible = !!L.stars; point.intensity = 0;
  if (set.win) set.win.emissiveIntensity = L.win ?? 0; if (set.lampMat) set.lampMat.emissiveIntensity = L.lamp ?? .2;
  set.restore?.(); set.low = 1; set.snow?.forEach(m => { m.visible = !!s.snow; }); hidden.forEach(m => { m.visible = true; }); hidden = (s.hide ?? []).map(k => set[k]); hidden.forEach(m => { m.visible = false; }); // e.g. hide: ['painting'] once it has fallen
  const big = s.set === 'giant', e = big ? 46 : s.wideShadow ? 20 : 11; Object.assign(sun.shadow.camera, { left: -e, right: e, top: e, bottom: -e, near: 1, far: big ? 260 : 60 }); sun.shadow.camera.updateProjectionMatrix();
  const c = cur = { i, s, set, t: 0, T0: f0 / FPS, dur: (f1 - f0) / FPS, A: {}, crowd: [], once: new Set(), shake: s.shake ?? 0, flash: 0, dark: 0, lines: 0, cam: null, S: set, light: point, burst, lerp, E, sun, hemi, THREE };
  c.add = o => { scene.add(o); props.push(o); return o; }; // props live for one shot only
  c.put = (parent, o) => { parent.add(o); props.push(o); return o; }; // same, attached to a head, hand or set
  c.w = (l, w) => wordT(l, w) - c.T0;
  c.ev = (t0, fn, id) => { const k = id ?? t0; if (c.t >= t0 && !c.once.has(k)) { c.once.add(k); fn(); } };
  c.k = (a, b, e = 'io') => E[e](Math.max(0, Math.min(1, (c.t - a) / (b - a))));
  c.hold = (a, b) => c.t >= a && c.t < b;
  for (const n in s.cast ?? {}) { const [x, z, ry, an, ex, y] = s.cast[n], a = c.A[n] = actor(n); a.root.visible = true; a.at(x, z, y ?? 0).ry(ry ?? 0); a.anim = an ?? 'idle'; a.expr = ex ?? 'neutral'; a.base = [x, y ?? 0, z]; }
  if (s.crowd) { const q = s.crowd; let k = 0; for (const [x, z, ry] of CROWDS[q.p](q.n ?? 14)) { const a = crowdA(k + (q.from ?? 0)); a.root.visible = true; a.at(x, z, q.y ?? 0).ry(ry); a.anim = q.a ?? 'idle'; a.expr = q.f ?? 'happy'; a.base = [x, q.y ?? 0, z]; c.crowd.push(a); k++; } }
  s.init?.(c); set.hold?.(0, 0);
}
const CROWDS = {
  // facing the stage (backs to a camera at +z)
  stage: n => Array.from({ length: n }, (_, i) => { const r = rng(i + 3); r(); const row = Math.floor(i / 6); return [(i % 6 - 2.5) * 1.55 + (row % 2) * .6 + (r() - .5) * .3, -2.8 + row * 1.35 + (r() - .5) * .3, 180 + (r() - .5) * 16]; }),
  ring: n => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283 + .2; return [Math.sin(a) * 4.6, Math.cos(a) * 4.6, a * 57.3 + 180]; }),
  back: n => Array.from({ length: n }, (_, i) => { const r = rng(i + 8); r(); return [(i % 7 - 3) * 1.4 + (Math.floor(i / 7) % 2) * .6, -2.6 - Math.floor(i / 7) * 1.3 + (r() - .5) * .3, (r() - .5) * 20]; }),
  walkers: n => Array.from({ length: n }, (_, i) => { const r = rng(i + 21); r(); return [(i % 3 - 1) * 2.1 + (r() - .5) * .8, 4 - Math.floor(i / 3) * 2.2 + (r() - .5) * .8, 0]; }),
  well: n => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283 + .35, q = i % 2 ? 3.9 : 2.7; return [-4.6 + Math.sin(a) * q, 7.5 + Math.cos(a) * q, a * 57.3 + 180]; }),
};
function step(render) {
  const c = cur, s = c.s, T = c.T0 + c.t;
  const line = TM.lines.findIndex(l => T >= l.start && T < l.end), L = TM.lines[line], env = L ? TM.env[Math.min(TM.env.length - 1, Math.floor(T * FPS))] ?? 0 : 0;
  for (const n in c.A) c.A[n].talk = L && L.v === n && (n !== (EP.narr ?? 'pip') || s.say) ? env : s.shout === n ? .9 : 0;
  c.crowd.forEach(a => { a.talk = L?.v === 'crowd' ? env : 0; });
  c.env = L ? env : 0; c.v = L?.v; s.run?.(c.t, c);
  for (const n in c.A) c.A[n].update(c.t, DT); c.crowd.forEach(a => a.update(c.t, DT)); c.set.tick?.(T, DT); c.set.hold?.(T, DT); stepParts(DT);
  const k = (s.ease ? E[s.ease] : E.io)(Math.min(1, c.t / Math.max(.1, s.camT ?? c.dur))), a = s.cam, b = s.to ?? a, q = c.cam ?? a.map((v, i) => lerp(v, b[i] ?? v, k)), big = s.set === 'giant' ? 10 : 1, mv = s.still ? 1 : big;
  const sh = c.shake * mv, n = (f, p) => Math.sin(T * f + p) * .6 + Math.sin(T * f * 1.7 + p * 2.3) * .4;
  cam.position.set(q[0] + n(1.3, 0) * .03 * mv + n(47, 1) * sh, q[1] + n(1.1, 2) * .03 * mv + n(53, 3) * sh, q[2]); cam.fov = 2 * Math.atan(Math.tan((q[6] ?? 42) * Math.PI / 360) * (s.wide ?? 1.36)) * 180 / Math.PI; cam.setViewOffset(W, H, 0, H * (s.drop ?? .07), W, H); cam.updateProjectionMatrix(); cam.lookAt(q[3] + n(41, 4) * sh, q[4] + n(59, 5) * sh, q[5]); cam.rotation.z += (s.tilt ?? 0) + n(37, 6) * c.shake * .1;
  const LT = LIGHTS[s.light ?? 'day'].sun[2]; sun.target.position.set(q[3], big > 1 ? 14 : 0, q[5]); sun.position.set(q[3] + LT[0], LT[1], q[5] + LT[2]);
  if (render) {
    R.render(scene, cam); g2.drawImage(R.domElement, 0, 0);
    if (c.lines) { g2.save(); g2.translate(W / 2, H * .45); const r = rng(Math.floor(T * 15)); g2.fillStyle = `rgba(255,255,255,${.5 * c.lines})`; for (let i = 0; i < 46; i++) { const an = r() * 6.283, d = 620 + r() * 260, w = .006 + r() * .012; g2.beginPath(); g2.moveTo(Math.cos(an) * d, Math.sin(an) * d * 1.35); g2.lineTo(Math.cos(an - w) * 1500, Math.sin(an - w) * 1500); g2.lineTo(Math.cos(an + w) * 1500, Math.sin(an + w) * 1500); g2.fill(); } g2.restore(); }
    const vg = g2.createRadialGradient(W / 2, H * .46, 620, W / 2, H * .46, 1300); vg.addColorStop(0, 'rgba(10,0,20,0)'); vg.addColorStop(1, `rgba(10,0,20,${s.vig ?? .42})`); g2.fillStyle = vg; g2.fillRect(0, 0, W, H);
    if (c.dark > 0) { g2.fillStyle = `rgba(5,0,12,${c.dark})`; g2.fillRect(0, 0, W, H); }
    if (c.flash > 0) { g2.fillStyle = `rgba(255,255,255,${Math.min(1, c.flash)})`; g2.fillRect(0, 0, W, H); }
    const tb = EP.badge ?? 1.7; if (T < tb) badge(EP, T, (tb - T) / .2);
    caption(T, s.capY ?? 1430);
    const end = TM.dur + (EP.tail ?? .5), eb = end - 1.25; if (T > eb && EP.next) { const k = E.out(Math.min(1, (T - eb) / .25)); g2.save(); g2.translate(W / 2, EP.nextY ? EP.nextY : 330 - (1 - k) * 260); if (EP.nextY) g2.scale(k, k); g2.fillStyle = '#e8332f'; g2.strokeStyle = '#17101f'; g2.lineWidth = 14; g2.font = '74px "Lilita One"'; g2.font = `${Math.min(74, 74 * 720 / g2.measureText(EP.next).width)}px "Lilita One"`; g2.textAlign = 'center'; g2.textBaseline = 'middle'; const w = g2.measureText(EP.next).width / 2 + 60; g2.beginPath(); g2.roundRect(-w, -66, w * 2, 132, 66); g2.stroke(); g2.fill(); g2.fillStyle = '#fff'; g2.fillText(EP.next, 0, 5); g2.restore(); }
  }
  c.flash = Math.max(0, c.flash - DT * 5); c.t += DT;
}
// render one frame of a shot; frames inside a shot must be asked for in order
let pos = [-1, 0];
export function frame(f, q = .93) {
  const i = SHOTS.findIndex(x => f >= x.f0 && f < x.f1), n = f - SHOTS[i].f0;
  if (pos[0] !== i || pos[1] > n) { begin(i); pos = [i, 0]; }
  while (pos[1] < n) { step(false); pos[1]++; } step(true); pos[1]++;
  return out.toDataURL('image/jpeg', q);
}
window.TS = { load, frame, R, scene, cam, sun };
