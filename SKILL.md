---
name: vrm-blacky-reference
description: >-
  Perpustakaan langsung 122 karakter 3D pure anime .fbx lengkap dengan 1.547 tekstur PNG,
  material & shader JSON (106 karakter anime game AAA gaya Genshin Impact lintas 5 arketipe
  tubuh dengan Diffuse/Lightmap/Normalmap/Face SDF Lightmap/Shadow Ramp/MetalMap, 14 karakter
  anime VTuber/VRoid, dan 2 sampel resmi VRM 1.0 .vrm + .fbx), bundel studi anatomi & rambut
  anime Mira Sela (Rossi, Kurumi, Pochi, audit anti-pola Opal, dan skrip QA irisan rambut
  Blender cek_rambut.py), serta database 959 model VRM gratis Booth.pm (SQLite + JSONL + CLI).
  Gunakan saat membuat konsep, memodelkan wajah/rambut/badan, rigging Humanoid/SpringBone/PhysBones,
  shading anime NPR/MToon/lilToon, atau mengaudit karakter 3D anime/VRM/VTuber/VRChat/game anime
  di Blender, Unity, maupun VRoid.
---

# VRM Blacky Reference

Skill lintas-agent khusus **pembuatan & revisi karakter 3D bergaya anime (VRM, VRChat, VTuber, dan game anime seperti Genshin Impact / HSR)** yang menyatukan tiga acuan langsung di disk:

1. **122 file biner `.fbx` pure anime + 1.547 tekstur PNG + `materials.json` + 2 `.vrm` VRM 1.0** siap buka langsung di `assets/fbx/` dan `assets/samples/`:
   - **106 karakter anime game AAA (`assets/fbx/genshin_anime/`)** lintas 5 arketipe tubuh (`tall_female_lady`, `medium_female_girl`, `chibi_short_female`, `tall_male`, `medium_male_boy`) dengan 45–47 BlendShape wajah, `Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Shadow_Ramp`, `MetalMap`, dan `shader_materials/*.json`.
   - **14 karakter anime VTuber / VRoid (`assets/fbx/vtuber_anime/`)** (`AvatarSample_A/B/C`, `Sendagaya_Shibu/Shino`, `Vita`, `Vivi`, `Victoria_Rubin`, `Sakurada_Fumiriya`, `Darkness_Shibu`, `HairSample_Female/Male`, `fem_vroid`, `masc_vroid`) dengan 210 atlas tekstur mata/wajah/rambut/pakaian terpisah.
   - **2 sampel resmi VRM 1.0 (`assets/samples/`)**: `VRM1_Constraint_Twist_Sample` dan `Seed-san` (`.vrm` + `.fbx` + tekstur).
2. **Bundel studi teknis karakter anime Mira Sela** di [references/mira-sela-studies/](references/mira-sela-studies/README.md) — standar kedalaman profil wajah & komponen mata (Rossi), sambungan poni & pelipis (Kurumi), topologi rambut panjang & pembagian gerak `Hair03` (Pochi), audit anti-pola (Opal), 3 studi visual interaktif HTML, serta skrip QA irisan rambut Blender headless (`cek_rambut.py`).
3. **Database lokal 959 model karakter 3D VRM gratis Booth.pm** (`database/vrm_models.sqlite` & `database/vrm_models.jsonl`) lengkap dengan CLI pencari, brief matcher, binary VRM inspector, dan preview fetcher.

## Pilih titik mulai

