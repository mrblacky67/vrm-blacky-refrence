#!/usr/bin/env python3
"""
Headless Blender Studio Preview Renderer for README Visual Reference Gallery.

Renders clean, bright, properly textured front-3/4 anime character showcases (560x720 JPEG)
into references/previews/ so GitHub visitors and AI agents can immediately see the
3D models in the repository README.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import vrm_assets  # noqa: E402

BLENDER_RENDER_PY = r'''
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

def pick_diffuse_texture(mat_name: str, tex_dir: Path, is_genshin: bool):
    if not tex_dir.exists():
        return None
    pngs = sorted(tex_dir.glob("*.png"))
    if not pngs:
        return None
    mlow = mat_name.lower()

    def score(p: Path) -> int:
        n = p.name.lower()
        if any(bad in n for bad in ("lightmap", "normal", "ramp", "metal", "shadow", "mask", "_n.", "_p.", "_hn.", "_st.", "_rs.", "_rd.", "lut", "noise", "emotion")):
            return -200
        s = 0
        if "diffuse" in n or n.endswith("_d.png"):
            s += 25
        if is_genshin:
            if "effect" in n and "effect" not in mlow:
                return -200
            if ("face" in mlow or "eye" in mlow or "brow" in mlow) and "face_diffuse" in n:
                return 120
            if "hair" in mlow and "tex_hair_diffuse" in n:
                return 125
            if "hair" in mlow and "hair_diffuse" in n:
                return 115
            if ("dress" in mlow or "cloak" in mlow or "skirt" in mlow) and ("dress_diffuse" in n or "body_diffuse" in n):
                return 110 if "dress_diffuse" in n else 95
            if "body" in mlow and "body_diffuse" in n:
                return 120
            if "body_diffuse" in n:
                s += 10
        else:
            for kw, keys in [
                ("面", ("face_01_d", "face_00")),
                ("肌", ("body_01_d", "body_00")),
                ("目hl", ("iris_00_d", "face_01_d")),
                ("目白", ("face_01_d",)),
                ("目", ("iris_00_d", "iris")),
                ("睫眉", ("face_01_d",)),
                ("口内", ("face_01_d",)),
                ("发alpha", ("hair_02_d",)),
                ("发1", ("hair_01_d",)),
                ("cloth1", ("cloth_01_d",)),
                ("cloth2", ("cloth_02_d",)),
                ("cloth3", ("cloth_02_d", "cloth_01_d")),
                ("iris", ("iris", "eyeiris")),
                ("eyehighlight", ("eyehighlight",)),
                ("eyewhite", ("eyewhite",)),
                ("eyelash", ("eyelash",)),
                ("eyeline", ("eyeline",)),
                ("facebrow", ("facebrow", "brow")),
                ("facemouth", ("facemouth", "mouth")),
                ("face", ("face_00", "face_01", "face")),
                ("hairback", ("hairback", "hair_02")),
                ("hair", ("hair_01", "hair_00", "hair")),
                ("tops", ("tops", "onepiece")),
                ("bottoms", ("bottoms",)),
                ("shoes", ("shoes",)),
                ("cloth_02", ("cloth_02",)),
                ("cloth", ("cloth_01", "cloth")),
                ("body", ("body_01", "body_00", "body")),
            ]:
                if kw in mlow and any(k in n for k in keys):
                    s += 60
        return s

    ranked = sorted(pngs, key=score, reverse=True)
    return ranked[0] if ranked and score(ranked[0]) > 0 else None

def build_anime_materials(tex_dir: Path, mode: str):
    is_genshin = (mode == "genshin")
    for mat in bpy.data.materials:
        mlow = mat.name.lower()
        mat.use_nodes = True
        nt = mat.node_tree

        # Grab embedded image first ONLY for VTuber/VRoid models where images are genuinely packed
        img = None
        if mode == "vtuber":
            for n in nt.nodes:
                if n.type == "TEX_IMAGE" and n.image and n.image.size[0] > 0:
                    img = n.image
                    break
        if img is None:
            cand = pick_diffuse_texture(mat.name, tex_dir, is_genshin=is_genshin)
            if cand:
                img = bpy.data.images.load(str(cand), check_existing=True)

        # Hide invisible/overlay materials (Rossi emotion/shadow overlays / Genshin effects)
        hide_mat = False
        if mode == "rossi" and any(k in mat.name for k in ("表情", "发影", "目影")):
            hide_mat = True
        if is_genshin and any(k in mlow for k in ("effect", "skill", "mat_effect")):
            hide_mat = True

        nt.nodes.clear()
        out_n = nt.nodes.new("ShaderNodeOutputMaterial")
        if hide_mat:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(tr.outputs["BSDF"], out_n.inputs["Surface"])
            continue

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.85
        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = 0.0
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.12

        emis = nt.nodes.new("ShaderNodeEmission")
        emis.inputs["Strength"].default_value = 1.0

        tex_n = None
        if mode == "rossi" and mat.name == "目白":
            bsdf.inputs["Base Color"].default_value = (0.98, 0.98, 0.99, 1.0)
            emis.inputs["Color"].default_value = (0.98, 0.98, 0.99, 1.0)
        elif img is not None:
            if is_genshin or (mode == "rossi" and not any(k in mat.name for k in ("发Alpha", "睫眉", "目HL"))):
                img.alpha_mode = "NONE"
            tex_n = nt.nodes.new("ShaderNodeTexImage")
            tex_n.image = img
            nt.links.new(tex_n.outputs["Color"], bsdf.inputs["Base Color"])
            nt.links.new(tex_n.outputs["Color"], emis.inputs["Color"])
        else:
            bsdf.inputs["Base Color"].default_value = (0.85, 0.82, 0.80, 1.0)
            emis.inputs["Color"].default_value = (0.85, 0.82, 0.80, 1.0)

        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = 0.65
        nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
        nt.links.new(emis.outputs["Emission"], mix.inputs[2])

        # Alpha transparency ONLY on genuine cutout materials (NEVER on Genshin Diffuse!)
        use_alpha = (
            tex_n is not None
            and not is_genshin
            and (
                (mode == "vtuber" and any(k in mlow for k in ("lash", "brow", "eyeline", "eyeextra", "eyehighlight", "mouth", "hair", "alpha", "iris")))
                or (mode == "rossi" and any(k in mat.name for k in ("发Alpha", "睫眉", "目HL")))
            )
        )
        if use_alpha:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            amix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(tex_n.outputs["Alpha"], amix.inputs["Fac"])
            nt.links.new(tr.outputs["BSDF"], amix.inputs[1])
            nt.links.new(mix.outputs["Shader"], amix.inputs[2])
            nt.links.new(amix.outputs["Shader"], out_n.inputs["Surface"])
        else:
            nt.links.new(mix.outputs["Shader"], out_n.inputs["Surface"])

def render_one(job: dict):
    fbx_path = Path(job["fbx_path"])
    tex_dir = Path(job["tex_dir"])
    out_jpg = Path(job["out_jpg"])
    mode = job.get("mode", "genshin")
    out_jpg.parent.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path), ignore_leaf_bones=True)

    # Hide helper meshes (glTF Icosphere, effects, colliders, weapons)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for m in meshes:
        ml = m.name.lower()
        if any(bad in ml for bad in ("icosphere", "gltf_not_exported", "effect", "collider", "hit", "weapon", "shadow_plane", "sphere")):
            m.hide_render = True
            m.hide_viewport = True

    vis_meshes = [m for m in meshes if not m.hide_render] or meshes
    if not vis_meshes:
        return {"ok": False, "name": job["name"], "error": "no meshes"}

    # Normalize tiny 0.01x FBX scale cleanly
    xs, ys, zs = [], [], []
    for m in vis_meshes:
        for c in m.bound_box:
            w = m.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    h = max(zs) - min(zs)
    if 0.005 < h < 0.1:
        for o in bpy.data.objects:
            if o.parent is None:
                o.scale = (o.scale.x * 100.0, o.scale.y * 100.0, o.scale.z * 100.0)
        bpy.context.view_layer.update()
        xs, ys, zs = [], [], []
        for m in vis_meshes:
            for c in m.bound_box:
                w = m.matrix_world @ Vector(c)
                xs.append(w.x); ys.append(w.y); zs.append(w.z)

    # Hide invisible/overlay materials by deleting their polygons in-memory for clean studio preview
    if mode == "rossi":
        hide_names = {"表情", "发影", "目影"}
        for obj in vis_meshes:
            hide_idx = {i for i, s in enumerate(obj.material_slots) if s.material and s.material.name in hide_names}
            if hide_idx:
                import bmesh
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                del_f = [f for f in bm.faces if f.material_index in hide_idx]
                if del_f:
                    bmesh.ops.delete(bm, geom=del_f, context="FACES")
                    bm.to_mesh(obj.data)
                bm.free()

    build_anime_materials(tex_dir, mode=mode)

    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    cx = (min_x + max_x) * 0.5
    cy = (min_y + max_y) * 0.5
    height = max(max_z - min_z, 0.2)

    # Clean studio full-body framing with slight headroom
    focus_z = min_z + height * float(job.get("focus_z_ratio", 0.52))
    span = height * float(job.get("span_ratio", 1.12))

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 70.0
    cam_obj = bpy.data.objects.new("Cam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj

    fov_v = 2.0 * math.atan(cam_data.sensor_height / (2.0 * cam_data.lens))
    dist = (span * 0.52) / math.tan(fov_v * 0.5)
    yaw_deg = float(job.get("yaw_deg", 14.0))
    front_sign = float(job.get("front_sign", -1.0))
    rad = math.radians(yaw_deg)
    cam_x = cx + math.sin(rad) * dist
    cam_y = cy + front_sign * math.cos(rad) * dist
    cam_z = focus_z + height * 0.04
    cam_obj.location = (cam_x, cam_y, cam_z)

    target = Vector((cx, cy, focus_z))
    cam_obj.rotation_euler = (target - cam_obj.location).to_track_quat("-Z", "Y").to_euler()

    # Soft studio lighting & dark indigo-slate backdrop
    world = bpy.data.worlds.new("StudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.11, 0.12, 0.16, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    key_data = bpy.data.lights.new("Key", type="SUN")
    key_data.energy = 2.5
    key_obj = bpy.data.objects.new("Key", key_data)
    bpy.context.collection.objects.link(key_obj)
    key_obj.rotation_euler = (math.radians(52), math.radians(15), math.radians(25 if front_sign < 0 else 205))

    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 16
    sc.render.resolution_x = 560
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = str(out_jpg)
    bpy.ops.render.render(write_still=True)
    return {"ok": out_jpg.exists(), "name": job["name"], "out": str(out_jpg)}

def main():
    argv = sys.argv
    idx = argv.index("--")
    jobs = json.loads(Path(argv[idx + 1]).read_text(encoding="utf-8"))
    results = []
    for j in jobs:
        try:
            r = render_one(j)
            results.append(r)
            print("RENDER_OK:", json.dumps(r), flush=True)
        except Exception as e:
            results.append({"ok": False, "name": j["name"], "error": str(e)})
            print("RENDER_ERR:", j["name"], e, flush=True)
    Path(argv[idx + 2]).write_text(json.dumps(results, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
'''


def main() -> int:
    blender = vrm_assets.find_blender()
    if not blender:
        print("[error] Blender not found", file=sys.stderr)
        return 1

    prev_dir = ROOT / "references" / "previews"
    prev_dir.mkdir(parents=True, exist_ok=True)

    jobs = [
        {"name": "Arlecchino", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Arlecchino/Arlecchino.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Arlecchino/textures"), "out_jpg": str(prev_dir / "Arlecchino.jpg"), "yaw_deg": 14, "front_sign": -1},
        {"name": "Kamisato_Ayaka", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Kamisato_Ayaka/Kamisato_Ayaka.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Kamisato_Ayaka/textures"), "out_jpg": str(prev_dir / "Kamisato_Ayaka.jpg"), "yaw_deg": -14, "front_sign": -1},
        {"name": "Raiden_Shogun", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Raiden_Shogun/Raiden_Shogun.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Raiden_Shogun/textures"), "out_jpg": str(prev_dir / "Raiden_Shogun.jpg"), "yaw_deg": 14, "front_sign": -1},
        {"name": "Nahida", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Nahida/Nahida.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Nahida/textures"), "out_jpg": str(prev_dir / "Nahida.jpg"), "yaw_deg": -12, "front_sign": -1},
        {"name": "Zhongli", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Zhongli/Zhongli.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Zhongli/textures"), "out_jpg": str(prev_dir / "Zhongli.jpg"), "yaw_deg": 14, "front_sign": -1},
        {"name": "Kaedehara_Kazuha", "mode": "genshin", "fbx_path": str(ROOT / "assets/fbx/genshin_anime/Kaedehara_Kazuha/Kaedehara_Kazuha.fbx"), "tex_dir": str(ROOT / "assets/fbx/genshin_anime/Kaedehara_Kazuha/textures"), "out_jpg": str(prev_dir / "Kaedehara_Kazuha.jpg"), "yaw_deg": -14, "front_sign": -1},
        {"name": "Rossi", "mode": "rossi", "fbx_path": str(ROOT / "assets/fbx/vrchat_mmd_anime/Rossi/Rossi.fbx"), "tex_dir": str(ROOT / "assets/fbx/vrchat_mmd_anime/Rossi/textures"), "out_jpg": str(prev_dir / "Rossi.jpg"), "yaw_deg": 14, "front_sign": -1},
        {"name": "Sendagaya_Shibu", "mode": "vtuber", "fbx_path": str(ROOT / "assets/fbx/vtuber_anime/Sendagaya_Shibu/Sendagaya_Shibu.fbx"), "tex_dir": str(ROOT / "assets/fbx/vtuber_anime/Sendagaya_Shibu/textures"), "out_jpg": str(prev_dir / "Sendagaya_Shibu.jpg"), "yaw_deg": 14, "front_sign": 1},
        {"name": "Vita", "mode": "vtuber", "fbx_path": str(ROOT / "assets/fbx/vtuber_anime/Vita/Vita.fbx"), "tex_dir": str(ROOT / "assets/fbx/vtuber_anime/Vita/textures"), "out_jpg": str(prev_dir / "Vita.jpg"), "yaw_deg": -14, "front_sign": 1},
    ]

    work = Path(tempfile.mkdtemp(prefix="readme_previews_"))
    sp = work / "render.py"
    jp = work / "jobs.json"
    op = work / "out.json"
    sp.write_text(BLENDER_RENDER_PY, encoding="utf-8")
    jp.write_text(json.dumps(jobs), encoding="utf-8")

    proc = subprocess.run(
        [blender, "--background", "--factory-startup", "--python", str(sp), "--", str(jp), str(op)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    print(proc.stdout[-1500:])
    if proc.returncode != 0:
        print(proc.stderr[-1200:], file=sys.stderr)
    shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
