"""Shot 1 (2 s): the enemy's blade strike lands on the camera.
Run: blender -b --factory-startup --python-exit-code 1 -P shot01.py -- <draft|final|probe> [frames like 1,30,60]
Look targets (measured from the reference, see README section 1): ~30-50% near-black, enemy glow red
#911e23-#df3f13, dark areas red-brown #2c0e12, orange fog."""
import bpy, os, sys, math, zlib, random
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PH = os.path.expanduser(r"~\AssetForge\library\polyhaven")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "draft"
FRAMES = [int(f) for f in argv[1].split(",")] if len(argv) > 1 else None

FPS, LEN = 30, 54
SCALE = 7.0                      # enemy ~16 m tall
STRIKE = 50                      # animation sync point (the edit's white flash hits at frame 47)
ACT_START, ACT_END = 0, 96       # MSA_Anim_1 range (probe decides the slice actually used)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1,)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, LEN
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = (1080, 1920)
sc.render.resolution_percentage = 100 if MODE == "final" else 50
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
ee = sc.eevee
ee.taa_render_samples = 64 if MODE == "final" else 16
ee.volumetric_tile_size = '4' if MODE == "final" else '8'
ee.volumetric_samples = 96 if MODE == "final" else 48
ee.volumetric_end = 120
ee.use_volumetric_shadows = True
sc.render.use_motion_blur = MODE == "final"
sc.render.motion_blur_shutter = 0.25

# ---------- enemy ----------
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "enemy_marceline_sentinel_2k.glb"))
ico = sc.objects.get("Icosphere")          # empty bounds sphere shipped in the file
if ico:
    bpy.data.objects.remove(ico)
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
root = arm.parent or arm
while root.parent:
    root = root.parent
root.scale = (SCALE,) * 3
root.location = (0, 0, SCALE * 1.0)       # model min z is -1.0 -> feet on the ground

act = bpy.data.actions["MSA_Anim_1"]
arm.animation_data.action = act

if MODE == "probe":
    for f in range(ACT_START, ACT_END + 1, 4):
        sc.frame_set(f)
        out = []
        for b in ("MechPalmL_020", "MechPalmR_033"):
            p = arm.matrix_world @ arm.pose.bones[b].head
            out.append(f"{b[4:9]} y={p.y:6.1f} z={p.z:5.1f}")
        print("PROBE", f, *out)
    sys.exit(0)

# retime: play the slice ACT_A..ACT_B of the action over frames 1..STRIKE+10
ACT_A, ACT_B = float(os.environ.get("ACT_A", 20)), float(os.environ.get("ACT_B", 53))
arm.animation_data.action = None
tr = arm.animation_data.nla_tracks.new()
st = tr.strips.new("attack", 1, act)
st.action_frame_start, st.action_frame_end = ACT_A, ACT_B
st.frame_start, st.frame_end = 1, STRIKE + 2
st.extrapolation = 'HOLD'

# feet on the ground: drop the rig so its lowest vertex at frame 1 touches z=0
sc.frame_set(1)
dg = bpy.context.evaluated_depsgraph_get()
low = min((o.evaluated_get(dg).matrix_world @ v.co).z for o in sc.objects if o.type == 'MESH'
          for v in o.evaluated_get(dg).to_mesh().vertices)
root.location.z -= low
# lunge: the whole body drives forward into the strike
for f, y in ((1, 0.0), (28, 0.0), (STRIKE, -float(os.environ.get("LUNGE", 5)))):
    root.location.y = y; root.keyframe_insert("location", index=1, frame=f)

