"""Print size, parts, materials and animations of the two robots (no render)."""
import bpy, mathutils, os, sys
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "models")

def bounds(objs):
    pts = [o.matrix_world @ mathutils.Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)])
    hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

for f in ("hero_yellow_heavy_robot_4k.glb", "enemy_marceline_sentinel_2k.glb"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(M, f))
    objs = list(bpy.context.scene.objects)
    lo, hi = bounds(objs)
    print("\n==", f)
    print("size m (x,y,z):", [round(v, 2) for v in hi - lo], "min", [round(v, 2) for v in lo])
    meshes = [o for o in objs if o.type == 'MESH']
    print("meshes", len(meshes), "armatures", [o.name for o in objs if o.type == 'ARMATURE'])
    for m in bpy.data.materials:
        print(" mat", m.name, [n.image.name + f" {n.image.size[0]}px" for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image] if m.node_tree else '')
    for a in bpy.data.actions:
        print(" action", a.name, a.frame_range[:])
    arm = next((o for o in objs if o.type == 'ARMATURE'), None)
    if arm:
        print(" bones", len(arm.data.bones), [b.name for b in arm.data.bones][:40])
    # biggest parts by bbox volume, with height centre, to find arms/fists
    def info(o):
        lo, hi = bounds([o]); d = hi - lo
        return (d.x * d.y * d.z, o.name, [round(v, 2) for v in (lo + hi) / 2], [round(v, 2) for v in d])
    for v, n, c, d in sorted(map(info, meshes), reverse=True)[:25]:
        print("  part", n[:40], "centre", c, "size", d)
