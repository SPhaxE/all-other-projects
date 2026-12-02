#!/usr/bin/env python3
"""Blender 4.0 Cycles 渲染双层复合 BioNest Pillow（曲率流线四瓣封闭外壳 + 3D I-WP 极小曲面内填充）。

同时支持：
- mode == 'quadflow': 对 hybrid_shell.npz 运行 QuadriFlow 主曲率全四边形重拓扑，输出 hybrid_quadflow.npz
- mode == 'render': 同时载入最外层四瓣封闭表皮 + 内部 I-WP 极小曲面填充核，用暖白半透角蛋白 SSS + AO 棚拍渲染
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import bpy
from mathutils import Vector

OUT_DIR = Path("/tmp/bionest_3d")


def load_tri_mesh(name: str, npz_path: Path) -> bpy.types.Object:
    d = np.load(npz_path)
    verts = d["verts"].astype(np.float32)
    faces = d["faces"].astype(np.int32)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(len(faces) * 3)
    mesh.loops.foreach_set("vertex_index", faces.ravel())
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 3, 3, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(len(faces), 3, dtype=np.int32))
    mesh.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def run_quadflow(target_faces: int = 1100):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj = load_tri_mesh("Shell", OUT_DIR / "hybrid_shell.npz")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    res = bpy.ops.object.quadriflow_remesh(
        use_mesh_symmetry=True,
        use_preserve_sharp=False,
        use_preserve_boundary=False,
        smooth_normals=True,
        mode="FACES",
        target_faces=target_faces,
    )
    qv = np.array([list(vt.co) for vt in obj.data.vertices], dtype=np.float32)
    qf = np.array([list(p.vertices) for p in obj.data.polygons if len(p.vertices) == 4], dtype=np.int32)
    non_q = sum(1 for p in obj.data.polygons if len(p.vertices) != 4)
    out = OUT_DIR / "hybrid_quadflow.npz"
    np.savez(out, verts=qv, quads=qf)
    print(f"QuadriFlow {res}: {len(qv)} verts, {len(qf)} quads (non-quad: {non_q}) -> {out}")


def run_render(out_png: Path, rx: int = 1280, ry: int = 720, samples: int = 36):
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

    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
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

    # Load both outer sealed 4-lobed clover skin + inner volumetric I-WP TPMS core
    skin_obj = load_tri_mesh("BioNest_Outer_Clover", OUT_DIR / "hybrid_outer_skin.npz")
    core_obj = load_tri_mesh("BioNest_Inner_TPMS", OUT_DIR / "hybrid_inner_core.npz")

    # Compute combined lowest z to rest cleanly on z=0 gallery floor
    skin_d = np.load(OUT_DIR / "hybrid_outer_skin.npz")
    min_z = float(skin_d["verts"][:, 2].min())
    skin_obj.location = (0.0, 0.0, -min_z)
    core_obj.location = (0.0, 0.0, -min_z)

    # Shared tactile bio-keratin material with AO depth differentiation:
    # outer clover stays crisp luminous ivory, recessed TPMS core naturally falls into soft warm-stone shadow depth!
    def make_keratin_mat(name: str, ao_dark: tuple[float, float, float], bright: tuple[float, float, float]):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.samples = 2
        ao.inputs["Distance"].default_value = 0.018
        ao.inputs["Color"].default_value = (*bright, 1.0)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.06
        ramp.color_ramp.elements[0].color = (*ao_dark, 1.0)
        ramp.color_ramp.elements[1].position = 0.80
        ramp.color_ramp.elements[1].color = (*bright, 1.0)
        nt.links.new(ao.outputs["AO"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.34
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.44
        if "Subsurface Weight" in bsdf.inputs:
            bsdf.inputs["Subsurface Weight"].default_value = 0.24
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.0022
        if "Subsurface Radius" in bsdf.inputs:
            bsdf.inputs["Subsurface Radius"].default_value = (0.96, 0.88, 0.75)
        return mat

    mat_outer = make_keratin_mat("BioKeratin_Outer", (0.58, 0.568, 0.548), (0.975, 0.966, 0.946))
    mat_inner = make_keratin_mat("BioKeratin_Inner", (0.46, 0.450, 0.434), (0.905, 0.896, 0.876))
    skin_obj.data.materials.append(mat_outer)
    core_obj.data.materials.append(mat_inner)

    # Seamless warm alabaster gallery studio floor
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

    world = bpy.data.worlds.new("Gallery_World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.98, 0.972, 0.955, 1.0)
    bg.inputs["Strength"].default_value = 0.36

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

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "bionest_hybrid.blend"))
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered Hybrid BioNest Pillow -> {out_png}")


if __name__ == "__main__":
    mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "render"
    if mode == "quadflow":
        tf = int(sys.argv[sys.argv.index("--faces") + 1]) if "--faces" in sys.argv else 1100
        run_quadflow(target_faces=tf)
    else:
        out_p = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else (OUT_DIR / "bionest_hybrid_v1.png")
        rx = int(sys.argv[sys.argv.index("--rx") + 1]) if "--rx" in sys.argv else 1280
        ry = int(sys.argv[sys.argv.index("--ry") + 1]) if "--ry" in sys.argv else 720
        smp = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 36
        run_render(out_p, rx=rx, ry=ry, samples=smp)