# glow: only the red markings already painted on the model emit (data-driven, no invented strips)
GLOW = srgb("#df3f13")
for m in bpy.data.materials:
    if not m.node_tree:
        continue
    N, L = m.node_tree.nodes, m.node_tree.links.new
    bsdf = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None)
    tex = bsdf and bsdf.inputs["Base Color"].links and bsdf.inputs["Base Color"].links[0].from_node
    if not tex:
        continue
    # Painted text decals ("DO OR DIE", a smiley) must NOT glow. Glow only:
    #  PrimaryMAT: the head emblem (top-left UV island), LightMetalMAT: the bright blade edges.
    mask = N.new("ShaderNodeMapRange"); mask.inputs[4].default_value = 0.0
    if m.name == "PrimaryMAT":
        sep = N.new("ShaderNodeSeparateColor"); L(tex.outputs["Color"], sep.inputs[0])
        mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; L(sep.outputs[1], mx.inputs[0]); L(sep.outputs[2], mx.inputs[1])
        red = N.new("ShaderNodeMath"); red.operation = 'SUBTRACT'; L(sep.outputs[0], red.inputs[0]); L(mx.outputs[0], red.inputs[1])
        uv = N.new("ShaderNodeUVMap"); us = N.new("ShaderNodeSeparateXYZ"); L(uv.outputs[0], us.inputs[0])
        inu = N.new("ShaderNodeMath"); inu.operation = 'LESS_THAN'; inu.inputs[1].default_value = 0.16; L(us.outputs[0], inu.inputs[0])
        inv = N.new("ShaderNodeMath"); inv.operation = 'GREATER_THAN'; inv.inputs[1].default_value = 0.72; L(us.outputs[1], inv.inputs[0])
        box = N.new("ShaderNodeMath"); box.operation = 'MULTIPLY'; L(inu.outputs[0], box.inputs[0]); L(inv.outputs[0], box.inputs[1])
        red2 = N.new("ShaderNodeMath"); red2.operation = 'MULTIPLY'; L(red.outputs[0], red2.inputs[0]); L(box.outputs[0], red2.inputs[1])
        mask.inputs[1].default_value, mask.inputs[2].default_value = 0.08, 0.25
        mask.inputs[4].default_value = 40.0
        L(red2.outputs[0], mask.inputs[0])
    elif m.name == "LightMetalMAT":
        bw = N.new("ShaderNodeRGBToBW"); L(tex.outputs["Color"], bw.inputs[0])
        mask.inputs[1].default_value, mask.inputs[2].default_value = 0.72, 0.9
        mask.inputs[4].default_value = float(os.environ.get("BLADE", 12.0))
        L(bw.outputs[0], mask.inputs[0])
    L(mask.outputs[0], bsdf.inputs["Emission Strength"])
    bsdf.inputs["Emission Color"].default_value = GLOW
    # darken the body so it reads as a silhouette in the fog
    mul = N.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 1.0
    L(tex.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (0.35, 0.3, 0.3, 1)
    L(mul.outputs[2], bsdf.inputs["Base Color"])


# ---------- ground ----------
def img(path, cs='Non-Color'):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = cs; return i

bpy.ops.mesh.primitive_plane_add(size=400)
ground = bpy.context.active_object
gm = bpy.data.materials.new("ground"); gm.use_nodes = True; ground.data.materials.append(gm)
N, L = gm.node_tree.nodes, gm.node_tree.links.new
b = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (40, 40, 1)
L(tc.outputs["UV"], mp.inputs[0])
gb = f"{PH}\\burned_ground_01\\maps\\burned_ground_01_"
cr = f"{PH}\\cracked_red_ground\\maps\\cracked_red_ground_"
def tx(p, cs='Non-Color', scale=None):
    t = N.new("ShaderNodeTexImage"); t.image = img(p, cs)
    if scale:
        m2 = N.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value = scale; L(tc.outputs["UV"], m2.inputs[0]); L(m2.outputs[0], t.inputs[0])
    else:
        L(mp.outputs[0], t.inputs[0])
    return t
dif = tx(gb + "diff_2k.jpg", 'sRGB'); rough = tx(gb + "rough_2k.jpg"); nor = tx(gb + "nor_gl_2k.jpg")
nm = N.new("ShaderNodeNormalMap"); L(nor.outputs[0], nm.inputs["Color"]); L(nm.outputs[0], b.inputs["Normal"])
dk = N.new("ShaderNodeMix"); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs[0].default_value = 1
L(dif.outputs[0], dk.inputs[6]); dk.inputs[7].default_value = (0.25, 0.18, 0.16, 1); L(dk.outputs[2], b.inputs["Base Color"])
# ash ground is matte: the raw map read as wet orange plastic under the back light
rr = N.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.75; rr.inputs[4].default_value = 1.0
L(rough.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs["Roughness"])
b.inputs["Specular IOR Level"].default_value = 0.2
# lava: emission in the deepest cracks of cracked_red_ground, tiled larger so cracks read as fissures
disp = tx(cr + "disp_2k.jpg", scale=(30, 30, 1))
lava = N.new("ShaderNodeMapRange"); lava.inputs[1].default_value = 0.0; lava.inputs[2].default_value = float(os.environ.get("LAVA_T", 0.26))
lava.inputs[3].default_value = 10.0; lava.inputs[4].default_value = 0.0; L(disp.outputs[0], lava.inputs[0])
L(lava.outputs[0], b.inputs["Emission Strength"]); b.inputs["Emission Color"].default_value = srgb("#ff3a00")

# ---------- far cliffs: real Poly Haven scans as dark silhouettes in the fog (depth layers) ----------
CLIFFS = [("namaqualand_cliff_01", (-70, 95, 0), 25, 9.0), ("coastal_cliff_04", (55, 120, 0), -40, 7.0),
          ("namaqualand_cliff_01", (10, 170, 0), 200, 14.0)]
for i, (cid, loc, rot, s) in enumerate(CLIFFS):
    bf = next(f for f in (f"{PH}\\{cid}\\{cid}_1k.blend", f"{PH}\\{cid}\\{cid}_2k.blend") if os.path.exists(f))
    with bpy.data.libraries.load(bf, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    meshes = [o for o in dst.objects if o and o.type == 'MESH']
    best = max(meshes, key=lambda o: len(o.data.vertices))   # the file ships LOD copies: keep the full one
    for o in [best]:
        if True:
            sc.collection.objects.link(o)
            o.location, o.rotation_euler, o.scale = loc, (0, 0, math.radians(rot)), (s, s, s)
            print("cliff", cid, "dims", tuple(round(d, 1) for d in o.dimensions))

# ---------- air ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
wN, wL = w.node_tree.nodes, w.node_tree.links.new
env = wN.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}\\kloppenheim_07_puresky\\kloppenheim_07_puresky_2k.hdr")
tint = wN.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1
wL(env.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = srgb("#ff5a2a")
wL(tint.outputs[2], wN["Background"].inputs[0]); wN["Background"].inputs[1].default_value = 0.02

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 30, 30)); fog = bpy.context.active_object
fog.scale = (160, 160, 60); fog.name = "fog"
fm = bpy.data.materials.new("fog"); fm.use_nodes = True; fog.data.materials.append(fm)
fN = fm.node_tree.nodes; fN.remove(fN["Principled BSDF"])
pv = fN.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = srgb("#8a3a1e")
pv.inputs["Density"].default_value = float(os.environ.get("FOG", 0.012)); pv.inputs["Anisotropy"].default_value = 0.4
# billowing smoke: density varies with slow-drifting 4D noise in world space (the reference smoke is lumpy, not a flat haze)
fL = fm.node_tree.links.new
co = fN.new("ShaderNodeTexCoord"); nz = fN.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
nz.inputs["Scale"].default_value = 0.04; nz.inputs["Detail"].default_value = 4; nz.inputs["Roughness"].default_value = 0.6
fL(co.outputs["Object"], nz.inputs["Vector"])
nz.inputs["Scale"].default_value = 0.04 * 160  # object coords of the 160 m cube run -1..1
dw = nz.inputs["W"].driver_add("default_value"); dw.driver.expression = "frame * 0.004"
cr2 = fN.new("ShaderNodeMapRange"); cr2.inputs[1].default_value = 0.35; cr2.inputs[2].default_value = 0.7
cr2.inputs[3].default_value = 0.2 * pv.inputs["Density"].default_value; cr2.inputs[4].default_value = 2.2 * pv.inputs["Density"].default_value
fL(nz.outputs["Fac"], cr2.inputs[0]); fL(cr2.outputs[0], pv.inputs["Density"])
fm.node_tree.links.new(pv.outputs[0], fN["Material Output"].inputs["Volume"])

