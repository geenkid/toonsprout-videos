// Shared helpers for episode files: camera framings, props and story states.
import * as THREE from 'three';
import { box, rbox } from '../actors.js';
import { textPlane, miniTown, house } from '../sets.js';
export { box, textPlane, house, THREE };
export const P = (t, o) => ({ v: 'pip', t, ...o });
export const V = (v, t, o) => ({ v, t, ...o });
// medium shot of someone at x,z standing on height y; h = body height, d = distance, side = sideways camera offset
export const mid = (x, z, { y = 0, h = 2, d = 3.4, side = .3, up = 0, fov = 42 } = {}) => [x + side, y + h * .78 + up, z + d, x, y + h * .74, z, fov];
export const sprout = (c, n, name, opt) => { const a = c.A[n]; a.setSprout(name, opt); a.dirty = true; return a; };
export const none = (c, n) => { c.A[n].sprout.visible = false; };
export function glowOn(c, a) { const m = new THREE.Mesh(rbox(.62, .7, .62, .28, 3), new THREE.MeshBasicMaterial({ color: 0x8dff6a, transparent: true, opacity: .42, depthWrite: false })); m.position.y = .42; a.sprout.add(m); a.dirty = true; return m; }
export const swap = (c, n, name, p, opt) => { sprout(c, n, name, opt); c.burst('leaf', p, 22); c.burst('spark', p, 14); c.flash = .4; };
export function dog(c, col = 0xe0a55c) {
  const g = new THREE.Group(); box(g, .5, .45, .85, col, 0, .55, 0, .14); const h = new THREE.Group(); h.position.set(0, .95, .45); g.add(h); box(h, .62, .55, .5, col, 0, 0, 0, .14); box(h, .32, .24, .22, 0xfff0dc, 0, -.1, .32, .08); box(h, .14, .1, .08, 0x2b1a20, 0, -.02, .45, .03);
  for (const s of [-1, 1]) { box(h, .1, .14, .05, 0x2b1a20, s * .16, .1, .26, .03); box(h, .16, .34, .16, 0x9a6632, s * .34, .06, 0, .06); for (const z of [-.28, .28]) box(g, .17, .4, .17, col, s * .16, .2, z, .06); }
  g.tail = box(g, .12, .4, .12, col, 0, .9, -.45, .05); g.head = h; return c.add(g);
}
export function cat(c) {
  const col = 0x8f8aa5, g = dog(c, col), h = g.head; h.children.filter(m => Math.abs(m.position.x) > .3).forEach(m => { m.visible = false; }); h.children[1].scale.set(.8, .6, .6);
  for (const s of [-1, 1]) { const e = box(h, .2, .3, .12, col, s * .2, .34, 0, .03); e.rotation.z = -s * .35; box(h, .1, .16, .02, 0xffa8c0, s * .2, .33, .06, .01).rotation.z = -s * .35; for (const y of [-.06, -.14]) box(h, .3, .025, .025, 0xffffff, s * .3, y, .36, .01).rotation.z = s * (y + .1) * 3; }
  g.tail.scale.y = 2; g.tail.position.y = 1.1; return g;
}
export function photo(c, back) {
  const g = new THREE.Group(); box(g, 2.5, 1.9, .06, 0xf3e6c8, 0, 0, 0, .03);
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 768; const x = cv.getContext('2d'); x.fillStyle = back ? '#ead9b4' : '#b9a27a'; x.fillRect(0, 0, 1024, 768);
  if (back) { x.fillStyle = '#5a1622'; x.font = '150px "Lilita One"'; x.textAlign = 'center'; x.save(); x.translate(512, 330); x.rotate(-.05); x.fillText('SHE IS STILL', 0, 0); x.fillText('DOWN THERE', 0, 170); x.restore(); }
  else {
    x.fillStyle = '#8d7852'; x.fillRect(0, 560, 1024, 208); const fl = ['#d9c39a', '#cdb58a', null, '#e2cfa8', '#c7ae80'];
    fl.forEach((f, i) => { const X = 60 + i * 188, Y = 330; x.fillStyle = '#5c4a30'; x.fillRect(X + 30, Y + 150, 92, 210); x.fillStyle = '#dcc9a2'; x.beginPath(); x.roundRect(X, Y, 152, 160, 28); x.fill(); x.fillStyle = '#4a3a24';
      if (f) { x.fillRect(X + 72, Y - 60, 8, 62); x.fillStyle = f; for (let k = 0; k < 7; k++) { x.beginPath(); x.ellipse(X + 76 + Math.cos(k * .9) * 34, Y - 78 + Math.sin(k * .9) * 34, 20, 20, 0, 0, 7); x.fill(); } x.fillStyle = '#6b5535'; x.beginPath(); x.arc(X + 76, Y - 78, 20, 0, 7); x.fill(); x.fillStyle = '#33271a'; for (const e of [46, 106]) { x.beginPath(); x.ellipse(X + e, Y + 70, 11, 17, 0, 0, 7); x.fill(); } x.lineWidth = 7; x.strokeStyle = '#33271a'; x.beginPath(); x.arc(X + 76, Y + 98, 24, .3, 2.84); x.stroke(); }
      else { x.strokeStyle = '#3a2a18'; x.lineWidth = 13; x.lineCap = 'round'; x.beginPath(); x.moveTo(X + 76, Y); x.lineTo(X + 76, Y - 90); x.lineTo(X + 44, Y - 140); x.moveTo(X + 76, Y - 70); x.lineTo(X + 112, Y - 118); x.stroke(); x.strokeStyle = '#1d140c'; x.lineWidth = 9; let s = 3; x.beginPath(); for (let k = 0; k < 40; k++) { s = (s * 73 + 41) % 997; x.lineTo(X + 14 + s % 126, Y + 18 + (s * 7) % 124); } x.stroke(); } });
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.72), new THREE.MeshLambertMaterial({ map: t, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: .25 })); m.position.z = .04; g.add(m); return c.add(g);
}
export function lockHat(c) { const g = new THREE.Group(), o = {}; box(g, 1.25, .5, 1.15, 0x8b93a8, 0, .25, 0, .1); box(g, 1.7, .14, 1.6, 0x6f778c, 0, .05, 0, .06); for (const s of [-1, 1]) for (const z of [-.45, .45]) box(g, .13, .13, .13, 0xd8dff0, s * .64, .3, z, .05); box(g, .36, .34, .16, 0xffc93c, 0, .1, .84, .06); box(g, .08, .14, .05, 0x3a2a10, 0, .1, .93, .02); box(g, .26, .2, .08, 0xc9d0e0, 0, .32, .82, .04); return c.add(g); }
export function table(c, x, z, w = 2.4) { const g = new THREE.Group(); box(g, w, .16, 1.1, 0xb9763f, 0, .95, 0, .06); for (const s of [-1, 1]) box(g, .16, .9, .9, 0x8a5226, s * (w / 2 - .25), .45, 0, .05); for (const zz of [-.95, .95]) box(g, w, .14, .42, 0x9a6a3c, 0, .5, zz, .05); g.position.set(x, 0, z); return c.add(g); }
export function moon(c) { const g = new THREE.Group(); const o = { emissive: 0x777766 }; box(g, 7, 3, 5, 0xe8e4d0, 0, 0, -.8, 1.2, o); for (const [x, z, s] of [[-1.7, .9, .7], [1.8, .5, .9], [.9, -1.6, .6]]) box(g, s, .1, s, 0xc9c4ae, x, 1.5, z, .04, o); g.position.y = 38.1; return c.add(g); }
export function truck(c) { const g = new THREE.Group(); box(g, 3.4, 1.3, 1.6, 0xfff3dc, -.5, .9, 0, .14); box(g, 1.3, 1.1, 1.5, 0x4fc3ff, 1.75, .75, 0, .18); box(g, .5, .5, 1.52, 0x24344a, 2.05, 1.0, 0, .08); box(g, 3.42, .3, 1.62, 0xff5f7a, -.5, .9, 0, .05); box(g, 4.9, .25, 1.5, 0x3a3550, .1, .2, 0, .08); for (const x of [-1.5, 1.5]) for (const z of [-.75, .75]) box(g, .75, .75, .3, 0x20202c, x, .1, z, .2); g.scale.setScalar(.92); return c.add(g); }
/* ---------- season 2 ---------- */
export const fall = (c, o = {}) => { const n = Math.floor(c.t * 12); c.ev(n / 12, () => c.burst('snow', [o.x ?? 0, o.y ?? 4.4, o.z ?? 0], o.n ?? 5, { spread: o.s ?? 6, spreadY: 2 }), 'sn' + n); };
export function ice(c, x, z, { w = 1.5, h = 2.5, d = 1.4, y = 0 } = {}) { const m = new THREE.Mesh(rbox(w, h, d, .16, 3), new THREE.MeshLambertMaterial({ color: 0x9fdcff, emissive: 0x4aa0e0, emissiveIntensity: .35, transparent: true, opacity: .42, depthWrite: false })); m.position.set(x, y + h / 2, z); m.renderOrder = 4; return c.add(m); }
export function penguin(c) { const g = new THREE.Group(); box(g, .62, .85, .5, 0x2a3050, 0, .5, 0, .2); box(g, .44, .62, .1, 0xffffff, 0, .44, .23, .05); const h = box(g, .52, .44, .46, 0x2a3050, 0, 1.08, 0, .16); g.head = h; for (const s of [-1, 1]) { box(g, .1, .13, .04, 0xffffff, s * .12, 1.13, .23, .03); box(g, .05, .07, .03, 0x111122, s * .12, 1.12, .255, .01); box(g, .24, .08, .32, 0xffa02e, s * .16, .05, .12, .03); const w = box(g, .12, .5, .3, 0x2a3050, s * .36, .55, 0, .05); w.rotation.z = s * .35; (g.wings ??= []).push(w); } box(g, .18, .1, .2, 0xffa02e, 0, 1.0, .3, .04); return c.add(g); }
export function bucket(c) { const g = new THREE.Group(); box(g, .6, .55, .6, 0x8b93a8, 0, 0, 0, .1); box(g, .68, .1, .68, 0xb8c0d4, 0, .28, 0, .04); box(g, .5, .04, .5, 0x6ec8ff, 0, .32, 0, .02); return c.add(g); }
export function lens(c) { const g = new THREE.Group(); const r = new THREE.Mesh(new THREE.TorusGeometry(.62, .09, 8, 28), new THREE.MeshLambertMaterial({ color: 0xffc93c })); g.add(r); const m = new THREE.Mesh(new THREE.CircleGeometry(.6, 28), new THREE.MeshLambertMaterial({ color: 0xd8f4ff, emissive: 0x88c8ee, emissiveIntensity: .3, transparent: true, opacity: .28, depthWrite: false })); g.add(m); box(g, .16, .8, .16, 0x7a4b2a, 0, -1.05, 0, .05); return c.add(g); }
export function pot(c, s = 1) { const g = new THREE.Group(); box(g, 1.1, .8, 1.1, 0xc96a3c, 0, .4, 0, .14); box(g, 1.3, .26, 1.3, 0xdb7f4c, 0, .84, 0, .08); box(g, 1.08, .06, 1.08, 0x5a3a22, 0, .96, 0, .02); g.scale.setScalar(s); return c.add(g); }
export function sign(c, txt, w = 1.5, h = 1, size = 150) { const g = new THREE.Group(); box(g, .12, .6, .1, 0x7a4b2a, 0, -h / 2 - .2, -.04, .03); box(g, w + .12, h + .12, .06, 0x7a4b2a, 0, 0, 0, .03); const t = textPlane(txt, w, h, { bg: '#fff6e0', fg: '#d8262f', size }); t.position.z = .045; g.add(t); return c.add(g); }
// two giant fingers coming down from above
export function fingers(c, s = 0xdcbfe0) { const g = new THREE.Group(); g.l = box(g, 1.7, 7, 1.9, s, -2.9, 2.6, 0, .75); g.r = box(g, 1.7, 7, 1.9, s, 2.9, 2.6, 0, .75); box(g, 7.6, 4.4, 4, s, 0, 8, 0, 1.3); g.l.rotation.z = .12; g.r.rotation.z = -.12; return c.add(g); }
export const crowdAs = (c, name, opt) => c.crowd.forEach(a => { a.setSprout(name, opt); a.dirty = true; });
let tt; export const townOn = c => { tt ??= miniTown(9); return sprout(c, 'pip', 'towntwig', { town: tt }); }; // Pip with the tiny town on the leaf
// the giants set: Moe (with the stolen houses on his head if town), kid shown or not
export function moe(c, { e = 'neutral', an = 'lie', x = 0, z = 0, s = 13, town = 1, kid = 0 } = {}) { const m = c.S.moe; m.reset(); m.root.visible = true; m.scale = s; m.root.scale.setScalar(s); m.root.position.set(x, 0, z); m.expr = e; m.anim = an; c.S.moeTown.visible = !!town; c.S.kid.root.visible = !!kid; return m; }
export const giantTalk = (c, a, v) => { a.talk = c.v === v ? c.env : 0; };
export function potTown(c, s = 1) { const g = pot(c, s), t = miniTown(9); box(g, .1, .5, .1, 0x5fc040, 0, 1.15, 0, .03); box(g, 1.7, .09, 1.4, 0x6fe04a, 0, 1.42, 0, .04, { emissive: 0x2c7a12 }); t.scale.setScalar(.044); t.position.set(0, 1.46, 0); g.add(t); g.town = t; return g; }
