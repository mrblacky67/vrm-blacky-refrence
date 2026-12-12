#!/usr/bin/env python3
"""
Package local Pochi 1.2.0 (VRChat/Booth) and Rossi (PMX) reference models into:
  - assets/fbx/vrchat_mmd_anime/Pochi/  (9 official .fbx files + extracted textures + UV maps + preview + materials.json)
  - assets/fbx/vrchat_mmd_anime/Rossi/  (Rossi.pmx + converted rigged Rossi.fbx + textures + other_tex + materials.json)
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import vrm_assets  # noqa: E402

POCHI_SRC = Path(r"C:\Users\haikal\Downloads\PochibyKT_Pochi_1.2.0\PochibyKT_Pochi_1.2.0")
ROSSI_SRC = Path(r"C:\Users\haikal\Downloads\Rossi")
OUT_BASE = ROOT / "assets" / "fbx" / "vrchat_mmd_anime"

PMX_AND_AUDIT_BLENDER_PY = r'''
import bpy
import json
import struct
import sys
from pathlib import Path
from mathutils import Vector

def read_pmx_text(f, enc):
    n = struct.unpack("<i", f.read(4))[0]
    return f.read(n).decode(enc, errors="replace") if n > 0 else ""

def read_idx(f, sz, signed=True):
    if sz == 1:
        return struct.unpack("<b" if signed else "<B", f.read(1))[0]
    if sz == 2:
        return struct.unpack("<h" if signed else "<H", f.read(2))[0]
    if sz == 4:
        return struct.unpack("<i" if signed else "<I", f.read(4))[0]
    raise ValueError(f"bad idx size {sz}")

def import_pmx_to_blender(pmx_path: Path, tex_root: Path):
    with pmx_path.open("rb") as f:
        sig = f.read(4)
        assert sig == b"PMX ", f"Invalid PMX signature: {sig}"
        ver = struct.unpack("<f", f.read(4))[0]
        gcnt = struct.unpack("<B", f.read(1))[0]
        g = list(f.read(gcnt))
        enc = "utf-16-le" if g[0] == 0 else "utf-8"
        add_uv = g[1]
        v_sz, t_sz, m_sz, b_sz, morph_sz, rb_sz = g[2], g[3], g[4], g[5], g[6], g[7]

        model_name = read_pmx_text(f, enc)
        model_name_en = read_pmx_text(f, enc)
        comment = read_pmx_text(f, enc)
        comment_en = read_pmx_text(f, enc)

        # Vertices
        vcount = struct.unpack("<i", f.read(4))[0]
        verts = []
        uvs = []
        weights = []
        scale = 0.08  # Standard MMD unit -> meters (1 MMD unit ~ 8 cm)
        for _ in range(vcount):
            px, py, pz = struct.unpack("<3f", f.read(12))
            nx, ny, nz = struct.unpack("<3f", f.read(12))
            u, v = struct.unpack("<2f", f.read(8))
            if add_uv > 0:
                f.read(16 * add_uv)
            wtype = struct.unpack("<B", f.read(1))[0]
            vw = []
            if wtype == 0:  # BDEF1
                b0 = read_idx(f, b_sz, True)
                if b0 >= 0:
                    vw.append((b0, 1.0))
            elif wtype == 1:  # BDEF2
                b0 = read_idx(f, b_sz, True)
                b1 = read_idx(f, b_sz, True)
                w0 = struct.unpack("<f", f.read(4))[0]
                if b0 >= 0:
                    vw.append((b0, w0))
                if b1 >= 0:
                    vw.append((b1, 1.0 - w0))
            elif wtype == 2:  # BDEF4
                bs = [read_idx(f, b_sz, True) for _ in range(4)]
                ws = struct.unpack("<4f", f.read(16))
                for b, w in zip(bs, ws):
                    if b >= 0 and w > 0.0:
                        vw.append((b, w))
            elif wtype == 3:  # SDEF
                b0 = read_idx(f, b_sz, True)
                b1 = read_idx(f, b_sz, True)
                w0 = struct.unpack("<f", f.read(4))[0]
                f.read(36)  # C, R0, R1
                if b0 >= 0:
                    vw.append((b0, w0))
                if b1 >= 0:
                    vw.append((b1, 1.0 - w0))
            elif wtype == 4:  # QDEF
                bs = [read_idx(f, b_sz, True) for _ in range(4)]
                ws = struct.unpack("<4f", f.read(16))
                for b, w in zip(bs, ws):
                    if b >= 0 and w > 0.0:
                        vw.append((b, w))
            _edge = struct.unpack("<f", f.read(4))[0]
            # MMD (+X left, +Y up, -Z front) -> Blender (+X right, -Y front, +Z up)
            verts.append((-px * scale, pz * scale, py * scale))
            uvs.append((u, 1.0 - v))
            weights.append(vw)

        # Faces (triangles)
        icount = struct.unpack("<i", f.read(4))[0]
        indices = [read_idx(f, v_sz, False) for _ in range(icount)]
        tris = [(indices[i], indices[i+2], indices[i+1]) for i in range(0, icount, 3)]

        # Textures
        tcount = struct.unpack("<i", f.read(4))[0]
        tex_paths = [read_pmx_text(f, enc) for _ in range(tcount)]

        # Materials
        mcount = struct.unpack("<i", f.read(4))[0]
        mats_raw = []
        for _ in range(mcount):
            mn = read_pmx_text(f, enc)
            mn_en = read_pmx_text(f, enc)
            diff = struct.unpack("<4f", f.read(16))
            spec = struct.unpack("<3f", f.read(12))
            spec_p = struct.unpack("<f", f.read(4))[0]
            amb = struct.unpack("<3f", f.read(12))
            flags = struct.unpack("<B", f.read(1))[0]
            edge_c = struct.unpack("<4f", f.read(16))
            edge_s = struct.unpack("<f", f.read(4))[0]
            tex_i = read_idx(f, t_sz, True)
            sph_i = read_idx(f, t_sz, True)
            sph_m = struct.unpack("<B", f.read(1))[0]
            toon_f = struct.unpack("<B", f.read(1))[0]
            if toon_f == 0:
                _toon_i = read_idx(f, t_sz, True)
            else:
                _toon_i = struct.unpack("<B", f.read(1))[0]
            _memo = read_pmx_text(f, enc)
            face_idx_cnt = struct.unpack("<i", f.read(4))[0]
            mats_raw.append({
                "name": mn_en or mn or f"Mat_{len(mats_raw)}",
                "name_jp": mn,
                "diffuse": list(diff),
                "tex_idx": tex_i,
                "tri_count": face_idx_cnt // 3,
            })

        # Bones
        bcount = struct.unpack("<i", f.read(4))[0]
        bones_raw = []
        for _ in range(bcount):
            bn = read_pmx_text(f, enc)
            bn_en = read_pmx_text(f, enc)
            bx, by, bz = struct.unpack("<3f", f.read(12))
            parent_i = read_idx(f, b_sz, True)
            _layer = struct.unpack("<i", f.read(4))[0]
            bflag = struct.unpack("<H", f.read(2))[0]
            tail_pos = None
            tail_idx = -1
            if bflag & 0x0001:
                tail_idx = read_idx(f, b_sz, True)
            else:
                tx, ty, tz = struct.unpack("<3f", f.read(12))
                tail_pos = (-tx * scale, tz * scale, ty * scale)
            if (bflag & 0x0100) or (bflag & 0x0200):
                _ip = read_idx(f, b_sz, True)
                _ir = struct.unpack("<f", f.read(4))[0]
            if bflag & 0x0400:
                f.read(12)
            if bflag & 0x0800:
                f.read(24)
            if bflag & 0x2000:
                f.read(4)
            if bflag & 0x0020:
                _ik_t = read_idx(f, b_sz, True)
                _ik_l = struct.unpack("<i", f.read(4))[0]
                _ik_a = struct.unpack("<f", f.read(4))[0]
                ik_cnt = struct.unpack("<i", f.read(4))[0]
                for _ in range(ik_cnt):
                    _lb = read_idx(f, b_sz, True)
                    lim = struct.unpack("<B", f.read(1))[0]
                    if lim:
                        f.read(24)
            bones_raw.append({
                "name": bn_en or bn or f"Bone_{len(bones_raw)}",
                "name_jp": bn,
                "head": (-bx * scale, bz * scale, by * scale),
                "parent": parent_i,
                "tail_idx": tail_idx,
                "tail_off": tail_pos,
            })

    # Build Blender Scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm_data = bpy.data.armatures.new("Rossi_Armature")
    arm_obj = bpy.data.objects.new("Rossi_Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    ebones = []
    used_bnames = set()
    final_bnames = []
    for idx, b in enumerate(bones_raw):
        base = b["name"]
        nm = base
        c = 1
        while nm in used_bnames:
            nm = f"{base}_{c}"
            c += 1
        used_bnames.add(nm)
        final_bnames.append(nm)
        eb = arm_data.edit_bones.new(nm)
        h = Vector(b["head"])
        eb.head = h
        if b["tail_idx"] >= 0 and b["tail_idx"] < len(bones_raw):
            t = Vector(bones_raw[b["tail_idx"]]["head"])
        elif b["tail_off"] is not None:
            t = h + Vector(b["tail_off"])
        else:
            t = h + Vector((0.0, 0.0, 0.05))
        if (t - h).length < 0.002:
            t = h + Vector((0.0, 0.0, 0.04))
        eb.tail = t
        ebones.append(eb)

    for idx, b in enumerate(bones_raw):
        pi = b["parent"]
        if 0 <= pi < len(ebones) and pi != idx:
            ebones[idx].parent = ebones[pi]
    bpy.ops.object.mode_set(mode="OBJECT")

    mesh = bpy.data.meshes.new("Rossi_Mesh")
    mesh.from_pydata(verts, [], tris)
    mesh.update()
    mesh_obj = bpy.data.objects.new("Rossi", mesh)
    bpy.context.collection.objects.link(mesh_obj)

    # UVs
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            vi = mesh.loops[li].vertex_index
            uv_layer.data[li].uv = uvs[vi]

    # Smooth shading
    for p in mesh.polygons:
        p.use_smooth = True

    # Materials & Textures
    tri_cursor = 0
    for mi, mr in enumerate(mats_raw):
        mat = bpy.data.materials.new(name=mr["name"])
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = tuple(mr["diffuse"][:4])
            bsdf.inputs["Roughness"].default_value = 0.75
        if 0 <= mr["tex_idx"] < len(tex_paths):
            rel_t = tex_paths[mr["tex_idx"]].replace("\\", "/")
            cand = tex_root / rel_t
            if not cand.exists():
                cand = tex_root / "textures" / Path(rel_t).name
            if not cand.exists():
                cand = tex_root / "other_tex" / Path(rel_t).name
            if cand.exists() and bsdf:
                img = bpy.data.images.load(str(cand), check_existing=True)
                tex_n = nt.nodes.new("ShaderNodeTexImage")
                tex_n.image = img
                nt.links.new(tex_n.outputs["Color"], bsdf.inputs["Base Color"])
                if any(k in mr["name"].lower() or k in cand.name.lower() for k in ("eye", "lash", "brow", "hair", "alpha", "emotion")):
                    nt.links.new(tex_n.outputs["Alpha"], bsdf.inputs["Alpha"])
        mesh.materials.append(mat)
        for ti in range(tri_cursor, min(tri_cursor + mr["tri_count"], len(mesh.polygons))):
            mesh.polygons[ti].material_index = mi
        tri_cursor += mr["tri_count"]

    # Vertex groups & Armature modifier
    vgroups = {}
    for vi, vw in enumerate(weights):
        for bi, w in vw:
            if 0 <= bi < len(final_bnames) and w > 0.0:
                bn = final_bnames[bi]
                vg = vgroups.get(bn)
                if vg is None:
                    vg = mesh_obj.vertex_groups.new(name=bn)
                    vgroups[bn] = vg
                vg.add([vi], w, "ADD")

    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mesh_obj.parent = arm_obj

    return {
        "model_name": model_name,
        "model_name_en": model_name_en,
        "verts": len(verts),
        "tris": len(tris),
        "bones": len(final_bnames),
        "materials": len(mats_raw),
    }

def audit_fbx_file(fbx_path: Path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(fbx_path), ignore_leaf_bones=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    tris = 0
    verts = 0
    skeys = []
    z_min, z_max = None, None
    for m in meshes:
        m.data.calc_loop_triangles()
        tris += len(m.data.loop_triangles)
        verts += len(m.data.vertices)
        for corner in m.bound_box:
            wc = m.matrix_world @ Vector(corner)
            z_min = wc.z if z_min is None else min(z_min, wc.z)
            z_max = wc.z if z_max is None else max(z_max, wc.z)
        if m.data.shape_keys and m.data.shape_keys.key_blocks:
            for kb in m.data.shape_keys.key_blocks:
                if kb.name != "Basis" and kb.name not in skeys:
                    skeys.append(kb.name)
    bones = [b.name for a in arms for b in a.data.bones]
    mats = [{"name": m.name, "use_nodes": bool(m.use_nodes)} for m in bpy.data.materials]
    h = round(z_max - z_min, 3) if (z_min is not None and z_max is not None) else None
    if h and 0.005 < h < 0.05:
        h = round(h * 100.0, 2)
    return {
        "mesh_count": len(meshes),
        "triangle_count": tris,
        "vertex_count": verts,
        "bone_count": len(bones),
        "shape_key_count": len(skeys),
        "shape_keys": skeys[:60],
        "material_count": len(mats),
        "materials": mats,
        "estimated_height_m": h,
    }

def main():
    argv = sys.argv
    idx = argv.index("--")
    cfg = json.loads(Path(argv[idx + 1]).read_text(encoding="utf-8"))
    out = {}

    # 1. Convert Rossi.pmx -> Rossi.fbx
    rossi_dir = Path(cfg["rossi_dir"])
    rossi_pmx = rossi_dir / "Rossi.pmx"
    rossi_fbx = rossi_dir / "Rossi.fbx"
    r_info = import_pmx_to_blender(rossi_pmx, rossi_dir)
    bpy.ops.export_scene.fbx(
        filepath=str(rossi_fbx),
        use_selection=False,
        path_mode="COPY",
        embed_textures=False,
        add_leaf_bones=False,
        bake_anim=False,
    )
    r_audit = audit_fbx_file(rossi_fbx)
    out["rossi"] = {"pmx_import": r_info, "fbx_audit": r_audit}

    # 2. Audit Pochi FBXs
    pochi_dir = Path(cfg["pochi_dir"])
    out["pochi"] = {}
    for fbx in sorted(pochi_dir.glob("*.fbx")):
        out["pochi"][fbx.name] = audit_fbx_file(fbx)

    Path(argv[idx + 2]).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
'''


def resize_pngs(folder: Path, max_dim: int = 1024) -> None:
    blender_bin = vrm_assets.find_blender()
    if not blender_bin:
        return
    py = f"""
