// Locations for the blocky series. Each set is built once from simple rounded blocks and reused by every episode.
import * as THREE from 'three';
import { box, mat, rng, rbox, SPROUTS, CASTING, Actor } from './actors.js';
const G = () => new THREE.Group();
const at = (g, x, y, z, ry = 0) => { g.position.set(x, y, z); g.rotation.y = ry; return g; };

function canvasTex(w, h, draw, rep) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t;
}
export function textPlane(txt, w, h, { bg = '#7a4a26', fg = '#fff3d0', size = 90 } = {}) {
  const lines = txt.split('\n');
  const t = canvasTex(Math.round(512 * w / h), 512, (g, W, H) => {
    if (bg) { g.fillStyle = bg; g.fillRect(0, 0, W, H); } g.fillStyle = fg; g.font = `${size}px Lilita One`; g.textAlign = 'center'; g.textBaseline = 'middle';
    lines.forEach((l, i) => g.fillText(l, W / 2, H / 2 + (i - (lines.length - 1) / 2) * size * 1.12));
  });
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshLambertMaterial({ map: t, transparent: !bg }));
}
function ground(color1, color2, size = 90, tile = 2.2) {
  const t = canvasTex(256, 256, (g) => {
    g.fillStyle = color1; g.fillRect(0, 0, 256, 256); const r = rng(5); g.fillStyle = color2;
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.globalAlpha = .25 + r() * .5; g.beginPath(); g.roundRect(x * 64 + 3 + (y % 2) * 32, y * 64 + 3, 58, 58, 12); g.fill(); if (y % 2 && x === 3) { g.beginPath(); g.roundRect(-29, y * 64 + 3, 58, 58, 12); g.fill(); } }
  }, [size / tile / 2, size / tile / 2]);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshLambertMaterial({ map: t })); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m;
}
export function windowMat(set) { return set.win ??= new THREE.MeshLambertMaterial({ color: 0xbfe9ff, emissive: 0xffc65a, emissiveIntensity: 0 }); }
export function house(set, i, sprout, pal) {
  const g = G(), r = rng(i * 71 + 3); r(); const w = 3 + r() * 1.2, h = 2.8 + r() * 1.8, d = 3;
  const c = pal ? pal[0][i % pal[0].length] : [0xffb3a7, 0xffe29a, 0xa8dcf5, 0xc7b6f2, 0xb9e8a6, 0xffc58a, 0xf7a8cf][i % 7], rc = pal ? pal[1][i % pal[1].length] : [0xd9534f, 0x3f8fc9, 0x7a5bd0, 0xe08a2c, 0x3fa66b][i % 5];
  box(g, w, h, d, c, 0, h / 2, 0, .18); box(g, w + .1, .35, d + .1, 0x9a8a8a, 0, .17, 0, .08);
  box(g, w + .5, .45, d + .5, rc, 0, h + .1, 0, .15); box(g, w * .82, .5, d * .82, rc, 0, h + .5, 0, .15); box(g, w * .55, .45, d * .55, rc, 0, h + .9, 0, .15);
  box(g, .95, 1.6, .14, 0x7a4a2a, 0, .85, d / 2 + .02, .08); box(g, .12, .12, .1, 0xffd34d, .3, .85, d / 2 + .12, .04);
  const wm = windowMat(set);
  for (const x of [-1, 1]) for (let y = 1.6; y < h - .5; y += 1.25) if (y > 2 || Math.abs(x) * w * .32 > .6) { box(g, .82, .82, .1, 0xffffff, x * w * .33, y, d / 2 + .01, .06); const m = box(g, .66, .66, .1, 0, x * w * .33, y, d / 2 + .04, .04); m.material = wm; box(g, .9, .16, .26, 0x8a5a33, x * w * .33, y - .5, d / 2 + .1, .04); for (let k = -1; k < 2; k++) box(g, .16, .16, .16, [0xff5f7a, 0xffd34d, 0xff9ad5][(k + i + 3) % 3], x * w * .33 + k * .26, y - .36, d / 2 + .13, .06); }
  if (set.snow) { const o = { emissive: 0x8899bb, emissiveIntensity: .35 }; for (const [q, y] of [[.55, .36], [-.08, .74], [-.35, 1.14]]) set.snow.push(box(g, q > 0 ? w + q : w * (q < -.2 ? .57 : .84), .2, q > 0 ? d + q : d * (q < -.2 ? .57 : .84), 0xffffff, 0, h + y, 0, .1, o)); }
  const s = G(); (set.roofs ??= []).push(s); SPROUTS[sprout](s); s.scale.setScalar(2.4); s.position.y = h + 1.05; g.add(s);
  return g;
}
function tree(s = 1, c = 0x4db04a) { const g = G(); box(g, .5, 1.8, .5, 0x7a4b2a, 0, .9, 0, .12); box(g, 2.2, 1.3, 2.2, c, 0, 2.3, 0, .4); box(g, 1.5, 1.1, 1.5, c, .15, 3.2, 0, .35, { emissive: 0x0a2204 }); g.scale.setScalar(s); return g; }
function lamp(set) { const g = G(); box(g, .16, 3, .16, 0x3a3550, 0, 1.5, 0, .05); box(g, .5, .16, .5, 0x3a3550, 0, 3.42, 0, .05); const m = box(g, .4, .42, .4, 0, 0, 3.14, 0, .1); m.material = set.lampMat ??= new THREE.MeshLambertMaterial({ color: 0xfff2c0, emissive: 0xffc65a, emissiveIntensity: .2 }); return g; }
function cloud(s) { const g = G(), o = { emissive: 0x8899aa, emissiveIntensity: .5 }; box(g, 3, .9, 1.4, 0xffffff, 0, 0, 0, .4, o); box(g, 1.7, 1, 1.3, 0xffffff, -.3, .6, 0, .4, o); box(g, 1.3, .7, 1.2, 0xffffff, 1.3, .3, 0, .3, o); g.traverse(m => { m.castShadow = false; }); g.scale.setScalar(s); return g; }
function well() { const g = G(); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; for (let k = 0; k < 2; k++) { const b = box(g, .78, .48, .42, [0x9a95a8, 0x85809a][(i + k) % 2], Math.sin(a + k * .3) * 1.15, .25 + k * .48, Math.cos(a + k * .3) * 1.15, .1); b.rotation.y = a + k * .3; } } const h = new THREE.Mesh(new THREE.CircleGeometry(1.05, 24), new THREE.MeshBasicMaterial({ color: 0x07050f })); h.rotation.x = -Math.PI / 2; h.position.y = .75; g.add(h); g.hole = h; for (const s of [-1, 1]) box(g, .18, 2.9, .18, 0x7a4b2a, s * 1.25, 1.45, 0, .05); box(g, 3.2, .25, 1.6, 0xb5432a, 0, 3, 0, .1); box(g, 2.6, .25, 1.1, 0xd9534f, 0, 3.22, 0, .1); return g; }

