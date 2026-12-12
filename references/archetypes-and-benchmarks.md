# 3D Character Archetypes & Technical Benchmarks (Booth.pm Free VRM Data)

Panduan desain dan budget teknis karakter 3D yang diturunkan secara empiris dari **959 model karakter VRM gratis** di Booth.pm (termasuk **114 model** yang mencantumkan jumlah segitiga secara eksplisit). Gunakan halaman ini untuk mengunci proporsi, target poligon, shader, dan struktur rig sebelum mulai memodelkan.

---

## Ringkasan Budget Poligon Empiris per Arketipe

| Arketipe / Tier | Target Rekomendasi (Tris) | Median Katalog Booth | Rentang P25–P75 | Material Slot | Atlas Tekstur |
| --- | --- | ---: | --- | --- | --- |
| **Ultra Low-Poly / #256fes / PS1** | `250 – 3,000` | `2,776` (low-poly) | `1,735 – 4,036` | `1 – 2` | `256×256` – `1024×1024` |
| **Chibi / Deformed / Mascot** | `3,500 – 14,000` | `9,044` (chibi) / `11,022` (mascot) | `3,962 – 31,532` | `1 – 4` | `1024×1024` – `2048×2048` |
| **Quest / Mobile Lightweight** | `6,000 – 15,000` (max `20,000`) | `~13,000` (top Quest picks) | `4,045 – 15,000` | `1 – 3` | `1024×1024` – `2048×2048` |
| **Kemono / Furry** | `12,000 – 35,000` | `23,950` | `7,781 – 37,536` | `2 – 5` | `2048×2048` |
| **Standard Anime / VTuber VRM** | `18,000 – 38,000` | `28,000` | `13,986 – 38,319` | `3 – 6` | `2048×2048` |
| **VRoid Studio Baseline** | `23,000 – 40,000` | `33,429` | `23,036 – 38,949` | `4 – 8` | `2048×2048` |
| **High-Detail Male / Female / Mecha** | `30,000 – 65,000` | `35,193` – `41,932` | `22,978 – 53,777` | `4 – 8` | `2048×2048` – `4096×4096` |

---

## Panduan Detail per Arketipe

### 1. Ultra Low-Poly, Retro PS1/PS2 & #256fes (`low_poly_retro` — 78 model)
- **Proporsi**: Siluet tegas dan mudah dibaca dari jauh; kepala relatif besar (`3–4.5` kepala), tangan bisa memakai bentuk mitten atau 3 jari tergabung.
- **Topologi & Shading**: Gunakan satu tekstur atlas (`256×256` hingga `1024×1024`) dengan shading baked/hand-painted atau `MToon` / `Unlit` tanpa normal map berat. Hindari subsurf; arahkan setiap edge mengikuti lipatan utama siluet.
- **Referensi kunci di database**:
  - `5367812` (*256アロナちゃん*, `256` tris, VRM 1.0 + Quest)
  - `5791280` (*オリジナル3Dモデル「アニー」*, `256` tris, `#256fes` ekspresif dengan 1 tekstur `256×256`)
  - `2057765` (*ボナパルト式こひつじさん*, `1,540` tris, Quest)
  - `6014250` (*MINIUS ミニウス*, `3,962` tris, Quest + PhysBones)
  - `3935498` (*cococo こここ*, `6,500` tris, `.blend` + `.fbx` + `.vrm` + Quest)
- **Perintah cepat**: `python scripts/query_vrm.py --style low_poly_retro --max-polys 8000`

### 2. Chibi, Deformed & Mascot (`chibi_deformed` — 30 model, `mascot_creature` — 103 model)
- **Proporsi**: Tinggi total `2.0 – 3.5` kali tinggi kepala (`0.85 m – 1.25 m`). Lengan dan tungkai pendek dengan sendi sederhana; fokuskan detail poligon pada **kepala, mata, poni, dan siluet aksesori**.
- **Rigging**: Jari opsional (cukup `hand` atau 2–3 jari untuk karakter boneka/maskot). Batasi SpringBone pada telinga, ekor, pita, dan rambut samping agar tidak saling bertabrakan pada skala kecil.
- **Referensi kunci di database**:
  - `3853613` (*inuinu いぬいぬ*, `13,000` tris, `.blend` + `.fbx` + Quest, 14.9k wishes)
  - `4196947` (*Maromage まろまげ*, `13,000` tris, `.blend` + direct `.vrm` + Quest)
  - `5615337` (*キツネツキ式 狐akyo*, `4,045` tris, Quest)
  - `4086965` (*ShibaCat*, `9,044` tris, Quest)
  - `6159032` (*ボクセルまめひなた*, `9,400` tris, gaya voxel + Quest)
- **Perintah cepat**: `python scripts/query_vrm.py --style chibi_deformed`

### 3. Standard Anime / VTuber VRM (`anime` — 393 model, `female` — 123 model)
- **Proporsi**: `5.0 – 6.5` kepala (`1.45 m – 1.65 m`). Lebar bahu ~`1.4–1.6×` lebar kepala; panggul seimbang; mata besar dengan highlight berlapis.
- **Wajah & Shader**:
  - Gunakan `MToon` untuk kompatibilitas VRM universal (VSeeFace, Cluster, Warudo, VMagicMirror, Three-VRM) atau `lilToon` bila menargetkan VRChat PC (konversi ke MToon saat ekspor `.vrm`).
  - Transfer normal wajah dari bola/ellipsoid halus agar bayangan cel-shading tidak pecah di pangkal hidung.
  - Siapkan minimal 5 viseme (`aa/ih/ou/ee/oh`), kedip terpisah (`blinkLeft/blinkRight`), dan 5 emosi; tambahkan 52 BlendShape ARKit jika brief menyebut VTuber/PerfectSync.
