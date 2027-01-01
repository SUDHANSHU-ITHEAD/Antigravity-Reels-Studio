"""Blender 4.0 procedural scene: SC03 — Architectural Teal Learning Hall.

Creates a monumental minimalist learning space with glowing gold horizon,
repeating architectural pillars, reflective slate floor, and slow lateral dolly.
"""
import math
import sys
from pathlib import Path
import bpy

STUDIO = Path(__file__).resolve().parent.parent.parent
BLEND_OUT = STUDIO / "PRODUCTION_PACKS" / "BLENDER_3D" / "sc03_learning_hall.blend"
FRAMES_OUT = STUDIO / "RENDERS" / "BLENDER" / "sc03_hall"


def make_mat(name, color, roughness=0.45, metallic=0.0, emission=None, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 20
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.fps = 30
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"

    world = bpy.data.worlds.new("HallWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.006, 0.018, 0.032, 1.0)
    bg.inputs["Strength"].default_value = 0.8

    m_floor = make_mat("Floor", (0.010, 0.028, 0.042, 1.0), roughness=0.18, metallic=0.35)
    m_pillar = make_mat("Pillar", (0.022, 0.058, 0.082, 1.0), roughness=0.52, metallic=0.15)
    m_gold = make_mat("GoldEmit", (0.95, 0.72, 0.35, 1.0), emission=(0.95, 0.72, 0.35, 1.0), strength=6.5)
    m_teal = make_mat("TealEmit", (0.12, 0.65, 0.60, 1.0), emission=(0.12, 0.65, 0.60, 1.0), strength=5.0)

    # Reflective floor
    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 8, 0))
    bpy.context.active_object.data.materials.append(m_floor)

    # Repeating architectural colonnade
    for i in range(9):
        y = 1.5 + i * 2.4
        for side in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 3.1, y, 2.4))
            p = bpy.context.active_object
            p.scale = (0.45, 0.45, 4.8)
            p.data.materials.append(m_pillar)
            # Thin teal accent strip on inner edge
            bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 2.86, y, 2.1))
            st = bpy.context.active_object
            st.scale = (0.03, 0.08, 3.6)
            st.data.materials.append(m_teal)

    # Overhead golden beams
    for i in range(5):
        y = 3.0 + i * 4.2
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, 4.65))
        b = bpy.context.active_object
        b.scale = (6.4, 0.14, 0.08)
        b.data.materials.append(m_gold)

    # Horizon portal ring
    bpy.ops.mesh.primitive_torus_add(major_radius=1.65, minor_radius=0.04, location=(0, 20.5, 2.0), rotation=(math.radians(90), 0, 0))
    portal = bpy.context.active_object
    portal.data.materials.append(m_gold)

    # Lights
    bpy.ops.object.light_add(type="AREA", location=(0, 18.0, 2.2))
    l1 = bpy.context.active_object
    l1.data.energy = 600
    l1.data.color = (0.95, 0.78, 0.45)
    l1.data.size = 3.5
    l1.rotation_euler = (math.radians(-90), 0, 0)

    bpy.ops.object.camera_add(location=(0.0, -1.8, 1.35), rotation=(math.radians(88), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 28
    scene.camera = cam

    scene.frame_start = 1
    scene.frame_end = 90
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.0, 5.2, 1.48)
    cam.keyframe_insert(data_path="location", frame=90)

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"[OK] Saved Blender scene: {BLEND_OUT}")

    if "--render" in sys.argv:
        FRAMES_OUT.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(FRAMES_OUT / "frame_")
        scene.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True)
        print(f"[OK] Rendered SC03 animation to {FRAMES_OUT}")


if __name__ == "__main__":
    build_scene()