function townHall(set) {
  const g = G(); box(g, 9, 5, 4, 0xfff0d2, 0, 2.5, 0, .25); box(g, 9.6, .6, 4.6, 0x8a4fc9, 0, 5.2, 0, .2); box(g, 3.4, 9, 3.4, 0xffe6ba, 0, 4.5, .4, .25); box(g, 4, .6, 4, 0x8a4fc9, 0, 9.2, .4, .2); box(g, 2.6, .8, 2.6, 0x9d62dd, 0, 9.8, .4, .2); box(g, 1.3, .8, 1.3, 0xb27cf0, 0, 10.5, .4, .2);
  const clock = box(g, 1.9, 1.9, .2, 0xffffff, 0, 7.4, 2.12, .5); clock.castShadow = false;
  set.hh = box(g, .16, .55, .08, 0x2b2233, 0, 0, 0, .04); set.mh = box(g, .12, .8, .08, 0x2b2233, 0, 0, 0, .04);
  set.clock = (h, m) => { for (const [o, a, l] of [[set.hh, (h % 12 + m / 60) / 12, .24], [set.mh, m / 60, .36]]) { const q = a * 6.283; o.rotation.z = -q; o.position.set(Math.sin(q) * l, 7.4 + Math.cos(q) * l, 2.26); } }; set.clock(3, 0);
  for (let i = -1; i < 2; i += 2) for (let k = 0; k < 2; k++) box(g, 1.1, 1.7, .14, windowMat(set), i * (2.4 + k * 1.4) * .95, 2.6, 2.02, .1);
  for (const x of [-1.5, 1.5]) box(g, .5, 3.4, .5, 0xffffff, x, 1.7, 2.5, .15);
  box(g, 1.8, 2.6, .2, 0x6b3f1c, 0, 1.3, 2.12, .12); box(g, 4, .35, 1.4, 0xd9cdbb, 0, .17, 2.8, .08);
  const t = textPlane('TOWN HALL', 3, .62, { bg: '#6d2a9c', size: 330 }); t.position.set(0, 3.75, 2.8); g.add(t); box(g, 3.3, .8, .12, 0xffc93c, 0, 3.75, 2.7, .06);
  const s = G(); SPROUTS.marigold(s); s.scale.setScalar(2.6); s.position.set(0, 10.7, .4); g.add(s); set.marigold = s; return g;
}

