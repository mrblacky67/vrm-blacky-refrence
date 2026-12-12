---
name: vrm-blacky-reference
description: >-
  Database referensi model karakter 3D VRM gratis dari Booth.pm (SQLite + JSONL + CLI query)
  beserta panduan teknis pembuatan karakter 3D (proporsi, budget poligon, topologi, rig
  Humanoid/SpringBone/PhysBones, shader MToon/lilToon, dan ekspresi VRM/ARKit). Gunakan saat
  membuat konsep, memodelkan, rigging, atau merevisi karakter 3D, avatar VRM, VTuber, VRChat,
  chibi, kemono, mecha, atau low-poly di Blender, Unity, maupun VRoid.
---

# VRM Blacky Reference

Skill ini menyediakan database lokal berisi katalog model karakter 3D VRM gratis yang di-scrape dari Booth.pm (`database/vrm_models.sqlite` dan `database/vrm_models.jsonl`), lengkap dengan CLI pencarian instan (`scripts/query_vrm.py`) dan panduan arketipe/workflow untuk membangun karakter 3D yang siap pakai.

## Pilih titik mulai

| Kebutuhan | Bahan kerja / perintah |
| --- | --- |
| Cocokkan brief karakter baru dengan referensi Booth + budget poligon otomatis | Jalankan `python scripts/query_vrm.py --brief "<deskripsi karakter>" --limit 10` |
| Lihat daftar referensi terbaik per gaya (Anime, Chibi, Low-Poly, Blender `.blend`, Kemono, Mecha, Base Body, VRM 1.0, CC0) | Buka [pilihan referensi per gaya](references/top-picks-by-style.md) |
| Tentukan proporsi, target segitiga (tris), jumlah material, dan fitur rig sesuai gaya | Baca [arketipe & benchmark 3D](references/archetypes-and-benchmarks.md) dan [ringkasan katalog](references/catalog-summary.md) |
| Ikuti alur modeling, rigging Humanoid/SpringBone, BlendShape, dan QA ekspor VRM | Ikuti [workflow pembuatan karakter VRM](references/vrm-character-workflow.md) |
| Inspeksi detail penuh satu model (spesifikasi, semua URL gambar preview, daftar file unduhan gratis, lisensi) | Jalankan `python scripts/query_vrm.py --inspect <ITEM_ID>` |
| Perbarui / sinkron ulang katalog terbaru langsung dari Booth.pm | Jalankan `python scripts/scrape_booth_vrm.py --workers 8` |

## Perintah CLI yang sering dipakai

Semua perintah berjalan dengan Python 3.10+ bawaan (tanpa instalasi library eksternal):

```bash
# 1. Pencarian natural-language (ID / EN / JP) + rekomendasi budget poligon
python scripts/query_vrm.py --brief "chibi anime witch low poly blender" --limit 8

# 2. Cari model yang menyertakan file .blend (non-VRoid) untuk referensi Blender MCP
python scripts/query_vrm.py --format blend --exclude-vroid --fully-free --limit 15

# 3. Cari model ringan (Quest / mobile / PS1-PS2 budget <= 15k tris)
python scripts/query_vrm.py --max-polys 15000 --sort wishes --limit 15

# 4. Cari model VRM 1.0 atau ARKit 52 PerfectSync
python scripts/query_vrm.py --vrm 1.0 --limit 15
python scripts/query_vrm.py --rig ARKit_PerfectSync --limit 15

# 5. Cari model berlisensi permisif (CC0 / komersial OK) dalam format JSON untuk otomasi
python scripts/query_vrm.py --license CC0 --json --limit 10

# 6. Statistik katalog & persentil poligon
python scripts/query_vrm.py --stats
```

Filter `--style` yang tersedia: `anime`, `chibi_deformed`, `low_poly_retro`, `kemono_furry`, `male`, `female`, `mecha_scifi`, `fantasy_gothic`, `mascot_creature`, `base_body`, `vroid_made`.

## Alur kerja agent saat membuat karakter 3D

1. **Ambil 3–5 referensi pembanding.** Jalankan `--brief` atau kombinasi filter `--style`, `--format`, dan `--max-polys` untuk menemukan model gratis yang paling dekat dengan permintaan pengguna.
2. **Inspeksi spesifikasi & gambar preview.** Jalankan `--inspect <ITEM_ID>` pada 2–3 kandidat teratas. Perhatikan proporsi tubuh, jumlah poligon, jumlah material, shader (`MToon`/`lilToon`), fitur rig (`Humanoid`, `SpringBone`, `PhysBones`, `ARKit_PerfectSync`), dan tautan gambar preview (`image_urls`).
3. **Kunci budget teknis sebelum modeling.** Tetapkan target segitiga, batas material, resolusi atlas tekstur, jumlah tulang secondary motion, dan daftar ekspresi berdasarkan [arketipe & benchmark 3D](references/archetypes-and-benchmarks.md).
4. **Bangun atau revisi model.** Ikuti [workflow pembuatan karakter VRM](references/vrm-character-workflow.md) untuk orientasi sumbu, skala meter (`1 unit = 1 m`), edge loop wajah/sendi, bone Humanoid, dan BlendShape. Jika bekerja di Blender bersama skill `blacky-low-poly`, padukan budget poligon dan referensi proporsi dari database ini.
5. **Verifikasi lisensi sebelum mengunduh atau mengadaptasi aset.** Hormati syarat setiap kreator di halaman Booth (`VN3`, `redistribute_no`, `commercial_no`). Gunakan model referensi sebagai studi proporsi/topologi/rig, atau pilih model bertanda `CC0`/`MIT`/`modify_ok` jika ingin memodifikasi aset secara langsung sesuai ketentuan halaman aslinya.
