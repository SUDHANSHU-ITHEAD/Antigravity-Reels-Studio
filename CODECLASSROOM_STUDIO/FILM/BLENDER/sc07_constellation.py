"""Blender 4.0 procedural scene: SC07 — Digital Network Constellation.

Shows the central glowing Python pillar node connected to a wider orbital
constellation of future CodeClassroom disciplines as the camera pulls back.
"""
import math
import sys
from pathlib import Path
import bpy

STUDIO = Path(__file__).resolve().parent.parent.parent
BLEND_OUT = STUDIO / "PRODUCTION_PACKS" / "BLENDER_3D" / "sc07_constellation.blend"
FRAMES_OUT = STUDIO / "RENDERS" / "BLENDER" / "sc07_constellation"


def make_mat(name, color, roughness=0.35, metallic=0.2, emission=None, strength=1.0):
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
    scene.cycles.max_bounces = 3
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.fps = 30
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"

    world = bpy.data.worlds.new("SpaceWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.005, 0.015, 0.028, 1.0)
    bg.inputs["Strength"].default_value = 0.7

    m_gold = make_mat("GoldCore", (0.95, 0.74, 0.36, 1.0), roughness=0.2, metallic=0.85, emission=(0.95, 0.74, 0.36, 1.0), strength=5.0)
    m_teal = make_mat("TealNode", (0.12, 0.65, 0.60, 1.0), roughness=0.25, metallic=0.5, emission=(0.12, 0.65, 0.60, 1.0), strength=4.2)
    m_ring = make_mat("OrbitRing", (0.35, 0.45, 0.52, 1.0), roughness=0.3, metallic=0.9)

    # Central flagship hero node (Python)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.48, location=(0, 0, 0))
    core = bpy.context.active_object
    core.data.materials.append(m_gold)

    # Orbital rings
    for i, r in enumerate([1.8, 2.7, 3.6]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r, minor_radius=0.018,
            location=(0, 0, 0),
            rotation=(math.radians(72 + i * 14), math.radians(i * 22), 0),
        )
        ring = bpy.context.active_object
        ring.data.materials.append(m_ring if i != 1 else m_teal)
        ring.keyframe_insert(data_path="rotation_euler", frame=1)
        ring.rotation_euler.z += math.radians(40 if i % 2 == 0 else -30)
        ring.keyframe_insert(data_path="rotation_euler", frame=90)

    # Satellite pillar nodes (Data, Web, AI, CS, Career)
    coords = [
        (1.85, 0.4, 0.55),
        (-1.95, -0.35, 0.75),
        (0.55, 1.65, -0.85),
        (-0.85, -1.75, -0.65),
        (2.45, -0.85, -0.55),
        (-2.65, 0.65, 0.15),
    ]
    for c in coords:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.22, location=c)
        n = bpy.context.active_object
        n.data.materials.append(m_teal)
        # Connector rod from origin to satellite
        bpy.ops.curve.primitive_bezier_curve_add(location=(0, 0, 0))
        curve = bpy.context.active_object
        curve.data.bevel_depth = 0.012
        pts = curve.data.splines[0].bezier_points
        pts[0].co = (0, 0, 0)
        pts[1].co = c
        curve.data.materials.append(m_gold)

    # Camera pulls gently back and orbits slightly
    bpy.ops.object.camera_add(location=(0.0, -3.2, 0.9), rotation=(math.radians(74), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 35
    scene.camera = cam

    scene.frame_start = 1
    scene.frame_end = 90
    cam.keyframe_insert(data_path="location", frame=1)
    cam.keyframe_insert(data_path="rotation_euler", frame=1)
    cam.location = (1.8, -6.2, 1.65)
    cam.rotation_euler = (math.radians(75), 0, math.radians(16))
    cam.keyframe_insert(data_path="location", frame=90)
    cam.keyframe_insert(data_path="rotation_euler", frame=90)

    BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"[OK] Saved Blender scene: {BLEND_OUT}")

    if "--render" in sys.argv:
        FRAMES_OUT.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(FRAMES_OUT / "frame_")
        scene.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True)
        print(f"[OK] Rendered SC07 animation to {FRAMES_OUT}")


if __name__ == "__main__":
    build_scene()