# lights: fire glow from far behind (silhouette + lit fog), lava bounce from below, red rim
def light(name, kind, loc, col, energy, size=1.0, shadow=True):
    l = bpy.data.lights.new(name, kind); l.color = srgb(col)[:3]; l.energy = energy; l.use_shadow = shadow
    if kind == 'AREA':
        l.size = size
    o = bpy.data.objects.new(name, l); o.location = loc; sc.collection.objects.link(o); return o
back = light("fire_back", 'POINT', (6, 60, 8), "#ff5a1f", float(os.environ.get("BACK", 3e5)), shadow=False); back.data.shadow_soft_size = 12
rim = light("rim", 'POINT', (-14, 22, 26), "#ff3a1a", float(os.environ.get("RIM", 2e4)), shadow=False)
rim.data.shadow_soft_size = 6   # a point, not an area light: the area light showed as a box in the fog
for i, x in enumerate((-12, 9, -3, 15)):
    light(f"lava{i}", 'POINT', (x, -4 + 9 * i, 1.5), "#ff4a10", 1.5e3, shadow=False)

# embers: rising specks
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.03, location=(0, 0, -50)); speck = bpy.context.active_object
em = bpy.data.materials.new("ember"); em.use_nodes = True; speck.data.materials.append(em)
eb = em.node_tree.nodes["Principled BSDF"]; eb.inputs["Emission Color"].default_value = srgb("#ff7a20"); eb.inputs["Emission Strength"].default_value = 60
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 12, 0.2)); src = bpy.context.active_object
src.scale = (40, 40, 1); src.name = "ember_src"
ps = src.modifiers.new("embers", 'PARTICLE_SYSTEM').particle_system.settings
ps.count, ps.frame_start, ps.frame_end, ps.lifetime = 450, -120, LEN, 200
ps.normal_factor, ps.factor_random = 0.6, 0.4
ps.effector_weights.gravity = -0.04
ps.brownian_factor = 0.6
ps.render_type, ps.instance_object = 'OBJECT', speck
ps.particle_size, ps.size_random = 1.0, 0.8
src.show_instancer_for_render = False
random.seed(zlib.crc32(b"shot01"))

