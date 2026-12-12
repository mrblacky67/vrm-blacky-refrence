#!/usr/bin/env python3
"""
Pure Anime 3D Character FBX + Materials + Textures Library Builder.

Builds a 100% anime-focused direct-access library (>115 rigged .fbx characters with full
Diffuse, Lightmap, Normalmap, Face SDF Lightmap, Shadow Ramp, MetalMap textures, shader
material JSONs, and uniform materials.json manifests):

  1. assets/fbx/genshin_anime/  — 100+ Genshin Impact playable & iconic anime characters
                                  (all 5 anime body archetypes: Lady, Girl, Loli, Male, Boy)
                                  from zeroruka/GI-Assets, audited directly via headless Blender.
  2. assets/fbx/vtuber_anime/   — 14 VRoid / VTuber anime characters (AvatarSample A/B/C,
                                  Sendagaya Shibu/Shino, Vita, Vivi, Victoria Rubin,
                                  Sakurada Fumiriya, Darkness Shibu, HairSample F/M, fem/masc).
  3. assets/samples/            — 2 official VRM 1.0 anime sample references (.vrm + .fbx +
                                  textures + materials.json): VRM1_Constraint_Twist_Sample & Seed-san.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import vrm_assets  # noqa: E402

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SKIP_GENSHIN_FOLDERS = {"Dvalin", "Baizhu2"}

VRM1_SAMPLES = [
    {
        "slug": "VRM1_Constraint_Twist_Sample",
        "name": "VRM1 Constraint Twist Sample (Anime Female VRM 1.0)",
        "url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/VRM1_Constraint_Twist_Sample/vrm/VRM1_Constraint_Twist_Sample.vrm",
        "preview_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/VRM1_Constraint_Twist_Sample/screenshot/screenshot.jpg",
        "license": "VRM Public License 1.0 (pixiv Inc.)",
        "source": "https://github.com/vrm-c/vrm-specification/tree/master/samples/VRM1_Constraint_Twist_Sample",
        "style": "anime_female_vrm1",
    },
    {
        "slug": "Seed-san",
        "name": "Seed-san (Stylized Anime VRM 1.0)",
        "url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/Seed-san/vrm/Seed-san.vrm",
        "preview_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/Seed-san/screenshot/screenshot.png",
        "license": "VRM Public License 1.0 (VirtualCast, Inc.)",
        "source": "https://github.com/vrm-c/vrm-specification/tree/master/samples/Seed-san",
        "style": "anime_stylized_vrm1",
    },
]

VTUBER_ANIME_SOURCES: list[dict[str, str]] = [
    {
        "slug": "AvatarSample_A",
        "name": "VRoid AvatarSample A (Anime Female)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/stable/AvatarSample_A.vrm",
        "license": "VRoid Studio Sample License (pixiv)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female",
    },
    {
        "slug": "AvatarSample_B",
        "name": "VRoid AvatarSample B (Anime Female)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/stable/AvatarSample_B.vrm",
        "license": "VRoid Studio Sample License (pixiv)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female",
    },
    {
        "slug": "AvatarSample_C",
        "name": "VRoid AvatarSample C (Anime Male)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/stable/AvatarSample_C.vrm",
        "license": "VRoid Studio Sample License (pixiv)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_male",
    },
    {
        "slug": "Sendagaya_Shibu",
        "name": "Sendagaya Shibu (CC0 Anime Male VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Sendagaya_Shibu.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_male_cc0",
    },
    {
        "slug": "Sendagaya_Shino",
        "name": "Sendagaya Shino (CC0 Anime Female VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Sendagaya_Shino.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female_cc0",
    },
    {
        "slug": "Vita",
        "name": "Vita (CC0 Anime Female VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Vita.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female_cc0",
    },
    {
        "slug": "Vivi",
        "name": "Vivi (CC0 Anime Female VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Vivi.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female_cc0",
    },
    {
        "slug": "Victoria_Rubin",
        "name": "Victoria Rubin (CC0 Anime Female VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Victoria_Rubin.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female_cc0",
    },
    {
        "slug": "Sakurada_Fumiriya",
        "name": "Sakurada Fumiriya (CC0 Anime Female VTuber)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Sakurada_Fumiriya.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_female_cc0",
    },
    {
        "slug": "Darkness_Shibu",
        "name": "Darkness Shibu (CC0 Gothic Anime Male)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Darkness_Shibu.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_vtuber_gothic_male_cc0",
    },
    {
        "slug": "HairSample_Female",
        "name": "HairSample Female (CC0 Anime Hair Topology)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/HairSample_Female.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_hair_study_female",
    },
    {
        "slug": "HairSample_Male",
        "name": "HairSample Male (CC0 Anime Hair Topology)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/HairSample_Male.vrm",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_hair_study_male",
    },
    {
        "slug": "fem_vroid",
        "name": "VRoid Base Anime Female (CC0)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/fem_vroid.vrm",
        "license": "CC0 / Open VRoid Sample",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_base_female",
    },
    {
        "slug": "masc_vroid",
        "name": "VRoid Base Anime Male (CC0)",
        "url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/masc_vroid.vrm",
        "license": "CC0 / Open VRoid Sample",
        "source": "https://github.com/madjin/vrm-samples",
        "style": "anime_base_male",
    },
]

BLENDER_WORKER_SCRIPT = r'''
import bpy
import json
import sys
from pathlib import Path
from mathutils import Vector

def safe_name(s: str) -> str:
    out = "".join(c if (c.isalnum() or c in "._-") else "_" for c in (s or "tex"))
    return out.strip("_") or "tex"

def compute_scene_stats():
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    total_tris = 0
    total_verts = 0
    shape_keys = []
    z_min = None
    z_max = None
    for m in meshes:
        m.data.calc_loop_triangles()
        total_tris += len(m.data.loop_triangles)
        total_verts += len(m.data.vertices)
        for corner in m.bound_box:
            wc = m.matrix_world @ Vector(corner)
            z_min = wc.z if z_min is None else min(z_min, wc.z)
            z_max = wc.z if z_max is None else max(z_max, wc.z)
        if m.data.shape_keys and m.data.shape_keys.key_blocks:
            for kb in m.data.shape_keys.key_blocks:
                if kb.name != "Basis" and kb.name not in shape_keys:
                    shape_keys.append(kb.name)
    bone_names = []
    for a in arms:
        for b in a.data.bones:
            bone_names.append(b.name)
    height_m = round(z_max - z_min, 3) if (z_min is not None and z_max is not None and (z_max - z_min) < 10.0) else None
    if height_m and height_m > 3.5:
        # Handle centimeter-scaled FBX imports cleanly
        height_m = round(height_m / 100.0, 3) if height_m > 50 else height_m
    return meshes, total_tris, total_verts, bone_names, shape_keys, height_m

def extract_material_info(mat) -> dict:
    info = {
        "name": mat.name,
        "use_nodes": bool(mat.use_nodes),
        "base_color": None,
        "metallic": None,
        "roughness": None,
        "textures": [],
    }
    if not mat.use_nodes or not mat.node_tree:
        return info
    for node in mat.node_tree.nodes:
        if node.type == "BSDF_PRINCIPLED":
            bc = node.inputs.get("Base Color")
            if bc and hasattr(bc, "default_value"):
                info["base_color"] = [round(float(x), 4) for x in bc.default_value]
            met = node.inputs.get("Metallic")
            if met and hasattr(met, "default_value"):
                info["metallic"] = round(float(met.default_value), 4)
            rgh = node.inputs.get("Roughness")
            if rgh and hasattr(rgh, "default_value"):
                info["roughness"] = round(float(rgh.default_value), 4)
        elif node.type == "TEX_IMAGE" and node.image:
            info["textures"].append({
                "image_name": node.image.name,
                "filepath": Path(node.image.filepath_raw or node.image.name).name,
                "size": [int(node.image.size[0]), int(node.image.size[1])],
            })
    return info

def process_vrm_job(job: dict) -> dict:
    vrm_glb = Path(job["glb_path"])
    out_dir = Path(job["out_dir"])
    fbx_path = Path(job["fbx_path"])
    tex_dir = out_dir / "textures"
    max_tex_dim = int(job.get("max_tex_dim", 1024))

    out_dir.mkdir(parents=True, exist_ok=True)
    tex_dir.mkdir(parents=True, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(vrm_glb))

    saved_textures = []
    used_names = set()
    for idx, img in enumerate(bpy.data.images):
        w, h = int(img.size[0]), int(img.size[1])
        if w <= 0 or h <= 0:
            continue
        if max_tex_dim > 0 and max(w, h) > max_tex_dim:
            scale = max_tex_dim / float(max(w, h))
            nw = max(16, int(round(w * scale)))
            nh = max(16, int(round(h * scale)))
            try:
                img.scale(nw, nh)
                w, h = nw, nh
            except Exception:
                pass
        base = safe_name(Path(img.name).stem)
        fname = f"{idx:02d}_{base}.png"
        while fname in used_names:
            fname = f"{idx:02d}_{base}_{len(used_names)}.png"
        used_names.add(fname)
        fp = tex_dir / fname
        try:
            img.filepath_raw = str(fp)
            img.file_format = "PNG"
            img.save()
            if fp.exists():
                try:
                    img.pack()
                except Exception:
                    pass
                saved_textures.append({
                    "file": f"textures/{fname}",
                    "width": w,
                    "height": h,
                    "size_bytes": fp.stat().st_size,
                })
        except Exception as e:
            saved_textures.append({"file": fname, "error": str(e)})

    bpy.ops.export_scene.fbx(
        filepath=str(fbx_path),
        use_selection=False,
        path_mode="COPY",
        embed_textures=True,
        add_leaf_bones=False,
        bake_anim=False,
    )

    meshes, total_tris, total_verts, bone_names, shape_keys, height_m = compute_scene_stats()
    materials = [extract_material_info(m) for m in bpy.data.materials]
    vspec = dict(job.get("vrm_spec") or {})
    if height_m and not vspec.get("estimated_height_m"):
        vspec["estimated_height_m"] = height_m

    manifest = {
        "slug": job["slug"],
        "name": job["name"],
        "collection": job["collection"],
        "style": job.get("style", ""),
        "license": job.get("license", ""),
        "source": job.get("source", ""),
        "fbx_file": fbx_path.name,
        "fbx_size_bytes": fbx_path.stat().st_size if fbx_path.exists() else 0,
        "embed_textures": True,
        "mesh_count": len(meshes),
        "triangle_count": total_tris,
        "vertex_count": total_verts,
        "bone_count": len(bone_names),
        "bone_names_sample": bone_names[:30],
        "shape_key_count": len(shape_keys),
        "shape_keys": shape_keys[:60],
        "material_count": len(materials),
        "materials": materials,
        "textures": saved_textures,
        "vrm_spec": vspec,
    }
    (out_dir / "materials.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": fbx_path.exists(), "slug": job["slug"], "tris": total_tris, "bones": len(bone_names)}

def process_fbx_audit_job(job: dict) -> dict:
    fbx_path = Path(job["fbx_path"])
    out_dir = Path(job["out_dir"])

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path), ignore_leaf_bones=True)

    meshes, total_tris, total_verts, bone_names, shape_keys, height_m = compute_scene_stats()
    materials = [extract_material_info(m) for m in bpy.data.materials]

    # Collect existing extracted textures & shader material JSONs
    textures_list = []
    tex_dir = out_dir / "textures"
    if tex_dir.exists():
        for tf in sorted(tex_dir.glob("*.png")):
            role = "other"
            low = tf.name.lower()
            if "facelightmap" in low or "face_shadow" in low:
                role = "face_sdf_lightmap"
            elif "shadow_ramp" in low or "ramp" in low:
                role = "shadow_ramp"
            elif "lightmap" in low:
                role = "lightmap"
            elif "normal" in low:
                role = "normalmap"
            elif "metalmap" in low or "metal" in low:
                role = "metalmap"
            elif "diffuse" in low or "face" in low:
                role = "diffuse"
            textures_list.append({
                "file": f"textures/{tf.name}",
                "role": role,
                "size_bytes": tf.stat().st_size,
            })

    shader_jsons = []
    sm_dir = out_dir / "shader_materials"
    if sm_dir.exists():
        shader_jsons = [f"shader_materials/{p.name}" for p in sorted(sm_dir.glob("*.json"))]

    manifest = {
        "slug": job["slug"],
        "name": job["name"],
        "collection": job["collection"],
        "style": job.get("style", ""),
        "body_archetype": job.get("body_archetype", ""),
        "weapon_class": job.get("weapon_class", ""),
        "license": job.get("license", ""),
        "source": job.get("source", ""),
        "fbx_file": fbx_path.name,
        "fbx_size_bytes": fbx_path.stat().st_size if fbx_path.exists() else 0,
        "embed_textures": False,
        "mesh_count": len(meshes),
        "triangle_count": total_tris,
        "vertex_count": total_verts,
        "bone_count": len(bone_names),
        "bone_names_sample": bone_names[:30],
        "shape_key_count": len(shape_keys),
        "shape_keys": shape_keys[:60],
        "material_count": len(materials),
        "materials": materials,
        "textures": textures_list,
        "shader_material_jsons": shader_jsons,
        "vrm_spec": {
            "vrm_version": "FBX-Anime",
            "estimated_height_m": height_m,
            "shaders": ["Genshin-NPR-Toon (Diffuse+Lightmap+SDF+Ramp)"],
        },
    }
    (out_dir / "materials.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "slug": job["slug"], "tris": total_tris, "bones": len(bone_names), "height": height_m}

def main():
    argv = sys.argv
    idx = argv.index("--")
    jobs_file = Path(argv[idx + 1])
    out_file = Path(argv[idx + 2])
    jobs = json.loads(jobs_file.read_text(encoding="utf-8"))
    results = []
    for j in jobs:
        try:
            if j.get("mode") == "fbx_audit":
                r = process_fbx_audit_job(j)
            else:
                r = process_vrm_job(j)
            results.append(r)
        except Exception as e:
            results.append({"ok": False, "slug": j.get("slug"), "error": str(e)})
    out_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
'''


def safe_slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", (s or "").strip()).strip("_") or "model"


def download_with_retry(url: str, dest: Path, retries: int = 4) -> bool:
    if dest.exists() and dest.stat().st_size > 1024:
        return True
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = resp.read()
            tmp.write_bytes(data)
            tmp.replace(dest)
            return True
        except Exception as e:
            if tmp.exists():
                tmp.unlink(missing_ok=True)
            if attempt == retries - 1:
                print(f"[dl-err] {dest.name}: {e}", file=sys.stderr)
                return False
            time.sleep(1.5 * (attempt + 1))
    return False


def pick_primary_genshin_fbx(char_dir: Path) -> Path | None:
    fbxs = sorted(char_dir.rglob("*.fbx"))
    if not fbxs:
        return None
    # Prefer Default/ or direct child, avoid Alternate / Censored / merge / NPC duplicates if main Avatar_ exists
    def rank(p: Path) -> tuple[int, int, int, str]:
        rel = str(p.relative_to(char_dir)).replace("\\", "/").lower()
        is_alt = 1 if ("alternate/" in rel or "censored/" in rel or "costume" in rel or "wing" in rel or "weapon" in rel) else 0
        is_def = 0 if ("default/" in rel or "/" not in rel) else 1
        is_avatar = 0 if p.name.lower().startswith("avatar_") else 1
        return (is_alt, is_def, is_avatar, rel)

    fbxs.sort(key=rank)
    return fbxs[0]


def parse_genshin_archetype(fbx_name: str) -> tuple[str, str]:
    body = "anime_humanoid"
    weapon = ""
    m = re.search(r"Avatar_(Lady|Girl|Loli|Male|Boy)_(Sword|Pole|Bow|Catalyst|Claymore|None)?", fbx_name, re.I)
    if m:
        bmap = {
            "lady": "tall_female_lady",
            "girl": "medium_female_girl",
            "loli": "chibi_short_female",
            "male": "tall_male",
            "boy": "medium_male_boy",
        }
        body = bmap.get(m.group(1).lower(), m.group(1).lower())
        weapon = (m.group(2) or "").lower()
    return body, weapon


def get_genshin_tree_files(tree_repo: Path) -> list[str]:
    """Read complete Models/Characters file list from a tiny blobless git tree clone."""
    if not (tree_repo / ".git").exists():
        if tree_repo.exists():
            shutil.rmtree(tree_repo)
        subprocess.run(
            [
                "git", "clone", "--filter=blob:none", "--no-checkout", "--depth", "1",
                "https://github.com/zeroruka/GI-Assets.git", str(tree_repo),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=120,
        )
    out = subprocess.check_output(
        ["git", "-C", str(tree_repo), "ls-tree", "-r", "--name-only", "HEAD", "--", "Models/Characters"],
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return [line.strip() for line in out.splitlines() if line.strip()]


def pick_primary_genshin_rel_fbx(char_name: str, rel_files: list[str]) -> str | None:
    prefix = f"Models/Characters/{char_name}/"
    fbxs = [f for f in rel_files if f.lower().endswith(".fbx")]
    if not fbxs:
        return None

    def rank(rel: str) -> tuple[int, int, int, str]:
        sub = rel[len(prefix):].lower()
        is_alt = 1 if ("alternate/" in sub or "censored/" in sub or "costume" in sub or "wing" in sub or "weapon" in sub or "effect" in sub) else 0
        is_def = 0 if ("default/" in sub or "/" not in sub) else 1
        fname = Path(rel).name.lower()
        is_avatar = 0 if fname.startswith(("avatar_", "npc_avatar_")) else 1
        return (is_alt, is_def, is_avatar, sub)

    fbxs.sort(key=rank)
    return fbxs[0]


def prepare_genshin_collection_https(tree_repo: Path, max_count: int, dl_workers: int = 16) -> list[dict[str, Any]]:
    out_root = ROOT / "assets" / "fbx" / "genshin_anime"
    out_root.mkdir(parents=True, exist_ok=True)

    all_files = get_genshin_tree_files(tree_repo)
    by_char: dict[str, list[str]] = {}
    for rel in all_files:
        parts = rel.split("/")
        if len(parts) >= 4:
            by_char.setdefault(parts[2], []).append(rel)

    dl_tasks: list[tuple[str, Path]] = []
    jobs: list[dict[str, Any]] = []

    for char_name in sorted(by_char.keys()):
        if char_name in SKIP_GENSHIN_FOLDERS:
            continue
        rel_files = by_char[char_name]
        primary_fbx_rel = pick_primary_genshin_rel_fbx(char_name, rel_files)
        if not primary_fbx_rel:
            continue

        slug = safe_slug(char_name)
        dest_dir = out_root / slug
        tex_dir = dest_dir / "textures"
        sm_dir = dest_dir / "shader_materials"
        dest_fbx = dest_dir / f"{slug}.fbx"

        fbx_parent = str(Path(primary_fbx_rel).parent).replace("\\", "/")
        char_root = f"Models/Characters/{char_name}"

        # Select primary FBX + PNG textures in its folder (or char root / Textures) + Materials/*.json
        dl_tasks.append((primary_fbx_rel, dest_fbx))

        seen_png: set[str] = set()
        for rel in rel_files:
            low = rel.lower()
            parent = str(Path(rel).parent).replace("\\", "/")
            fname = Path(rel).name
            if low.endswith(".png"):
                if parent in (fbx_parent, char_root, f"{fbx_parent}/Textures", f"{char_root}/Textures"):
                    if fname not in seen_png:
                        seen_png.add(fname)
                        dl_tasks.append((rel, tex_dir / fname))
            elif low.endswith(".json"):
                if parent in (f"{fbx_parent}/Materials", f"{char_root}/Materials", fbx_parent, char_root):
                    dl_tasks.append((rel, sm_dir / fname))

        body_arch, weapon_cls = parse_genshin_archetype(Path(primary_fbx_rel).name)
        jobs.append({
            "mode": "fbx_audit",
            "slug": slug,
            "name": char_name,
            "collection": "genshin_anime",
            "style": f"anime_game_{body_arch}",
            "body_archetype": body_arch,
            "weapon_class": weapon_cls,
            "license": "Reference Study Asset (Genshin Impact / HoYoverse non-commercial fan/study reference via zeroruka/GI-Assets)",
            "source": f"https://github.com/zeroruka/GI-Assets/tree/main/Models/Characters/{urllib.parse.quote(char_name)}",
            "out_dir": str(dest_dir),
            "fbx_path": str(dest_fbx),
        })
        if len(jobs) >= max_count:
            break

    print(f"[genshin] downloading {len(dl_tasks)} files for {len(jobs)} characters ({dl_workers} threads)...", flush=True)
    t0 = time.time()
    ok_cnt = 0
    err_cnt = 0

    def dl_one(pair: tuple[str, Path]) -> bool:
        rel, dest = pair
        url = "https://raw.githubusercontent.com/zeroruka/GI-Assets/main/" + urllib.parse.quote(rel, safe="/")
        return download_with_retry(url, dest, retries=4)

    with concurrent.futures.ThreadPoolExecutor(max_workers=dl_workers) as ex:
        for idx, ok in enumerate(ex.map(dl_one, dl_tasks), 1):
            if ok:
                ok_cnt += 1
            else:
                err_cnt += 1
            if idx % 200 == 0 or idx == len(dl_tasks):
                print(f"[genshin-dl] {idx}/{len(dl_tasks)} ok={ok_cnt} err={err_cnt} ({time.time()-t0:.1f}s)", flush=True)

    # Keep only characters whose FBX downloaded cleanly
    valid_jobs = [j for j in jobs if Path(j["fbx_path"]).exists() and Path(j["fbx_path"]).stat().st_size > 1024]
    print(f"[genshin] ready {len(valid_jobs)}/{len(jobs)} Genshin Impact anime FBX models", flush=True)
    return valid_jobs


def optimize_genshin_textures(max_dim: int = 1024) -> None:
    """Downscale oversized >1024px Diffuse/Lightmap/Normalmap PNGs while preserving Shadow Ramps intact."""
    ps_script = f"""
