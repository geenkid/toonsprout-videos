// Blocky ToonSprout characters: rounded cube heads, stubby limbs, drawn faces, and a plant ("sprout") on every head.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const geoCache = new Map(), matCache = new Map();
export function rbox(w, h, d, r = 0.08, seg = 2) {
  const k = [w, h, d, r, seg].map(x => +x.toFixed(3)).join();
  if (!geoCache.has(k)) geoCache.set(k, new RoundedBoxGeometry(w, h, d, seg, Math.min(r, w / 2.01, h / 2.01, d / 2.01)));
  return geoCache.get(k);
}
export function mat(color, o = {}) {
  const k = color + JSON.stringify(o);
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshLambertMaterial({ color, ...o }));
  return matCache.get(k);
}
export function box(parent, w, h, d, color, x = 0, y = 0, z = 0, r = 0.08, o) {
  const m = new THREE.Mesh(rbox(w, h, d, r), typeof color === 'object' ? color : mat(color, o));
  m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; parent.add(m); return m;
}
const grp = (parent, x = 0, y = 0, z = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); parent.add(g); return g; };

/* ---------- sprouts ---------- */
function petals(g, n, r, w, h, color, y, tilt = 0.25, o) {
  for (let i = 0; i < n; i++) {
    const p = grp(g, 0, y, 0); p.rotation.y = i / n * Math.PI * 2;
    const b = box(p, w, 0.07, h, color, 0, 0, r, 0.035, o); b.rotation.x = -tilt;
  }
}
const stem = (g, h, c = 0x4caf3f) => box(g, 0.09, h, 0.09, c, 0, h / 2, 0, 0.03);
export const SPROUTS = {
  none() {},
  twig(g) {
    const c = 0x8a5a33;
    const a = box(g, 0.1, 0.5, 0.1, c, 0, 0.24, 0, 0.03); a.rotation.z = 0.08;
    const b = box(g, 0.075, 0.34, 0.075, c, 0.13, 0.5, 0, 0.03); b.rotation.z = -0.75;
    const d = box(g, 0.075, 0.38, 0.075, c, -0.1, 0.6, 0, 0.03); d.rotation.z = 0.42;
    const e = box(g, 0.055, 0.18, 0.055, c, -0.23, 0.7, 0, 0.02); e.rotation.z = 1.2;
  },
  bloomtwig(g) {
    SPROUTS.twig(g);
    [[0.27, 0.62], [-0.2, 0.8], [-0.34, 0.74], [0.02, 0.5]].forEach(([x, y], i) => {
      const l = box(g, 0.2, 0.07, 0.13, 0x6fe04a, x, y, 0, 0.03, { emissive: 0x2c7a12 }); l.rotation.z = i % 2 ? 0.6 : -0.5;
    });
    const f = grp(g, -0.16, 0.9, 0); petals(f, 5, 0.13, 0.13, 0.17, 0xff9ad5, 0, 0.3, { emissive: 0x7a2456 });
    box(f, 0.13, 0.1, 0.13, 0xffe14d, 0, 0.03, 0, 0.04);
  },
  graytwig(g) { SPROUTS.twig(g); g.traverse(m => { if (m.isMesh) m.material = mat(0x9b98a3); }); },
  leaftwig(g) { SPROUTS.twig(g); for (const [x, y, r] of [[.27, .64, .5], [-.12, .84, -.4]]) { const l = box(g, .3, .08, .19, 0x6fe04a, x, y, 0, .035, { emissive: 0x2c7a12 }); l.rotation.z = r; } },
  drycactus(g) { SPROUTS.cactus(g); g.traverse(m => { if (m.isMesh) m.material = mat(0x8a6b45); }); g.children.forEach(m => { m.rotation.z += .22; }); },
  daisy(g, s) {
    stem(g, 0.42);
    const f = grp(g, 0, 0.48, 0.02); f.rotation.x = 0.75;
    const lit = s?.dark ? 0x3a3350 : 0xffffff;
    petals(f, 9, 0.25, 0.14, 0.26, lit, 0, 0.12, s?.dark ? {} : { emissive: 0x55534a });
    box(f, 0.26, 0.12, 0.26, s?.dark ? 0x241f33 : 0xffc928, 0, 0.03, 0, 0.06);
    const l = box(g, 0.22, 0.05, 0.12, 0x4caf3f, 0.12, 0.16, 0, 0.02); l.rotation.z = 0.5;
  },
  cactus(g) {
    const c = 0x2fae5d;
    box(g, 0.3, 0.62, 0.3, c, 0, 0.31, 0, 0.13);
    box(g, 0.26, 0.13, 0.15, c, 0.22, 0.28, 0, 0.06); box(g, 0.15, 0.3, 0.15, c, 0.33, 0.38, 0, 0.07);
    box(g, 0.26, 0.13, 0.15, c, -0.22, 0.38, 0, 0.06); box(g, 0.15, 0.24, 0.15, c, -0.33, 0.46, 0, 0.07);
    for (let i = 0; i < 9; i++) box(g, 0.03, 0.03, 0.05, 0xf4ffd8, [-.08, .08, 0][i % 3], 0.12 + 0.05 * i, 0.16, 0.01);
    petals(g, 5, 0.08, 0.09, 0.12, 0xff5fa2, 0.65, 0.5);
  },
  marigold(g) {
    stem(g, 0.3);
    const f = grp(g, 0, 0.5, 0); f.rotation.x = 0.55;
    petals(f, 12, 0.46, 0.24, 0.42, 0xff8a1f, -0.05, 0.1); petals(f, 10, 0.32, 0.22, 0.34, 0xffb02e, 0.05, 0.35);
    petals(f, 8, 0.18, 0.16, 0.24, 0xffd75a, 0.13, 0.6); box(f, 0.22, 0.14, 0.22, 0xa8541a, 0, 0.15, 0, 0.06);
  },
  pepper(g) {
    stem(g, 0.2);
    [[0, 0.42, 0], [0.17, 0.3, 0.5], [-0.17, 0.3, -0.5]].forEach(([x, y, r]) => {
      const p = box(g, 0.15, 0.38, 0.15, 0xf0321e, x, y, 0, 0.07, { emissive: 0x4a0800 }); p.rotation.z = -r;
    });
  },
  dandelion(g) {
    stem(g, 0.45, 0x7fc05a);
    for (let i = 0; i < 26; i++) {
      const a = i * 2.4, y = 1 - 2 * (i + .5) / 26, r = Math.sqrt(1 - y * y);
      box(g, 0.07, 0.07, 0.07, 0xffffff, Math.cos(a) * r * 0.25, 0.65 + y * 0.25, Math.sin(a) * r * 0.25, 0.02, { emissive: 0x666677 });
    }
  },
  mushroom(g) { box(g, 0.16, 0.3, 0.16, 0xfff1d8, 0, 0.15, 0, 0.06); box(g, 0.52, 0.24, 0.52, 0xe23b4e, 0, 0.38, 0, 0.11); [[.12, .1], [-.13, .05], [0, -.14]].forEach(([x, z]) => box(g, 0.1, 0.05, 0.1, 0xffffff, x, 0.5, z, 0.02)); },
  tulip(g, s) { stem(g, 0.36); box(g, 0.26, 0.3, 0.26, s?.c ?? 0xb45cff, 0, 0.5, 0, 0.09); [[.1, .1], [-.1, .1], [.1, -.1], [-.1, -.1]].forEach(([x, z]) => box(g, 0.1, 0.16, 0.1, s?.c ?? 0xb45cff, x, 0.66, z, 0.04)); },
  fern(g) { for (let i = 0; i < 6; i++) { const p = grp(g); p.rotation.y = i * 1.05; const b = box(p, 0.12, 0.05, 0.45, 0x55c14a, 0, 0.18, 0.2, 0.02); b.rotation.x = -0.6; } },
  sunflower(g) { stem(g, 0.38); const f = grp(g, 0, 0.5, 0); f.rotation.x = 1.0; petals(f, 11, 0.24, 0.12, 0.22, 0xffd21f, 0, 0.1); box(f, 0.32, 0.1, 0.32, 0x6b3f1c, 0, 0.03, 0, 0.05); },
  bonsai(g) { box(g, 0.12, 0.35, 0.12, 0x7a4b2a, 0, 0.17, 0, 0.04); box(g, 0.5, 0.2, 0.4, 0x3f9c46, 0.05, 0.42, 0, 0.09); box(g, 0.3, 0.18, 0.3, 0x55b85a, -0.08, 0.58, 0, 0.08); },
  flame(g, s) {
    const e = { emissive: 0xff6a10, emissiveIntensity: .9 }, k = s?.s ?? 1;
    box(g, .62 * k, .5 * k, .5 * k, 0xff5a1f, 0, .2 * k, 0, .18, e); box(g, .4 * k, .62 * k, .4 * k, 0xff9a1f, .04, .42 * k, .03, .16, e).rotation.z = .16;
    box(g, .24 * k, .55 * k, .26 * k, 0xffd84a, -.05, .5 * k, .1, .1, { emissive: 0xffb52e, emissiveIntensity: 1 }).rotation.z = -.14; box(g, .2 * k, .4 * k, .2 * k, 0xff5a1f, -.22 * k, .42 * k, 0, .08, e).rotation.z = .3; box(g, .16 * k, .34 * k, .16 * k, 0xff9a1f, .25 * k, .4 * k, 0, .07, e).rotation.z = -.35;
  },
  candle(g) { box(g, .16, .42, .16, 0xff9ad5, 0, .2, 0, .04); for (const y of [.1, .24]) box(g, .17, .05, .17, 0xffffff, 0, y, 0, .02); box(g, .13, .2, .13, 0xffb52e, 0, .52, 0, .06, { emissive: 0xffa020 }); },
  rose(g) { stem(g, .4); box(g, .34, .28, .34, 0xe8304a, 0, .52, 0, .12); box(g, .22, .14, .22, 0xff6a80, 0, .68, 0, .06); },
  pineapple(g) { box(g, .46, .62, .46, 0xf2b02a, 0, .33, 0, .18); for (let i = 0; i < 12; i++) box(g, .07, .07, .5, 0xc9801a, -.14 + (i % 3) * .14, .14 + Math.floor(i / 3) * .13, 0, .02); petals(g, 7, .1, .1, .34, 0x4caf3f, .7, 1.0); },
  // Pip's leaf with somebody's town on it (season 2)
  towntwig(g, s) { SPROUTS.twig(g); const l = box(g, .78, .07, .62, 0x6fe04a, .2, .72, 0, .035, { emissive: 0x2c7a12 }); l.name = 'leaf'; if (s?.town) { const t = s.town; t.scale.setScalar(.02); t.position.set(.2, .76, 0); g.add(t); } },
  berry(g) { stem(g, 0.24); [[0, .36, 0], [.14, .28, .05], [-.14, .3, .02], [.03, .26, .15]].forEach(([x, y, z]) => box(g, 0.17, 0.17, 0.17, 0x4666ff, x, y, z, 0.08)); },
};
export const CROWD_SPROUTS = ['tulip', 'mushroom', 'fern', 'sunflower', 'bonsai', 'berry', 'pepper', 'dandelion'];

