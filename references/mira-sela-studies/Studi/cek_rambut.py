"""Inspect Mira's evaluated hair in background Blender. Writes only a new CSV when requested."""
import argparse
import bpy
import csv
import itertools
import math
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri

def segment(first, second):
    # Intersect both sets of triangle edges against the other triangle.
    hits = []
    for tri, target in ((first, second), (second, first)):
        for i, a in enumerate(tri):
            edge = tri[i-1] - a
            if edge.length < 1e-6:
                continue
            q = intersect_ray_tri(*target, edge, a, True)
            if q is not None and (q-a).length <= edge.length + 1e-5:
                hits.append(q)
    if len(hits) < 2:
        return None
    a,b = max(itertools.combinations(hits,2), key=lambda ab: (ab[0]-ab[1]).length_squared)
    if (a-b).length < 1e-4:
        return None
    return (a+b)*0.5, b-a

def direction(yaw, pitch=0):
    t, p = math.radians(yaw), math.radians(pitch)
    return Vector((math.sin(t)*math.cos(p), -math.cos(t)*math.cos(p), math.sin(p)))

VIEWS = {'Depan': direction(0), 'Kiri gambar 45': direction(-45), 'Kanan gambar 45': direction(45),
         'Profil -X':direction(-90), 'Profil +X':direction(90), 'Atas 56':direction(0,56), 'Belakang':direction(180)}
SKIN = ('Mira | face sculpt', 'Mira | Body', 'Auréa • shell')
def audit(args, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    root = sc.objects.get(args.anchor)
    if root is None:
        raise ValueError('Gunakan --anchor sesuai nama rig rambut')
    to_head = root.evaluated_get(graph).matrix_world.inverted()
    pieces, surfaces = [], []
    all_verts, all_tris = [], []
    for obj in sc.objects:
        if not obj.visible_get() or obj.type not in ('MESH','CURVE'):
            continue
        hair = obj.name.startswith(args.prefix)
        if not hair and not obj.name.startswith(SKIN+('Line | ', 'Eye | ', 'Brows | ')):
            continue
        ev = obj.evaluated_get(graph)
        mesh = ev.to_mesh()
        try:
            tr = to_head @ ev.matrix_world
            verts = [1000*(tr @ v.co) for v in mesh.vertices]
            mesh.calc_loop_triangles()
            faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        finally:
            ev.to_mesh_clear()
        if not faces:
            continue
        off = len(all_verts)
        all_tris.extend((a+off, b+off, c+off) for a,b,c in faces)
        all_verts.extend(verts)
        if not hair and not obj.name.startswith(SKIN):
            continue
        if hair and obj.name.endswith('Inner cap'):
            continue
        part = (obj.name, BVHTree.FromPolygons(verts, faces, all_triangles=True), verts, faces)
        (pieces if hair else surfaces).append(part)
    if len(pieces) < 2:
        raise ValueError('Cek visibilitas dan --prefix rambut')
    whole = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    rows = []
    for kind, pairs in [('Rambut', itertools.combinations(pieces,2)), ('Kulit',itertools.product(pieces,surfaces))]:
        for (name1,bvh1,v1,f1),(name2,bvh2,v2,f2) in pairs:
            overlap = bvh1.overlap(bvh2)
            if not overlap:
                continue
            visible = {key:0. for key in VIEWS}
            for u,v in overlap:
                cut = segment([v1[k] for k in f1[u]],[v2[k] for k in f2[v]])
                if cut is None:
                    continue
                point, edge = cut
                for key, d in VIEWS.items():
                    if whole.ray_cast(point + d * 0.01,d)[0] is None:
                        visible[key] += edge.cross(d).length
            top = max(visible, key=visible.get)
            peak = round(visible[top],2)
            rows.append([frame, kind, name1, name2, peak, top if peak else '', *[round(x,2) for x in visible.values()]])
    rows.sort(key=lambda row:(row[1],-row[4],row[2],row[3]))
    print('FRAME',frame,'hair pieces',len(pieces),'skin pieces',len(surfaces))
    for kind in ('Rambut','Kulit'):
        sub = [r for r in rows if r[1]==kind]
        print(kind,'BVH',len(sub),'visible >0.00',sum(r[4]>0 for r in sub),'at least 1 mm',sum(r[4]>=1 for r in sub))
        for row in sub[:8]:
            print(row)
    return rows

def main():
    if not bpy.app.background:
        raise RuntimeError('Jalankan di Blender --background untuk menjaga sesi aktif')
    p = argparse.ArgumentParser()
    p.add_argument('--frames',nargs='+',type=int,default=[48])
    p.add_argument('--prefix', default='Opal • ')
    p.add_argument('--anchor', default='Mira | Opal • Hair')
    p.add_argument('--csv',type=Path)
    args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.csv and args.csv.exists():
        raise FileExistsError('Pilih nama CSV baru agar laporan lama tetap utuh')
    rows = [row for frame in args.frames for row in audit(args, frame)]
    if args.csv:
        with args.csv.open('x',encoding='utf-8-sig',newline='') as out:
            writer = csv.writer(out)
            writer.writerow(['Frame','Uji','Objek A','Objek B','Maks mm','Sudut utama',*VIEWS])
            writer.writerows(rows)

if __name__ == '__main__':
    main()
