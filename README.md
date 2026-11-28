# owner

A recipe for a short original robot-fight video with the look of
[this reference](https://www.youtube.com/watch?v=5hWgAEELzT0).

Copy the look and the editing. Don't copy its characters, names or story (Skibidi Toilet belongs to someone else).

Everything below was measured from the video or checked by hand. Where a number is a starting guess, it says so.

---

## 1. The reference, measured

Source: 1,101 s, 1080p, 16:9. Frames sampled every 92 s, colours read from the pixels.

| Frame | Average colour | Brightest 5% (the glow) | Near-black pixels |
|---|---|---|---|
| 46 s, red robot close-up | `#30171d` | `#772424` | 37% |
| 229 s, purple tech room | `#2d125a` | `#b86bee` | 32% |
| 321 s, yellow beams | `#503816` | `#fcf267` | 19% |
| 505 s, red robot in smoke | `#2c0e12` | `#911e23` | 78% |
| 688 s, red fire trail | `#54140d` | `#df3f13` | 31% |
| 963 s, yellow hero | `#3e2d17` | `#e2de5f` | 47% |

What that means:
- **About a third of every frame is near-black.** The robots are dark shapes. Only their light strips glow.
- **Each faction has one glow colour:** red `#911e23`–`#df3f13`, purple `#b86bee`, yellow `#e2de5f`–`#fcf267`. They never mix on one robot.
- **The air is warm.** Even the dark parts lean red-brown (`#2c0e12`, `#32170c`), from orange fog.
- **Hits blow out to pure white** (`#fefefe` at 413 s). 9 of the 24 sampled cut frames are mostly white, and 3 more are white static.
- **Scene changes use TV static / scanlines** (seen at 62 s, 422 s, 586 s, 621 s, and the last 4 s).
- **Cuts:** 64 hard cuts found. They bunch up in fights: 7 cuts in 12 s at 697–709 s, about 1.7 s per shot.
- **Dialogue** is in YouTube's subtitle track (`[NAME]` + line). There's no voice acting. Robot lines are in CAPS.
- **Opening:** 3 s of black with a small credit. Too slow for a Short, so we drop it.

The source frames used for this are not in the repo. To redo them, run the `watch-video` skill on the link.

---

## 2. Assets (checked, free, licence noted)

### Robot models (Sketchfab, CC Attribution: credit the author in the description)
Out of 30 search results, 8 were looked at. These 2 passed:

| Use | Model | Author | Faces | Why |
|---|---|---|---|---|
| Hero | [Yellow Heavy Robot 8K](https://sketchfab.com/3d-models/8fe08c70a9e1479e8d35d47e68b15afc) | Martark | 128k | Worn, real PBR detail, heavy build, 8K textures |
| Enemy | [Animated Mech – Marceline Sentinel Armor](https://sketchfab.com/3d-models/9f169c3bcc61445993bf0ce269edc863) | RainOnTheMoon | 70k | Big walker, already has 2 animations |

Rejected: Titan Mech 01 and Giant Robot (toy-like, cartoon shading), Robot RK11 (too thin and small-scale), steampunk robots (wrong era), Cyber Samurai (human-sized), Ion and Chappie (copies of characters from a game and a film).

**Limits:**
- Sketchfab downloads need a login. Kyle downloads them as `.blend` or `.glb` into `assets/models/`.
- Neither model has glow strips. We add them (step 4.2).
- Only the enemy has animation. The hero needs a simple rig.

### Ground and sky (Poly Haven, CC0, no login: use the `asset-forge` skill)
- Ground: `burned_ground_01`, `cracked_red_ground`, `rock_ground_02`
- Lava cracks: Poly Haven has **no lava texture**. Use an emission mask driven by the cavity map of `cracked_red_ground`.
- Sky light: `kloppenheim_07_puresky` (overcast night). Strength very low, tinted red. It only gives soft fill light.

### Sound
`earshot` skill: impacts, beam charge, metal stomps, static crackle, low rumble.

---

## 3. The short

- 9:16, 1080x1920, 30 fps, about 45 s.
- Opens straight on a hit. No black opening.
- Same story shape as the reference, but ours: two robots, the hero gets knocked down, powers up in their glow colour, wins with one big hit, glitch-out ending.
- Names, lines and designs are ours. Decide them before building. Nothing from Skibidi Toilet: no toilets, TV/camera/speaker heads, songs or names.

| # | Length | Shot |
|---|---|---|
| 1 | 2 s | Enemy hit lands on camera → white flash |
| 2 | 7 s | Low angle, hero gets up in the smoke, glow turns on |
| 3 | 8 s | Enemy charges its weapon, embers swirl |
| 4 | 10 s | Clash. Cuts every ~1.7 s (the reference's fight pace), 2 white flashes |
| 5 | 10 s | Hero's core powers up, finishing hit |
| 6 | 8 s | Wide shot, enemy falls, static glitch, end card |

---

## 4. Build steps

### 4.1 Blender scene (EEVEE)
1. Output 1080x1920, 30 fps. Colour management: AgX, look "Punchy".
2. World: the HDRI above at strength ~0.05 (starting guess), tinted red.
3. Fog: a volume cube with Principled Volume, colour about `#54140d`, density ~0.03 (starting guess). Tune it until ~30–40% of the frame reads near-black, like the reference.
4. Ground: the Poly Haven textures + the lava emission mask (`#df3f13`).
5. Embers: a particle system of small emission spheres (`#df3f13`), slow rise.

### 4.2 Robots
1. Import the models. Darken the base colour until only the glow parts read in the fog.
2. Add emission only on eyes, core, arm seams and weapon. Use the measured colours: hero yellow `#e2de5f`, enemy red `#911e23`. Start emission strength high (~20) and tune it against the reference frames.
3. Hero: Rigify or a basic armature (arms, head, core). Enemy: use its own animations, then add hit reactions.

### 4.3 Camera
- Low and looking up, lens 24–35 mm.
- Hits: shake for 6–10 frames (Noise modifier with a fixed phase, so renders match).

### 4.4 Render
- One PNG sequence per shot: `renders/shotNN/####.png`.
- Test-render 1 frame per shot first and time it. Then estimate the full render before starting it.

### 4.5 Finish (HyperFrames, local render)
1. Shots in order.
2. White flash on every hit: a white layer, opacity 1 → 0. Match the hold length to the reference's flash frames.
3. TV static between shots 3→4 and at the end: a CRT/glitch block from the registry (`hyperframes add`).
4. Captions burned in (Shorts are watched muted): white, black outline, speaker name in its robot's glow colour, robot lines in CAPS.
5. Sound from `earshot`. A boom on every flash.
6. `npx hyperframes render`

---

## 5. Done means

Put our frames side by side with the reference frames listed in section 1.
- [ ] Near-black share 30–50% per frame (measure it the same way)
- [ ] Glow colours within the measured ranges, one per robot
- [ ] Dark areas lean red-brown, not grey
- [ ] Every big hit goes to pure white
- [ ] Fight cuts ~1.7 s
- [ ] First second has action
- [ ] Captions readable on a phone
- [ ] Credit lines for both CC-BY models in the video description
- [ ] Nothing from Skibidi Toilet

Fix the worst gap, render again, compare again.

---

## Folders

```
assets/models/    downloaded robots (+ licence.txt with credit lines)
assets/textures/  Poly Haven
blender/          one .blend per shot
renders/shotNN/   PNG sequences
edit/             HyperFrames project
audio/            sounds
out/              final mp4
```