/* ---------- faces ---------- */
const FACES = {
  //        eyeH pupil  brow(angle,lift)  mouth
  neutral: { e: 1, b: [0, 0], m: 'line' }, happy: { e: 1, b: [-.1, 6], m: 'smile' }, joy: { e: 1.05, b: [-.15, 14], m: 'grin' },
  sad: { e: .85, b: [.38, 4], m: 'frown', look: [0, .35] }, cry: { e: .8, b: [.45, 6], m: 'wobble', tears: 1, look: [0, .3] },
  shock: { e: 1.3, b: [0, 26], m: 'O', p: .55 }, scared: { e: 1.2, b: [.4, 16], m: 'wobble', p: .6 },
  angry: { e: .8, b: [-.42, -10], m: 'grit' }, smug: { e: .55, b: [-.22, 2], m: 'smirk', look: [.2, .1] },
  laugh: { e: 0, arc: 1, b: [-.1, 10], m: 'grin' }, sleep: { e: 0, b: [0, 0], m: 'line' }, trance: { e: 1.05, b: [0, 0], m: 'line', glow: '#7dff5a' },
  think: { e: .8, b: [-.2, 8], m: 'smirk', look: [.3, -.4] }, blank: { e: 0, none: 1, m: 'line' }, sneeze: { e: 0, sq: 1, b: [.3, 8], m: 'wobble' },
};
class Face {
  constructor(o) {
    this.o = o; this.cv = document.createElement('canvas'); this.cv.width = this.cv.height = 384; this.g = this.cv.getContext('2d');
    this.tx = new THREE.CanvasTexture(this.cv); this.tx.colorSpace = THREE.SRGBColorSpace; this.tx.anisotropy = 4; this.key = '';
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshLambertMaterial({ map: this.tx, transparent: true, emissive: 0xffffff, emissiveMap: this.tx, emissiveIntensity: 0.18, depthWrite: false }));
    this.mesh.renderOrder = 2;
  }
  draw(name, talk, blink, lx, ly) {
    const f = FACES[name] || FACES.neutral; talk = Math.round(talk * 5) / 5; lx = Math.round(((f.look?.[0] ?? 0) + lx) * 10) / 10; ly = Math.round(((f.look?.[1] ?? 0) + ly) * 10) / 10;
    const key = [name, talk, blink, lx, ly].join(); if (key === this.key) return; this.key = key;
    const g = this.g, o = this.o; g.clearRect(0, 0, 384, 384); g.lineCap = g.lineJoin = 'round';
    const ex = 78, ey = 172, ew = 37, eh = 50 * (blink ? 0.08 : f.e);
    g.fillStyle = o.blush ?? 'rgba(255,90,90,.32)';
    for (const s of [-1, 1]) { g.beginPath(); g.ellipse(192 + s * 132, 240, 27, 17, 0, 0, 7); g.fill(); }
    if (!f.none) for (const s of [-1, 1]) {
      const x = 192 + s * ex;
      g.strokeStyle = '#2a1c24'; g.lineWidth = 12;
      if (eh < 6) {
        g.beginPath();
        if (f.arc) g.arc(x, ey + 14, 32, Math.PI * 1.1, Math.PI * 1.9);
        else if (f.sq) { g.moveTo(x - s * 26, ey - 22); g.lineTo(x + s * -4 + s * -14, ey); g.moveTo(x + s * 28, ey - 24); g.lineTo(x - s * 18, ey); g.lineTo(x + s * 28, ey + 24); }
        else g.arc(x, ey - 6, 32, Math.PI * .1, Math.PI * .9);
        g.stroke();
      } else {
        g.fillStyle = f.glow ?? '#fff';
        if (f.glow) { g.shadowColor = f.glow; g.shadowBlur = 34; }
        g.beginPath(); g.roundRect(x - ew, ey - eh, ew * 2, eh * 2, 30); g.fill(); g.shadowBlur = 0;
        if (!f.glow) {
          g.lineWidth = 5; g.stroke(); g.save(); g.clip();
          const p = f.p ?? 1, px = x + lx * 20 - s * 3, py = ey + 4 + ly * 24;
          g.fillStyle = o.eye ?? '#2b1a33'; g.beginPath(); g.roundRect(px - 23 * p, py - 31 * p, 46 * p, 62 * p, 21 * p); g.fill();
          g.fillStyle = '#fff'; g.beginPath(); g.arc(px + 8 * p, py - 13 * p, 9 * p, 0, 7); g.fill(); g.restore();
          if (o.lash) { g.lineWidth = 9; g.beginPath(); g.moveTo(x + s * 30, ey - eh + 8); g.lineTo(x + s * 52, ey - eh - 8); g.stroke(); }
        }
      }
      if (f.b) {
        g.save(); g.translate(x, ey - 74 - f.b[1]); g.rotate(s * f.b[0]); g.fillStyle = o.brow ?? '#3b2418';
        g.beginPath(); g.roundRect(-34, -8, 68, 16, 8); g.fill(); g.restore();
      }
      if (f.tears) { g.fillStyle = 'rgba(110,200,255,.9)'; g.beginPath(); g.roundRect(x - 11, ey + 44, 22, 70, 11); g.fill(); }
    }
    // mouth
    const mx = 192, my = 284; g.strokeStyle = '#3a1520'; g.lineWidth = 11; g.fillStyle = '#5b1525';
    const open = (w, h) => { g.beginPath(); g.roundRect(mx - w, my - h * .7, w * 2, h * 1.7, Math.min(w, h * .85)); g.fill(); g.save(); g.clip(); g.fillStyle = '#ff7f8d'; g.beginPath(); g.ellipse(mx, my + h, w * .75, h * .5, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillRect(mx - w * .7, my - h * .7, w * 1.4, h * .3); g.restore(); };
    if (talk > .15) open(30 + talk * 16, 12 + talk * 30);
    else if (f.m === 'O') { g.beginPath(); g.ellipse(mx, my + 6, 25, 34, 0, 0, 7); g.fill(); }
    else if (f.m === 'grin') { g.beginPath(); g.moveTo(mx - 62, my - 18); g.quadraticCurveTo(mx, my - 8, mx + 62, my - 18); g.quadraticCurveTo(mx + 48, my + 48, mx, my + 48); g.quadraticCurveTo(mx - 48, my + 48, mx - 62, my - 18); g.fill(); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(mx - 70, my - 20, 140, 22); g.fillStyle = '#ff7f8d'; g.beginPath(); g.ellipse(mx, my + 46, 36, 20, 0, 0, 7); g.fill(); g.restore(); }
    else if (f.m === 'grit') { g.fillStyle = '#fff'; g.beginPath(); g.roundRect(mx - 48, my - 18, 96, 36, 10); g.fill(); g.lineWidth = 7; g.stroke(); g.beginPath(); for (let i = -1; i < 2; i++) { g.moveTo(mx + i * 24, my - 18); g.lineTo(mx + i * 24, my + 18); } g.moveTo(mx - 48, my); g.lineTo(mx + 48, my); g.lineWidth = 5; g.stroke(); }
    else {
      g.beginPath();
      if (f.m === 'smile') g.arc(mx, my - 26, 42, Math.PI * .15, Math.PI * .85);
      else if (f.m === 'frown') g.arc(mx, my + 36, 38, Math.PI * 1.18, Math.PI * 1.82);
      else if (f.m === 'smirk') { g.moveTo(mx - 32, my + 6); g.quadraticCurveTo(mx + 14, my + 14, mx + 42, my - 16); }
      else if (f.m === 'wobble') { g.moveTo(mx - 42, my + 6); for (let i = 0; i < 4; i++) g.quadraticCurveTo(mx - 32 + i * 21, my + (i % 2 ? 20 : -12), mx - 21 + i * 21, my + 4); }
      else { g.moveTo(mx - 26, my); g.lineTo(mx + 26, my); }
      g.stroke();
    }
    this.tx.needsUpdate = true;
  }
}

