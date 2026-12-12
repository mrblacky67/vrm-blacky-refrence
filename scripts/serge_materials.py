"""Apply selected Serge textile finishes to a separate Blender file.

Run in Blender background mode. Without --output only inspect the plan.
Only local, single-user garment meshes and a single Principled shader per
target material are supported. See references/argent-serge/README.md.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

UV_NAME = "Serge • cloth (m)"
REST = "Serge_leather_rest"

# Family, pitch (mm), dye variation, relief, roughness variation.
PRESETS = {
    "dress": (0, 1.46, 0.84, 0.52, 0.31),
    "hood": (0, 1.43, 0.83, 0.44, 0.28),
    "cape": (0, 1.55, 0.83, 0.49, 0.31),
    "lining": (0, 1.38, 0.68, 0.47, 0.30),
    "ivory": (1, 1.22, 0.35, 0.45, 0.24),
    "tabard": (1, 1.19, 0.33, 0.44, 0.26),
    "edging": (1, 1.07, 0.52, 0.34, 0.29),
    "taffeta": (1, 1.19, 0.51, 0.42, 0.24),
    "voile": (1, 1.06, 0.30, 0.40, 0.22),
    "satin": (1, 1.22, 0.57, 0.38, 0.31),
    "leather": (2, None, None, None, None),
}


def tile(twill):
    N = 1024
    n = 64
    rng = np.random.default_rng(715 if twill else 923)

    def field(w, h=None):
        if not h:
            h = w
        grid = rng.standard_normal((h, w), dtype=np.float32)

        def interp(sz):
            x = (np.arange(N, dtype="f") + 0.5) * (sz / N)
            i = x.astype(np.int32)
            u = x - i.astype("f")
            return i, (i + 1) % sz, u * u * (3 - 2 * u)

        x, xn, tx = interp(w)
        y, yn, ty = interp(h)
        r = grid[:, x] * (1 - tx) + grid[:, xn] * tx
        return r[y, :] * (1 - ty[:, None]) + r[yn, :] * ty[:, None]

    q = (np.arange(N, dtype="f") + 0.5) * (n / N)
    x = (
        q[None, :]
        + 0.153 * field(7, 7)
        + 0.055 * field(36, 19)
        + 0.022 * field(106, 80)
    )
    y = q[:, None] + 0.162 * field(6, 8) + 0.049 * field(22, 36) + 0.023 * field(77, 96)
    i = np.floor(x)
    j = np.floor(y)
    u = x - i - 0.5
    v = y - j - 0.5
    phase = (i - j) % (4 if twill else 2)
    warp = phase < (2 if twill else 1)
    # Each strand arcs over a pair of perpendicular yarns, then dips below.
    a = np.where(warp, u, v)
    b = np.where(warp, v, u)
    if twill:
        b = np.where((phase == 0) | (phase == 3), b + 0.5, b - 0.5) * 0.5
    edge = np.maximum(0, np.cos(np.pi * a)) ** 0.68
    arch = 0.42 + 0.58 * np.cos(np.pi * b)
    relief = edge * arch
    groove = (1 - edge) ** 3
    fibre = np.where(warp, field(410, 16), field(16, 410))
    yarn = np.where(warp, field(64, 7), field(7, 64))
    speck = field(535)
    irregular = field(13) + 0.4 * field(57)
    diagonal = np.where(warp, 1.0, -1.0).astype("f") * edge * arch
    dust = np.maximum(fibre - 1.65, 0)

    def norm(a, d):
        v = (a - a.mean()) * d / max(a.std(), 1e-5)
        return np.clip(v + 0.5, 0, 1)

    r = norm(
        0.73 * relief
        - 0.10 * groove
        + 0.30 * diagonal
        + 0.162 * fibre
        + 0.135 * yarn
        + 0.066 * speck
        + 0.08 * irregular
        + 0.27 * dust,
        0.196,
    )
    g = norm(
        0.82 * relief
        - 0.14 * groove
        + 0.086 * diagonal
        + 0.064 * fibre
        + 0.049 * yarn
        + 0.019 * speck,
        0.207,
    )
    bl = norm(
        -0.57 * relief
        - 0.17 * diagonal
        + 0.12 * irregular
        + 0.08 * yarn
        + 0.095 * fibre
        + 0.08 * speck,
        0.185,
    )
    img = bpy.data.images.new(
        "Serge • "
        + ("01  /  Cavalry twill" if twill else "02  /  Fine batiste")
        + "  •  R dye  G height  B rough",
        width=N,
        height=N,
        alpha=False,
        float_buffer=False,
        is_data=True,
    )
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(
        np.stack((r, g, bl, np.ones_like(r)), axis=-1).astype("f").ravel()
    )
    img.update()
    img.pack()
    return img


def textile(index):
    nt = bpy.data.node_groups.new(
        ["Serge   /   2 over 2 twill", "Serge   /   Fine batiste"][index],
        "ShaderNodeTree",
    )

    def socket(k, t="Float", default=None, output=False):
        e = nt.interface.new_socket(
            name=k, in_out="OUTPUT" if output else "INPUT", socket_type="NodeSocket" + t
        )
        if default is not None:
            e.default_value = default
        return e

    socket("Color", "Color", output=True)
    socket("Roughness", output=True)
    socket("Normal", "Vector", output=True)
    socket("Color", "Color")
    socket("Roughness")
    nor = socket("Normal", "Vector")
    nor.hide_value = True
    strength = socket("Amount", default=1.0)
    strength.min_value = 0.0
    strength.max_value = 2.0
    step = socket("Thread mm", default=1.5)
    step.min_value = 0.3
    step.max_value = 3.5
    shade = socket("Dye variation", default=0.8)
    shade.min_value = 0
    shade.max_value = 1.7
    deep = socket("Relief", default=0.55)
    deep.min_value = 0
    deep.max_value = 1
    gloss = socket("Roughness variation", default=0.34)
    gloss.min_value = 0
    gloss.max_value = 1.0

    def node(kind, x, y, label=""):
        n = nt.nodes.new(
            "ShaderNode" + kind
            if kind not in ("NodeGroupInput", "NodeGroupOutput")
            else kind
        )
        n.location = (x, y)
        if label:
            n.label = label
        return n

    link = nt.links.new

    def calc(op, x, y, a, b, c=None):
        f = node("Math", x, y)
        f.operation = op
        for j, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                f.inputs[j].default_value = v
            else:
                link(v, f.inputs[j])
        f.hide = True
        return f.outputs[0]

    ip = node("NodeGroupInput", -1240, 240)
    op = node("NodeGroupOutput", 1120, 180)
    uv = node("UVMap", -1240, 570, "Cut in metres")
    uv.uv_map = UV_NAME
    freq = calc("DIVIDE", -995, 355, 1000 / 64, ip.outputs["Thread mm"])
    v = node("VectorMath", -782, 570)
    v.operation = "SCALE"
    link(uv.outputs[0], v.inputs[0])
    link(freq, v.inputs["Scale"])
    tex = node("TexImage", -580, 570, "Warp and weft")
    tex.image = tile(index == 0)
    tex.interpolation = "Linear"
    tex.extension = "REPEAT"
    link(v.outputs[0], tex.inputs[0])
    split = node("SeparateColor", -265, 542)
    link(tex.outputs[0], split.inputs[0])
    # Subtle variations in the cloth finish across several centimetres.
    nap = node("TexNoise", -770, 138, "Brushed nap")
    nap.noise_dimensions = "2D"
    link(uv.outputs[0], nap.inputs["Vector"])
    for k, d in [
        ("Scale", 30.0),
        ("Detail", 5.2),
        ("Roughness", 0.62),
        ("Distortion", 0.13),
    ]:
        nap.inputs[k].default_value = d
    base = calc("SUBTRACT", -485, 84, nap.outputs["Fac"], 0.5)
    dye = calc("SUBTRACT", -37, 514, split.outputs[0], 0.5)
    var = calc("MULTIPLY_ADD", 148, 514, base, 0.74, dye)
    dyed = calc("MULTIPLY", 337, 514, var, ip.outputs["Dye variation"])
    weight = calc("MULTIPLY_ADD", 513, 514, dyed, ip.outputs["Amount"], 1.0)
    tint = node("MixRGB", 803, 553, "Preserve dye")
    tint.blend_type = "MULTIPLY"
    tint.inputs[0].default_value = 1
    link(ip.outputs["Color"], tint.inputs[1])
    link(weight, tint.inputs[2])
    link(tint.outputs[0], op.inputs["Color"])
    rou = calc("SUBTRACT", -37, 288, split.outputs[2], 0.5)
    rou = calc("MULTIPLY_ADD", 148, 288, base, 0.92, rou)
    rou = calc("MULTIPLY", 337, 288, rou, ip.outputs["Roughness variation"])
    rou = calc(
        "MULTIPLY_ADD", 515, 288, rou, ip.outputs["Amount"], ip.outputs["Roughness"]
    )
    rou.node.use_clamp = True
    link(rou, op.inputs["Roughness"])
    b = node("Bump", 804, 6, "Thread profile")
    link(
        calc("MULTIPLY", 318, -124, ip.outputs["Amount"], ip.outputs["Relief"]),
        b.inputs["Strength"],
    )
    link(
        calc("MULTIPLY", 314, -215, ip.outputs["Thread mm"], 0.00019),
        b.inputs["Distance"],
    )
    link(split.outputs[1], b.inputs["Height"])
    link(ip.outputs["Normal"], b.inputs["Normal"])
    link(b.outputs[0], op.inputs["Normal"])
    return nt


def leather():
    group = bpy.data.node_groups.new("Serge   /   Grained calfskin", "ShaderNodeTree")
    for d in ("INPUT", "OUTPUT"):
        for name, t in [
            ("Color", "Color"),
            ("Roughness", "Float"),
            ("Normal", "Vector"),
        ]:
            group.interface.new_socket(
                name=name, in_out=d, socket_type="NodeSocket" + t
            )
    amount = group.interface.new_socket(
        name="Amount", in_out="INPUT", socket_type="NodeSocketFloat"
    )
    amount.min_value = 0
    amount.max_value = 2
    amount.default_value = 1.0

    def node(kind, x, y):
        k = group.nodes.new(kind if kind.startswith("Node") else "ShaderNode" + kind)
        k.location = x, y
        return k

    link = group.links.new

    def op(key, x, y, a, b, c=None):
        h = node("Math", x, y)
        h.operation = key
        h.hide = True
        for j, p in enumerate([a, b, c]):
            if p is None:
                continue
            if isinstance(p, (float, int)):
                h.inputs[j].default_value = p
            else:
                link(p, h.inputs[j])
        return h.outputs[0]

    ip = node("NodeGroupInput", -240, 500)
    out = node("NodeGroupOutput", 900, 260)
    pos = node("Attribute", -1140, 230)
    pos.attribute_name = REST
    pos.width = 210
    fine = node("TexNoise", -872, 65)
    fine.inputs["Scale"].default_value = 550
    fine.inputs["Detail"].default_value = 2.6
    fine.inputs["Roughness"].default_value = 0.6
    link(pos.outputs[1], fine.inputs[0])
    cell = node("TexVoronoi", -865, 490)
    cell.feature = "DISTANCE_TO_EDGE"
    cell.inputs["Scale"].default_value = 405.0
    link(pos.outputs[1], cell.inputs["Vector"])
    v = op("MULTIPLY", -605, 380, cell.outputs[0], 6.0)
    v.node.use_clamp = True
    k = op("MULTIPLY_ADD", -592, 25, fine.outputs["Fac"], 1.45, -1.03)
    h = op("MULTIPLY_ADD", -391, 150, v, 0.57, k)
    weight = op("MULTIPLY", -108, 135, ip.outputs["Amount"], h)
    fac = op("MULTIPLY_ADD", 128, 456, weight, 0.50, 1)
    dye = node("MixRGB", 545, 524)
    dye.blend_type = "MULTIPLY"
    dye.inputs[0].default_value = 1.0
    link(fac, dye.inputs[2])
    link(ip.outputs["Color"], dye.inputs[1])
    link(dye.outputs[0], out.inputs["Color"])
    rough = op("MULTIPLY_ADD", 322, 230, weight, -0.16, ip.outputs["Roughness"])
    link(rough, out.inputs["Roughness"])
    bump = node("Bump", 549, 100)
    bump.inputs["Distance"].default_value = 0.00018
    link(op("MULTIPLY", 242, 63, ip.outputs["Amount"], 0.45), bump.inputs["Strength"])
    link(h, bump.inputs["Height"])
    link(ip.outputs["Normal"], bump.inputs["Normal"])
    link(bump.outputs[0], out.inputs["Normal"])
    return group


def principled(mat):
    tree = mat.node_tree
    nodes = [n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"] if tree else []
    if len(nodes) != 1 or mat.get("serge_preset") or tree.nodes.get("Serge"):
        raise ValueError(f"{mat.name}: expected one untreated Principled BSDF")
    return nodes[0]


def finish(mat, name, group):
    idx, mm, dye, relief, rough = PRESETS[name]
    dest = mat.copy()
    dest.name = f"Serge / {mat.name} / {name}"
    bs = principled(dest)
    dest["serge_preset"] = name
    dest["serge_source"] = mat.name
    nt = dest.node_tree
    link = nt.links.new
    x, y = bs.location[:]
    for other in nt.nodes:
        other.select = False
        if other.type in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL") and not other.parent:
            other.location.x += 550
    n = nt.nodes.new("ShaderNodeGroup")
    n.node_tree = group
    n.name = "Serge"
    n.label = f"SERGE  /  {name}"
    n.width = 242
    n.location = (x + 45 if not bs.parent else x - 330, y)
    n.use_custom_color = True
    n.color = (0.25, 0.15, 0.35)
    if idx != 2:
        for key, v in [
            ("Thread mm", mm),
            ("Dye variation", dye),
            ("Relief", relief),
            ("Roughness variation", rough),
        ]:
            n.inputs[key].default_value = v
    for key, target in [
        ("Base Color", "Color"),
        ("Roughness", "Roughness"),
        ("Normal", "Normal"),
    ]:
        pin = bs.inputs[key]
        if pin.is_linked:
            src = pin.links[0].from_socket
            if key == "Base Color" and any(
                l.from_socket == src for l in bs.inputs["Emission Color"].links
            ):
                link(n.outputs[target], bs.inputs["Emission Color"])
            link(src, n.inputs[target])
        elif key == "Normal":
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            geo.location = (x - 185, y - 380)
            geo.hide = True
            link(geo.outputs["Normal"], n.inputs[target])
        else:
            n.inputs[target].default_value = pin.default_value
        link(n.outputs[target], pin)
    nt.nodes.active = n
    return dest


def metres(ob):
    # Use unposed mesh coordinates. Translation is irrelevant for the grain.
    mesh = ob.data
    verts = np.empty(3 * len(mesh.vertices), "f")
    mesh.vertices.foreach_get("co", verts)
    unit = bpy.context.scene.unit_settings.scale_length
    return (verts.reshape(-1, 3) @ np.array(ob.matrix_world.to_3x3()).T) * unit


def pattern(ob, row, indices):
    mesh = ob.data
    layer = mesh.uv_layers.get(row["uv"]) if "uv" in row else mesh.uv_layers.active
    if not layer or mesh.attributes.get(UV_NAME) or len(mesh.uv_layers) >= 8:
        raise ValueError(f"{ob.name}: supply a valid fabric UV and one free UV slot")
    uv = np.empty(len(mesh.loops) * 2, "f")
    layer.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2).astype(float)
    if not np.isfinite(uv).all():
        raise ValueError(f"{ob.name}: non-finite UV")
    mesh.calc_loop_triangles()
    triangles = [t for t in mesh.loop_triangles if t.material_index in indices]
    if not triangles:
        raise ValueError(f"{ob.name}: no cloth faces in selected slots")
    p = metres(ob)[[tuple(t.vertices) for t in triangles]]
    q = uv[[tuple(t.loops) for t in triangles]]
    dp = p[:, 1:] - p[:, :1]
    dq = q[:, 1:] - q[:, :1]
    area = np.linalg.norm(np.cross(dp[:, 0], dp[:, 1]), axis=1)
    valid = area > 1e-13
    if not valid.any() or np.any(abs(np.linalg.det(dq[valid])) < 1e-14):
        raise ValueError(f"{ob.name}: degenerate mapping, unwrap the garment first")
    scale = row.get("metres_per_uv")
    if scale is None:
        scale = [math.sqrt(area[valid].sum() / abs(np.linalg.det(dq[valid])).sum())] * 2
    scale = np.asarray(scale, dtype=float)
    if scale.shape != (2,) or not np.isfinite(scale).all() or scale.min() <= 0:
        raise ValueError("metres_per_uv must be two positive numbers")
    stretch = np.linalg.svd(
        np.linalg.solve(dq[valid] * scale, dp[valid]), compute_uv=False
    )
    low, high = np.percentile(stretch, [5, 95])
    print(
        f"{ob.name} / {layer.name} / metres per UV {scale.round(4)} / stretch p05-p95 {low:.2f}–{high:.2f}"
    )
    if low < 0.65 or high > 1.5:
        print("CHECK UV: inspect stretched islands or use a separate fabric unwrap")
    return np.ascontiguousarray(uv * scale, "f")


def inspect_plan(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Plan must be a non-empty JSON list")
    seen = set()
    work = []
    for row in rows:
        if set(row) - {"object", "materials", "uv", "metres_per_uv"}:
            raise ValueError(f"Unknown field in {row}")
        ob = bpy.context.scene.objects.get(row["object"])
        if (
            not ob
            or ob.type != "MESH"
            or ob.library
            or ob.data.library
            or ob.data.users != 1
            or ob in seen
        ):
            raise ValueError(
                f"{row['object']}: expected a unique local single-user mesh"
            )
        seen.add(ob)
        names = row["materials"]
        if not isinstance(names, dict) or not names:
            raise ValueError("Provide a mapping of material names to presets")
        slots = {}
        for j, slot in enumerate(ob.material_slots):
            mat = slot.material
            if not mat or mat.name not in names:
                continue
            style = names[mat.name]
            if style not in PRESETS or mat.library or slot.link != "DATA":
                raise ValueError(
                    f"{mat.name}: use a supported preset and a local DATA slot"
                )
            principled(mat)
            slots[j] = (mat, style)
            print(f"{ob.name} / slot {j} / {mat.name} -> {style}")
        missing = set(names) - {m.name for m, _ in slots.values()}
        if missing:
            raise ValueError(f"{ob.name}: absent materials {sorted(missing)}")
        cloth = {i for i, (_, style) in slots.items() if style != "leather"}
        uv = pattern(ob, row, cloth) if cloth else None
        grain = len(cloth) < len(slots)
        if grain and ob.data.attributes.get(REST):
            raise ValueError(f"{ob.name}: rest attribute exists")
        work.append((ob, slots, uv, grain))
    return work


def apply(work):
    groups = {}
    copies = {}
    for ob, slots, uv, grain in work:
        mesh = ob.data
        if uv is not None:
            layers = mesh.uv_layers
            active = layers.active_index
            render = next((i for i, q in enumerate(layers) if q.active_render), active)
            layer = layers.new(name=UV_NAME, do_init=False)
            layer.data.foreach_set("uv", uv.ravel())
            layers.active_index = active
            layers[render].active_render = True
        if grain:
            attr = mesh.attributes.new(REST, "FLOAT_VECTOR", "POINT")
            attr.data.foreach_set(
                "vector", np.ascontiguousarray(metres(ob), "f").ravel()
            )
        for i, (m, style) in slots.items():
            idx = PRESETS[style][0]
            if idx not in groups:
                groups[idx] = leather() if idx == 2 else textile(idx)
            if (m, style) not in copies:
                copies[m, style] = finish(m, style, groups[idx])
            mesh.materials[i] = copies[m, style]
        mesh.update()
    bpy.context.view_layer.update()
    print(f"Serge: {len(work)} meshes, {len(copies)} material copies")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument(
        "--output", type=Path, help="New .blend path. Omit to check only."
    )
    args = parser.parse_args(
        sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    )
    if not bpy.app.background or not bpy.data.filepath:
        parser.error("Open the source .blend in background mode")
    if args.output and (
        args.output.exists()
        or args.output.suffix.lower() != ".blend"
        or not args.output.parent.is_dir()
    ):
        parser.error("Choose a new .blend path in an existing directory")
    work = inspect_plan(json.loads(args.plan.read_text(encoding="utf-8-sig")))
    if args.output:
        apply(work)
        state = bpy.ops.wm.save_as_mainfile(
            filepath=str(args.output.resolve()),
            compress=True,
            relative_remap=True,
            copy=True,
        )
        if "FINISHED" not in state:
            raise RuntimeError(str(state))
    else:
        print("Serge: plan checked, no file written")


if __name__ == "__main__":
    main()
