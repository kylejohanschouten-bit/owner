# owner

How to make a short, original robot-battle video in the look of
[this reference](https://www.youtube.com/watch?v=5hWgAEELzT0)
(an 18-min Skibidi Toilet fan episode, 2.5M views).

**We copy the look and the editing. We do NOT copy the characters, names or story.**
Those belong to someone else. Our robots, names and plot are our own.

---

## 1. What the reference actually does

Studied frame by frame (storyboard, every cut, first and last 3 s, captions).

| Part | What it is |
|---|---|
| Format | 16:9, 1080p, 18 min, about 64 hard cuts |
| Style | 3D (Source Filmmaker / Blender look), giant robots fighting in a burning city |
| Light | Almost black scenes. Each side has ONE glow colour: **red** (enemy), **purple/blue** (hero tech), **yellow** (hero upgrade). Glow comes from strips, eyes, cores and weapons |
| Air | Thick orange-red smoke and fog, floating embers, lava cracks in the ground, a dark red sky |
| Post | Heavy bloom (glow spills past the edges), lens dirt, slight film grain |
| Hits | A big hit = full-screen **white flash** for 2-6 frames, then cut |
| Transitions | **TV static / scanline glitch** between scenes (fits the "TV robot" theme) |
| Camera | Low angles looking up at the robots (makes them huge), slow push-ins, shaky cam on hits |
| Dialogue | No voice acting. Lines are in the subtitle track as `[NAME]` + text. Angry lines in ALL CAPS |
| Opening | 3 s black card with a small credit line |
| Ending | Fade to TV static |

**What we fix for a Short:** the reference opens on 3 s of black. On Shorts that kills it.
We open on the hit.

---

## 2. Our version (the plan)

- **Length:** 45 s, **9:16 vertical**, 1080x1920, 30 fps (= 1,350 frames).
- **Characters (original):**
  - **VOLT** - hero robot with a CRT screen for a head, **yellow** glow.
  - **WARDEN** - enemy giant, horned, **red** glow.
  - Optional third: **ECHO**, small drone sidekick, **purple** glow.
- **Story in 6 shots:**

| # | Time | Shot | Caption |
|---|---|---|---|
| 1 | 0-3 s | WARDEN's fist slams into camera, **white flash** | - |
| 2 | 3-10 s | Low angle: VOLT stands up in the smoke, screen-face flickers on | `[VOLT] YOU MISSED.` |
| 3 | 10-18 s | WARDEN charges a red beam, embers swirl | `[WARDEN] THIS TIME YOU DON'T GET UP.` |
| 4 | 18-28 s | Beam vs. yellow shield clash, shaky cam, 2 white flashes | `[ECHO] VOLT, THE CORE!` |
| 5 | 28-38 s | VOLT's chest core powers up, punches through, explosion | `[VOLT] WOMP WOMP.` |
| 6 | 38-45 s | Wide shot: WARDEN falls into lava, glitch to TV static, title card | `TO BE CONTINUED` |

---

## 3. Tools (all free, all on this PC)

| Job | Tool |
|---|---|
| 3D scenes, robots, lighting, render | **Blender 4.x, EEVEE** (fast; bloom + volumetrics built in) |
| Robot models | Sketchfab (CC-BY / CC0 mech models) or kitbash from Poly Haven / BlendSwap parts. Check the licence. Reject low-poly or AI junk |
| Sky, smoke, lava textures | Poly Haven (CC0) via the `asset-forge` skill |
| Captions, static glitch, flashes, grade, final cut | **HyperFrames** (`npx hyperframes render`, free, local) |
| Sound (impacts, beams, static, rumble) | `earshot` skill (free); music only from a free/licensed source |

Paid things (cloud render, paid models): ask Kyle first.

---

## 4. Step by step

### Step 1 - Blender scene setup
1. New scene, **EEVEE**. Output 1080x1920, 30 fps.
2. **World:** almost black, a dark red tint (`#1a0503`). Strength 0.2.
3. **Fog:** a big cube around the set with a **Volume Scatter** shader, colour `#ff5a1f`, density 0.02-0.05. Turn on *Volumetrics* in the render settings.
4. **Ground:** rocky plane + an emission lava-crack texture (`#ff3300`, strength 5-10).
5. **Embers:** a particle system of tiny emission spheres (orange), slow rise and drift.
6. **Bloom:** in EEVEE Next use the compositor **Glare** node (Fog Glow, threshold 0.8). In older EEVEE turn on *Bloom* (intensity 0.3, radius 7).

### Step 2 - Robots
1. Import or kitbash VOLT and WARDEN. Keep the body materials **dark and rough** (base colour near black, roughness 0.6).
2. Add **emission strips** only where the glow goes: eyes, chest core, arm lines, weapon. One colour per robot (yellow / red / purple), strength 20-50.
3. Rig simply: Rigify or a basic armature. Fist, arm, head and core are all the animation you need.
4. Animate heavy: slow wind-up, fast hit, small bounce back.

### Step 3 - Camera
- Lens 24-35 mm, camera **low**, looking up.
- Slow push-in on dialogue shots.
- On every hit: 6-10 frames of camera shake (Noise modifier on the camera's location and rotation curves). Set a fixed noise *phase* so every render matches.

### Step 4 - Render
- Render each shot to a PNG sequence: `renders/shot01/####.png` and so on.
- EEVEE at this size: about 2-10 s per frame, so about 1-4 hours for all 1,350 frames.
- Run renders in the background, one shot at a time, and check the first frames before running the whole thing.

### Step 5 - Finish in HyperFrames
In a HyperFrames project:
1. Place the 6 shots in order on the timeline.
2. **White flash:** a full-white layer, opacity 1 → 0 over 3-4 frames, on every hit (shots 1, 4, 5).
3. **TV static:** a noise/scanline overlay for 6-10 frames between shots 3→4 and at the end (use the registry's glitch/CRT block: `hyperframes add` + search "glitch" / "crt").
4. **Captions:** burned in (Shorts viewers often watch muted).
   - Bold condensed font, white, black outline. Speaker name small above in that robot's glow colour.
   - Angry lines in CAPS. Each line pops in fast (scale 0.9 → 1 over 4 frames).
5. **Grade:** lift the reds and oranges, crush the blacks, add light film grain and lens dirt.
6. **Sound:** a deep boom + sub-bass hit on every white flash, beam charge whine, static crackle on transitions, low rumble bed.
7. Render: `npx hyperframes render`.

### Step 6 - Check before posting
Put our frames side by side with the reference storyboard and compare:
- [ ] Blacks as deep? Glow as strong?
- [ ] One colour per robot, nothing muddy?
- [ ] Fog and embers in every shot?
- [ ] A white flash on every big hit?
- [ ] Hook in the first second (no black opening)?
- [ ] Captions readable on a phone, muted?
- [ ] Nothing from Skibidi Toilet (names, faces, toilets, songs)?

Fix the worst gap first and render again.

---

## 5. Folder layout

```
owner/
  README.md          this guide
  blender/           .blend files, one per shot
  assets/            models and textures (with licence notes)
  renders/shotNN/    PNG sequences
  edit/              HyperFrames project (captions, flashes, static, grade)
  audio/             sound effects and music
  out/               final mp4
```