/* ---------- poses: joint values as a function of time ---------- */
const S = Math.sin, PI = Math.PI;
const base = { y: 0, lean: 0, roll: 0, hx: 0, hy: 0, hz: 0, alx: 0, alz: .16, arx: 0, arz: .16, llx: 0, lrx: 0, sq: 0, tw: 0 };
export const ANIMS = {
  idle: t => ({ sq: S(t * 4) * .015, hz: S(t * 2) * .03, alx: S(t * 2) * .06, arx: -S(t * 2) * .06 }),
  walk: t => { const p = t * 9; return { llx: S(p) * .7, lrx: -S(p) * .7, alx: -S(p) * .6, arx: S(p) * .6, y: Math.abs(S(p)) * .07, hz: S(p) * .05, lean: .06 }; },
  run: t => { const p = t * 15; return { llx: S(p) * 1.1, lrx: -S(p) * 1.1, alx: -S(p) * 1.2, arx: S(p) * 1.2, y: Math.abs(S(p)) * .14, lean: .26, hx: -.15, hz: S(p) * .06 }; },
  cheer: t => { const j = Math.abs(S(t * 8)); return { y: j * .32, alx: -2.8 + S(t * 16) * .15, arx: -2.8 - S(t * 16) * .15, alz: .3, arz: .3, sq: (1 - j) * -.07, hx: -.15 }; },
  laugh: t => ({ lean: .12 + S(t * 20) * .06, hx: -.25 + S(t * 20) * .1, alx: -.9, alz: -.35, arx: -.9, arz: -.35, y: Math.abs(S(t * 10)) * .05 }),
  pointlaugh: t => ({ lean: -.1 + S(t * 20) * .05, hx: -.12 + S(t * 20) * .09, alx: -.9, alz: -.4, arx: -1.5, arz: .05, y: Math.abs(S(t * 10)) * .05 }),
  sad: t => ({ lean: .1, hx: .38 + S(t * 2) * .03, alx: .05, arx: .05, alz: .05, arz: .05, y: -.02 }),
  point: t => ({ arx: -1.5 + S(t * 6) * .04, arz: .02, hx: -.05, alz: .25 }),
  shock: t => ({ lean: -.18, hx: -.12, alx: -.6, alz: .95, arx: -.6, arz: .95, roll: S(t * 45) * .015, y: Math.max(0, .3 - t * 1.6) * Math.min(1, t * 12) }),
  lift: t => ({ alx: -3.0, arx: -3.0, alz: .22, arz: .22, hx: -.1, lean: S(t * 5) * .03, sq: -.03 }),
  fly: t => ({ lean: 1.05, hx: -.75, alx: -2.9, arx: -2.9, alz: .2, arz: .2, llx: S(t * 8) * .2 + .2, lrx: -S(t * 8) * .2 + .2 }),
  push: t => ({ arx: -1.55, alx: -.2, lean: .14, hx: -.05 }),
  reach: t => ({ arx: -2.15 + S(t * 5) * .05, arz: .1, lean: .12, hx: -.2 }),
  hands: t => ({ alx: -2.4, arx: -2.4, alz: -.18, arz: -.18, hx: .05, roll: S(t * 40) * .012 }),
  shiver: t => ({ roll: S(t * 55) * .025, alx: -.9, arx: -.9, alz: -.4, arz: -.4, hx: .1, sq: -.04 }),
  zombie: t => { const p = t * 5; return { alx: -1.35 + S(p) * .06, arx: -1.35 - S(p) * .06, alz: .02, arz: .02, llx: S(p) * .4, lrx: -S(p) * .4, hz: S(p) * .13, y: Math.abs(S(p)) * .03 }; },
  zombiestand: t => ({ alx: -1.35, arx: -1.35, alz: .02, arz: .02, hz: S(t * 2) * .12, hx: .1 }),
  kneel: t => ({ y: -.36, llx: -1.4, lrx: -1.4, lean: .5, hx: .3, alx: -.8, arx: -.8 }),
  wave: t => ({ arx: -2.7, arz: .25 + S(t * 14) * .35, hz: .08, sq: S(t * 7) * .02 }),
  sit: t => ({ y: -.42, llx: -1.5, lrx: -1.5, alx: -.4, arx: -.4, hz: S(t * 2) * .04 }),
  sadsit: t => ({ y: -.42, llx: -1.5, lrx: -1.5, alx: -.6, arx: -.6, alz: -.15, arz: -.15, hx: .4, lean: .15 }),
  flail: t => ({ alx: -2.2 + S(t * 28) * .8, arx: -2.2 - S(t * 28) * .8, alz: .6, arz: .6, llx: S(t * 24) * .8, lrx: -S(t * 24) * .8, hx: -.1 }),
  dance: t => ({ roll: S(t * 8) * .14, hz: -S(t * 8) * .16, alx: -1.8 + S(t * 8) * 1, arx: -1.8 - S(t * 8) * 1, alz: .4, arz: .4, y: Math.abs(S(t * 8)) * .15 }),
  think: t => ({ arx: -2.15, arz: -.45, hz: .12, hx: .05 }),
  proud: t => ({ alx: -.3, arx: -.3, alz: .75, arz: .75, lean: -.12, hx: -.14, sq: S(t * 4) * .02 }),
  speech: t => ({ alx: -1.1 + S(t * 5) * .35, arx: -1.1 - S(t * 5) * .35, alz: .7, arz: .7, hx: -.08, lean: -.03 }),
  lie: t => ({ alz: .12, arz: .12 }),
  crouch: t => ({ y: -.2, llx: -.9, lrx: -.9, lean: .4, hx: -.25, alx: -.5, arx: -.5 }),
  touch: t => ({ arx: -1.6, arz: 0, alx: 0, hx: .05, lean: .08 }),
  sidetouch: t => ({ arx: -.25, arz: 1.5, alx: .1, roll: -.06, hz: -.08 }),
  sidepoke: t => ({ arx: -.25, arz: 1.5 + S(t * 16) * .12, alx: .1, roll: -.06 + S(t * 16) * .03, hz: -.08 }),
  tug: t => ({ alx: -2.9, arx: -2.9, alz: -.25, arz: -.25, roll: S(t * 18) * .07, y: Math.abs(S(t * 9)) * .05, hx: .1 }),
};

