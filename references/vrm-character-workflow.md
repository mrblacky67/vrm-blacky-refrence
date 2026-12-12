# VRM 3D Character Creation Workflow (Using Booth Reference DB)

Panduan langkah demi langkah bagi agent (Antigravity, Codex, Claude Code, Cursor) saat diminta membuat, merevisi, atau mengaudit karakter 3D yang mengacu pada standar **VRM 0.x / VRM 1.0** dan katalog model gratis Booth.pm.

---

## 1. Tarik Referensi dari Database Sebelum Modeling

Jangan langsung menebak proporsi, budget poligon, atau struktur rig. Ambil 3–5 referensi konkret dulu dari database lokal:

```bash
# Cari referensi otomatis berdasarkan brief natural-language (ID/EN/JP)
python scripts/query_vrm.py --brief "chibi anime girl low poly blender" --limit 10

# Cari model dengan file sumber .blend untuk studi topologi langsung di Blender
python scripts/query_vrm.py --format blend --exclude-vroid --fully-free --limit 15

# Cari model ringan (Quest / mobile / PS1-PS2 budget)
python scripts/query_vrm.py --max-polys 15000 --sort wishes --limit 15

# Inspeksi detail teknis, daftar file unduhan, dan URL gambar preview satu model
python scripts/query_vrm.py --inspect <ITEM_ID>
```

Catat 4 hal dari hasil inspeksi referensi:
1. **Proporsi kepala-ke-badan** (`head-to-body ratio`): Chibi 2–3.5 kepala, Stylized Anime 5–6.5 kepala, Tall/Ikemen 6.5–7.5 kepala.
2. **Budget segitiga (triangles) & jumlah material**: Ambil median dari grup gaya yang cocok (`--stats` atau `--brief`).
3. **Daftar fitur rig & ekspresi**: Apakah butuh 5 viseme dasar + 5 ekspresi VRM (`neutral/happy/angry/sad/relaxed`), atau full 52 ARKit PerfectSync.
4. **Target shader & atlas tekstur**: `MToon` (standar lintas platform VRM), `lilToon` (VRChat PC), atau Unlit/Baked low-poly.

---

## 2. Proporsi, Skala & Orientasi Standar VRM

Semua model VRM wajib memakai konvensi ruang dunia yang konsisten agar retargeting animasi dan tracking wajah/tubuh tidak terbalik:

- **Satuan**: `1 unit = 1 meter`. Tinggi karakter dewasa anime umumnya `1.45 m – 1.75 m`; karakter chibi `0.90 m – 1.25 m`.
- **Origin & Pivot**: Kaki menapak tepat di `Z = 0` (Blender) / `Y = 0` (Unity/glTF), pusat simetri di `X = 0`.
- **Arah Hadap**:
  - Di **Blender**: karakter menghadap `-Y` (depan), atas `+Z`. Saat ekspor `.vrm` via VRM Add-on for Blender, arah hadap akan otomatis dipetakan ke konvensi glTF/VRM (`+Z` untuk VRM 0.x atau `-Z` sesuai spec VRM 1.0).
  - **Rest Pose**: **A-Pose** (lengan turun ~30°–45°) untuk deformasi bahu lebih alami saat sculpting/modeling, atau **T-Pose** bersih (lengan sejajar sumbu X, telapak menghadap bawah) saat binding/ekspor VRM agar kalibrasi tulang Humanoid presisi.
- **Apply Transforms**: Semua mesh dan armature wajib `Location = (0,0,0)`, `Rotation = (0,0,0)`, `Scale = (1,1,1)` sebelum skinning & export.

---

## 3. Topologi & Budget Geometri

### Aturan Topologi Deformasi
- **Wajah**: Edge loop konsentris mengelilingi **mata** dan **mulut** (minimal 2–3 ring bersih) agar BlendShape kedip (`blink`) dan vokal (`aa/ih/ou/ee/oh`) tidak merobek shading.
- **Sendi (Bahu, Siku, Lutut, Pinggul, Jari)**: Minimal **3 edge loop** di tiap tekukan sendi agar volume tidak kolaps saat ditekuk >90°.
- **Rambut**: Pisahkan massa rambut menjadi lapisan siluet yang terbaca:
  - *Bangs / poni depan* (bingkai wajah)
  - *Side locks* (membingkai pipi, biasanya diberi SpringBone ringan)
  - *Back hair / twin-tail / ponytail* (diberi rantai bone 3–6 segmen untuk ayunan)
- **Normals**:
  - Untuk gaya **anime/toon**, gunakan *custom split normals* atau *data transfer normal* dari ellipsoid sederhana ke mesh wajah agar bayangan hidung/pipi halus tanpa artefak poligon tajam.
  - Untuk gaya **low-poly / PS1-PS2**, pertahankan hard-edge yang disengaja pada aksesori keras dan baked shading pada tekstur.

