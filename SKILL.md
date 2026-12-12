---
name: vrm-blacky-reference
description: >-
  Buat, revisi, atau audit karakter 3D anime di Blender dan Unity untuk VRM, VRChat, VTuber, MMD, atau game.
  Terapkan standar kualitas Blacky dari Mira Sela Argent Serge untuk proporsi, wajah, rambut, busana berlapis,
  tenunan kain, kulit, aksesori, rig, dan pemeriksaan gerak. Gunakan juga untuk mencari acuan model lokal,
  shader anime, atau katalog VRM Booth. Cocok untuk permintaan seperti "bagusin baju", "tekstur kain tanpa
  ganti warna", "rapihin clipping" dan "standar model 3D Blacky".
---

# VRM Blacky Reference

Gunakan **Mira Sela · Argent Serge** sebagai standar pengerjaan karakter 3D Blacky. Ikuti desain, palet, proporsi, batas performa, dan bagian yang diminta pengguna. Ambil kualitas sambungan, kedalaman bentuk, respons bahan terhadap cahaya, dan ketelitian uji geraknya. Buat identitas karakter sesuai brief.

## Mulai dari masalah yang terlihat

- **Model baru atau revisi bentuk.** Baca [standar model 3D](references/argent-serge/model.md). Nilai siluet tubuh, volume profil, tumpuan kostum dan jarak antarbagian sebelum menambah ornamen. Pakai studi Rossi, Kurumi dan Pochi untuk membandingkan teknik. Opal hanya contoh kesalahan.
- **Kain polos, material, atau detail.** Baca [resep Serge dan contoh visual](references/argent-serge/README.md). Pada revisi tekstur, pertahankan bentuk, rig, UV utama dan warna dasar. Untuk material Principled di Blender gunakan [alat Serge](scripts/serge_materials.py) dengan daftar objek dan bahan yang eksplisit. Uji skala serat sebelum menerapkan.
- **Rig, ekspresi, atau ekspor.** Baca bagian uji gerak di [standar model](references/argent-serge/model.md) dan [workflow VRM](references/vrm-character-workflow.md). Bedakan pose manual, animasi keyframe, dan simulasi yang benar-benar berjalan. Verifikasi shader di aplikasi tujuan bila ekspor termasuk permintaan.
- **Pencarian referensi saja.** Langsung gunakan katalog di bawah. Pilih acuan yang menjawab masalah. Ambil ukuran dan teknik yang berguna, periksa izin aset sebelum memakai ulang atau membagikannya.

## Bukti hasil

Kerjakan revisi di salinan yang dapat diedit. Bandingkan sudut, cahaya dan pose yang sama, dari jarak pemakaian dan jarak dekat. Periksa lagi bagian yang tertutup dari depan. Buka ulang hasil, cek tekstur dan deformasi yang relevan, lalu sertakan file, gambar pembanding, serta batas pengujian yang tersisa.

## Pustaka acuan

1. **132 file biner `.fbx` + 2 `.vrm` + 1 `.pmx` pure anime + 1.683 tekstur PNG + `materials.json`** siap buka langsung di `assets/fbx/` dan `assets/samples/`:
   - **VRChat & MMD Benchmarks (`assets/fbx/vrchat_mmd_anime/`)**: **Pochi v1.2.0** (9 `.fbx`: `Pochi.fbx`, `Pochi_VRM.fbx`, `Pochi_Sotai.fbx`, `Pochi_Sotai_A.fbx`, `Pochi_Dress.fbx`, `Hair01–03.fbx`, `DoressForm.fbx` + 85 tekstur + `uv_guides/`) dan **Rossi** (`Rossi.fbx` rigged 441 bone + `Rossi.pmx` + 51 tekstur NPR/SDF/Normal/LUT).
   - **106 karakter anime game AAA (`assets/fbx/genshin_anime/`)** lintas 5 arketipe tubuh (`tall_female_lady`, `medium_female_girl`, `chibi_short_female`, `tall_male`, `medium_male_boy`) dengan 45–47 BlendShape wajah, `Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Shadow_Ramp`, `MetalMap`, dan `shader_materials/*.json`.
   - **14 karakter anime VTuber / VRoid (`assets/fbx/vtuber_anime/`)** (`AvatarSample_A/B/C`, `Sendagaya_Shibu/Shino`, `Vita`, `Vivi`, `Victoria_Rubin`, `Sakurada_Fumiriya`, `Darkness_Shibu`, `HairSample_Female/Male`, `fem_vroid`, `masc_vroid`) dengan 210 atlas tekstur mata/wajah/rambut/pakaian terpisah.
   - **2 sampel resmi VRM 1.0 (`assets/samples/`)**: `VRM1_Constraint_Twist_Sample` dan `Seed-san` (`.vrm` + `.fbx` + tekstur).
