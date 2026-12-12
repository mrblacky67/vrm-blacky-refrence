#!/usr/bin/env python3
"""
Direct VRM / FBX / Blend Asset Access, Binary Inspector, Preview Fetcher & Local Vault Indexer.

Zero external dependencies (Python 3.10+ stdlib only).
Enables AI agents to:
  1. Access bundled open-licensed .vrm and .fbx reference files directly (assets/samples/).
  2. Parse .vrm / .glb binary files directly (VRM 0.x & 1.0 meta, exact triangle/vertex counts,
     character height in meters, Humanoid bones, Expressions/ARKit, SpringBones, Materials/Shaders).
  3. Index any local .vrm / .fbx / .blend / .pmx / .zip folder into database/vrm_models.sqlite.
  4. Download public Booth.pm preview images (no login required) for visual inspection.
  5. Download free Booth.pm files using the user's own authenticated session cookie (BOOTH_COOKIE).
  6. Convert .vrm -> .fbx / .blend via local Blender headless CLI when installed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = ROOT / "database" / "vrm_models.sqlite"
SAMPLES_DIR = ROOT / "assets" / "samples"
FBX_LIB_DIR = ROOT / "assets" / "fbx"
LOCAL_DIR = ROOT / "assets" / "local"
PREVIEWS_DIR = ROOT / "assets" / "previews"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

ASSET_EXTENSIONS = {".vrm", ".fbx", ".blend", ".glb", ".gltf", ".pmx", ".pmd", ".vroid", ".obj"}

OPEN_SAMPLE_CATALOG: dict[str, dict[str, str]] = {
    "Seed-san": {
        "vrm_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/Seed-san/vrm/Seed-san.vrm",
        "preview_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/Seed-san/screenshot/screenshot.png",
        "license": "VRM Public License 1.0 (VirtualCast, Inc.)",
        "style": "stylized_mascot_vrm1",
        "source": "https://github.com/vrm-c/vrm-specification/tree/master/samples/Seed-san",
    },
    "VRM1_Constraint_Twist_Sample": {
        "vrm_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/VRM1_Constraint_Twist_Sample/vrm/VRM1_Constraint_Twist_Sample.vrm",
        "preview_url": "https://raw.githubusercontent.com/vrm-c/vrm-specification/master/samples/VRM1_Constraint_Twist_Sample/screenshot/screenshot.jpg",
        "license": "VRM Public License 1.0 (pixiv Inc.)",
        "style": "anime_female_vrm1",
        "source": "https://github.com/vrm-c/vrm-specification/tree/master/samples/VRM1_Constraint_Twist_Sample",
    },
    "fem_vroid": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/fem_vroid.vrm",
        "preview_url": "",
        "license": "CC0 / VRoid Sample",
        "style": "anime_female_vroid",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "masc_vroid": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/masc_vroid.vrm",
        "preview_url": "",
        "license": "CC0 / VRoid Sample",
        "style": "anime_male_vroid",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "cryptovoxels": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/cryptovoxels.vrm",
        "preview_url": "",
        "license": "Open Sample (Low-Poly Voxel)",
        "style": "low_poly_voxel",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "Sendagaya_Shibu": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Sendagaya_Shibu.vrm",
        "preview_url": "",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "style": "anime_male_vroid_cc0",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "Vita": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/beta/Vita.vrm",
        "preview_url": "",
        "license": "CC0 1.0 Public Domain (pixiv VRoid)",
        "style": "anime_female_vroid_cc0",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "AvatarSample_A": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/stable/AvatarSample_A.vrm",
        "preview_url": "",
        "license": "VRoid Studio Sample License (pixiv)",
        "style": "anime_female_vroid",
        "source": "https://github.com/madjin/vrm-samples",
    },
    "AvatarSample_C": {
        "vrm_url": "https://raw.githubusercontent.com/madjin/vrm-samples/master/vroid/stable/AvatarSample_C.vrm",
        "preview_url": "",
        "license": "VRoid Studio Sample License (pixiv)",
        "style": "anime_male_vroid",
        "source": "https://github.com/madjin/vrm-samples",
    },
}

ARKIT_HINT_NAMES = {
    "eyeblinkleft", "eyeblinkright", "jawopen", "mouthsmileleft", "mouthsmileright",
    "browinnerup", "cheekpuff", "tonguout", "tongueout", "mouthfunnel", "mouthpucker",
}


def read_glb_json(path: Path) -> dict[str, Any]:
    """Read the JSON chunk directly from a GLB / VRM binary file."""
    with path.open("rb") as f:
        header = f.read(12)
        if len(header) < 12:
            raise ValueError("File too small to be GLB/VRM")
        magic, version, _length = struct.unpack("<4sII", header)
        if magic != b"glTF":
            raise ValueError(f"Not a GLB/VRM binary (magic={magic!r})")
        chunk_hdr = f.read(8)
        if len(chunk_hdr) < 8:
            raise ValueError("Missing GLB JSON chunk header")
        chunk_len, chunk_type = struct.unpack("<I4s", chunk_hdr)
        if chunk_type != b"JSON":
            raise ValueError(f"First chunk is not JSON ({chunk_type!r})")
        raw_json = f.read(chunk_len).decode("utf-8", errors="replace").rstrip("\x00 ")
        return json.loads(raw_json)


def inspect_vrm_binary(path: Path) -> dict[str, Any]:
    """Extract rich 3D technical specs directly from a .vrm or .glb binary."""
    gltf = read_glb_json(path)
    exts = gltf.get("extensions") or {}
    accessors = gltf.get("accessors") or []
    meshes = gltf.get("meshes") or []
    materials = gltf.get("materials") or []
    images = gltf.get("images") or []
    nodes = gltf.get("nodes") or []

    # Calculate exact geometry stats & bounding-box height from POSITION accessors
    total_verts = 0
    total_tris = 0
    total_prims = 0
    morph_target_names: set[str] = set()
    y_min: float | None = None
    y_max: float | None = None

    for mesh in meshes:
        extras = mesh.get("extras") or {}
        for tn in extras.get("targetNames") or []:
            if isinstance(tn, str):
                morph_target_names.add(tn)
        for prim in mesh.get("primitives") or []:
            total_prims += 1
            attrs = prim.get("attributes") or {}
            pos_idx = attrs.get("POSITION")
            vcount = 0
            if pos_idx is not None and 0 <= pos_idx < len(accessors):
                acc = accessors[pos_idx]
                vcount = int(acc.get("count") or 0)
                total_verts += vcount
                amin = acc.get("min")
                amax = acc.get("max")
                if isinstance(amin, list) and len(amin) >= 2:
                    y_min = amin[1] if y_min is None else min(y_min, amin[1])
                if isinstance(amax, list) and len(amax) >= 2:
                    y_max = amax[1] if y_max is None else max(y_max, amax[1])

            idx_acc = prim.get("indices")
            mode = prim.get("mode", 4)  # 4 = TRIANGLES
            if idx_acc is not None and 0 <= idx_acc < len(accessors):
                icount = int(accessors[idx_acc].get("count") or 0)
                if mode == 4:
                    total_tris += icount // 3
                elif mode in (5, 6):
                    total_tris += max(0, icount - 2)
            elif mode == 4:
                total_tris += vcount // 3

    height_m = round(y_max - y_min, 3) if (y_min is not None and y_max is not None) else None

    # Parse VRM 1.0 or VRM 0.x extensions
    vrm_version = "glTF"
    meta: dict[str, Any] = {}
    humanoid_bones: dict[str, str] = {}
    expressions: list[str] = []
    spring_chains = 0
    spring_joints = 0
    spring_colliders = 0
    shaders: set[str] = set()

    if "VRMC_vrm" in exts:
        vrm1 = exts["VRMC_vrm"]
        vrm_version = f"1.0 ({vrm1.get('specVersion', '1.0')})"
        m = vrm1.get("meta") or {}
        meta = {
            "name": m.get("name") or "",
            "version": m.get("version") or "",
            "authors": m.get("authors") or [],
            "licenseUrl": m.get("licenseUrl") or "",
            "commercialUsage": m.get("commercialUsage") or "",
            "allowRedistribution": m.get("allowRedistribution"),
            "modification": m.get("modification") or "",
            "avatarPermission": m.get("avatarPermission") or "",
        }
        hb = (vrm1.get("humanoid") or {}).get("humanBones") or {}
        for bname, binfo in hb.items():
            nidx = (binfo or {}).get("node")
            node_name = nodes[nidx].get("name", f"node_{nidx}") if (nidx is not None and 0 <= nidx < len(nodes)) else str(nidx)
            humanoid_bones[bname] = node_name
        expr = vrm1.get("expressions") or {}
        for k in (expr.get("preset") or {}).keys():
            expressions.append(k)
        for k in (expr.get("custom") or {}).keys():
            expressions.append(f"custom:{k}")
        sb = exts.get("VRMC_springBone") or {}
        springs = sb.get("springs") or []
        spring_chains = len(springs)
        spring_joints = sum(len(s.get("joints") or []) for s in springs)
        spring_colliders = len(sb.get("colliders") or [])
        for mat in materials:
            mexts = mat.get("extensions") or {}
            if "VRMC_materials_mtoon" in mexts:
                shaders.add("MToon-1.0")
            elif "KHR_materials_unlit" in mexts:
                shaders.add("Unlit")
            else:
                shaders.add("PBR")

    elif "VRM" in exts:
        vrm0 = exts["VRM"]
        vrm_version = f"0.x ({vrm0.get('specVersion') or vrm0.get('exporterVersion') or '0.0'})"
        m = vrm0.get("meta") or {}
        meta = {
            "name": m.get("title") or "",
            "version": m.get("version") or "",
            "authors": [m["author"]] if m.get("author") else [],
            "licenseName": m.get("licenseName") or "",
            "otherLicenseUrl": m.get("otherLicenseUrl") or "",
            "commercialUssageName": m.get("commercialUssageName") or "",
            "allowedUserName": m.get("allowedUserName") or "",
        }
        for b in (vrm0.get("humanoid") or {}).get("humanBones") or []:
            bname = b.get("bone")
            nidx = b.get("node")
            if bname:
                node_name = nodes[nidx].get("name", f"node_{nidx}") if (nidx is not None and 0 <= nidx < len(nodes)) else str(nidx)
                humanoid_bones[bname] = node_name
        for g in (vrm0.get("blendShapeMaster") or {}).get("blendShapeGroups") or []:
            gname = g.get("presetName") or g.get("name") or ""
            if gname and gname != "unknown":
                expressions.append(gname)
            elif g.get("name"):
                expressions.append(f"custom:{g['name']}")
        sa = vrm0.get("secondaryAnimation") or {}
        bgs = sa.get("boneGroups") or []
        spring_chains = len(bgs)
        spring_joints = sum(len(bg.get("bones") or []) for bg in bgs)
        spring_colliders = sum(len(cg.get("colliders") or []) for cg in (sa.get("colliderGroups") or []))
        for mp in vrm0.get("materialProperties") or []:
            sh = mp.get("shader")
            if sh:
                shaders.add(sh)
    else:
        for mat in materials:
            mexts = mat.get("extensions") or {}
            if "KHR_materials_unlit" in mexts:
                shaders.add("Unlit")
            else:
                shaders.add("PBR")

    morph_lower = {re.sub(r"[^a-z0-9]", "", n.lower()) for n in morph_target_names}
    arkit_hits = sum(1 for h in ARKIT_HINT_NAMES if any(h in m for m in morph_lower))

    return {
        "file_path": str(path),
        "file_name": path.name,
        "file_size_bytes": path.stat().st_size,
        "file_size_mb": round(path.stat().st_size / (1024 * 1024), 2),
        "vrm_version": vrm_version,
        "generator": (gltf.get("asset") or {}).get("generator") or "",
        "meta": meta,
        "mesh_count": len(meshes),
        "primitive_count": total_prims,
        "vertex_count": total_verts,
        "triangle_count": total_tris,
        "material_count": len(materials),
        "texture_count": len(images),
        "node_count": len(nodes),
        "estimated_height_m": height_m,
        "humanoid_bone_count": len(humanoid_bones),
        "humanoid_bones": humanoid_bones,
        "expression_count": len(expressions),
        "expressions": expressions,
        "morph_target_count": len(morph_target_names),
        "arkit_likely": arkit_hits >= 5,
        "spring_bone_chains": spring_chains,
        "spring_bone_joints": spring_joints,
        "spring_bone_colliders": spring_colliders,
        "shaders": sorted(shaders),
    }


def ensure_local_assets_table(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS local_assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rel_path TEXT UNIQUE NOT NULL,
            abs_path TEXT NOT NULL,
            file_name TEXT NOT NULL,
            extension TEXT NOT NULL,
            file_size_bytes INTEGER NOT NULL,
            source_group TEXT NOT NULL,
            booth_item_id INTEGER,
            vrm_version TEXT,
            triangle_count INTEGER,
            vertex_count INTEGER,
            material_count INTEGER,
            humanoid_bone_count INTEGER,
            expression_count INTEGER,
            spring_bone_chains INTEGER,
            estimated_height_m REAL,
            shaders_json TEXT,
            meta_json TEXT,
            indexed_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_local_assets_ext ON local_assets(extension);
        CREATE INDEX IF NOT EXISTS idx_local_assets_booth ON local_assets(booth_item_id);
        """
    )


