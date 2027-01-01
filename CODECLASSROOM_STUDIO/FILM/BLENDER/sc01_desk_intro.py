"""Blender 4.0 procedural scene: SC01 — Minimalist Night Study Desk Intro.

Saves editable .blend to PRODUCTION_PACKS/BLENDER_3D/sc01_desk_intro.blend
and renders animated camera dolly PNG frames when run with --render.
"""
import math
import sys
from pathlib import Path
import bpy

STUDIO = Path(__file__).resolve().parent.parent.parent
BLEND_OUT = STUDIO / "PRODUCTION_PACKS" / "BLENDER_3D" / "sc01_desk_intro.blend"
FRAMES_OUT = STUDIO / "RENDERS" / "BLENDER" / "sc01_desk"

NAVY = (0.008, 0.025, 0.044, 1.0)     # #142B3A linear approx
TEAL = (0.020, 0.275, 0.250, 1.0)     # #278F88 linear approx
GOLD = (0.680, 0.480, 0.190, 1.0)     # #D8B879 linear approx
SLATE = (0.115, 0.175, 0.220, 1.0)    # #607581 linear approx
DARK_METAL = (0.035, 0.055, 0.072, 1.0)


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


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = 0.35

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.005, 0.015, 0.028, 1.0)
    bg.inputs["Strength"].default_value = 0.7
    return scene


def build_scene():
    scene = reset_scene()

    m_desk = make_mat("DeskMat", (0.025, 0.042, 0.056, 1.0), roughness=0.38, metallic=0.15)
    m_wall = make_mat("WallMat", NAVY, roughness=0.85)
    m_laptop = make_mat("LaptopMat", DARK_METAL, roughness=0.32, metallic=0.75)
    m_screen = make_mat("ScreenEmit", TEAL, roughness=0.1, emission=(0.08, 0.45, 0.44, 1.0), strength=4.2)
    m_gold = make_mat("GoldMat", GOLD, roughness=0.25, metallic=0.92)
    m_lamp_glow = make_mat("LampGlow", GOLD, roughness=0.1, emission=(0.95, 0.72, 0.35, 1.0), strength=8.5)
    m_book = make_mat("BookMat", SLATE, roughness=0.65)
    m_book2 = make_mat("Book2Mat", (0.02, 0.14, 0.15, 1.0), roughness=0.60)
    m_mug = make_mat("MugMat", (0.72, 0.70, 0.65, 1.0), roughness=0.35)

    # Desk surface
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.05))
    desk = bpy.context.active_object
    desk.scale = (6.0, 2.8, 0.1)
    desk.data.materials.append(m_desk)

    # Back wall
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 2.2, 2.5), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.active_object
    wall.data.materials.append(m_wall)

    # Architectural horizontal gold trim bar on wall
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2.16, 1.25))
    trim = bpy.context.active_object
    trim.scale = (8.0, 0.02, 0.015)
    trim.data.materials.append(m_gold)

    # Laptop base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.05, 0.02))
    lbase = bpy.context.active_object
    lbase.scale = (0.78, 0.52, 0.035)
    lbase.data.materials.append(m_laptop)

    # Laptop lid
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.32, 0.25), rotation=(math.radians(-105), 0, 0))
    llid = bpy.context.active_object
    llid.scale = (0.78, 0.50, 0.022)
    llid.data.materials.append(m_laptop)

    # Glowing laptop screen plane
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.305, 0.25), rotation=(math.radians(75), 0, 0))
    scr = bpy.context.active_object
    scr.scale = (0.70, 0.43, 1.0)
    scr.data.materials.append(m_screen)

    # Desk lamp on left
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=0.04, location=(-0.95, 0.25, 0.02))
    bpy.context.active_object.data.materials.append(m_laptop)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.85, location=(-0.95, 0.25, 0.44), rotation=(0, math.radians(18), 0))
    bpy.context.active_object.data.materials.append(m_gold)
    bpy.ops.mesh.primitive_cone_add(radius1=0.18, radius2=0.06, depth=0.18, location=(-0.78, 0.22, 0.84), rotation=(math.radians(12), math.radians(-35), 0))
    bpy.context.active_object.data.materials.append(m_laptop)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(-0.74, 0.22, 0.78))
    bpy.context.active_object.data.materials.append(m_lamp_glow)

    # Books stack on right
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.88, 0.22, 0.04), rotation=(0, 0, math.radians(-10)))
    b1 = bpy.context.active_object
    b1.scale = (0.48, 0.34, 0.075)
    b1.data.materials.append(m_book)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.86, 0.20, 0.11), rotation=(0, 0, math.radians(4)))
    b2 = bpy.context.active_object
    b2.scale = (0.42, 0.30, 0.06)
    b2.data.materials.append(m_book2)

    # Ceramic mug
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.16, location=(0.56, -0.18, 0.08))
    bpy.context.active_object.data.materials.append(m_mug)

    # Floating subtle logic rings behind desk
    for i, r in enumerate([1.2, 1.65, 2.15]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r, minor_radius=0.008,
            location=(0, 1.35, 0.85),
            rotation=(math.radians(78 + i * 3), math.radians(i * 12), 0),
        )
        ring = bpy.context.active_object
        ring.data.materials.append(m_gold if i == 1 else m_screen)
        ring.rotation_euler.z = 0
        ring.keyframe_insert(data_path="rotation_euler", frame=1)
        ring.rotation_euler.z = math.radians(28 if i % 2 == 0 else -22)
        ring.keyframe_insert(data_path="rotation_euler", frame=90)

    # Lighting
    # Warm key spot from desk lamp
    bpy.ops.object.light_add(type="SPOT", location=(-0.72, 0.18, 0.78))
    spot = bpy.context.active_object
    spot.data.energy = 110
    spot.data.color = (1.0, 0.82, 0.52)
    spot.data.spot_size = math.radians(78)
    spot.data.spot_blend = 0.65
    spot.rotation_euler = (math.radians(25), math.radians(-38), 0)

    # Teal rim area light behind laptop
    bpy.ops.object.light_add(type="AREA", location=(0.9, 1.5, 1.8))
    rim = bpy.context.active_object
    rim.data.energy = 85
    rim.data.color = (0.18, 0.78, 0.75)
    rim.data.size = 2.4
    rim.rotation_euler = (math.radians(-48), math.radians(15), math.radians(155))

    # Subtle fill light
    bpy.ops.object.light_add(type="AREA", location=(-1.8, -1.8, 1.6))
    fill = bpy.context.active_object
    fill.data.energy = 28
    fill.data.color = (0.55, 0.70, 0.82)
    fill.data.size = 2.0
    fill.rotation_euler = (math.radians(52), 0, math.radians(-38))

    # Animated Camera Dolly
    bpy.ops.object.camera_add(location=(-0.55, -2.55, 0.78), rotation=(math.radians(76), 0, math.radians(-11)))
    cam = bpy.context.active_object
    cam.data.lens = 38
    scene.camera = cam

    scene.frame_start = 1
    scene.frame_end = 90
    cam.keyframe_insert(data_path="location", frame=1)
    cam.keyframe_insert(data_path="rotation_euler", frame=1)

    cam.location = (0.0, -1.18, 0.42)
    cam.rotation_euler = (math.radians(82), 0, 0)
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
        print(f"[OK] Rendered SC01 animation to {FRAMES_OUT}")


if __name__ == "__main__":
    build_scene()