import bpy
from pathlib import Path
root = Path(r"{folder}")
resized = 0
for p in sorted(root.rglob("*.png")):
    if any(k in p.name for k in ("LUT", "lut", "Ramp", "ramp", "SDF", "RS", "RD", "ST", "UV")):
        continue
    if p.stat().st_size < 300_000:
        continue
    try:
        img = bpy.data.images.load(str(p), check_existing=False)
        img.alpha_mode = "CHANNEL_PACKED"
        w, h = img.size[0], img.size[1]
        if max(w, h) > {max_dim}:
            scale = float({max_dim}) / float(max(w, h))
            img.scale(max(16, int(round(w * scale))), max(16, int(round(h * scale))))
            img.filepath_raw = str(p)
            img.file_format = "PNG"
            img.save()
            resized += 1
        bpy.data.images.remove(img)
    except Exception:
        pass
print(f"[opt] Safely resized {{resized}} PNGs in {folder.name} to max {max_dim}px (CHANNEL_PACKED).")
"""
    r = subprocess.run([blender_bin, "--background", "--factory-startup", "--python-expr", py], capture_output=True, text=True, timeout=180)
    for line in r.stdout.splitlines():
        if "[opt]" in line:
            print(line, flush=True)


def extract_pochi() -> Path:
    pochi_dir = OUT_BASE / "Pochi"
    if pochi_dir.exists():
        shutil.rmtree(pochi_dir)
    tex_dir = pochi_dir / "textures"
    uv_dir = pochi_dir / "uv_guides"
    pochi_dir.mkdir(parents=True, exist_ok=True)
    tex_dir.mkdir(parents=True, exist_ok=True)
    uv_dir.mkdir(parents=True, exist_ok=True)

    # Extract FBX & PNG textures from PochibyKT_Pochi_1.2.0.unitypackage
    upkg = POCHI_SRC / "PochibyKT_Pochi_1.2.0.unitypackage"
    guid_paths: dict[str, str] = {}
    with tarfile.open(upkg, "r:gz") as tf:
        members = tf.getmembers()
        for m in members:
            parts = m.name.split("/")
            if len(parts) == 2 and parts[1] == "pathname":
                p = tf.extractfile(m).read().decode("utf-8", "ignore").splitlines()[0].strip()
                guid_paths[parts[0]] = p
        seen_tex: set[str] = set()
        for m in members:
            parts = m.name.split("/")
            if len(parts) != 2 or parts[1] != "asset":
                continue
            p = guid_paths.get(parts[0], "")
            low = p.lower()
            fname = Path(p).name
            if low.endswith(".fbx"):
                dest = pochi_dir / fname
                with tf.extractfile(m) as src, dest.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
            elif low.endswith(".png"):
                if fname in seen_tex:
                    fname = f"{Path(p).parent.name}_{fname}"
                seen_tex.add(fname)
                dest = tex_dir / fname
                with tf.extractfile(m) as src, dest.open("wb") as dst:
                    shutil.copyfileobj(src, dst)

    # Copy official thumbnail, UV maps, and Expressions readme
    thumb = POCHI_SRC / "アバターサムネ.png"
    if thumb.exists():
        shutil.copy2(thumb, pochi_dir / "preview.png")
    for uv in (POCHI_SRC / "PSD" / "UV").glob("*.png"):
        shutil.copy2(uv, uv_dir / uv.name)
    for txt in ["Expressionsメニューの説明書.txt", "更新履歴.txt"]:
        tp = POCHI_SRC / txt
        if tp.exists():
            shutil.copy2(tp, pochi_dir / txt)

    resize_pngs(pochi_dir, max_dim=1024)
    print(f"[pochi] extracted {len(list(pochi_dir.glob('*.fbx')))} FBX + {len(list(tex_dir.glob('*.png')))} textures", flush=True)
    return pochi_dir


def copy_rossi() -> Path:
    rossi_dir = OUT_BASE / "Rossi"
    if rossi_dir.exists():
        shutil.rmtree(rossi_dir)
    tex_dir = rossi_dir / "textures"
    other_dir = rossi_dir / "other_tex"
    rossi_dir.mkdir(parents=True, exist_ok=True)
    tex_dir.mkdir(parents=True, exist_ok=True)
    other_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(ROSSI_SRC / "Rossi.pmx", rossi_dir / "Rossi.pmx")
    for p in (ROSSI_SRC / "textures").glob("*"):
        if p.is_file():
            shutil.copy2(p, tex_dir / p.name)
    for p in (ROSSI_SRC / "other tex").glob("*"):
        if p.is_file():
            shutil.copy2(p, other_dir / p.name)

    resize_pngs(rossi_dir, max_dim=1024)
    print(f"[rossi] staged Rossi.pmx + {len(list(tex_dir.glob('*.png')))} base textures + {len(list(other_dir.glob('*.png')))} NPR/SDF/Normal textures", flush=True)
    return rossi_dir


def main() -> int:
    blender_bin = vrm_assets.find_blender()
    if not blender_bin:
        print("[error] Blender not found!", file=sys.stderr)
        return 1

    pochi_dir = extract_pochi()
    rossi_dir = copy_rossi()

    work = Path(tempfile.mkdtemp(prefix="pochi_rossi_"))
    script_p = work / "worker.py"
    cfg_p = work / "cfg.json"
    out_p = work / "out.json"
    script_p.write_text(PMX_AND_AUDIT_BLENDER_PY, encoding="utf-8")
    cfg_p.write_text(json.dumps({"pochi_dir": str(pochi_dir), "rossi_dir": str(rossi_dir)}), encoding="utf-8")

    proc = subprocess.run(
        [blender_bin, "--background", "--factory-startup", "--python", str(script_p), "--", str(cfg_p), str(out_p)],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if proc.returncode != 0 or not out_p.exists():
        print(proc.stdout[-1200:], file=sys.stderr)
        print(proc.stderr[-1200:], file=sys.stderr)
        return 1

    res = json.loads(out_p.read_text(encoding="utf-8"))
    shutil.rmtree(work, ignore_errors=True)

    # Write uniform materials.json for Pochi & Rossi
    pochi_main = res["pochi"].get("Pochi.fbx") or {}
    pochi_tex = [
        {"file": f"textures/{p.name}", "size_bytes": p.stat().st_size}
        for p in sorted((pochi_dir / "textures").glob("*.png"))
    ]
    pochi_manifest = {
        "slug": "Pochi",
        "name": "Pochi v1.2.0 (VRChat / Booth Anime Avatar by Pochi by KT)",
        "collection": "vrchat_mmd_anime",
        "style": "anime_vrchat_booth_reference",
        "license": "Personal / Study Reference (Pochi by KT — Booth #6283622, free VRChat/VRM avatar)",
        "source": "https://pochibykt.booth.pm/items/6283622",
        "fbx_file": "Pochi.fbx",
        "all_fbx_files": [p.name for p in sorted(pochi_dir.glob("*.fbx"))],
        "fbx_audits": res["pochi"],
        "triangle_count": pochi_main.get("triangle_count"),
        "vertex_count": pochi_main.get("vertex_count"),
        "bone_count": pochi_main.get("bone_count"),
        "shape_key_count": pochi_main.get("shape_key_count"),
        "shape_keys": pochi_main.get("shape_keys") or [],
        "material_count": pochi_main.get("material_count"),
        "materials": pochi_main.get("materials") or [],
        "textures": pochi_tex,
        "uv_guides": [f"uv_guides/{p.name}" for p in sorted((pochi_dir / "uv_guides").glob("*.png"))],
        "vrm_spec": {
            "vrm_version": "VRChat-FBX + VRM",
            "estimated_height_m": pochi_main.get("estimated_height_m"),
            "shaders": ["lilToon / MToon (BodyMask01-03, Hair_Mixed_AO, Hair03Normal)"],
        },
    }
    (pochi_dir / "materials.json").write_text(json.dumps(pochi_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    rossi_aud = res["rossi"]["fbx_audit"]
    rossi_tex = [
        {"file": f"textures/{p.name}", "role": "diffuse", "size_bytes": p.stat().st_size}
        for p in sorted((rossi_dir / "textures").glob("*.png"))
    ] + [
        {"file": f"other_tex/{p.name}", "role": "npr_sdf_normal_lut", "size_bytes": p.stat().st_size}
        for p in sorted((rossi_dir / "other_tex").glob("*.png"))
    ]
    rossi_manifest = {
        "slug": "Rossi",
        "name": "Rossi (Anime MMD PMX + Converted Rigged FBX by 茶叶味香皂)",
        "collection": "vrchat_mmd_anime",
        "style": "anime_mmd_mira_reference",
        "license": "Personal / Study Reference (Rossi by 茶叶味香皂 — Mira Sela Face/Hair/Weight Benchmark)",
        "source": "Local study reference (Standar Model Mira)",
        "fbx_file": "Rossi.fbx",
        "pmx_file": "Rossi.pmx",
        "pmx_import_stats": res["rossi"]["pmx_import"],
        "triangle_count": rossi_aud.get("triangle_count"),
        "vertex_count": rossi_aud.get("vertex_count"),
        "bone_count": rossi_aud.get("bone_count"),
        "shape_key_count": rossi_aud.get("shape_key_count"),
        "material_count": rossi_aud.get("material_count"),
        "materials": rossi_aud.get("materials") or [],
        "textures": rossi_tex,
        "vrm_spec": {
            "vrm_version": "MMD-PMX + FBX",
            "estimated_height_m": rossi_aud.get("estimated_height_m"),
            "shaders": ["Anime NPR (Face SDF + Eye Layers + LUT + Matcap)"],
        },
    }
    (rossi_dir / "materials.json").write_text(json.dumps(rossi_manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Summary
    for d in (pochi_dir, rossi_dir):
        mb = sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) / 1048576
        fbxs = len(list(d.glob("*.fbx")))
        print(f"[ok] {d.name}: {fbxs} FBX | total {mb:.1f} MB", flush=True)
    print("ROSSI PMX->FBX:", json.dumps(res["rossi"]["pmx_import"]), "| FBX audit:", json.dumps({k: rossi_aud[k] for k in ["triangle_count", "bone_count", "material_count", "estimated_height_m"]}))
    print("POCHI FBX AUDITS:", {k: (v["triangle_count"], v["bone_count"], v["shape_key_count"]) for k, v in res["pochi"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