export class Actor {
  constructor(o) {
    this.o = o; const s = this.scale = o.scale ?? 1;
    this.root = new THREE.Group(); this.root.scale.setScalar(s);
    this.body = grp(this.root, 0, 0.5, 0);
    const w = o.wide ?? 1, bh = 0.62;
    this.torso = grp(this.body);
    box(this.torso, 0.66 * w, bh, 0.42 * w, o.shirt, 0, bh / 2, 0, 0.12);
    if (o.coat) { box(this.torso, 0.74 * w, bh * 1.25, 0.48 * w, o.coat, 0, bh / 2 - .08, 0, 0.12); box(this.torso, .3, bh * .9, .06, o.shirt, 0, bh / 2, .24 * w, .03); }
    if (o.hood) { const h = box(this.torso, 0.6, 0.22, 0.34, o.hood, 0, bh - .02, -.16, .1); h.rotation.x = -.3; box(this.torso, .34, .16, .05, o.hood, 0, .17, .21, .03); }
    if (o.stripe) box(this.torso, 0.675 * w, .12, 0.43 * w, o.stripe, 0, bh * .5, 0, .04);
    if (o.sash) { const q = box(this.torso, .16, .92, .5 * w, o.sash, 0, .3, 0, .04); q.rotation.z = .62; }
    if (o.apron) box(this.torso, .5, .6, .05, o.apron, 0, .24, .22 * w, .04);
    if (o.skirt) box(this.torso, .8 * w, .3, .56 * w, o.skirt, 0, .02, 0, .1);
    const limb = (x, y, lw, lh, c, hc, z = 0) => { const p = grp(this.torso, x, y, z); box(p, lw, lh, lw, c, 0, -lh / 2 + .04, 0, .07); if (hc) box(p, lw * 1.12, lw * 1.05, lw * 1.12, hc, 0, -lh, 0, .08); return p; };
    this.aL = limb(-.42 * w, bh - .08, .2, .42, o.coat ?? o.shirt, o.skin); this.aR = limb(.42 * w, bh - .08, .2, .42, o.coat ?? o.shirt, o.skin);
    const leg = x => { const p = grp(this.body, x, .02, 0); box(p, .25 * w, .42, .26, o.pants, 0, -.2, 0, .07); box(p, .28 * w, .16, .38, o.shoes ?? 0x3b2b3a, 0, -.42, .05, .07); return p; };
    this.lL = leg(-.17 * w); this.lR = leg(.17 * w);
    this.head = grp(this.torso, 0, bh, 0);
    const hs = o.head ?? [1.06, .96, .96];
    box(this.head, ...hs, o.skin, 0, hs[1] / 2, 0, .2, undefined).geometry = rbox(...hs, .2, 4);
    for (const x of [-1, 1]) box(this.head, .12, .22, .2, o.skin, x * (hs[0] / 2 + .03), .42, 0, .05);
    this.face = new Face(o); this.face.mesh.scale.set(.9, .9, 1); this.face.mesh.position.set(0, hs[1] * .5 - .02, hs[2] / 2 + .012); this.head.add(this.face.mesh);
    this.hair(o, hs);
    this.sprout = grp(this.head, 0, hs[1] - .03 + (o.hairH ?? 0), 0);
    this.setSprout(o.sprout ?? 'none', o.sproutOpt);
    this.reset();
  }
  hair(o, [w, h, d]) {
    const c = o.hair, H = this.head; if (c == null) return;
    const cap = (y = .2) => box(H, w + .06, y, d + .06, c, 0, h - y / 2 + .035, 0, .1);
    if (o.style === 'mop') { cap(.24); [-.36, -.12, .13, .37].forEach((x, i) => { const b = box(H, .25, .2 + (i % 2) * .08, .12, c, x, h - .24, d / 2 + .0, .05); b.rotation.z = (i - 1.5) * .1; }); for (const s of [-1, 1]) box(H, .1, .4, d * .7, c, s * (w / 2 + .01), h - .3, -.12, .05); box(H, w + .02, .6, .1, c, 0, h - .35, -d / 2, .05); }
    else if (o.style === 'puffs') { cap(.2); box(H, w + .02, .55, .1, c, 0, h - .32, -d / 2, .05); box(H, w * .9, .16, .08, c, 0, h - .17, d / 2, .05); for (const s of [-1, 1]) box(H, .4, .4, .4, c, s * .62, h - .08, -.12, .16); }
    else if (o.style === 'flat') { cap(.16); box(H, w * .8, .2, d * .8, c, 0, h + .06, 0, .06); box(H, w + .02, .35, .1, c, 0, h - .2, -d / 2, .05); }
    else if (o.style === 'bun') { cap(.24); box(H, w + .06, .75, .14, c, 0, h - .4, -d / 2, .07); for (const s of [-1, 1]) box(H, .13, .62, .6, c, s * (w / 2 + .02), h - .36, -.12, .06); box(H, .5, .14, .1, c, -.24, h - .18, d / 2 + .01, .05).rotation.z = .2; box(H, .5, .14, .1, c, .24, h - .18, d / 2 + .01, .05).rotation.z = -.2; }
    else if (o.style === 'long') { cap(.22); box(H, w + .08, 1.25, .18, c, 0, h - .6, -d / 2, .08); for (const s of [-1, 1]) box(H, .13, 1.05, .5, c, s * (w / 2 + .03), h - .5, -.1, .06); box(H, w * .95, .15, .09, c, 0, h - .16, d / 2, .05); }
    else if (o.style === 'bald') { for (const s of [-1, 1]) box(H, .16, .3, .5, c, s * (w / 2), h - .5, -.15, .07); }
    else cap();
  }
  setSprout(name, opt) {
    if (this.spName === name && !opt) return; this.spName = name; this.sprout.clear(); this.sprout.scale.setScalar(1); SPROUTS[name](this.sprout, opt);
  }
  reset() { this.pose = null; this.flat = 0; this.droop = 0; this.fix = null; this.anim = 'idle'; this.t0 = 0; this.expr = this.o.expr ?? 'neutral'; this.talk = 0; this.look = [0, 0]; this.phase = this.o.phase ?? 0; this.wob = 0; this.wv = 0; this.spin = 0; this.speed = 1; this.yaw = null; this.snap = true; this.root.visible = true; this.root.rotation.set(0, 0, 0); this.head.scale.setScalar(1); this.root.scale.setScalar(this.scale); this.sprout.visible = true; this.sprout.scale.setScalar(1); if (this.spName !== (this.o.sprout ?? 'none') || this.dirty) { this.dirty = false; this.spName = null; this.setSprout(this.o.sprout ?? 'none', this.o.sproutOpt); } }
  play(a, t) { if (a !== this.anim) { this.anim = a; this.t0 = t ?? this.now ?? 0; } return this; }
  f(e) { this.expr = e; return this; }
  at(x, z, y = 0) { this.root.position.set(x, y, z); return this; }
  ry(deg) { this.root.rotation.y = deg * PI / 180; return this; }
  update(t, dt) {
    this.now = t; const T = (t - this.t0) * this.speed + this.phase;
    const tgt = { ...base, ...ANIMS[this.anim](this.anim === 'shock' ? t - this.t0 : T) };
    if (!this.pose || this.snap) { this.pose = tgt; this.snap = false; this.wx = 0; }
    else { const k = 1 - Math.exp(-dt * 20); for (const j in tgt) this.pose[j] += (tgt[j] - this.pose[j]) * k; }
    const p = this.fix ? { ...this.pose, ...this.fix } : this.pose; // fix: joints an episode sets by hand
    this.body.position.y = .5 + p.y; this.torso.rotation.set(p.lean, p.tw, p.roll);
    this.body.scale.set(1 - p.sq * .5, 1 + p.sq, 1 - p.sq * .5);
    this.head.rotation.set(p.hx + this.look[1] * .25, p.hy + this.look[0] * .5, p.hz);
    this.aL.rotation.set(p.alx, 0, -p.alz); this.aR.rotation.set(p.arx, 0, p.arz); this.lL.rotation.x = p.llx; this.lR.rotation.x = p.lrx;
    // springy sprout: reacts to head motion
    const drive = p.hz + p.roll + p.y * .8 + p.hx * .5; const a = -90 * this.wob - 7 * this.wv + 420 * ((this.pd ?? drive) - drive); this.pd = drive;
    this.wv = Math.max(-9, Math.min(9, this.wv + a * dt)); this.wob = Math.max(-.6, Math.min(.6, this.wob + this.wv * dt));
    if (this.spName === 'flame') this.sprout.scale.set(1 + S(t * 19 + this.phase) * .06, 1 + S(t * 23 + this.phase * 3) * .13, 1);
    if (this.flat) this.sprout.scale.y = this.flat; // a flame going down
    this.sprout.rotation.set(this.wob * .5 + (this.droop ?? 0), this.spin, this.wob + S(t * 2.3 + this.phase) * .04);
    const bl = ((t + this.phase * 1.7 + 1.1) % 3.1) < .1 && this.expr !== 'trance';
    this.face.draw(this.expr, this.talk, bl, this.look[0], this.look[1]);
  }
}

