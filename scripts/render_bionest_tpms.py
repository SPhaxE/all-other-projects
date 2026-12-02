#!/usr/bin/env python3
"""Stage 2: 使用 Blender 4.0 Cycles 将 Stage 1 生成的 3D I-WP 极小曲面晶格枕渲染为红点年鉴级暖白棚拍大片。"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import bpy
from mathutils import Vector

OUT_DIR = Path("/tmp/bionest_3d")


def render_tpms_pillow(
    mesh_npz: Path,
    out_png: Path,
    res_x: int = 1200,
    res_y: int = 675,
    samples: int = 32,
    export_obj: Path | None = None,
) -> Path:
    data = np.load(mesh_npz)
    verts = data["verts"].astype(np.float32)
    faces = data["faces"].astype(np.int32)
    print(f"Loaded TPMS mesh: {len(verts):,} verts, {len(faces):,} tris")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.012
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.volume_bounces = 0

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Punchy"
    except Exception:
        scene.view_settings.view_transform = "Filmic"
        scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = -0.46

    # 1) Load triangle mesh into Blender directly via foreach_set
    mesh = bpy.data.meshes.new("BioNest_TPMS_Mesh")
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(faces) * 3)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 3, 3, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(len(faces), 3, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.update()

    pillow_obj = bpy.data.objects.new("BioNest_Pillow_TPMS", mesh)
    scene.collection.objects.link(pillow_obj)
    min_z = float(verts[:, 2].min())
    pillow_obj.location = (0.0, 0.0, -min_z)

    # Optional OBJ export for author reuse in KeyShot / Rhino
    if export_obj is not None:
        bpy.ops.object.select_all(action="DESELECT")
        pillow_obj.select_set(True)
        bpy.context.view_layer.objects.active = pillow_obj
        try:
            bpy.ops.wm.obj_export(filepath=str(export_obj), export_selected_objects=True)
            print(f"Exported OBJ -> {export_obj}")
        except Exception as exc:
            print(f"OBJ export skipped: {exc}")

    # 2) Sculptural matte warm bio-based keratin material (AO cavity depth + soft warm SSS)
    mat_p = bpy.data.materials.new("BioKeratin_TPMS")
    mat_p.use_nodes = True
    nt = mat_p.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 2
    ao.inputs["Distance"].default_value = 0.018
    ao.inputs["Color"].default_value = (0.96, 0.95, 0.928, 1.0)

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (0.50, 0.49, 0.472, 1.0)   # Rich warm-stone internal lattice shadow
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (0.975, 0.966, 0.946, 1.0)  # Luminous warm matte keratin surface

    nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.34
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.44
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.24
    if "Subsurface Scale" in bsdf.inputs:
        bsdf.inputs["Subsurface Scale"].default_value = 0.0024
    if "Subsurface Radius" in bsdf.inputs:
        bsdf.inputs["Subsurface Radius"].default_value = (0.96, 0.88, 0.75)
    pillow_obj.data.materials.append(mat_p)

    # 3) Seamless warm alabaster gallery studio surface (#F6F5F2 calibrated!)
    bpy.ops.mesh.primitive_plane_add(size=6.5, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "Gallery_Floor"
    mat_f = bpy.data.materials.new("Gallery_Alabaster")
    mat_f.use_nodes = True
    fbsdf = mat_f.node_tree.nodes.get("Principled BSDF")
    fbsdf.inputs["Base Color"].default_value = (0.975, 0.968, 0.950, 1.0)
    fbsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in fbsdf.inputs:
        fbsdf.inputs["Specular IOR Level"].default_value = 0.03
    floor.data.materials.append(mat_f)

    # 4) Soft luminous gallery skylight
    world = bpy.data.worlds.new("Gallery_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.98, 0.972, 0.955, 1.0)
    bg.inputs["Strength"].default_value = 0.36

    # 5) 3-point Muji / Red Dot Yearbook studio lighting
    def add_area_light(name, loc, target, energy, size_x, size_y, color=(1.0, 0.99, 0.97)):
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.shape = "RECTANGLE"
        ldata.size = size_x
        ldata.size_y = size_y
        ldata.color = color
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        scene.collection.objects.link(lobj)
        lobj.location = loc
        lobj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return lobj

    add_area_light("Key_Softbox", (-0.64, -0.44, 0.44), (0.0, 0.0, 0.03), energy=56.0, size_x=0.38, size_y=0.32, color=(1.0, 0.988, 0.964))
    add_area_light("Fill_Softbox", (0.84, -0.22, 0.56), (0.0, 0.0, 0.02), energy=26.0, size_x=0.90, size_y=0.70, color=(0.98, 0.99, 1.0))
    add_area_light("Rim_Softbox", (0.14, 0.68, 0.36), (0.0, 0.0, 0.03), energy=30.0, size_x=0.68, size_y=0.30, color=(1.0, 0.995, 0.985))

    # 6) 76mm medium-format studio camera at clean slight 3/4 elevated hero angle
    cam_data = bpy.data.cameras.new("Studio_Cam")
    cam_data.lens = 76.0
    cam_data.sensor_width = 36.0
    cam_obj = bpy.data.objects.new("Studio_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    cam_loc = Vector((-0.065, -0.70, 0.54))
    cam_target = Vector((0.0, 0.006, 0.028))
    cam_obj.location = cam_loc
    cam_obj.rotation_euler = (cam_target - cam_loc).to_track_quat("-Z", "Y").to_euler()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "bionest_tpms.blend"))

    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered TPMS BioNest Pillow -> {out_png}")
    return out_png


if __name__ == "__main__":
    mesh_p = Path(sys.argv[sys.argv.index("--mesh") + 1]) if "--mesh" in sys.argv else (OUT_DIR / "bionest_tpms_mesh.npz")
    out_p = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else (OUT_DIR / "bionest_tpms_v1.png")
    rx = int(sys.argv[sys.argv.index("--rx") + 1]) if "--rx" in sys.argv else 1200
    ry = int(sys.argv[sys.argv.index("--ry") + 1]) if "--ry" in sys.argv else 675
    smp = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 28
    obj_p = Path(sys.argv[sys.argv.index("--obj") + 1]) if "--obj" in sys.argv else None
    render_tpms_pillow(mesh_p, out_p, res_x=rx, res_y=ry, samples=smp, export_obj=obj_p)
