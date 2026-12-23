# Duel in the Sand

A short knife duel in a desert canyon. It runs in the browser on its own small WebGL2 engine, and the whole game is one HTML file.

![The opening scene](docs/cutscene.jpg)
![The duel](docs/duel.jpg)

## Play

**[Play in the browser](https://brightwav3.github.io/duel-in-the-sand/)** (about 8 MB to load)

To play offline, download [`game/index.html`](game/index.html) and open it with a double-click.

You need a keyboard and a current version of Chrome, Edge or Firefox. So far it has only been tested in Edge.

| Key | Action |
|---|---|
| W A S D | move |
| Shift | run |
| Left button / J | quick cut, three in a row |
| Middle button / K | heavy cut |
| Right button / L | block, or parry just before the hit |
| Space | roll |
| Esc | pause |
| Enter | skip the opening scene |

Red sparks mean the strike cannot be blocked. Dodge it.

## Build

Code, page or sounds changed (needs Node.js):

```
node game/build.js
```

Characters or animations changed (needs Blender 5.2), then run the command above:

```
blender -b kit/parts.blend -P game/pack.py -- game/anim/ual1.zip game/anim/ual2.zip
```

## Folders

- `game/src`: engine, world, fight, HUD, page
- `game/build`: packed models, textures and sounds
- `game/anim`, `game/mocap`: source animations
- `kit`: the character kit, see [`kit/README.md`](kit/README.md) (in Czech)

## Sources

- Base body: Blender Human Base Meshes (CC0)
- Animations: Universal Animation Library 1 and 2 by Quaternius (CC0)
- Running: CMU Graphics Lab Motion Capture Database, recordings 16_36 and 16_46, [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu), BVH conversion by B. Hahne
- Rock and sand textures: Poly Haven (CC0)
- Sound effects and voices: made with ElevenLabs