2. **Bundel studi teknis karakter anime Mira Sela** di [references/mira-sela-studies/](references/mira-sela-studies/README.md) — standar kedalaman profil wajah & komponen mata (Rossi), sambungan poni & pelipis (Kurumi), topologi rambut panjang & pembagian gerak `Hair03` (Pochi), audit anti-pola (Opal), 3 studi visual interaktif HTML, serta skrip QA irisan rambut Blender headless (`cek_rambut.py`).
3. **Database lokal 959 model karakter 3D VRM gratis Booth.pm** (`database/vrm_models.sqlite` & `database/vrm_models.jsonl`) lengkap dengan CLI pencari, brief matcher, binary VRM inspector, dan preview fetcher.

## Pilih titik mulai

| Kebutuhan | Bahan kerja / perintah |
| --- | --- |
| Akses langsung model acuan VRChat/MMD **Pochi** (9 FBX + Hair03 + UV) & **Rossi** (PMX + FBX + SDF) | Jalankan `python scripts/query_vrm.py --local-assets --q vrchat_mmd_anime` atau `--inspect-asset Pochi` / `--inspect-asset Rossi` |
| Akses langsung 106 karakter anime game (`.fbx` + Diffuse/Lightmap/Face SDF/Ramp) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 30` atau buka [katalog lengkap 135 aset anime](references/fbx-library-catalog.md) |
| Akses langsung 14 karakter anime VTuber/VRoid (`.fbx` + tekstur terpisah) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20` |
| Filter karakter anime berdasarkan arketipe tubuh (`lady`, `girl`, `chibi`, `male`, `boy`, `hair`) | Jalankan `python scripts/query_vrm.py --local-assets --ext fbx --q lady --limit 20` |
| Inspeksi path `.fbx`, semua tekstur PNG, shader JSON & parameter material satu model | Jalankan `python scripts/query_vrm.py --inspect-asset Arlecchino` (atau `Pochi`, `Rossi`, `Kamisato_Ayaka`, `Nahida`, `Zhongli`, `Sendagaya_Shibu`) |
| Pelajari standar kedalaman profil wajah, belahan/poni/pelipis, weight paint rambut & ekspresi anime | Baca [ringkasan studi Mira Sela](references/mira-sela-studies/README.md) dan [Standar Model Mira](references/mira-sela-studies/Standar%20Model%20Mira.md) |
| Buka studi visual interaktif Rossi/Opal, Kurumi, atau Pochi | Buka [Studi Rossi dan Opal.html](references/mira-sela-studies/Studi%20Rossi%20dan%20Opal.html), [Studi Kurumi.html](references/mira-sela-studies/Studi%20Kurumi.html), [Studi Pochi.html](references/mira-sela-studies/Studi%20Pochi.html) |
| Jalankan audit irisan mesh rambut-vs-rambut & rambut-vs-kulit otomatis di Blender headless | Jalankan `references/mira-sela-studies/Studi/cek_rambut.py` via Blender `--background` |
| Cocokkan brief karakter baru dengan 959 katalog Booth + budget poligon + file lokal terdekat | Jalankan `python scripts/query_vrm.py --brief "<deskripsi karakter>" --limit 10` |
| Bongkar struktur biner `.vrm` (tris, tinggi meter, bone Humanoid, BlendShape, SpringBone) | Jalankan `python scripts/vrm_assets.py inspect-file assets/samples/VRM1_Constraint_Twist_Sample.vrm` |

## Katalog dan audit lewat CLI

```bash
# 1. Jelajahi 132 file .fbx + .pmx + .vrm pure anime
python scripts/query_vrm.py --local-assets --q vrchat_mmd_anime
python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 25
python scripts/query_vrm.py --local-assets --ext fbx --q tall_female_lady --limit 20
python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20

# 2. Dossier lengkap 1 model (path .fbx, semua textures/*.png, shader JSON, daftar material)
python scripts/query_vrm.py --inspect-asset Pochi
python scripts/query_vrm.py --inspect-asset Rossi
python scripts/query_vrm.py --inspect-asset Arlecchino --json

# 3. Cari referensi di katalog 959 VRM Booth + rekomendasi budget poligon
python scripts/query_vrm.py --brief "karakter anime cewek rambut panjang vrm 1.0 fbx" --limit 10

# 4. Audit irisan rambut Blender headless (dari studi Mira Sela)
blender --background --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python "references/mira-sela-studies/Studi/cek_rambut.py" -- --frames 1 24 48 --prefix "Hair • " --anchor "HairRig" --csv "audit_rambut.csv"
```