export const SETS = {
  square() {
    const g = G(); g.add(ground('#d8c3a0', '#c4a882')); const S = g; S.snow = []; S.houses = [];
    S.hall = at(townHall(S), 0, 0, -15); g.add(S.hall);
    const sp = ['tulip', 'mushroom', 'cactus', 'sunflower', 'fern', 'berry', 'pepper'];
    // two side streets and a back row so every camera direction has houses
    let i = 0; for (const sx of [-1, 1]) for (const z of [-12, -7.4, -2.8, 1.8, 6.4, 11]) { const h = at(house(S, i, sp[i++ % 7]), sx * (11.2 + (i % 2) * .4), 0, z, -sx * Math.PI / 2); g.add(h); S.houses.push(h); }
    for (const x of [-9, -4.4, .2, 4.8, 9.4]) g.add(at(house(S, i, sp[i++ % 7]), x, 0, 18, Math.PI));
    for (const [x, z, s] of [[-7.4, -11, 1.1], [7.4, -11, 1], [-8, 14.6, 1.1], [8, 14.4, .9], [-15, -17, 1.8], [15, -17, 1.9], [-20, 2, 2.2], [20, 4, 2.2]]) g.add(at(tree(s, [0x4db04a, 0x65bf4e, 0x3f9f58][(i++) % 3]), x, 0, z));
    for (const [x, z] of [[-6.2, -6], [6.2, -6], [-6.8, 4], [6.8, 4], [-6.8, 11], [6.8, 11]]) g.add(at(lamp(S), x, 0, z));
    S.stage = G(); box(S.stage, 7, .7, 3.6, 0xb9763f, 0, .35, 0, .08); box(S.stage, 7.2, .14, 3.8, 0xd99a58, 0, .74, 0, .05); for (let k = -3; k <= 3; k++) box(S.stage, .9, .5, .08, k % 2 ? 0xff5f7a : 0xfff3dc, k * .98, .38, 1.84, .04);
    for (const x of [-3.3, 3.3]) box(S.stage, .16, 4, .16, 0x7a4b2a, x, 2, -1.5, .05);
    S.banner = G(); box(S.banner, 6.6, 1.1, .1, 0x6d2a9c, 0, 3.6, -1.5, .06); const bt = textPlane('SPROUT DAY', 6, .95, { bg: '#6d2a9c', fg: '#ffd84d', size: 400 }); bt.position.set(0, 3.6, -1.43); S.banner.add(bt); S.stage.add(S.banner);
    S.stage.position.set(0, 0, -7); g.add(S.stage);
    S.bunting = G(); for (const z of [-3, 3, 9]) for (let k = 0; k <= 24; k++) { const x = -9.6 + k * .8, y = 4.6 + Math.pow(x / 9.6, 2) * 1.5; const f = box(S.bunting, .4, .46, .04, [0xff5f7a, 0xffd34d, 0x4fc3ff, 0x7bd35c][k % 4], x, y, z, .02); f.rotation.z = .785; f.castShadow = false; } g.add(S.bunting);
    S.well = at(well(), -4.6, 0, 7.5); g.add(S.well);
    S.clouds = G(); [[-14, 19, -34, 2], [11, 23, -38, 2.6], [2, 17, -42, 1.8], [-10, 20, 36, 2.4], [14, 18, 34, 2]].forEach(([x, y, z, s]) => S.clouds.add(at(cloud(s), x, y, z))); g.add(S.clouds);
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283; const h = box(g, 17, 7 + k % 3 * 2.5, 9, [0x8ad06a, 0x74c062, 0x9adb78][k % 3], Math.sin(a) * 42, 1, Math.cos(a) * 42, 2.5); h.rotation.y = a; h.castShadow = false; }
    S.bakeryHouse = S.houses[2]; S.homeHouse = S.houses[8]; S.schoolHouse = S.houses[7];
    { const w = ground('#f3f7ff', '#ffffff'); w.position.y = .03; g.add(w); S.snow.push(w); const r = rng(77); for (let k = 0; k < 26; k++) { const a = r() * 6.283, q = 5.5 + r() * 4; const m = box(g, 1.4 + r() * 1.8, .5 + r() * .5, 1.2 + r(), 0xffffff, Math.sin(a) * q, .1, Math.cos(a) * q, .24, { emissive: 0x8899bb, emissiveIntensity: .3 }); S.snow.push(m); } S.snow.push(box(S.stage, 7.1, .2, 3.6, 0xffffff, 0, .84, 0, .1), box(S.hall, 4.1, .22, 4.1, 0xffffff, 0, 9.56, .4, .1), box(S.hall, 9.7, .22, 4.7, 0xffffff, 0, 5.56, 0, .1)); }
    S.bakery = textPlane('BAKERY', 2.6, .7, { bg: '#d9534f', size: 330 }); S.bakery.position.set(-9.55, 2.95, -2.8); S.bakery.rotation.y = Math.PI / 2; g.add(S.bakery);
    S.tick = t => { S.clouds.position.x = Math.sin(t * .1) * 2 + t * .15; };
    return g;
  },
  room() {
    const g = G(), S = g; const fl = box(g, 9, .3, 8, 0xc98d55, 0, -.15, 0, .02); fl.castShadow = false; for (let i = -4; i < 5; i++) box(g, .04, .02, 8, 0x9d6835, i, .01, 0, .01);
    box(g, 9, 5.5, .3, 0x6fb7d8, 0, 2.75, -4, .02); box(g, .3, 5.5, 8, 0x62a9cc, -4.5, 2.75, 0, .02); box(g, .3, 5.5, 8, 0x62a9cc, 4.5, 2.75, 0, .02); for (let i = 0; i < 9; i++) for (let k = 0; k < 5; k++) box(g, .16, .16, .04, 0xffffff, -4 + i, .8 + k + (i % 2) * .5, -3.84, .06).castShadow = false; box(g, 9, .35, .1, 0xffffff, 0, .17, -3.82, .03);
    // window
    box(g, 2.5, 2.5, .16, 0xffffff, 1.9, 2.7, -3.84, .06); S.sky = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 2.1), new THREE.MeshBasicMaterial({ color: 0x9adfff })); S.sky.position.set(1.9, 2.7, -3.75); g.add(S.sky); box(g, .1, 2.2, .1, 0xffffff, 1.9, 2.7, -3.72, .03); box(g, 2.2, .1, .1, 0xffffff, 1.9, 2.7, -3.72, .03);
    // bed
    S.bed = G(); box(S.bed, 2.2, .5, 3.9, 0x8a5a33, 0, .35, 0, .1); box(S.bed, 2.3, 1.7, .25, 0x7a4b2a, 0, .85, -2, .12); box(S.bed, 2, .35, 3.7, 0xffffff, 0, .68, 0, .14); box(S.bed, 1.4, .3, .8, 0xfff3dc, 0, .95, -1.35, .14); S.blanket = box(S.bed, 2.16, .3, 2.4, 0xff7d6b, 0, .82, .65, .12); at(S.bed, -2.6, 0, -1.7); g.add(S.bed);
    box(g, 1.7, .14, .9, 0x9a6a3c, 1.9, 1.15, -3.2, .05); for (const x of [1.2, 2.6]) box(g, .14, 1.1, .7, 0x8a5a33, x, .55, -3.2, .04); box(g, .3, .5, .3, 0x4caf3f, 2.4, 1.45, -3.2, .1); box(g, .5, .1, .4, 0xd8344a, 1.6, 1.27, -3.2, .03); box(g, .45, .1, .36, 0x3563c9, 1.62, 1.37, -3.2, .03);
    const rug = box(g, 3.4, .06, 2.6, 0xffc93c, .6, .04, .9, .03); box(g, 2.7, .07, 1.9, 0xff8a5c, .6, .05, .9, .03); rug.castShadow = false;
    const p = textPlane('I ♥\nPLANTS', 1.2, 1.5, { bg: '#7bd35c', size: 120 }); p.position.set(-.5, 3, -3.83); g.add(p);
    S.restore = () => { S.sky.material.color.set(0x9adfff); }; // night shots repaint the window
    // door on the right wall
    S.door = G(); box(S.door, .14, 3.1, 1.7, 0xfff3dc, 0, 1.55, .85, .06); box(S.door, .12, .14, .14, 0xffc93c, -.12, 1.5, 1.5, .05); at(S.door, 4.3, 0, .2); g.add(S.door);
    return g;
  },
  office() {
    const g = G(), S = g; box(g, 11, .3, 9, 0x7a4326, 0, -.15, 0, .02); box(g, 7, .05, 5, 0x9c2f4a, 0, .03, .5, .02); box(g, 6.4, .06, 4.4, 0xb8405c, 0, .035, .5, .02);
    box(g, 11, 6.5, .3, 0x54306f, 0, 3.25, -4, .02); box(g, .3, 6.5, 9, 0x4a2963, -5.4, 3.25, 0, .02); box(g, .3, 6.5, 9, 0x4a2963, 5.4, 3.25, 0, .02); box(g, 11, 1.5, .12, 0x6b3f1c, 0, .75, -3.82, .03);
    for (let i = -5; i <= 5; i++) box(g, .12, 4.8, .04, 0x623a80, i, 4, -3.83, .02);
    box(g, 4, .2, 1.7, 0x8a5226, 0, 1.25, -1.3, .07); box(g, 3.6, 1.1, 1.3, 0x6b3f1c, 0, .6, -1.3, .07); box(g, .9, .5, .06, 0xffc93c, 0, .7, -.62, .03); box(g, .5, .08, .7, 0xfff3dc, .9, 1.4, -1.2, .02); box(g, .14, .5, .14, 0xffc93c, -1.3, 1.6, -1.3, .04);
    S.painting = G(); box(S.painting, 3.2, 2.5, .16, 0xffc93c, 0, 0, 0, .06); const pc = new Actor({ ...CASTING.mayor, expr: 'happy' }); pc.update(0, 0); pc.root.scale.set(.85, .85, .04); pc.root.position.set(0, -1.15, .1); const back = box(S.painting, 2.8, 2.1, .06, 0x8fc6a4, 0, 0, .07, .02); back.castShadow = false; S.painting.add(pc.root); at(S.painting, 0, 4.3, -3.75); g.add(S.painting);
    for (const sx of [-1, 1]) { const b = G(); box(b, 2.1, 4.4, .7, 0x5a341a, 0, 2.2, 0, .06); for (let r = 0; r < 4; r++) { box(b, 1.8, .85, .1, 0x3a2010, 0, .6 + r * 1.02, .33, .03); for (let k = 0; k < 6; k++) box(b, .2, .55 + ((k * 7 + r) % 3) * .08, .3, [0xd8344a, 0x3563c9, 0x3fa66b, 0xffc93c, 0x8a4fc9][(k + r * 2) % 5], -.7 + k * .28, .5 + r * 1.02, .38, .03); } g.add(at(b, sx * 3.7, 0, -3.5)); }
    return g;
  },
  cave() {
    const g = G(), S = g, r = rng(12); const fl = box(g, 26, .4, 40, 0xb87a5e, 0, -.2, 0, .1); fl.castShadow = false;
    // warm, skin-like walls: a clue the kids do not notice yet
    for (let z = -16; z < 16; z += 2.1) for (const sx of [-1, 1]) for (let k = 0; k < 4; k++) { const b = box(g, 3, 2.5, 2.6, [0xc98468, 0xbe795e, 0xd18e70][Math.floor(r() * 3)], sx * (6 - k * k * .35 + r() * .5), .9 + k * 1.9, z + r(), .6); b.rotation.z = sx * k * .12; }
    for (let z = -16; z < 16; z += 2.4) box(g, 11, 2, 2.8, 0xb87358, 0, 8.6 + r(), z, .6); box(g, 14, 12, 2, 0xa9684e, 0, 4, -17, .4);
    g.children.forEach(m => { m.castShadow = false; }); // keep the walls from shading the actors
    // hanging roots, really the underside of the town
    for (let i = 0; i < 46; i++) { const h = 1.2 + r() * 3.4, x0 = (r() - .5) * 9, z = -14 + r() * 26, x = z > -2 && Math.abs(x0) < 2.4 ? x0 + Math.sign(x0) * 2.4 : x0; const b = box(g, .16 + r() * .2, h, .16 + r() * .2, [0x6b4a2c, 0x7d5a36, 0x5a7a34][i % 3], x, 8 - h / 2, z, .07); b.rotation.z = (r() - .5) * .4; b.castShadow = false; }
    S.glow = new THREE.MeshLambertMaterial({ color: 0x8affc8, emissive: 0x3dffa0, emissiveIntensity: .9 });
    for (let i = 0; i < 30; i++) { const sx = i % 2 ? 1 : -1, x = sx * (3.1 + r() * 1.2), z = -14 + r() * 26, s = .5 + r() * .9; const m = G(); box(m, .14, .4, .14, 0xe8fff2, 0, .2, 0, .05); box(m, .5, .22, .5, S.glow, 0, .46, 0, .1); m.scale.setScalar(s); g.add(at(m, x, 0, z)); }
    for (let i = 0; i < 7; i++) { const l = box(g, .3, .4, .3, new THREE.MeshLambertMaterial({ color: 0xffe9a0, emissive: 0xffb52e, emissiveIntensity: 1 }), (r() - .5) * 6, 3.6 + r() * 2, -11 + i * 3.2, .1); (S.lan ??= []).push(l); }
    S.tick = t => { S.lan.forEach((l, i) => { l.position.y += Math.sin(t * 1.4 + i) * .002; }); S.glow.emissiveIntensity = .8 + Math.pow(Math.max(0, Math.sin(t * 5)), 6) * .7; };
    return g;
  },
  edge() {
    const g = G(), S = g; const t = ground('#5fae4d', '#54a045', 60, 3); g.add(t);
    for (let i = -8; i <= 8; i++) { if (Math.abs(i) < 1) continue; box(g, .3, 1.5, .25, 0xf2ead8, i * 1.3, .75, -4, .08); if (i !== -1 && i !== 8) box(g, 1.3, .18, .12, 0xf2ead8, i * 1.3 + .65, 1, -4.02, .04); }
    S.sign = G(); box(S.sign, .22, 2.3, .22, 0x7a4b2a, 0, 1.1, 0, .05); box(S.sign, 2.7, 1.3, .16, 0x8a5a33, 0, 2.3, .05, .08); const tx = textPlane('NOTHING\nPAST HERE', 2.5, 1.1, { bg: '#8a5a33', size: 190 }); tx.position.set(0, 2.3, .14); S.sign.add(tx); at(S.sign, 2.2, 0, -3.6, -.12); g.add(S.sign);
    const r = rng(8); for (let i = 0; i < 90; i++) { const b = box(g, .1, .3 + r() * .4, .1, [0x7bd35c, 0x4c9c3e, 0x8fe06a][i % 3], (r() - .5) * 24, .2, -3 + r() * 14, .03); b.rotation.z = (r() - .5) * .5; b.castShadow = false; }
    for (const [x, z, s] of [[-6, 2, 1.1], [7, 3, 1.3], [-9, 7, 1.4], [9, 9, 1.2]]) g.add(at(tree(s), x, 0, z));
    S.fogs = []; for (let i = 0; i < 26; i++) { const m = new THREE.Mesh(rbox(6, 3.4, 2, .9), new THREE.MeshLambertMaterial({ color: 0xf4f7ff, emissive: 0x8d96aa, emissiveIntensity: .7, transparent: true, opacity: .82, depthWrite: false })); m.position.set(-15 + (i % 7) * 5, 1 + Math.floor(i / 7) * 2.6, -8.6 - (i % 3) * 1.4); g.add(m); S.fogs.push(m); }
    S.tick = t => S.fogs.forEach((m, i) => { m.position.x += Math.sin(t * .6 + i) * .004; });
    return g;
  },
  // The town on the brown-haired giant: dark stone, and a flame on every roof and head.
  ember() {
    const g = G(), S = g; g.add(ground('#6a5058', '#5c444e')); const pal = [[0x8a6a72, 0x77606e, 0x9a7468, 0x6f5a70], [0x3a2f3c, 0x8f3a2a, 0x4a3a4c]]; let i = 0;
    for (const sx of [-1, 1]) for (const z of [-10, -5.4, -.8, 3.8, 8.4]) g.add(at(house(S, i++, 'flame', pal), sx * 8.6, 0, z, -sx * Math.PI / 2)); for (const x of [-9, -4.5, 0, 4.5, 9]) g.add(at(house(S, i++, 'flame', pal), x, 0, -14, 0));
    S.bowl = G(); box(S.bowl, 2.6, .5, 2.6, 0x4a3a4c, 0, .25, 0, .12); box(S.bowl, 1.4, 1, 1.4, 0x5c4a5c, 0, .9, 0, .15); box(S.bowl, 2.8, .6, 2.8, 0x3a2f3c, 0, 1.6, 0, .2); const f = G(); SPROUTS.flame(f, { s: 3.4 }); f.position.y = 1.7; S.bowl.add(f); S.big = f; at(S.bowl, 0, 0, -7); g.add(S.bowl);
    for (const [x, z] of [[-4.6, -4], [4.6, -4], [-4.6, 3], [4.6, 3]]) { const t = G(); box(t, .24, 1.9, .24, 0x3a2f3c, 0, .95, 0, .06); const q = G(); SPROUTS.flame(q, { s: 1.1 }); q.position.y = 1.85; t.add(q); (S.torch ??= []).push(q); g.add(at(t, x, 0, z)); }
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283; const h = box(g, 13, 8 + k % 3 * 5, 8, [0x5a3f50, 0x4c3648, 0x6a4852][k % 3], Math.sin(a) * 36, 1, Math.cos(a) * 36, 2.5); h.castShadow = false; }
    S.tick = t => { const k = S.low ?? 1; S.roofs.forEach((q, i) => q.scale.set(2.4, 2.4 * (1 + Math.sin(t * 18 + i) * .08) * k, 2.4)); S.big.scale.set(1 + Math.sin(t * 17) * .05, (1 + Math.sin(t * 21) * .12) * k, 1); S.torch.forEach((q, i) => q.scale.set(1, (1 + Math.sin(t * 20 + i * 2) * .14) * k, 1)); };
    return g;
  },
  // On top of the bald giant: smooth skin, and the houses he took in one neat row.
  bald() {
    const g = G(), S = g; const m = new THREE.Mesh(rbox(64, 14, 40, 6, 6), mat(0xdcbfe0)); m.position.set(0, -7, -4); m.receiveShadow = true; g.add(m); const r = rng(9); for (let k = 0; k < 12; k++) box(g, .5 + r(), .04, .5 + r(), 0xcba6d0, (r() - .5) * 30, .01, -8 + r() * 14, .02).castShadow = false;
    S.row = []; for (const [i, x, sp] of [[2, -5.2, 'cactus'], [8, 0, 'mushroom'], [7, 5.2, 'sunflower'], [5, 10.4, 'berry'], [4, -10.4, 'fern']]) { const h = at(house(S, i, sp), x, 0, -6.5); box(h, 4.6, .3, 3.8, 0x9a7a52, 0, .02, .2, .1); S.row.push(h); g.add(h); }
    const b = textPlane('BAKERY', 2.6, .7, { bg: '#d9534f', size: 330 }); b.position.set(-5.2, 2.75, -4.85);  const sc = textPlane('SCHOOL', 2.6, .7, { bg: '#3f8fc9', size: 330 }); sc.position.set(5.2, 2.75, -4.85); S.signs = G(); S.signs.add(b, sc); g.add(S.signs); S.restore = () => { S.row.forEach(h => { h.visible = true; }); S.signs.visible = true; };
    S.clouds = G(); [[-22, 9, -40, 3], [16, 12, -44, 3.4], [2, 6, -50, 3], [-34, 0, -30, 3], [36, 1, -34, 4]].forEach(([x, y, z, q]) => S.clouds.add(at(cloud(q), x, y, z))); g.add(S.clouds); S.tick = t => { S.clouds.position.x = t * .3; };
    return g;
  },
  // Season 2: the tiny town on Pip's leaf, planted in a flowerpot. Pip's room is the sky.
  leaf() { /* c.S.sky is Pip's giant face */
    const g = G(), S = g; const t = new THREE.Mesh(new THREE.CylinderGeometry(19, 19, .6, 40), new THREE.MeshLambertMaterial({ color: 0x7ddb58 })); t.position.y = -.3; t.receiveShadow = true; g.add(t);
    for (let i = -4; i <= 4; i++) { const v = box(g, .3, .05, 17, 0x5fc040, i * 4, .0, 0, .02); v.rotation.y = i < 0 ? .5 : i ? -.5 : 0; v.castShadow = false; } const sp = ['tulip', 'rose', 'pineapple', 'sunflower', 'fern']; let i = 0;
    for (const sx of [-1, 1]) for (const z of [-9, -4.4, .2, 4.8]) g.add(at(house(S, i + 2, sp[i++ % 5]), sx * (8 - (z < -8 ? 1 : 0)), 0, z, -sx * Math.PI / 2 * .85));
    for (const [x, z] of [[-4.6, -11.5], [4.6, -11.5]]) g.add(at(house(S, i + 2, sp[i++ % 5]), x, 0, z)); const ring = new THREE.Mesh(new THREE.TorusGeometry(21, 1.6, 8, 40), mat(0xc96a3c)); ring.rotation.x = Math.PI / 2; ring.position.y = -1.2; g.add(ring);
    const wall = new THREE.Mesh(new THREE.PlaneGeometry(420, 420), new THREE.MeshBasicMaterial({ color: 0x86cbe8, fog: false })); wall.position.set(0, 160, -95); g.add(wall); for (let a = -6; a <= 6; a++) for (let b = 0; b < 12; b++) { const d = new THREE.Mesh(rbox(4, 4, .4, 1.4), new THREE.MeshBasicMaterial({ color: 0xc9ecfa })); d.position.set(a * 17 + (b % 2) * 8, b * 17 - 4, -94); g.add(d); }
    S.sky = new Actor({ ...CASTING.pip }); S.sky.scale = 22; S.sky.root.scale.setScalar(22); S.home = [0, -22, -44]; S.sky.root.position.set(...S.home); g.add(S.sky.root); S.hold = (t, dt) => S.sky.update(t, dt); S.restore = () => { S.sky.reset(); S.sky.root.scale.setScalar(22); S.sky.root.position.set(...S.home); };
    return g;
  },
  // The reveal: the whole town grows on a giant kid's head.
  giant() {
    const g = G(), S = g;
    S.kid = new Actor({ ...CASTING.giant }); S.kid.root.scale.setScalar(1); S.kid.scale = 10; S.kid.root.scale.setScalar(10); g.add(S.kid.root);
    const town = miniTown(3); town.scale.setScalar(.034); town.position.set(0, .985, 0); S.kid.head.add(town); S.town = town;
    const fl = ground('#8fd06b', '#7cc25a', 400, 24); g.add(fl);
    S.others = []; S.friends = G(); g.add(S.friends); // other giants: hidden until the ep 8 reveal
    [[-34, -42, 11, 0x9a5d3a, 0xff6b6b, 0x3a2a55], [32, -50, 12, 0xffd2a8, 0x7bd35c, 0x8a3f1c], [-62, -84, 13, 0xf2b48c, 0xb77bff, 0x4a8f3a], [66, -92, 12, 0x7c4a2c, 0xffa63d, 0x2f7a3a], [2, -110, 14, 0xffc79c, 0xff8fc4, 0x57a83e]].forEach(([x, z, s, skin, shirt, hair], i) => {
      const a = new Actor({ skin, shirt, hair, style: ['mop', 'puffs', 'long'][i % 3], pants: 0x35507a, sprout: 'none', phase: i * 1.3, expr: 'happy' }); a.scale = s; a.root.scale.setScalar(s); a.root.position.set(x, 0, z); a.root.rotation.y = -x * .008; const m = miniTown(i + 5); m.scale.setScalar(.034); m.position.y = .985; a.head.add(m); a.town = m; S.friends.add(a.root); S.others.push(a);
    });
    S.moe = new Actor({ ...CASTING.moe }); S.moe.scale = 13; S.moe.root.scale.setScalar(13); S.moe.root.visible = false; g.add(S.moe.root);
    S.moeTown = G(); [[2, -11, 'cactus'], [8, -3.7, 'mushroom'], [7, 3.7, 'sunflower'], [5, 11, 'berry']].forEach(([i, x, q]) => S.moeTown.add(at(house({}, i, q), x, 0, 6))); S.moeTown.scale.setScalar(.034); S.moeTown.position.y = .965; S.moe.head.add(S.moeTown);
    S.restore = () => { S.hairs?.forEach(h => S.moe.head.remove(h)); S.hairs = []; S.moe.root.visible = false; S.moe.scale = 13; S.moe.root.position.set(0, 0, 0); S.moe.root.rotation.y = 0; S.moeTown.visible = false; S.kid.root.visible = true; S.kid.root.rotation.y = 0; S.kid.root.position.set(0, 0, 0); }; // season 2: the giant with no town
    for (let i = 0; i < 16; i++) { const r = rng(i + 40); r(); g.add(at(cloud(3 + r() * 4), (r() - .5) * 170, 24 + r() * 26, -50 - r() * 90)); }
    for (let i = 0; i < 26; i++) { const r = rng(i + 90); r(); const x = (r() - .5) * 150; g.add(at(tree(1.6 + r()), x, 0, Math.abs(x) < 16 ? -24 - r() * 60 : -r() * 80)); }
    S.hold = (t, dt) => { S.kid.update(t, dt); if (S.moe.root.visible) S.moe.update(t, dt); S.others.forEach(o => o.update(t, dt)); };
    return g;
  },
};
export function miniTown(seed) {
  const g = G(), r = rng(seed * 31 + 7), set = {}; r(); box(g, 30, 1, 27, 0x7ccf5a, 0, 0, 0, .5);
  for (let i = 0; i < 13; i++) { const a = i / 13 * 6.283, q = i % 2 ? 11 : 8; const h = house(set, i + seed, ['tulip', 'mushroom', 'cactus', 'sunflower', 'fern'][i % 5]); h.scale.setScalar(.95); g.add(at(h, Math.sin(a) * q * 1.05, .5, Math.cos(a) * q * .95, a)); }
  const th = G(); box(th, 5, 5, 4, 0xfff0d2, 0, 2.5, 0, .25); box(th, 5.6, .7, 4.6, 0x8a4fc9, 0, 5.2, 0, .2); box(th, 2.6, 9, 2.6, 0xffe6ba, 0, 4.5, .4, .25); box(th, 3.2, .8, 3.2, 0x8a4fc9, 0, 9.3, .4, .2); g.add(at(th, 0, .5, -1)); for (const [x, z] of [[-4, 4], [4, 3], [-5, -3], [13, 1], [-13, 0]]) g.add(at(tree(1), x, .5, z)); set.g = g; g.win = set.win; return g;
}