| Kebutuhan | Bahan kerja / perintah |
| --- | --- |
| Akses langsung 106 karakter anime game (`.fbx` + Diffuse/Lightmap/Face SDF/Ramp) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 30` atau buka [katalog 122 anime FBX](references/fbx-library-catalog.md) |
| Akses langsung 14 karakter anime VTuber/VRoid (`.fbx` + tekstur terpisah) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20` |
| Filter karakter anime berdasarkan arketipe tubuh (`lady`, `girl`, `chibi`, `male`, `boy`, `hair`) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q lady --limit 20` |
| Inspeksi path `.fbx`, semua tekstur PNG, shader JSON & parameter material satu model | Jalankan `python scripts/query_vrm.py --inspect-asset Arlecchino` (atau `Furina`, `Raiden_Shogun`, `Nahida`, `Zhongli`, `Sendagaya_Shibu`) |
| Pelajari standar kedalaman profil wajah, belahan/poni/pelipis, weight paint rambut & ekspresi anime | Baca [ringkasan studi Mira Sela](references/mira-sela-studies/README.md) dan [Standar Model Mira](references/mira-sela-studies/Standar%20Model%20Mira.md) |
| Buka studi visual interaktif Rossi/Opal, Kurumi, atau Pochi | Buka [Studi Rossi dan Opal.html](references/mira-sela-studies/Studi%20Rossi%20dan%20Opal.html), [Studi Kurumi.html](references/mira-sela-studies/Studi%20Kurumi.html), [Studi Pochi.html](references/mira-sela-studies/Studi%20Pochi.html) |
| Jalankan audit irisan mesh rambut-vs-rambut & rambut-vs-kulit otomatis di Blender headless | Jalankan `references/mira-sela-studies/Studi/cek_rambut.py` via Blender `--background` |
| Cocokkan brief karakter baru dengan 959 katalog Booth + budget poligon + file lokal terdekat | Jalankan `python scripts/query_vrm.py --brief "<deskripsi karakter>" --limit 10` |
| Bongkar struktur biner `.vrm` (tris, tinggi meter, bone Humanoid, BlendShape, SpringBone) | Jalankan `python scripts/vrm_assets.py inspect-file assets/samples/VRM1_Constraint_Twist_Sample.vrm` |
| Unduh gambar preview publik item Booth (tanpa login) atau indeks folder `.vrm`/`.fbx`/`.pmx` lokal | Jalankan `python scripts/vrm_assets.py fetch-previews <ITEM_ID>` atau `python scripts/vrm_assets.py index-local --extract <folder>` |

## Perintah CLI Cepat (Python 3.10+ bawaan, tanpa `pip install`)

```bash
# 1. Jelajahi 122 file .fbx pure anime + jumlah material, tekstur, tris, bone & tinggi meter
python scripts/query_vrm.py --local-assets --ext fbx --limit 25
python scripts/query_vrm.py --local-assets --ext fbx --q tall_female_lady --limit 20
python scripts/query_vrm.py --local-assets --ext fbx --q chibi_short_female --limit 15
python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20

# 2. Dossier lengkap 1 model (path .fbx, semua textures/*.png, shader JSON, daftar material)
python scripts/query_vrm.py --inspect-asset Arlecchino
python scripts/query_vrm.py --inspect-asset Furina --json
python scripts/query_vrm.py --inspect-asset Sendagaya_Shibu

# 3. Cari referensi di katalog 959 VRM Booth + rekomendasi budget poligon
python scripts/query_vrm.py --brief "karakter anime cewek rambut panjang vrm 1.0 fbx" --limit 10
python scripts/query_vrm.py --format blend --exclude-vroid --limit 15

# 4. Inspeksi biner VRM 1.0
python scripts/vrm_assets.py inspect-file assets/samples/VRM1_Constraint_Twist_Sample.vrm

# 5. Audit irisan rambut Blender headless (dari studi Mira Sela)
blender --background --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python "references/mira-sela-studies/Studi/cek_rambut.py" -- --frames 1 24 48 --prefix "Hair • " --anchor "HairRig" --csv "audit_rambut.csv"
```

## Alur kerja agent saat membuat atau merevisi karakter 3D anime

1. **Kunci standar wajah, rambut & anti-pola lebih dulu.** Ikuti ukuran proporsi wajah (Rossi/Kurumi/Pochi), kedalaman rongga mata, struktur belahan/poni/pelipis, pembagian root rambut (`Front/Side/BackHairRoot`), pembauran weight paint 3–4 bone, dan hindari anti-pola Opal di [Standar Model Mira.md](references/mira-sela-studies/Standar%20Model%20Mira.md).
2. **Buka `.fbx` anime + tekstur/material pembanding langsung di Blender/Unity.** Pilih arketipe tubuh yang sesuai (`tall_female_lady` mis. `Arlecchino`/`Raiden_Shogun`/`Clorinde`, `medium_female_girl` mis. `Furina`/`Hu_Tao`/`Kamisato_Ayaka`, `chibi_short_female` mis. `Nahida`/`Klee`, `tall_male` mis. `Zhongli`/`Neuvillette`, atau base VTuber `Sendagaya_Shibu`/`VRM1_Constraint_Twist_Sample`) untuk patokan skala meter, topologi wajah/rambut, UV, dan SDF/toon material.
3. **Kunci budget teknis sesuai target platform.** Baca [arketipe & benchmark 3D](references/archetypes-and-benchmarks.md) dan [workflow karakter VRM](references/vrm-character-workflow.md) untuk target tris, jumlah material, bone Humanoid, SpringBone/PhysBones, dan ekspresi VRM/ARKit 52.
4. **Bangun bertahap & uji QA.** Evaluasi kepala polos tanpa rambut dari depan, 45°, dan profil sebelum membentuk volume rambut; lalu jalankan uji ekspresi (`Blink`/`Smile`), uji putar kepala ±12°, serta skrip `cek_rambut.py` bila memakai Blender.
5. **Patuhi ketentuan lisensi.** Aset `genshin_anime/` hanya untuk studi referensi & riset non-komersial (hak cipta HoYoverse); aset `vtuber_anime/` dan `assets/samples/` berlisensi CC0 / VRoid Sample / VRM Public License 1.0.