Add-Type -AssemblyName System.Drawing
$root = "{ROOT / 'assets' / 'fbx' / 'genshin_anime'}"
$resized = 0
foreach ($p in Get-ChildItem $root -Recurse -Filter "*.png") {{
    if ($p.Name -match "Ramp|MetalMap|Face_Shadow|FaceLightmap") {{ continue }}
    if ($p.Length -lt 350KB) {{ continue }}
    try {{
        $img = [System.Drawing.Image]::FromFile($p.FullName)
        $w = $img.Width; $h = $img.Height
        if ([Math]::Max($w, $h) -le {max_dim}) {{ $img.Dispose(); continue }}
        $scale = {max_dim}.0 / [Math]::Max($w, $h)
        $nw = [int][Math]::Round($w * $scale)
        $nh = [int][Math]::Round($h * $scale)
        $bmp = New-Object System.Drawing.Bitmap($nw, $nh, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $g.DrawImage($img, 0, 0, $nw, $nh)
        $img.Dispose()
        $tmp = $p.FullName + ".tmp.png"
        $bmp.Save($tmp, [System.Drawing.Imaging.ImageFormat]::Png)
        $g.Dispose(); $bmp.Dispose()
        Move-Item -Force $tmp $p.FullName
        $resized++
    }} catch {{
        Write-Warning "Skip $($p.Name): $_"
    }}
}}
Write-Output "[opt] Resized $resized oversized Genshin PNG textures to max {max_dim}px."
"""
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=300)
    print(res.stdout.strip(), flush=True)
    if res.stderr.strip():
        print(res.stderr.strip()[:500], file=sys.stderr)


def run_blender_batches(jobs: list[dict[str, Any]], blender_bin: str, workers: int) -> list[dict[str, Any]]:
    if not jobs:
        return []
    work_dir = Path(tempfile.mkdtemp(prefix="anime_fbx_blender_"))
    script_path = work_dir / "worker.py"
    script_path.write_text(BLENDER_WORKER_SCRIPT, encoding="utf-8")

    n = min(workers, len(jobs))
    buckets: list[list[dict[str, Any]]] = [[] for _ in range(n)]
    for i, j in enumerate(jobs):
        buckets[i % n].append(j)

    def run_bucket(bi: int, bucket: list[dict[str, Any]]) -> list[dict[str, Any]]:
        jf = work_dir / f"jobs_{bi}.json"
        of = work_dir / f"out_{bi}.json"
        jf.write_text(json.dumps(bucket, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [blender_bin, "--background", "--factory-startup", "--python", str(script_path), "--", str(jf), str(of)],
            capture_output=True,
            text=True,
            timeout=900,
        )
        if of.exists():
            return json.loads(of.read_text(encoding="utf-8"))
        print(f"[blender-{bi} err] rc={proc.returncode}\n{proc.stderr[-600:]}", file=sys.stderr)
        return []

    all_res: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
        for res in ex.map(lambda p: run_bucket(*p), enumerate(buckets)):
            all_res.extend(res)
            ok_n = sum(1 for r in res if r.get("ok"))
            print(f"[blender] worker done: {ok_n}/{len(res)} ok", flush=True)

    shutil.rmtree(work_dir, ignore_errors=True)
    return all_res


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Pure Anime (Genshin + VTuber VRM) FBX + Materials Library.")
    parser.add_argument("--gi-tree", type=Path, default=Path(tempfile.gettempdir()) / "gi_tree_probe2")
    parser.add_argument("--genshin-max", type=int, default=106)
    parser.add_argument("--dl-workers", type=int, default=16)
    parser.add_argument("--max-tex-dim", type=int, default=1024)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--cache-dir", type=Path, default=Path(tempfile.gettempdir()) / "vrm_blacky_dl_cache")
    args = parser.parse_args()

    blender_bin = vrm_assets.find_blender()
    if not blender_bin:
        print("[error] Blender not found", file=sys.stderr)
        return 1

    all_jobs: list[dict[str, Any]] = []

    # 1. Fetch Genshin Impact Anime characters via fast parallel HTTPS & optimize >1024px textures
    gi_jobs = prepare_genshin_collection_https(args.gi_tree, args.genshin_max, dl_workers=args.dl_workers)
    optimize_genshin_textures(max_dim=args.max_tex_dim)
    all_jobs.extend(gi_jobs)

    # 2. Download & queue 2 official VRM 1.0 anime samples into assets/samples/
    samples_dir = ROOT / "assets" / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)
    for item in VRM1_SAMPLES:
        slug = item["slug"]
        vrm_dest = samples_dir / f"{slug}.vrm"
        download_with_retry(item["url"], vrm_dest)
        if item.get("preview_url"):
            pext = Path(item["preview_url"]).suffix or ".png"
            download_with_retry(item["preview_url"], samples_dir / f"{slug}_preview{pext}")
        glb_tmp = args.cache_dir / "samples" / f"{slug}.glb"
        glb_tmp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(vrm_dest, glb_tmp)
        spec = vrm_assets.inspect_vrm_binary(vrm_dest)
        spec.pop("file_path", None)
        all_jobs.append({
            "mode": "vrm_convert",
            "slug": slug,
            "name": item["name"],
            "collection": "vrm1_official_anime",
            "style": item["style"],
            "license": item["license"],
            "source": item["source"],
            "glb_path": str(glb_tmp),
            "out_dir": str(samples_dir / f"{slug}_materials"),
            "fbx_path": str(samples_dir / f"{slug}.fbx"),
            "max_tex_dim": args.max_tex_dim,
            "vrm_spec": spec,
        })

    # 3. Download & queue 14 VRoid / VTuber Anime models into assets/fbx/vtuber_anime/
    vt_root = ROOT / "assets" / "fbx" / "vtuber_anime"
    vt_root.mkdir(parents=True, exist_ok=True)

    def prep_vtuber(item: dict[str, str]) -> dict[str, Any] | None:
        slug = item["slug"]
        glb_p = args.cache_dir / "vroid_anime" / f"{slug}.glb"
        if not download_with_retry(item["url"], glb_p):
            return None
        spec = {}
        try:
            spec = vrm_assets.inspect_vrm_binary(glb_p)
            spec.pop("file_path", None)
        except Exception:
            pass
        out_dir = vt_root / slug
        return {
            "mode": "vrm_convert",
            "slug": slug,
            "name": item["name"],
            "collection": "vtuber_vroid_anime",
            "style": item["style"],
            "license": item["license"],
            "source": item["source"],
            "glb_path": str(glb_p),
            "out_dir": str(out_dir),
            "fbx_path": str(out_dir / f"{slug}.fbx"),
            "max_tex_dim": args.max_tex_dim,
            "vrm_spec": spec,
        }

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for res in ex.map(prep_vtuber, VTUBER_ANIME_SOURCES):
            if res:
                all_jobs.append(res)

    print(f"[run] Starting headless Blender audit/conversion for {len(all_jobs)} pure anime models...", flush=True)
    t0 = time.time()
    results = run_blender_batches(all_jobs, blender_bin, workers=args.workers)
    ok_n = sum(1 for r in results if r.get("ok"))
    err = [r for r in results if not r.get("ok")]
    print(f"[done] {ok_n}/{len(results)} anime models ready in {time.time()-t0:.1f}s (errors={len(err)})", flush=True)
    if err:
        print("[errors]", err[:10], file=sys.stderr)

    all_fbx = list((ROOT / "assets").rglob("*.fbx"))
    tot_mb = sum(p.stat().st_size for p in (ROOT / "assets").rglob("*") if p.is_file()) / 1048576
    print(f"[summary] Pure Anime .fbx count: {len(all_fbx)} | total assets/ size: {tot_mb:.1f} MB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