export const LIGHTS = {
  day: { sky: ['#3fa9f5', '#bfe9ff'], fog: [0xbfe9ff, 40, 110], hemi: [0xdff3ff, 0xb59a78, 1.75], sun: [0xfff0cf, 2.7, [7, 14, 9]], win: 0, lamp: .2 },
  gold: { sky: ['#ff8a5c', '#ffe0a0'], fog: [0xffd9a0, 36, 100], hemi: [0xffe3c4, 0x9a6a5a, 1.45], sun: [0xffb066, 3.0, [-10, 8, 8]], win: .5, lamp: .8 },
  night: { sky: ['#0b1038', '#3a3f86'], fog: [0x2a2f6a, 26, 80], hemi: [0x8f9ff4, 0x3c3868, 1.5], sun: [0xa8bcff, 1.25, [-6, 14, 7]], win: 1, lamp: 1.4, stars: 1 },
  spooky: { sky: ['#07150f', '#1f5a45'], fog: [0x1b4a3b, 20, 62], hemi: [0x8ff0c4, 0x2c4450, 1.5], sun: [0xa8ffd6, 1.6, [5, 12, -6]], win: .15, lamp: 1.2, stars: 1 },
  indoor: { sky: ['#222', '#222'], hemi: [0xfff1de, 0xa07860, 1.7], sun: [0xffe9c8, 2.0, [4, 8, 7]] },
  indoornight: { sky: ['#111', '#111'], hemi: [0x9aa6f4, 0x4a406a, 1.4], sun: [0xb8c6ff, 1.5, [3, 7, 4]] },
  office: { sky: ['#222', '#222'], hemi: [0xffe2c8, 0x7a4a6a, 1.45], sun: [0xffd9a0, 2.2, [4, 8, 7]] },
  cave: { sky: ['#1a0f1c', '#3a1f28'], fog: [0x5a2f34, 10, 34], hemi: [0xffd9c4, 0x5a7a7a, 1.45], sun: [0xffd0a0, 2.1, [3, 8, 6]] },
  fog: { sky: ['#cfd8ea', '#f4f7ff'], fog: [0xe6ecf8, 12, 40], hemi: [0xf2f6ff, 0x8aa07a, 1.7], sun: [0xffffff, 1.4, [5, 12, 8]] },
  pale: { sky: ['#3b4a78', '#aebbe0'], fog: [0xaebbe0, 14, 50], hemi: [0xe6eeff, 0x8088b0, 1.9], sun: [0xe8f0ff, 2.2, [3, 10, 8]], win: 0, lamp: .2 },
  moon: { sky: ['#05060f', '#141a3c'], hemi: [0xc9d2ff, 0x9a9684, 1.5], sun: [0xffffff, 2.4, [6, 9, 10]], stars: 1 },
  huge: { sky: ['#2f9df0', '#d8f2ff'], fog: [0xcfeeff, 60, 230], hemi: [0xe6f6ff, 0xb59a78, 1.7], sun: [0xfff0cf, 2.7, [40, 70, 55]] },
  snow: { sky: ['#8fb2dc', '#e4eefb'], fog: [0xdfe9f8, 18, 62], hemi: [0xe8f0ff, 0x9aa8c8, 1.75], sun: [0xe6efff, 1.5, [6, 13, 9]], win: .9, lamp: 1.2 },
  ember: { sky: ['#3a1430', '#ff7a3c'], fog: [0xc8583a, 22, 78], hemi: [0xffdcc4, 0x9a6470, 1.9], sun: [0xffbe80, 2.7, [8, 11, 9]], win: 1.2 },
  embercold: { sky: ['#0c1230', '#41508a'], fog: [0x39457a, 16, 60], hemi: [0xa8baff, 0x4a4a70, 1.35], sun: [0xb8c8ff, 1.2, [6, 12, 9]], win: .1 },
  above: { sky: ['#2f9df0', '#fff0c8'], fog: [0xd8eeff, 30, 120], hemi: [0xf0f8ff, 0xc9b59a, 1.8], sun: [0xfff0c8, 2.9, [9, 12, 10]], win: 0, lamp: .2 },
  hugeshade: { sky: ['#243a78', '#8fa6d8'], fog: [0x8fa6d8, 60, 230], hemi: [0xc4d2ff, 0x6a6a90, 1.5], sun: [0xdfe8ff, 1.4, [40, 70, 55]] },
  hugenight: { sky: ['#070b2c', '#39408c'], fog: [0x2c3478, 70, 260], hemi: [0xaab8ff, 0x4a4a78, 1.6], sun: [0xc4d0ff, 1.7, [-35, 60, 60]], stars: 1 },
  hugedusk: { sky: ['#5b3aa8', '#ffb48a'], fog: [0xffb48a, 60, 230], hemi: [0xffd6c0, 0x7a5a8a, 1.45], sun: [0xffa66a, 2.6, [-45, 45, 55]] },
};