- **Referensi kunci di database**:
  - `3741802` (*RadDollV3*, Quest + FBX + VRM, 27.4k wishes — model paling populer di katalog)
  - `3262452` (*アルバイ子のヌタチさん*, `17,904` tris, FBX + UnityPackage + VRM — contoh budget sangat efisien)
  - `3226395` (*止丸式初音ミクNT*, `65,737` tris, PSD + FBX + VRM — studi detail rambut panjang & shader)
  - `7942646` (*白ー(shiro)*, `66,851` tris, `.blend` + UnityPackage + VRM + VN3)
  - `4492266` (*#Chima-Ella3D*, ARKit 52 PerfectSync)
- **Perintah cepat**: `python scripts/query_vrm.py --style anime --exclude-vroid --limit 15`

### 4. Kemono, Furry & Kemonomimi (`kemono_furry` — 114 model)
- **Proporsi & Topologi**:
  - *Kemonomimi* (telinga & ekor pada tubuh anime): pasang bone telinga di parent `head` (2–3 segmen) dan ekor di parent `hips` (4–6 segmen) dengan collider di kaki/punggung.
  - *Full Kemono / Anthro*: bentuk moncong (snout) menyatu bersih dengan edge loop pipi; perhatikan deformasi rahang untuk lip sync `aa/oh`, serta opsi kaki digitigrade (perlu rotasi rest-pose lutut/pergelangan yang tetap ramah retargeting Humanoid).
- **Referensi kunci di database**:
  - `3853613` (*inuinu*, `13,000` tris, `.blend`)
  - `1148939` (*響狐リク*, Quest + FBX + VRM)
  - `8861598` (*茜犬-Akane-*, **CC0** + Quest + VRM)
  - `4049870` (*フェクタ/Fecta*, `57,528` tris, PSD + FBX + VRM)
  - `1405107` (*カチュア*, kemono cat, PMX + VRM)
- **Perintah cepat**: `python scripts/query_vrm.py --style kemono_furry`

### 5. Mecha, Sci-Fi & Hard-Surface (`mecha_scifi` — 53 model)
- **Konstruksi Mesh**: Pisahkan pelat zirah keras (dada, bahu, pelindung lengan/betis) dengan weight `1.0` rigid pada tulang induknya agar tidak melar seperti karet saat sendi ditekuk. Gunakan bevel tajam atau *weighted normals* untuk highlight metalik.
- **Shader & Emissive**: Manfaatkan *matcap* / *rim light* MToon + tekstur emissive (visor, garis sirkuit) pada channel terpisah.
- **Referensi kunci di database**:
  - `5114812` (*オーガロン*, mecha VRM populer, 2.9k wishes)
  - `4806558` (*ハイドロン*, FBX + VRM)
  - `6029627` (*黒曜/Kokuyou*, VRM 1.0 + Commercial OK)
  - `3533263` (*ラムダ団重戦闘員*, `57,651` tris, FBX + VRM)
  - `5947999` (*お掃除ロボットアバター*, `2,600` tris, direct `.vrm` ringan)
- **Perintah cepat**: `python scripts/query_vrm.py --style mecha_scifi`

### 6. Male Stylized / Ikemen (`male` — 63 model)
- **Proporsi**: `6.5 – 7.5` kepala (`1.68 m – 1.85 m`). Lebar bahu `1.8–2.1×` lebar kepala, leher lebih tebal, dagu lebih tegas, pinggul lebih sempit daripada bahu, dan rumpun rambut pendek bertumpuk rapi.
- **Referensi kunci di database**:
  - `5380991` (*Julius ユリウス*, `66,297` tris, Quest + FBX + VRM)
  - `6530838` (*Lucian the Street Fighter*, `.blend` + `.fbx` + Quest + ARKit 52)
  - `3752943` (*Akai*, `.blend` + `.fbx` + PhysBones + VRM)
  - `7424576` (*ぽす太*, `3,519` tris, ARKit 52 PerfectSync ringan)
- **Perintah cepat**: `python scripts/query_vrm.py --style male`

### 7. Base Body & Studi Blender `.blend` (`base_body` — 40 model, `blend` — 116 model)
- Saat membangun karakter dari nol di **Blender / Blender MCP**, ambil minimal satu model dari filter `--format blend --exclude-vroid` untuk memverifikasi hirarki koleksi, penamaan bone Humanoid, ukuran skala meter, serta cara kreator membagi material wajah/rambut/pakaian.
- **Referensi kunci di database**:
  - `6272301` (*クロエ LO1126/1136 ベースモデル*, `.blend` + PMX + VRM)
  - `4868350` (*素体 ロボット*, direct `.vrm`)
  - `725072` (*澤谷【乱舞】v1.3 -素体付き-*, FBX + Quest + PhysBones)
  - `3888695` (*フルスクラッチBlender製オリジナル3Dモデル*, full-scratch Blender `.blend` + VRM)
- **Perintah cepat**: `python scripts/query_vrm.py --format blend --exclude-vroid --limit 15`