### Target Budget Material & Tekstur
- **Low-Poly / Mobile / Quest**: `1–2` material, atlas `1024×1024` atau `2048×2048`.
- **Standard Anime VRM / VTuber**: `2–6` material (Wajah/Mata, Tubuh/Kulit, Rambut, Pakaian, Aksesori transparan), tekstur `2048×2048`.
- Hindari pemakaian alpha-blend (`Blend`) berlebihan pada helai rambut bertumpuk; utamakan `Opaque` atau `Alpha Clip / Cutout` untuk mencegah *sorting glitch* di Unity/WebGL/VRM viewer.

---

## 4. Kerangka Tulang VRM Humanoid (Rigging)

### Tulang Wajib (Required Bones)
1. **Torso**: `hips` → `spine` → (`chest` / `upperChest`) → `neck` → `head`
2. **Lengan (L/R)**: (`shoulder`) → `upperArm` → `lowerArm` → `hand`
3. **Kaki (L/R)**: `upperLeg` → `lowerLeg` → `foot` → (`toes`)

### Tulang Opsional yang Sangat Direkomendasikan
- **Mata**: `leftEye`, `rightEye` (atau kontrol UV offset bila memakai mata flat/low-poly).
- **Jari**: 3 ruas per jari × 5 jari × 2 tangan = 30 tulang (`Thumb/Index/Middle/Ring/Little` Proximal/Intermediate/Distal). Untuk karakter chibi/mitten, minimal `Thumb` + `Index` + gabungan jari tengah-kelingking.
- **Secondary Motion (SpringBone / PhysBones)**:
  - Rantai rambut panjang (3–5 bone per untai utama, jangan terlalu banyak rantai mikro agar CPU ringan).
  - Rok / jubah (4–8 rantai melingkar + collider paha/pinggul agar tidak menembus kaki).
  - Telinga hewan / ekor (untuk arketipe `kemono_furry`: 2–3 bone telinga, 4–6 bone ekor).

---

## 5. Ekspresi Wajah & Lip Sync (BlendShapes / Expressions)

### Paket Minimal Wajib VRM
- **Viseme (Lip Sync)**: `aa`, `ih`, `ou`, `ee`, `oh`
- **Mata**: `blink`, `blinkLeft`, `blinkRight`
- **Emosi**: `happy` (`joy`), `angry`, `sad` (`sorrow`), `relaxed` (`fun`), `surprised`
- **Pandangan (LookAt)**: `lookUp`, `lookDown`, `lookLeft`, `lookRight` (jika tidak memakai bone mata).

### Paket Lanjutan (VTuber / ARKit PerfectSync)
Tambahkan 52 BlendShape standar Apple ARKit (`eyeBlinkLeft`, `jawOpen`, `mouthSmileLeft`, `browInnerUp`, `cheekPuff`, dll.). Gunakan query berikut untuk melihat contoh model gratis yang sudah memiliki rig PerfectSync:

```bash
python scripts/query_vrm.py --rig ARKit_PerfectSync --limit 10
```

---

## 6. Checklist QA Sebelum Rilis / Ekspor VRM

1. **Siluet 360°**: Render tampak depan, samping, 3/4, dan belakang. Pastikan rambut belakang, kerah, dan pakaian tidak menembus bahu/punggung.
2. **Uji Pose Ekstrem**:
   - Angkat tangan ke atas 150° (cek lipatan ketiak & bahu).
   - Duduk / jongkok 90° (cek lipatan pinggul, lutut, dan collider rok).
   - Putar kepala ±45° & tunduk 30° (cek leher dan poni).
3. **Uji Ekspresi**: Aktifkan `blink` + `aa` + `happy` bersamaan — pastikan bulu mata tidak menembus kelopak dan gigi/lidah tidak tembus pipi.
4. **Uji Irisan Rambut Otomatis (Blender):**
   - Jalankan `references/mira-sela-studies/Studi/cek_rambut.py` pada mode `--background` untuk mendeteksi irisan BVH rambut-vs-rambut dan rambut-vs-kulit dari 7 sudut ortografis (lihat panduan lengkap & standar profil wajah/poni/pelipis/bobot rambut di [Standar Model Mira.md](mira-sela-studies/Standar%20Model%20Mira.md)).
5. **Cek Metadata & Lisensi VRM**:
   - Isi `Title`, `Version`, `Author`, `Thumbnail`, dan izin penggunaan (`avatarPermission`, `commercialUsage`, `redistribution`) di VRM Meta.
   - **Penting**: Saat mengunduh model referensi dari Booth.pm, jangan pernah mendistribusikan ulang mesh/tekstur asli kreator jika lisensinya `redistribute_no` atau `VN3` non-redistribusi. Gunakan sebagai referensi studi, proporsi, dan perbandingan teknis, atau pilih model `CC0` / `MIT` bila ingin memodifikasi langsung sebagai basis.
