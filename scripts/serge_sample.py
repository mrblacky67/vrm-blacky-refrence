"""Build an original cloth and leather swatch in an empty Blender process."""

import sys
from math import cos, pi, sin
from pathlib import Path

import bpy


def main():
    if (
        not bpy.app.background
        or bpy.data.filepath
        or "--" not in sys.argv
        or len(sys.argv) - sys.argv.index("--") != 2
    ):
        raise RuntimeError(
            "Use Blender background mode with factory startup and -- NEW_DIRECTORY"
        )
    folder = Path(sys.argv[-1]).resolve()
    folder.mkdir(exist_ok=False)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 14
    s.cycles.max_bounces = 2
    s.cycles.use_denoising = True
    s.render.use_stamp_filename = False
    s.render.use_stamp_date = False
    s.render.resolution_x = 1392
    s.render.resolution_y = 748
    s.render.resolution_percentage = 100
    s.world = bpy.data.worlds.new("Studio")
    s.world.color = (0.34, 0.34, 0.34)

    def mat(n, c, r, metal=0):
        m = bpy.data.materials.new(n)
        if bpy.app.version < (5, 0, 0):
            m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1)
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = r
        if n == "Onyx":
            rgb = m.node_tree.nodes.new("ShaderNodeRGB")
            rgb.outputs[0].default_value = (*c, 1)
            m.node_tree.links.new(rgb.outputs[0], b.inputs["Base Color"])
            m.node_tree.links.new(rgb.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 0.08
            bump = m.node_tree.nodes.new("ShaderNodeBump")
            m.node_tree.links.new(bump.outputs[0], b.inputs["Normal"])
        return m

    dark = mat("Onyx", (0.012, 0.014, 0.021), 0.52)
    ivory = mat("Pearl", (0.64, 0.59, 0.53), 0.55)
    lilac = mat("Amethyst", (0.067, 0.041, 0.099), 0.54)
    leather = mat("Graphite", (0.019, 0.015, 0.021), 0.43)
    edge = mat("Ink", (0.008, 0.006, 0.012), 0.29)
    silver = mat("Hardware", (0.51, 0.53, 0.59), 0.23, 0.85)
    wire = mat("Silk", (0.49, 0.404, 0.395), 0.53)

    def surface(name, pts, polys, mats, ids):
        me = bpy.data.meshes.new(name)
        me.from_pydata(pts, [], polys)
        me.update()
        ob = bpy.data.objects.new(name, me)
        s.collection.objects.link(ob)
        for m in mats:
            me.materials.append(m)
        for p, k in zip(me.polygons, ids):
            p.material_index = k
            p.use_smooth = True
        return ob

    def height(x, y):
        return (
            0.0085 * cos(62 * x + 9 * y - 0.6)
            + 0.002 * cos(144 * x - 21 * y)
            + 0.0028 * sin(40 * y + 28 * x)
        )

    def pos(u, y, z=0):
        x = u - 0.19 * y + 0.004 * cos(y * 22)
        return x, y, height(x, y) + z

    def cord(name, segments, r, m):
        c = bpy.data.curves.new(name, "CURVE")
        c.dimensions = "3D"
        c.bevel_depth = r
        c.bevel_resolution = 3
        c.use_fill_caps = True
        ob = bpy.data.objects.new(name, c)
        s.collection.objects.link(ob)
        c.materials.append(m)
        for line in segments:
            spl = c.splines.new("POLY")
            spl.points.add(len(line) - 1)
            for a, b in zip(spl.points, line):
                a.co = (*b, 1)
        return ob

    pts = []
    fs = []
    ids = []
    for start, end, i, d in [
        (-0.24, 0.009, 0, 0.002),
        (0.009, 0.069, 1, 0.001),
        (0.069, 0.24, 2, 0.0),
    ]:
        n = round((end - start) * 1000)
        len(pts)
        for j in range(87):
            y = -0.129 + j * 0.003
            for k in range(n + 1):
                u = start + (end - start) * k / n
                pts.append(
                    pos(
                        u,
                        y,
                        d
                        + 0.00063
                        * cos(460 * min(u - start, end - u))
                        * max(0, 1 - min(u - start, end - u) / 0.006),
                    )
                )
                if j * k:
                    a = len(pts) - 1
                    fs.append((a - n - 2, a - n - 1, a, a - 1))
                    ids.append(i)
    ob = surface("Mantle", pts, fs, [dark, ivory, lilac], ids)
    uv = ob.data.uv_layers.new(name="Tailoring")
    for l in ob.data.loops:
        x, y, _z = pts[l.vertex_index]
        uv.data[l.index].uv = (x * 2 + 0.5, y * 2 + 0.5)
    for x, d in [(0.009, 0.002), (0.069, 0.001)]:
        cord(
            "Rolled edge",
            [[pos(x, i * 0.001, d + 0.00051) for i in range(-125, 126)]],
            0.00124,
            edge,
        )
        cord(
            "Pearl cord",
            [[pos(x - 0.0013, i * 0.001, d + 0.00059) for i in range(-125, 126)]],
            0.00037,
            wire,
        )
        cord(
            "Saddle stitch",
            [
                [pos(x - 0.004, i * 0.004 + j * 0.00065, d + 0.00048) for j in range(4)]
                for i in range(-30, 30)
            ],
            0.00024,
            wire,
        )

    def strap(x, y, z=0):
        y = y - 0.018 + 0.082 * x
        return x, y, height(x, y) + 0.0049 + z

    pts = []
    fs = []
    for j in range(15):
        for k in range(124):
            pts.append(strap(-0.223 + 0.002 * k, (j - 7) * 0.002))
            if j * k:
                a = len(pts) - 1
                fs.append((a - 125, a - 124, a, a - 1))
    ob = surface("Strap", pts, fs, [leather], [0] * len(fs))
    ob.modifiers.new("Leather", "SOLIDIFY").thickness = 0.002
    b = ob.modifiers.new("Rounded cut", "BEVEL")
    b.width = 0.00055
    b.segments = 3
    for side in [-1, 1]:
        cord(
            "Saddle stitch",
            [
                [
                    strap(i * 0.004 + j * 0.00076, side * 0.0112, 0.00019)
                    for j in range(4)
                ]
                for i in range(-50, 5)
            ],
            0.00028,
            wire,
        )
    cord(
        "Tip",
        [[strap(0.0207, j * 0.001, 0.00025) for j in range(-11, 12)]],
        0.00025,
        wire,
    )

    def buckle(x):
        line = []
        for j in range(4):
            for i in range(11):
                a = (j + i / 10) * pi * 0.5
                line.append(
                    strap(
                        x + (0.007 if j in (0, 3) else -0.007) + 0.003 * cos(a),
                        (0.014 if j < 2 else -0.014) + 0.003 * sin(a),
                        0.002,
                    )
                )
        cord("Frame", [line + [line[0]]], 0.0018, silver)
        cord(
            "Pin",
            [
                [
                    strap(x - 0.010 + i * 0.001, 0, 0.0036 + 0.001 * sin(i * 0.16))
                    for i in range(23)
                ]
            ],
            0.00108,
            silver,
        )

    buckle(-0.031)
    for k in range(4):
        x = -0.067 - 0.016 * k
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.002, minor_radius=0.00051, location=strap(x, 0, 0.0003)
        )
        bpy.context.object.data.materials.append(silver)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=20, radius=0.00175, depth=0.00031, location=strap(x, 0, 0.00016)
        )
        bpy.context.object.data.materials.append(edge)
    for xyz, pwr, size, col in [
        ((-0.28, 0.29, 0.34), 4.8, 0.25, (0.86, 0.914, 1)),
        ((0.28, 0.09, 0.23), 2.9, 0.21, (1, 0.911, 0.84)),
        ((0.06, -0.36, 0.42), 1.9, 0.25, (0.78, 0.85, 1)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=xyz)
        o = bpy.context.object
        o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
        o.data.energy = pwr
        o.data.size = size
        o.data.color = col
    bpy.ops.object.camera_add(location=(0.06, -0.12, 0.77))
    o = bpy.context.object
    o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
    o.data.type = "ORTHO"
    o.data.ortho_scale = 0.26
    s.camera = o
    s.render.filepath = "//sample-"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.overlay.show_overlays = False
            space.shading.type = "MATERIAL"
            space.shading.use_scene_lights = True
            space.shading.use_scene_world = True
    bpy.ops.wm.save_as_mainfile(
        filepath=str(folder / "cloth-source.blend"), compress=True
    )
    s.render.filepath = str(folder / "fabric-base.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
