import { P, V, mid, sprout, none, dog, cat, box, THREE } from './_lib.js';
const gray = c => sprout(c, 'pip', 'graytwig');
// tiny Pip and Wren on the edge of the giant's hair
const tiny = c => { gray(c); for (const [n, x] of [['pip', -.45], ['wren', .45]]) { const a = c.A[n]; a.root.scale.setScalar(.42); a.root.position.set(x, 21.2, 4.25); a.ry(x < 0 ? 12 : -12); } };
export default {
  n: 7, id: 'sprout_ep7', title: 'NOTHING\nPAST HERE', next: 'FOLLOW FOR THE FINALE', music: 'sneaky', tail: 1.3,
  lines: [
    /*0*/ P('In this town, there is a sign that says, nothing past here.'),
    /*1*/ P('The mailman went past it. He came back with no pants.'),
    /*2*/ P("The baker's dog went past it. It came back a cat."),
    /*3*/ P('But my plant was dead, and nobody remembered me. So I had nothing to lose.'),
    /*4*/ P('Only Wren came with me. The girl from the well. She remembers everything.'),
    /*5*/ P('We walked into the fog. Ten steps. Twenty steps.'),
    /*6*/ P('And then the ground just stopped.', { gap: .35 }),
    /*7*/ P("It wasn't a cliff."),
    /*8*/ P('It was a forehead.', { gap: .6 }),
    /*9*/ P('There was a kid as big as the sky. Just standing there. Fast asleep.'),
    /*10*/ P('And my whole town was growing on his head.', { gap: .3 }),
    /*11*/ V('wren', 'A hundred years ago, he turned ten.'),
    /*12*/ P("I said, wait. So what power did he get?"),
    /*13*/ V('wren', "Pip. It's us.", { sp: .85, gap: .4 }),
    /*14*/ P('And that is when he opened his eyes.', { gap: .4 }),
  ],
  shots: [
    { at: 0, set: 'edge', light: 'fog', cam: [0, 1.6, 4.4, .6, 1.9, -3.6, 46], to: [1.4, 1.9, .2, 2.0, 2.2, -3.6, 42], cast: { pip: [.2, -.8, 165, 'idle', 'neutral'] }, sfx: [['drone', 0, .7], ['creak', .8, .8]], init: gray },
    { at: 1, set: 'edge', light: 'fog', cam: [.2, 1.6, 2.0, 0, 1.5, -3, 42], cast: { mail: [0, -3.2, 180, 'walk', 'smug'] }, sfx: [['step', .1], ['step', .4], ['step', .7]], run: (t, c) => { c.A.mail.root.position.z = -3.2 - t * 3; } },
    { at: [1, 5], set: 'edge', light: 'fog', cam: [.3, 1.4, 2.0, 0, 1.3, -2, 42], cast: { mail: [0, -4.5, 0, 'run', 'scared'] }, sfx: [['squeak', [1, 10]], ['boing', [1, 10], .7]], init: c => { const a = c.A.mail; c.old = []; for (const l of [a.lL, a.lR]) { const m = l.children[0]; c.old.push([m, m.material]); m.material = new THREE.MeshLambertMaterial({ color: 0xffd2a8 }); } c.sh = box(a.body, .76, .3, .52, 0xffffff, 0, .02, 0, .08); for (let i = 0; i < 6; i++) box(c.sh, .1, .1, .02, 0xff5f9a, (i % 3 - 1) * .22, (i > 2 ? .07 : -.07), .26, .03); }, run: (t, c) => { const a = c.A.mail; a.root.position.z = Math.min(-1.6, -5 + t * 4); c.ev(.85, () => a.play('shiver')); if (t > c.dur - .034) { c.old.forEach(([m, k]) => { m.material = k; }); a.body.remove(c.sh); } } },
    { at: 2, set: 'edge', light: 'fog', cam: [.6, 1.3, 1.6, 0, .9, -3, 42], cast: {}, sfx: [['bark', .1, .8], ['step', .4], ['step', .6]], init: c => { c.d = dog(c); c.d.rotation.y = Math.PI; }, run: (t, c) => { c.d.position.set(0, Math.abs(Math.sin(t * 12)) * .14, -2.4 - t * 3.2); c.d.tail.rotation.z = Math.sin(t * 30) * .6; } },
    { at: [2, 6], set: 'edge', light: 'fog', cam: [.3, 1.1, .8, 0, .75, -2, 40], to: [.2, 1.0, .1, 0, .8, -2, 40], cast: {}, sfx: [['meow', [2, 10]]], init: c => { c.d = cat(c); }, run: (t, c) => { c.d.position.set(0, 0, Math.min(-1.7, -4.5 + t * 3.4)); c.d.head.rotation.z = c.k(.9, 1.2) * .35; } },
    { at: 3, set: 'square', light: 'pale', cam: [0, 1.7, 3.2, 0, 1.6, 0, 42], to: [0, 1.75, 2.8, 0, 1.65, 0, 42], cast: { pip: [0, 0, 0, 'sad', 'sad'] }, crowd: { p: 'back', n: 10, f: 'neutral', a: 'idle' }, vig: .7, init: c => { gray(c); c.crowd.forEach(a => a.ry(180)); } },
    { at: [3, 9], set: 'edge', light: 'fog', cam: mid(0, 0, { side: .3, d: 3 }), to: mid(0, 0, { side: .1, d: 2.6 }), cast: { pip: [0, 0, 6, 'proud', 'angry'] }, init: gray, sfx: [['thud', .1, .6]] },
    { at: 4, set: 'edge', light: 'fog', cam: [.1, 1.6, 3.8, 0, 1.55, 0, 42], cast: { pip: [-.7, 0, 24, 'idle', 'happy'], wren: [.75, 0, -20, 'wave', 'joy'] }, init: gray, sfx: [['sparkle', .2, .6]] },
    { at: 5, set: 'edge', light: 'fog', cam: [0, 1.9, -.6, 0, 1.6, -6, 44], cast: { pip: [-.6, -4.2, 180, 'walk', 'scared'], wren: [.6, -4.2, 180, 'walk', 'happy'] }, vig: .5, sfx: [['whoosh', 0, .5], ['step', .3], ['step', .7], ['step', 1.1]], init: gray, run: (t, c) => { for (const n of ['pip', 'wren']) c.A[n].root.position.z = -4.2 - t * 1.6; } },
    { at: [5, 5], set: 'edge', light: 'fog', cam: [0, 1.6, -5.2, 0, 1.55, -9.2, 42], cast: { pip: [-.6, -9.4, 8, 'walk', 'scared'], wren: [.65, -9.4, -8, 'walk', 'neutral'] }, vig: .4, sfx: [['step', .2], ['step', .6], ['step', 1.0], ['step', 1.4]], init: gray, run: (t, c) => { for (const n of ['pip', 'wren']) c.A[n].root.position.z = -9.6 + t * .5; } },
    { at: 6, hide: ['friends'], set: 'giant', light: 'huge', cam: [1.6, 22.9, 8.2, 0, 21.8, 4.1, 42], to: [1.0, 23.7, 7.6, 0, 21.6, 4.1, 42], cast: { pip: [0, 0, 0, 'flail', 'shock'], wren: [0, 0, 0, 'idle', 'neutral'] }, sfx: [['stopmusic', [6, 5]], ['whoosh', [6, 5]], ['gasp', [6, 5, .2], .8]], shakeOff: 1, init: c => { asleep(c); tiny(c); } },
    { at: 7, hide: ['friends'], set: 'giant', light: 'huge', cam: [0, 23.6, 8.6, 0, 19.6, 4.8, 42], to: [0, 24.0, 8.8, 0, 19.0, 4.9, 42], cast: { pip: [0, 0, 0, 'shiver', 'shock'], wren: [0, 0, 0, 'idle', 'neutral'] }, sfx: [['drone', 0]], init: c => { asleep(c); tiny(c); } },
    { at: 8, hide: ['friends'], set: 'giant', light: 'huge', cam: [0, 21.5, 13, 0, 18.2, 4, 44], to: [0, 18.5, 21, 0, 16.5, 4, 46], ease: 'io', cast: { pip: [0, 0, 0, 'shiver', 'shock'], wren: [0, 0, 0, 'idle', 'neutral'] }, sfx: [['boom', [8, 3], 1.1], ['rumble', [8, 3], .7]], init: c => { asleep(c); tiny(c); } },
    { at: 9, hide: ['friends'], set: 'giant', light: 'huge', cam: [7, 12, 38, 0, 11.5, 0, 46], to: [-3, 9, 46, 0, 12.5, 0, 50], cast: { pip: [0, 0, 0, 'idle', 'shock'], wren: [0, 0, 0, 'idle', 'neutral'] }, sfx: [['startmusic', 0], ['snore', .5]], init: c => { asleep(c); tiny(c); } },
    { at: 10, hide: ['friends'], set: 'giant', light: 'huge', cam: [-9, 27, 17, 0, 21.8, 0, 44], to: [5, 27.5, 16, 0, 21.8, 0, 42], cast: { pip: [0, 0, 0, 'idle', 'shock'], wren: [0, 0, 0, 'idle', 'neutral'] }, sfx: [['sparkle', .3, .7]], init: c => { asleep(c); tiny(c); } },
    { at: 11, hide: ['friends'], set: 'giant', light: 'huge', cam: [.9, 22.2, 6.5, .2, 21.85, 4.2, 40], to: [.7, 22.1, 6.1, .3, 21.85, 4.2, 38], still: 1, cast: { pip: [0, 0, 0, 'idle', 'shock'], wren: [0, 0, 0, 'speech', 'sad'] }, init: c => { asleep(c); tiny(c); } },
    { at: 12, hide: ['friends'], set: 'giant', light: 'huge', say: 1, cam: [-.2, 22.05, 5.9, -.42, 21.85, 4.2, 38], still: 1, cast: { pip: [0, 0, 0, 'speech', 'shock'], wren: [0, 0, 0, 'idle', 'sad'] }, init: c => { asleep(c); tiny(c); } },
    { at: 13, hide: ['friends'], set: 'giant', light: 'hugedusk', cam: [.5, 22.05, 6.0, .42, 21.85, 4.2, 38], to: [.45, 22.0, 5.5, .42, 21.88, 4.2, 36], still: 1, cast: { pip: [0, 0, 0, 'idle', 'shock'], wren: [0, 0, 0, 'idle', 'smug'] }, sfx: [['stopmusic', 0], ['boom', [13, 1], .9]], init: c => { asleep(c); tiny(c); } },
    { at: 14, hide: ['friends'], set: 'giant', light: 'hugedusk', cam: [0, 17, 22, 0, 16.2, 0, 42], to: [0, 16.4, 13.5, 0, 16, 0, 42], ease: 'io', cast: { pip: [0, 0, 0, 'flail', 'shock'], wren: [0, 0, 0, 'flail', 'shock'] }, vig: .9, sfx: [['rumble', 0], ['stinger', [14, 6], 1.1]], init: c => { asleep(c); tiny(c); }, run: (t, c) => { c.shake = .015; c.ev(c.w(14, 6), () => { c.S.kid.expr = 'shock'; c.flash = .35; c.shake = .06; }); if (t > c.w(14, 6)) c.S.kid.look = [0, -.9]; c.dark = c.k(c.dur - .2, c.dur) * .8; } },
  ],
};
function asleep(c) { const k = c.S.kid; k.reset(); k.expr = 'sleep'; k.anim = 'lie'; k.phase = 0; }