def guess_booth_item_id(path: Path, valid_ids: set[int]) -> int | None:
    """Match a local file path to a Booth item ID if present in folder/filename."""
    for m in re.findall(r"(\d{6,8})", str(path)):
        cand = int(m)
        if cand in valid_ids:
            return cand
    return None


def load_sibling_materials_json(fpath: Path) -> tuple[dict[str, Any] | None, Path | None]:
    """Find sibling materials.json for an .fbx or .vrm file."""
    candidates = [
        fpath.parent / "materials.json",
        fpath.parent / f"{fpath.stem}_materials" / "materials.json",
    ]
    for c in candidates:
        if c.exists():
            try:
                return json.loads(c.read_text(encoding="utf-8")), c
            except Exception:
                pass
    return None, None


def cmd_index_local(
    db_path: Path, extra_dirs: list[Path], extract_zips: bool, as_json: bool
) -> int:
    scan_roots: list[tuple[str, Path]] = []
    if SAMPLES_DIR.exists():
        scan_roots.append(("bundled_sample", SAMPLES_DIR))
    if FBX_LIB_DIR.exists():
        scan_roots.append(("bundled_fbx", FBX_LIB_DIR))
    if LOCAL_DIR.exists():
        scan_roots.append(("local_vault", LOCAL_DIR))
    for d in extra_dirs:
        if d.exists():
            scan_roots.append(("custom_dir", d.resolve()))

    # Optional safe zip extraction into assets/local/extracted/<zip_stem>/
    if extract_zips:
        for group, root in list(scan_roots):
            if group in ("bundled_sample", "bundled_fbx"):
                continue
            for zp in root.rglob("*.zip"):
                target_dir = LOCAL_DIR / "extracted" / zp.stem
                if target_dir.exists() and any(target_dir.iterdir()):
                    continue
                try:
                    target_dir.mkdir(parents=True, exist_ok=True)
                    with zipfile.ZipFile(zp, "r") as zf:
                        for info in zf.infolist():
                            # Prevent path traversal
                            out_p = (target_dir / info.filename).resolve()
                            if not str(out_p).startswith(str(target_dir.resolve())):
                                continue
                            if info.is_dir():
                                out_p.mkdir(parents=True, exist_ok=True)
                            else:
                                ext = Path(info.filename).suffix.lower()
                                if ext in ASSET_EXTENSIONS or ext in {".png", ".jpg", ".jpeg", ".txt", ".md", ".pdf"}:
                                    out_p.parent.mkdir(parents=True, exist_ok=True)
                                    with zf.open(info) as src, out_p.open("wb") as dst:
                                        shutil.copyfileobj(src, dst)
                    print(f"[extract] {zp.name} -> {target_dir}", file=sys.stderr)
                except Exception as e:
                    print(f"[warn] failed extracting {zp}: {e}", file=sys.stderr)
        if LOCAL_DIR.exists() and all(r != LOCAL_DIR for _, r in scan_roots):
            scan_roots.append(("local_vault", LOCAL_DIR))

    conn = sqlite3.connect(str(db_path))
    ensure_local_assets_table(conn)
    valid_ids = {row[0] for row in conn.execute("SELECT id FROM items").fetchall()}
    conn.execute("DELETE FROM local_assets")

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    indexed: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    for group, sroot in scan_roots:
        for fpath in sorted(sroot.rglob("*")):
            if not fpath.is_file():
                continue
            ext = fpath.suffix.lower()
            if ext not in ASSET_EXTENSIONS:
                continue
            abs_str = str(fpath.resolve())
            if abs_str in seen_paths:
                continue
            seen_paths.add(abs_str)
            try:
                rel_str = str(fpath.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
            except ValueError:
                rel_str = abs_str.replace("\\", "/")

            booth_id = guess_booth_item_id(fpath, valid_ids)
            is_bundled = group in ("bundled_sample", "bundled_fbx")
            info: dict[str, Any] = {
                "rel_path": rel_str,
                "abs_path": "" if is_bundled else abs_str,
                "file_name": fpath.name,
                "extension": ext,
                "file_size_bytes": fpath.stat().st_size,
                "source_group": group,
                "booth_item_id": booth_id,
                "vrm_version": None,
                "triangle_count": None,
                "vertex_count": None,
                "material_count": None,
                "humanoid_bone_count": None,
                "expression_count": None,
                "spring_bone_chains": None,
                "estimated_height_m": None,
                "shaders": [],
                "meta": {},
            }

            if ext in {".vrm", ".glb"}:
                try:
                    spec = inspect_vrm_binary(fpath)
                    info.update(
                        {
                            "vrm_version": spec["vrm_version"],
                            "triangle_count": spec["triangle_count"],
                            "vertex_count": spec["vertex_count"],
                            "material_count": spec["material_count"],
                            "humanoid_bone_count": spec["humanoid_bone_count"],
                            "expression_count": spec["expression_count"],
                            "spring_bone_chains": spec["spring_bone_chains"],
                            "estimated_height_m": spec["estimated_height_m"],
                            "shaders": spec["shaders"],
                            "meta": spec["meta"],
                        }
                    )
                except Exception as e:
                    info["meta"] = {"parse_error": str(e)}

            mat_manifest, mat_path = load_sibling_materials_json(fpath)
            if mat_manifest:
                vspec = mat_manifest.get("vrm_spec") or {}
                try:
                    mat_rel = str(mat_path.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
                except Exception:
                    mat_rel = str(mat_path)
                tex_files = [
                    str((mat_path.parent / t["file"]).resolve().relative_to(ROOT.resolve())).replace("\\", "/")
                    for t in (mat_manifest.get("textures") or [])
                    if isinstance(t, dict) and t.get("file") and (mat_path.parent / t["file"]).exists()
                ]
                prev_rel = ""
                for cand_prev in (
                    fpath.parent / "preview.png",
                    fpath.parent / "preview.jpg",
                    fpath.parent / f"{fpath.stem}_preview.png",
                    fpath.parent / f"{fpath.stem}_preview.jpg",
                ):
                    if cand_prev.exists():
                        try:
                            prev_rel = str(cand_prev.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
                        except Exception:
                            prev_rel = str(cand_prev)
                        break

                fbx_sub = (mat_manifest.get("fbx_audits") or {}).get(fpath.name) or {}
                info["triangle_count"] = info["triangle_count"] or fbx_sub.get("triangle_count") or mat_manifest.get("triangle_count")
                info["vertex_count"] = info["vertex_count"] or fbx_sub.get("vertex_count") or mat_manifest.get("vertex_count")
                info["material_count"] = info["material_count"] or fbx_sub.get("material_count") or mat_manifest.get("material_count")
                info["humanoid_bone_count"] = info["humanoid_bone_count"] or fbx_sub.get("bone_count") or vspec.get("humanoid_bone_count") or mat_manifest.get("bone_count")
                info["expression_count"] = info["expression_count"] if info["expression_count"] is not None else (fbx_sub.get("shape_key_count") if fbx_sub.get("shape_key_count") is not None else (vspec.get("expression_count") if vspec.get("expression_count") is not None else mat_manifest.get("shape_key_count")))
                info["spring_bone_chains"] = info["spring_bone_chains"] if info["spring_bone_chains"] is not None else vspec.get("spring_bone_chains")
                info["estimated_height_m"] = info["estimated_height_m"] or fbx_sub.get("estimated_height_m") or vspec.get("estimated_height_m")
                info["vrm_version"] = info["vrm_version"] or vspec.get("vrm_version")
                if not info["shaders"] and vspec.get("shaders"):
                    info["shaders"] = vspec["shaders"]
                meta_merged = dict(info["meta"])
                meta_merged.update({
                    "name": mat_manifest.get("name") or fpath.stem,
                    "collection": mat_manifest.get("collection") or group,
                    "style": mat_manifest.get("style") or "",
                    "license": mat_manifest.get("license") or "",
                    "source": mat_manifest.get("source") or "",
                    "materials_json": mat_rel,
                    "textures": tex_files,
                    "texture_count": len(tex_files),
                    "preview": prev_rel,
                    "material_names": [m.get("name") for m in (mat_manifest.get("materials") or []) if m.get("name")],
                })
                info["meta"] = meta_merged

            conn.execute(
                """
                INSERT OR REPLACE INTO local_assets (
                    rel_path, abs_path, file_name, extension, file_size_bytes,
                    source_group, booth_item_id, vrm_version, triangle_count,
                    vertex_count, material_count, humanoid_bone_count,
                    expression_count, spring_bone_chains, estimated_height_m,
                    shaders_json, meta_json, indexed_at
                ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    info["rel_path"],
                    info["abs_path"],
                    info["file_name"],
                    info["extension"],
                    info["file_size_bytes"],
                    info["source_group"],
                    info["booth_item_id"],
                    info["vrm_version"],
                    info["triangle_count"],
                    info["vertex_count"],
                    info["material_count"],
                    info["humanoid_bone_count"],
                    info["expression_count"],
                    info["spring_bone_chains"],
                    info["estimated_height_m"],
                    json.dumps(info["shaders"], ensure_ascii=False),
                    json.dumps(info["meta"], ensure_ascii=False),
                    now,
                ),
            )
            indexed.append(info)

    conn.commit()
    conn.close()

    # Save portable manifest for bundled samples & FBX library
    bundled = [x for x in indexed if x["source_group"] in ("bundled_sample", "bundled_fbx")]
    manifest_path = ROOT / "database" / "bundled_assets.json"
    manifest_path.write_text(
        json.dumps(
            {
                "indexed_at_utc": now,
                "count": len(bundled),
                "fbx_count": sum(1 for x in bundled if x["extension"] == ".fbx"),
                "vrm_count": sum(1 for x in bundled if x["extension"] == ".vrm"),
                "assets": bundled,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    if as_json:
        print(json.dumps(indexed, ensure_ascii=False, indent=2))
    else:
        print(f"Indexed **{len(indexed)}** local 3D asset files ({len(bundled)} bundled in repo).\n")
        print_assets_table(indexed)
    return 0


def print_assets_table(assets: list[dict[str, Any]]) -> None:
    if not assets:
        print("No local .vrm/.fbx/.blend assets indexed yet. Run `python scripts/vrm_assets.py index-local`.")
        return
    print("| File | Ext | Size | Group | VRM | Tris | Bones | Expr | Height | Path |")
    print("| --- | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | --- |")
    for a in assets:
        mb = f"{a['file_size_bytes'] / (1024*1024):.2f} MB"
        tris = f"{a['triangle_count']:,}" if a.get("triangle_count") else "-"
        bones = str(a["humanoid_bone_count"]) if a.get("humanoid_bone_count") else "-"
        expr = str(a["expression_count"]) if a.get("expression_count") else "-"
        ht = f"{a['estimated_height_m']:.2f}m" if a.get("estimated_height_m") else "-"
        vrm = (a.get("vrm_version") or "-").split(" ")[0]
        print(
            f"| `{a['file_name']}` | `{a['extension']}` | {mb} | `{a['source_group']}` | "
            f"`{vrm}` | {tris} | {bones} | {expr} | {ht} | `{a['rel_path']}` |"
        )


def cmd_list(db_path: Path, ext_filter: str | None, as_json: bool) -> int:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    ensure_local_assets_table(conn)
    sql = "SELECT * FROM local_assets"
    params: list[Any] = []
    if ext_filter:
        e = ext_filter.lower()
        if not e.startswith("."):
            e = "." + e
        sql += " WHERE extension = ?"
        params.append(e)
    sql += " ORDER BY source_group, file_name"
    rows = []
    for r in conn.execute(sql, params).fetchall():
        d = dict(r)
        if not d.get("abs_path") and d.get("rel_path"):
            d["abs_path"] = str((ROOT / d["rel_path"]).resolve())
        rows.append(d)
    conn.close()

    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print_assets_table(rows)
    return 0


def download_file(url: str, dest: Path, cookie: str | None = None) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": USER_AGENT}
    if cookie:
        headers["Cookie"] = cookie
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        final_url = resp.geturl()
        if "users/sign_in" in final_url or "accounts.pixiv.net" in final_url:
            raise PermissionError(
                "Booth redirected to login. Supply your own authenticated Booth session cookie via BOOTH_COOKIE env var or download manually in your browser."
            )
        with dest.open("wb") as f:
            shutil.copyfileobj(resp, f)
    return dest


def cmd_fetch_previews(db_path: Path, item_id: int, out_dir: Path | None, as_json: bool) -> int:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT id, name, image_urls_json FROM items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if not row:
        print(f"[error] Item {item_id} not found in database.", file=sys.stderr)
        return 1

    urls = json.loads(row["image_urls_json"])
    target = out_dir or (PREVIEWS_DIR / str(item_id))
    saved: list[str] = []
    for idx, u in enumerate(urls, 1):
        ext = Path(u.split("?")[0]).suffix or ".jpg"
        fp = target / f"{item_id}_{idx:02d}{ext}"
        if not fp.exists():
            download_file(u, fp)
        saved.append(str(fp.resolve()))

    if as_json:
        print(json.dumps({"item_id": item_id, "name": row["name"], "files": saved}, ensure_ascii=False, indent=2))
    else:
        print(f"Downloaded **{len(saved)}** preview images for [{item_id}] {row['name']}:")
        for s in saved:
            print(f"- `{s}`")
    return 0


def cmd_fetch_booth(
    db_path: Path, item_id: int, cookie: str | None, extract: bool, as_json: bool
) -> int:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    row = conn.execute(
        "SELECT id, name, url, free_variations_json FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    conn.close()
    if not row:
        print(f"[error] Item {item_id} not found in database.", file=sys.stderr)
        return 1

    fvars = json.loads(row["free_variations_json"])
    if not cookie:
        print(
            f"[auth-required] Booth.pm requires a logged-in Booth/Pixiv session to download free files for item {item_id}.\n"
            f"1. Open in browser: {row['url']}\n"
            f"2. Download the free ZIP/VRM into: {LOCAL_DIR / f'booth_{item_id}'}\n"
            f"3. Index it so agents can access it directly:\n"
            f"   python scripts/vrm_assets.py index-local --extract\n\n"
            f"Or pass your own authenticated Booth session cookie via env var BOOTH_COOKIE.",
            file=sys.stderr,
        )
        return 2

    out_dir = LOCAL_DIR / f"booth_{item_id}"
    downloaded: list[str] = []
    for fv in fvars:
        for f in fv.get("files") or []:
            u = f.get("url")
            fname = re.sub(r'[<>:"/\\|?*]', "_", f.get("name") or f"file_{item_id}")
            if not u:
                continue
            dest = out_dir / fname
            download_file(u, dest, cookie=cookie)
            downloaded.append(str(dest.resolve()))

    if extract:
        cmd_index_local(db_path, [], extract_zips=True, as_json=False)

    if as_json:
        print(json.dumps({"item_id": item_id, "downloaded": downloaded}, ensure_ascii=False, indent=2))
    else:
        print(f"Downloaded {len(downloaded)} files for item {item_id}:")
        for d in downloaded:
            print(f"- `{d}`")
    return 0


def find_blender(explicit: str | None = None) -> str | None:
    if explicit and Path(explicit).exists():
        return explicit
    which = shutil.which("blender")
    if which:
        return which
    candidates = [
        r"D:\steam\steamapps\common\Blender\blender.exe",
        r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
    ]
    for base in [Path(r"C:\Program Files\Blender Foundation"), Path(r"D:\Program Files\Blender Foundation")]:
        if base.exists():
            for p in sorted(base.glob("*/blender.exe"), reverse=True):
                candidates.insert(0, str(p))
    for c in candidates:
        if Path(c).exists():
            return c
    return None


def cmd_convert_fbx(
    input_vrm: Path, output_fbx: Path | None, blender_bin: str | None, also_blend: bool
) -> int:
    blender = find_blender(blender_bin)
    if not blender:
        print("[error] Blender executable not found. Pass --blender <path/to/blender.exe>.", file=sys.stderr)
        return 1
    if not input_vrm.exists():
        print(f"[error] Input file not found: {input_vrm}", file=sys.stderr)
        return 1

    out_fbx = output_fbx or input_vrm.with_suffix(".fbx")
    out_fbx.parent.mkdir(parents=True, exist_ok=True)
    out_blend = out_fbx.with_suffix(".blend") if also_blend else None

    # glTF importer accepts .glb; create temporary symlink/copy with .glb if input ends with .vrm
    tmp_glb = input_vrm.with_name(f"._tmp_{input_vrm.stem}.glb")
    shutil.copy2(input_vrm, tmp_glb)

    py_expr = (
        "import bpy, sys; "
        "bpy.ops.wm.read_factory_settings(use_empty=True); "
        f"bpy.ops.import_scene.gltf(filepath=r'{tmp_glb.resolve()}'); "
        f"bpy.ops.export_scene.fbx(filepath=r'{out_fbx.resolve()}', use_selection=False, "
        "path_mode='AUTO', embed_textures=False, add_leaf_bones=False, bake_anim=False); "
    )
    if out_blend:
        py_expr += f"bpy.ops.wm.save_as_mainfile(filepath=r'{out_blend.resolve()}'); "

    try:
        res = subprocess.run(
            [blender, "--background", "--factory-startup", "--python-expr", py_expr],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if res.returncode != 0 or not out_fbx.exists():
            print(res.stdout[-1200:], file=sys.stderr)
            print(res.stderr[-1200:], file=sys.stderr)
            return 1
        print(f"[ok] exported {out_fbx} ({out_fbx.stat().st_size / (1024*1024):.2f} MB)")
        if out_blend and out_blend.exists():
            print(f"[ok] saved {out_blend} ({out_blend.stat().st_size / (1024*1024):.2f} MB)")
        return 0
    finally:
        if tmp_glb.exists():
            tmp_glb.unlink()


def cmd_fetch_open_samples(names: list[str], out_dir: Path) -> int:
    targets = list(OPEN_SAMPLE_CATALOG.keys()) if ("all" in names or not names) else names
    for name in targets:
        if name not in OPEN_SAMPLE_CATALOG:
            print(f"[warn] unknown sample '{name}'. Available: {', '.join(OPEN_SAMPLE_CATALOG)}", file=sys.stderr)
            continue
        meta = OPEN_SAMPLE_CATALOG[name]
        vrm_dest = out_dir / f"{name}.vrm"
        if not vrm_dest.exists():
            print(f"[download] {name}.vrm ...", flush=True)
            download_file(meta["vrm_url"], vrm_dest)
        if meta.get("preview_url"):
            pext = Path(meta["preview_url"]).suffix or ".png"
            pdest = out_dir / f"{name}_preview{pext}"
            if not pdest.exists():
                download_file(meta["preview_url"], pdest)
        spec = inspect_vrm_binary(vrm_dest)
        print(
            f"[ok] {name}.vrm | {spec['file_size_mb']} MB | VRM {spec['vrm_version']} | "
            f"tris={spec['triangle_count']:,} | bones={spec['humanoid_bone_count']} | "
            f"expr={spec['expression_count']} | height={spec['estimated_height_m']}m | "
            f"meta_license={spec['meta'].get('licenseName') or spec['meta'].get('licenseUrl')}"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Direct VRM / FBX / Blend Asset Access & Binary Inspector."
    )
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Path to vrm_models.sqlite")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_insp = sub.add_parser("inspect-file", help="Parse .vrm or .glb binary header & geometry stats")
    p_insp.add_argument("path", type=Path, help="Path to .vrm or .glb file")
    p_insp.add_argument("--json", action="store_true")

    p_list = sub.add_parser("list", help="List immediately accessible local .vrm/.fbx/.blend files")
    p_list.add_argument("--ext", type=str, help="Filter by extension (vrm, fbx, blend, glb)")
    p_list.add_argument("--json", action="store_true")

    p_idx = sub.add_parser("index-local", help="Scan & index local .vrm/.fbx/.blend folders into SQLite")
    p_idx.add_argument("dirs", nargs="*", type=Path, help="Optional extra local directories to scan")
    p_idx.add_argument("--extract", action="store_true", help="Auto-extract .zip archives in local vault")
    p_idx.add_argument("--json", action="store_true")

    p_prev = sub.add_parser("fetch-previews", help="Download public preview images for a Booth item ID")
    p_prev.add_argument("item_id", type=int)
    p_prev.add_argument("--out", type=Path, default=None)
    p_prev.add_argument("--json", action="store_true")

    p_booth = sub.add_parser("fetch-booth", help="Download free Booth item using your authenticated BOOTH_COOKIE")
    p_booth.add_argument("item_id", type=int)
    p_booth.add_argument("--cookie", type=str, default=os.environ.get("BOOTH_COOKIE"))
    p_booth.add_argument("--cookie-file", type=Path, default=None)
    p_booth.add_argument("--no-extract", action="store_true")
    p_booth.add_argument("--json", action="store_true")

    p_conv = sub.add_parser("convert-fbx", help="Convert a .vrm file to .fbx (and optional .blend) via Blender")
    p_conv.add_argument("input_vrm", type=Path)
    p_conv.add_argument("output_fbx", nargs="?", type=Path, default=None)
    p_conv.add_argument("--blender", type=str, default=None)
    p_conv.add_argument("--blend", action="store_true", help="Also save .blend file")

    p_samp = sub.add_parser("fetch-open-samples", help="Download official open-licensed VRM sample models")
    p_samp.add_argument("names", nargs="*", help=f"Sample names or 'all'. Available: {', '.join(OPEN_SAMPLE_CATALOG)}")
    p_samp.add_argument("--out", type=Path, default=SAMPLES_DIR)

    args = parser.parse_args()

    if args.cmd == "inspect-file":
        spec = inspect_vrm_binary(args.path)
        if args.json:
            print(json.dumps(spec, ensure_ascii=False, indent=2))
        else:
            print(f"# Binary VRM Inspection: `{spec['file_name']}`")
            print(f"- **Path:** `{spec['file_path']}` ({spec['file_size_mb']} MB)")
            print(f"- **VRM Spec:** `{spec['vrm_version']}` | **Generator:** `{spec['generator']}`")
            print(f"- **Geometry:** `{spec['triangle_count']:,}` tris | `{spec['vertex_count']:,}` verts | `{spec['mesh_count']}` meshes | `{spec['material_count']}` materials | `{spec['texture_count']}` textures")
            print(f"- **Estimated Height:** `{spec['estimated_height_m']} m`")
            print(f"- **Rig:** `{spec['humanoid_bone_count']}` Humanoid bones | `{spec['spring_bone_chains']}` SpringBone chains (`{spec['spring_bone_joints']}` joints, `{spec['spring_bone_colliders']}` colliders)")
            print(f"- **Expressions:** `{spec['expression_count']}` presets/custom (`{spec['morph_target_count']}` morph targets, ARKit-likely={spec['arkit_likely']})")
            print(f"- **Shaders:** {', '.join(spec['shaders']) or '-'}")
            print(f"- **Meta:** `{json.dumps(spec['meta'], ensure_ascii=False)}`")
            if spec["expressions"]:
                print(f"- **Expression List:** {', '.join(spec['expressions'][:30])}")
        return 0

    if args.cmd == "list":
        return cmd_list(args.db, args.ext, args.json)
    if args.cmd == "index-local":
        return cmd_index_local(args.db, args.dirs, args.extract, args.json)
    if args.cmd == "fetch-previews":
        return cmd_fetch_previews(args.db, args.item_id, args.out, args.json)
    if args.cmd == "fetch-booth":
        cookie = args.cookie
        if not cookie and args.cookie_file and args.cookie_file.exists():
            cookie = args.cookie_file.read_text(encoding="utf-8").strip()
        return cmd_fetch_booth(args.db, args.item_id, cookie, not args.no_extract, args.json)
    if args.cmd == "convert-fbx":
        return cmd_convert_fbx(args.input_vrm, args.output_fbx, args.blender, args.blend)
    if args.cmd == "fetch-open-samples":
        return cmd_fetch_open_samples(args.names, args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
