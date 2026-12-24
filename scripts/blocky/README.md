# Blocky originals ("Sprout Town")

Original ToonSprout series: blocky 3D characters, high-pitched narration, word-by-word captions, synthesized music and sound effects. Everything is made here, so there are no third-party clips, voices or songs. 1080x1920, 30 fps, 35-60 s per episode.

## World
In Sprout Town a plant grows out of your head when you turn ten, and it gives you a power. Pip grows a dead twig, which turns out to borrow any power for sixty seconds. Under the town something is asleep.

Fixed looks (never change them between episodes): **Pip** yellow hoodie, blue pants, red shoes, brown mop, twig. **Juno** teal shirt with white stripe, two hair puffs, daisy that goes dark when somebody lies. **Brick** big, red shirt, orange flat top, cactus = strength. **Mayor Marigold** tall, purple coat, gold sash, white bun, giant (plastic) marigold. **Wren** pale, light-blue hair, blooming twig, the mayor's sister. **Mom** coral shirt, apron, pink tulip. **Baker** pepper = fire. **Mailman** dandelion = flight. **Grandma** mushroom = grows giant.

| Ep | Title | Rule in the hook | Ends on |
|---|---|---|---|
| 1 | The Dead Twig | a plant grows on your head at ten | "We burned the last one" |
| 2 | The Power Thief | Pip steals any power with one touch | "She is still down there" |
| 3 | The 9 O'Clock Bell | nobody remembers what happens after nine | "One of them is still awake" |
| 4 | The Fake Flower | the bigger the flower, the stronger the power | "You just woke it up" |
| 5 | The Girl in the Well | never look down the well | "This isn't a cave" |
| 6 | The Kid Nobody Remembers | if your plant dies, everybody forgets you | Mom: "Are you lost, little boy?" |
| 7 | Nothing Past Here | the sign at the edge of town | the town grows on a giant kid's head |
| 8 | The Giant Woke Up | the ground is somebody's head | every giant has a town, and one is on fire (season 2) |

## Writing rules
First line is "In this town, [rule]" at 0.0 s with the rule happening on screen; then 2-4 fast funny examples; one personal problem; a turn in the middle; a last line that flips the rule. 125-155 words. New shot every 1-3 s. No "Part N" in the title or on screen (it halved views in the Dec 2026 competitor study); the episode number goes small in the post caption.

## Build
```
cd scripts/blocky && npm i
python3 -m venv /tmp/tts && /tmp/tts/bin/pip install numpy soundfile onnxruntime phonemizer espeakng-loader
# voice model (Kokoro-82M, Apache 2.0): from huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX-timestamped
#   put onnx/model.onnx, tokenizer.json and voices/{af_heart,am_puck,bf_emma,af_nova,af_sky,af_bella,am_onyx}.bin flat in one folder
PY=/tmp/tts/bin/python KOKORO=/path/to/folder ./make.sh ep1 out.mp4      # about 4-5 min on 4 cores
```
Check framing before a full render (one still per shot): `node render.mjs lines ep1 L.json`, `python narrate.py L.json $KOKORO T`, `node render.mjs stills ep1 T/timing.json OUT shots`.

Files: `actors.js` characters, faces, poses, plants. `sets.js` locations and lighting. `engine.js` shot player, captions, particles. `episodes/epN.js` script + shot list. `narrate.py` voices and word timings. `audio.py` music, sound effects, mix. The voices are stock synthetic voices, pitched up; never clone a creator's voice.