/* ---------- the cast ---------- */
export const CASTING = {
  pip: { skin: 0xffb98a, shirt: 0xffc81f, hood: 0xf0a800, pants: 0x3563c9, shoes: 0xe8443a, hair: 0x6b3a1e, style: 'mop', sprout: 'twig', brow: '#4a2611', scale: .95 },
  juno: { skin: 0x9a5d3a, shirt: 0x27c4b8, stripe: 0xffffff, pants: 0x6a4bd8, shoes: 0xffffff, hair: 0x2c1a2e, style: 'puffs', sprout: 'daisy', lash: 1, brow: '#1d0f1c', scale: .93, blush: 'rgba(255,80,110,.28)' },
  brick: { skin: 0xe88f6c, shirt: 0xd8344a, stripe: 0x2b2b3d, pants: 0x3b3b52, shoes: 0x20202c, hair: 0xe8622a, style: 'flat', hairH: .14, sprout: 'cactus', wide: 1.4, head: [1.24, 1.0, 1.04], scale: 1.16, brow: '#7a2c0c' },
  mayor: { skin: 0xf3cdb8, shirt: 0xfff3dc, coat: 0x6d2a9c, pants: 0x3d1a5c, shoes: 0x2a1040, hair: 0xe9e4f5, style: 'bun', sprout: 'marigold', sash: 0xffc93c, lash: 1, scale: 1.22, brow: '#8d84a8', eye: '#4a1466' },
  mom: { skin: 0xffbf94, shirt: 0xff7d6b, apron: 0xfff6ea, pants: 0x46648a, hair: 0x7a4322, style: 'long', sprout: 'tulip', sproutOpt: { c: 0xff6fae }, lash: 1, scale: 1.16, brow: '#4a2611' },
  wren: { skin: 0xd9f0e4, shirt: 0xf4f0ff, skirt: 0xb9a8ea, pants: 0x9a8bd0, shoes: 0x6b5aa8, hair: 0x7fd8e8, style: 'long', sprout: 'bloomtwig', lash: 1, scale: .93, brow: '#3f8fa0', eye: '#0d5a6b', blush: 'rgba(120,160,255,.35)' },
  baker: { skin: 0xc98a62, shirt: 0xffffff, apron: 0xffd9b0, pants: 0x555577, hair: 0x4a2c1a, style: 'bald', sprout: 'pepper', wide: 1.25, scale: 1.2 },
  mail: { skin: 0xffd2a8, shirt: 0x3f7fe0, sash: 0x7a4b2a, pants: 0x27406e, hair: 0xc9862c, style: 'flat', hairH: .14, sprout: 'dandelion', scale: 1.12 },
  milkman: { skin: 0xf0b98e, shirt: 0xffffff, stripe: 0x7fd0ff, pants: 0xffffff, shoes: 0x2b5f9a, hair: 0x7fd0ff, style: 'flat', hairH: .14, sprout: 'tulip', sproutOpt: { c: 0xff5f7a }, scale: 1.12, brow: '#5a3a20' },
  grandma: { skin: 0xf2c6a4, shirt: 0x9bd46a, skirt: 0x5fa04a, pants: 0x6a5a5a, hair: 0xf2f2f2, style: 'puffs', sprout: 'mushroom', scale: .98, brow: '#bbb' },
  ash: { skin: 0xd99a72, shirt: 0x4a4658, stripe: 0xff8a2f, pants: 0x2f2c3d, shoes: 0xff6a2f, hair: 0x2b2028, style: 'flat', sprout: 'flame', brow: '#1d1418', scale: .93 },
  dot: { skin: 0xf0b088, shirt: 0xff7fb0, stripe: 0xffffff, pants: 0x4a78d8, shoes: 0xffffff, hair: 0xe0762c, style: 'puffs', sprout: 'none', lash: 1, brow: '#8a3f10', scale: .93 },
  moe: { skin: 0xdcbfe0, shirt: 0x6f6a9c, stripe: 0x9a94c8, pants: 0x45416a, shoes: 0x2f2c48, sprout: 'none', brow: '#7a5a88', eye: '#3a2a5c', scale: 1, blush: 'rgba(200,90,170,.35)' },
  giant: { skin: 0xf6b184, shirt: 0x4fb4ff, pants: 0x2d5fa8, hair: 0x58b83e, style: 'mop', sprout: 'none', brow: '#2e6b1e', scale: 1, stripe: 0xffffff },
};
const pick = (r, a) => a[Math.floor(r() * a.length)];
export function rng(s) { return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
export function citizen(i) {
  const r = rng(i * 977 + 13); for (let k = 0; k < 3; k++) r();
  return new Actor({
    skin: pick(r, [0xffc79c, 0xa9683f, 0xf2b48c, 0x7c4a2c, 0xffd9b8, 0xc98a5c]), shirt: pick(r, [0xff6b6b, 0x4fa8ff, 0x7bd35c, 0xffa63d, 0xb77bff, 0x34c7b5, 0xff8fc4, 0xf4e04d]),
    pants: pick(r, [0x35507a, 0x5b3f6e, 0x4a5a3a, 0x6e4a35]), hair: pick(r, [0x2e1d18, 0x7a4526, 0xe0a23c, 0xb5432a, 0xd9d3cf, 0x3a2f55]), style: pick(r, ['mop', 'puffs', 'flat', 'long', 'bun', 'bald']),
    sprout: CROWD_SPROUTS[i % CROWD_SPROUTS.length], sproutOpt: i % 3 ? undefined : { c: 0xff5f7a }, stripe: r() > .6 ? 0xffffff : undefined, lash: r() > .5, scale: .92 + r() * .3, wide: 1 + r() * .25, phase: r() * 9, hairH: 0,
  });
}
