"""Save the enemy's base-colour textures as small PNGs to see where the red decals are."""
import bpy, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "look"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets", "models", "enemy_marceline_sentinel_2k.glb"))
for m in bpy.data.materials:
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    for sock in ("Base Color", "Emission Color"):
        if b and b.inputs[sock].links:
            im = b.inputs[sock].links[0].from_node.image
            c = im.copy(); c.scale(512, 512)
            c.filepath_raw = os.path.join(OUT, f"tex_{m.name}_{sock[:4]}.png"); c.file_format = 'PNG'; c.save()
            print("saved", m.name, sock, im.name)
