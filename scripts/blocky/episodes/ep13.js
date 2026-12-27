import { P, V, mid, sprout, none, box, lens, sign, townOn, THREE } from './_lib.js';
const day = { set: 'square' }, night = { set: 'room', light: 'indoornight' };
const dark = c => c.S.sky.material.color.set(0x1a2050);
// Juno's giant face fills the sky over the tiny town
const bigJuno = (c, y = -21) => { c.S.sky.root.visible = false; const a = c.A.juno; a.root.scale.setScalar(22); a.root.position.set(0, y, -40); return a; };
export default {
  n: 13, id: 'sprout_ep13', title: 'THE TINY\nVOICE', next: "FOLLOW. DON'T SNEEZE.", music: 'sneaky', tail: 1.4,
  lines: [
    /*0*/ P('In this town, if your plant starts talking, you never answer it.'),
    /*1*/ P('The baker answered his. Now it runs the bakery.'),
    /*2*/ P("Brick's cactus does all of his homework. It got an F.", { gap: .3 }),
    /*3*/ P('Then last night, my plant said,', { gap: .25 }),
    /*4*/ V('dot', 'Help!', { gap: .3 }),
    /*5*/ P('I looked under the bed. Nothing. I looked in the closet. Just Juno.'),
    /*6*/ V('juno', 'I can explain!', { gap: .3 }),
    /*7*/ P('But it was coming from my leaf.'),
    /*8*/ P('So we got the biggest magnifying glass in town.', { gap: .3 }),
    /*9*/ P('And Juno went really, really quiet.'),
    /*10*/ P('I said, what is it? Is it a bug?', { gap: .3 }),
    /*11*/ V('juno', "It's a bakery.", { gap: .4 }),
    /*12*/ P('There was a whole town on my leaf! With tiny houses. And tiny people.'),
    /*13*/ P('And every single one of them was pointing at my nose.', { gap: .25 }),
    /*14*/ P('Then somebody held up a sign.', { gap: .3 }),
    /*15*/ P('It said, please, do not sneeze.', { gap: .3 }),
    /*16*/ P('And that is when my nose, started to itch.'),
  ],
  shots: [
    { at: 0, ...day, cam: [.3, 1.8, 4.2, 0, 1.8, 0, 42], to: [.2, 1.9, 3.7, 0, 1.9, 0, 42], cast: { pip: [-.75, 0, 22, 'idle', 'shock'], juno: [.75, 0, -22, 'hands', 'scared'] }, crowd: { p: 'back', n: 7, a: 'idle', f: 'neutral' }, sfx: [['squeak', .3], ['squeak', .55], ['squeak', .8]], init: c => sprout(c, 'pip', 'leaftwig'), run: (t, c) => { c.A.pip.look = [0, -1]; c.A.juno.look = [-.6, -.6]; c.A.pip.sprout.scale.set(1, 1 + Math.abs(Math.sin(t * 12)) * .14, 1); } },
    { at: 1, ...day, cam: [-5.6, 2.4, 2.4, -7.6, 2.3, -1.8, 46], to: [-5.8, 2.4, 2.0, -7.6, 2.4, -1.8, 46], cast: { baker: [-7.7, -1.8, 28, 'sad', 'sad'] }, sfx: [['honk', [1, 6], .6], ['pop', [1, 6]]], init: c => { const a = c.A.baker, g = a.sprout; face(g, 0, .44, .1); const h = new THREE.Group(); box(h, .3, .12, .3, 0xffffff, 0, .66, 0, .04); box(h, .4, .22, .4, 0xffffff, 0, .8, 0, .1); g.add(h); a.dirty = true; g.scale.setScalar(1.35); }, run: (t, c) => { const a = c.A.baker; a.sprout.scale.setScalar(1.35 + Math.abs(Math.sin(t * 13)) * .12); a.fix = { arx: -1.2 }; } },
    { at: 2, ...day, cam: mid(0, 0, { side: .2, d: 3.6, h: 2.7, up: .1 }), cast: { brick: [0, 0, 0, 'idle', 'smug'] }, crowd: { p: 'back', n: 7, a: 'idle', f: 'happy' }, sfx: [['tick', .3], ['tick', .6], ['trombone', [2, 9], .5]], init: c => { const a = c.A.brick, g = a.sprout; face(g, 0, .42, .17); a.dirty = true; c.f = sign(c, 'F', .9, .9, 420); c.f.position.set(.95, 1.35, .95); c.f.visible = false; }, run: (t, c) => { c.ev(c.w(2, 9), () => { c.f.visible = true; c.A.brick.f('shock').play('shock'); }); c.A.brick.sprout.rotation.y = Math.sin(t * 6) * .3; } },
    { at: 3, ...night, cam: [-.9, 3.3, 1.2, -2.5, 1.2, -1.9, 44], to: [-1.2, 3.1, .7, -2.5, 1.25, -2.0, 42], cast: { pip: [-2.6, .35, 0, 'lie', 'sleep', 1.25] }, vig: .8, sfx: [['snore', .1, .4]], init: c => { dark(c); townOn(c); bed(c); }, run: (t, c) => { c.A.pip.root.rotation.x = -1.45; } },
    { at: 4, ...night, cam: [-2.2, 2.7, 2.0, -2.6, 2.55, -1.3, 42], cast: { pip: [-2.6, -1.3, 0, 'sit', 'shock', 1.1] }, vig: .85, sfx: [['stopmusic', 0], ['pop', .05]], init: c => { dark(c); townOn(c); }, run: (t, c) => { c.A.pip.look = [Math.sin(t * 14) * .8, 0]; } },
    { at: 5, ...night, cam: [1.0, 1.3, 3.2, -.8, 1.0, -.3, 44], cast: { pip: [-.55, -.2, 4, 'crouch', 'think', -.3] }, sfx: [['startmusic', 0], ['tick', [5, 5]]], init: c => { dark(c); townOn(c); }, run: (t, c) => { c.A.pip.look = [-.9 + Math.sin(t * 5) * .4, .3]; } },
    { at: [5, 6], ...night, cam: [.3, 1.7, 4.6, 0, 1.6, 0, 44], cast: { pip: [-1.05, .7, 140, 'shock', 'shock'], juno: [.45, -.9, -6, 'idle', 'happy'] }, sfx: [['creak', .2], ['boing', [5, 11]]], init: c => { dark(c); townOn(c); closet(c); }, run: (t, c) => { const k = c.k(c.w(5, 10), c.w(5, 11), 'out'); c.dr.rotation.y = -k * 2; } },
    { at: 6, ...night, cam: mid(.45, -.9, { side: -.15, d: 3.0 }), cast: { juno: [.45, -.9, -4, 'speech', 'scared'] }, init: c => { dark(c); closet(c); c.dr.rotation.y = -2; } },
    { at: 7, ...night, cam: mid(0, 0, { side: .2, d: 3.0, up: .4 }), to: [.3, 4.0, 2.6, .1, 2.2, 0, 44], cast: { pip: [0, 0, 0, 'idle', 'shock'] }, vig: .7, sfx: [['squeak', .5], ['squeak', .8], ['sparkle', [7, 6], .6]], init: c => { dark(c); townOn(c); }, run: (t, c) => { c.A.pip.look = [0, -1]; } },
    { at: 8, set: 'room', light: 'indoor', cam: [.2, 1.8, 4.4, 0, 1.75, 0, 42], cast: { pip: [-.75, 0, 20, 'idle', 'neutral'], juno: [.8, -.1, -24, 'point', 'think'] }, sfx: [['whoosh', .1], ['ding', [8, 5], .7]], init: c => { townOn(c); c.ln = lens(c); c.ln.scale.setScalar(1.25); c.ln.rotation.y = -.35; }, run: (t, c) => { const k = c.k(0, .5, 'out'); c.ln.position.set(.2 - k * .1, 2.6 - (1 - k) * 2, .75); c.A.pip.look = [.2, -1]; } },
    { at: 9, set: 'room', light: 'indoor', cam: mid(0, 0, { side: .1, d: 2.6 }), to: mid(0, 0, { side: 0, d: 2.1 }), cast: { juno: [0, 0, 0, 'idle', 'neutral'] }, vig: .6, sfx: [['stopmusic', 0], ['tick', .4], ['tick', .9]], init: c => { c.ln = lens(c); c.ln.scale.setScalar(.95); c.ln.position.set(.27, 1.42, .78); }, run: (t, c) => { c.ev(c.w(9, 4), () => c.A.juno.f('shock')); } },
    { at: 10, set: 'room', light: 'indoor', say: 1, cam: mid(0, 0, { side: .2, d: 2.9, up: .2 }), cast: { pip: [0, 0, 4, 'speech', 'scared'] }, init: townOn, run: (t, c) => { c.A.pip.look = [.4, -.6]; } },
    { at: 11, set: 'leaf', light: 'day', cam: [0, 3.0, 14, 0, 6.2, -12, 46], to: [0, 2.7, 12.6, 0, 6.6, -12, 46], cast: { juno: [0, 0, 0, 'lie', 'shock'] }, crowd: { p: 'walkers', n: 8, a: 'flail', f: 'shock' }, vig: .3, sfx: [['boom', .1, .8]], init: c => { bigJuno(c); c.crowd.forEach(a => a.ry(180)); }, run: (t, c) => { c.A.juno.look = [0, .6]; } },
    { at: 12, set: 'leaf', light: 'day', cam: [-6, 6.5, 15, 0, 2.0, -4, 48], to: [6, 5.5, 14, 0, 2.0, -4, 48], wideShadow: 1, cast: {}, crowd: { p: 'ring', n: 10, a: 'walk', f: 'happy' }, vig: .3, sfx: [['startmusic', 0], ['sparkle', .1], ['pop', [12, 9]], ['pop', [12, 12]]], init: c => { c.S.sky.root.visible = false; }, run: (t, c) => { c.crowd.forEach((a, i) => { const q = i / 10 * 6.283 + t * .3; a.at(Math.sin(q) * 4.4, Math.cos(q) * 4.4).ry(q * 57.3 + 90); }); } },
    { at: 13, set: 'leaf', light: 'day', cam: [0, 1.9, 5.6, 0, 1.7, 0, 46], to: [0, 1.8, 4.8, 0, 1.8, 0, 46], cast: {}, crowd: { p: 'back', n: 10, a: 'reach', f: 'shock' }, vig: .4, sfx: [['gasp', 0], ['cheer', .2, .5]], init: c => { c.S.sky.root.visible = false; c.crowd.forEach(a => { a.root.position.z += 1.6; }); }, run: (t, c) => { c.crowd.forEach(a => { a.look = [0, -1]; }); } },
    { at: 14, set: 'leaf', light: 'day', cam: [.2, 1.8, 4.4, 0, 1.7, 0, 42], to: [.1, 1.9, 3.9, 0, 1.9, 0, 42], cast: { dot: [0, 0, 0, 'lift', 'scared'] }, crowd: { p: 'back', n: 7, a: 'idle', f: 'scared' }, vig: .4, sfx: [['whoosh', [14, 3]], ['stopmusic', [14, 5]]], init: c => { c.S.sky.root.visible = false; c.sg = sign(c, 'PLEASE\nDO NOT\nSNEEZE', 2.0, 1.5, 135); c.sg.rotation.y = Math.PI; }, run: (t, c) => { c.sg.position.set(0, 3.2, .3); c.sg.rotation.y = Math.PI * (1 - c.k(c.w(14, 5) - .15, c.w(14, 5) + .2)); } },
    { at: 15, set: 'leaf', light: 'day', cam: [0, 3.0, 4.6, 0, 2.9, 0, 40], to: [0, 3.05, 4.1, 0, 3.0, 0, 40], cast: { dot: [0, 0, 0, 'lift', 'cry'] }, vig: .6, sfx: [['drone', 0, .8]], init: c => { c.S.sky.root.visible = false; c.sg = sign(c, 'PLEASE\nDO NOT\nSNEEZE', 2.0, 1.5, 135); c.sg.position.set(0, 3.2, .3); }, run: (t, c) => { c.sg.rotation.z = Math.sin(t * 20) * .02; } },
    { at: 16, set: 'room', light: 'indoor', cam: mid(0, 0, { side: .1, d: 2.8, up: .1 }), to: mid(0, 0, { side: 0, d: 1.9, up: -.12 }), cast: { pip: [0, 0, 0, 'idle', 'scared'] }, vig: .8, sfx: [['squeak', [16, 6], .8], ['squeak', [16, 7], .8], ['riser', [16, 7]]], init: townOn, run: (t, c) => { const a = c.A.pip; c.ev(c.w(16, 6), () => a.f('wob')); if (t > c.w(16, 6)) { a.f(Math.floor(t * 5) % 2 ? 'sneeze' : 'scared'); } c.dark = c.k(c.dur - .2, c.dur) * .8; } },
  ],
};
function face(g, x, y, z) { for (const s of [-1, 1]) { box(g, .11, .15, .04, 0xffffff, x + s * .08, y, z, .03); box(g, .05, .07, .03, 0x221122, x + s * .07, y, z + .025, .01); } box(g, .12, .05, .03, 0x5b1525, x, y - .14, z, .01); }
function bed(c) { const g = new THREE.Group(); box(g, 2.0, .4, 2.0, 0xff7d6b, -2.6, 1.05, -.5, .16); c.add(g); }
function closet(c) { const g = new THREE.Group(); box(g, 2.3, 3.4, .1, 0x5a341a, .45, 1.7, -1.7, .05); for (const x of [-.75, 1.65]) box(g, .16, 3.4, 1.3, 0x8a5226, x, 1.7, -1.1, .05); box(g, 2.6, .2, 1.4, 0x8a5226, .45, 3.4, -1.1, .05); c.add(g); const d = new THREE.Group(); box(d, 2.25, 3.2, .12, 0x9a6a3c, -1.12, 1.65, 0, .05); box(d, .12, .3, .12, 0xffc93c, -2.0, 1.6, .1, .04); d.position.set(1.6, 0, -.42); c.dr = c.add(d); }
