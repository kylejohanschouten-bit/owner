"""Quick look at the enemy: 3 angles x 2 animation frames, small EEVEE stills, plain grey studio."""
import bpy, os, math, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "look")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "enemy_marceline_sentinel_2k.glb"))
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 480, 480
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
arm = next(o for o in sc.objects if o.type == 'ARMATURE')
ico = sc.objects.get("Icosphere")
print("icosphere material:", [s.material.name for s in ico.material_slots] if ico else None, "hidden:", ico.hide_render if ico else None)
for act in [a.name for a in bpy.data.actions]:
    arm.animation_data.action = bpy.data.actions[act]
    fr = bpy.data.actions[act].frame_range
    for t in (0.0, 0.5):
        sc.frame_set(int(fr[0] + (fr[1] - fr[0]) * t))
        for ang in (0, 90, 200):
            a = math.radians(ang)
            cam.location = (math.sin(a) * -6, math.cos(a) * -6, 1.0)
            cam.rotation_euler = (math.radians(85), 0, a + math.pi)
            # glTF is Y-up converted to Z-up; aim roughly at the centre
            d = -cam.location
            cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(OUT, f"enemy_{act}_{int(t*100)}_{ang}.png")
            bpy.ops.render.render(write_still=True)