# ---------- camera ----------
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 24
cam.data.dof.use_dof = MODE == "final"
cam.data.dof.aperture_fstop = 2.8
# Track the striking blade: sample the left palm per frame, aim drifts from the body to the palm,
# and the camera ends just below/in front of where the blade lands, so the blade comes into the lens.
palm = {}
for f in range(1, LEN + 1):
    sc.frame_set(f)
    palm[f] = arm.matrix_world @ arm.pose.bones["MechPalmL_020"].head
PS = palm[STRIKE]
BODY = Vector((0, 0, SCALE * 1.3))
P0 = Vector((-2.0, -27, 1.2))
P1 = Vector((PS.x - 1.0, PS.y - float(os.environ.get("CAM_BACK", 12)), max(1.5, PS.z - float(os.environ.get("CAM_DROP", 9)))))
P1 = P0.lerp(P1, 0.4)   # move only part of the way: the full 15 m swoop smeared every frame under motion blur
print("STRIKE palm", tuple(round(v, 1) for v in PS), "camera end", tuple(round(v, 1) for v in P1))
for f in range(1, LEN + 1):
    t = min(1, (f - 1) / (STRIKE - 1)); e = t * t * (3 - 2 * t)
    p = P0.lerp(P1, e)                       # stays low most of the shot, rises into the strike
    w = min(1, max(0, (f - 34) / (STRIKE - 34)))
    AIM = BODY.lerp(palm[min(f + 2, LEN)], w * w)  # look slightly ahead of the blade
    k = max(0.0, 1 - abs(f - STRIKE) / 8) if f >= STRIKE - 3 else 0.0        # impact shake
    rng = random.Random(zlib.crc32(f"shake{f}".encode()))
    p += Vector((rng.uniform(-1, 1), 0, rng.uniform(-1, 1))) * 0.15 * k
    cam.location = p
    cam.rotation_euler = (AIM - p).to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler.y += rng.uniform(-1, 1) * 0.04 * k
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.dof.focus_distance = (Vector((0, 0, 0)) - p).length

# ---------- bloom (Blender 5.2 compositor, same pattern as AssetForge look.py) ----------
ng = bpy.data.node_groups.new("look", "CompositorNodeTree")
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
rl = ng.nodes.new("CompositorNodeRLayers")
g = ng.nodes.new("CompositorNodeGlare"); g.inputs["Type"].default_value = "Fog Glow"
g.inputs["Threshold"].default_value = 0.6; g.inputs["Strength"].default_value = 0.6; g.inputs["Size"].default_value = 0.8
out = ng.nodes.new("NodeGroupOutput")
ng.links.new(rl.outputs["Image"], g.inputs["Image"]); ng.links.new(g.outputs["Image"], out.inputs[0])
sc.compositing_node_group = ng; sc.render.use_compositing = True

# ---------- render ----------
OUTDIR = os.path.join(ROOT, "renders", "shot01" if MODE == "final" else "shot01_draft")
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "blender", "shot01.blend"))
if FRAMES:
    for f in FRAMES:
        sc.frame_set(f); sc.render.filepath = os.path.join(OUTDIR, f"f_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = os.path.join(OUTDIR, "f_")
    sc.render.use_overwrite, sc.render.use_placeholder = False, True
    bpy.ops.render.render(animation=True)
