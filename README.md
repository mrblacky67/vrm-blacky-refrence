# VRM Blacky Reference

Cross-agent skill & perpustakaan referensi karakter 3D **pure anime** (VRChat, MMD, VTuber/VRM, dan game anime bergaya Genshin Impact / HSR) siap akses langsung oleh AI agent — lengkap dengan **132 file `.fbx` + 2 `.vrm` + 1 `.pmx`**, **1.683 tekstur PNG**, **bundel studi teknis Mira Sela (Rossi, Kurumi, Pochi, audit Opal & `cek_rambut.py`)**, serta **database 959 model VRM gratis Booth.pm**.

[**Buka SKILL.md**](SKILL.md) · [**Katalog 135 Aset Anime**](references/fbx-library-catalog.md) · [**Studi Mira Sela (Rossi/Kurumi/Pochi)**](references/mira-sela-studies/README.md) · [**Standar Model Mira**](references/mira-sela-studies/Standar%20Model%20Mira.md) · [**Arketipe & Benchmark 3D**](references/archetypes-and-benchmarks.md) · [**Pilihan Booth per Gaya**](references/top-picks-by-style.md) · [**Workflow VRM**](references/vrm-character-workflow.md)

---

## Standar pengerjaan karakter · Argent Serge

Gunakan [standar model 3D Blacky](references/argent-serge/model.md) untuk menilai bentuk tubuh, profil wajah, rambut, konstruksi pakaian, aksesori dan gerak. [Panduan kain dan kulit](references/argent-serge/README.md) memuat 11 preset material, cara memeriksa UV dan contoh yang bisa dirender ulang di Blender.

| Permukaan awal | Tenunan, pantulan dan butiran kulit |
| --- | --- |
| [![Sampel sebelum pemberian tekstur](references/argent-serge/base.png)](references/argent-serge/base.png) | [![Sampel dengan material Serge](references/argent-serge/finish.png)](references/argent-serge/finish.png) |

Contoh pemakaian untuk agen

> Pakai $vrm-blacky-reference buat memperbaiki bahan baju ini sesuai standar Argent Serge. Pertahankan warna, bentuk, rig dan UV asli. Periksa serat dari jarak dekat dan saat satu badan terlihat.

## Galeri Referensi Visual di Repositori

### 1. Acuan VRChat, MMD & VTuber / VRM 1.0 (`assets/fbx/vrchat_mmd_anime/`, `vtuber_anime/`, `assets/samples/`)

| Pochi v1.2.0 (VRChat · 9 FBX + 85 Tex) | Rossi (MMD PMX + FBX · 81k tris) | VRM 1.0 Constraint Twist | Seed-san (VRM 1.0) | Sendagaya Shibu (VTuber CC0) | Vita (VTuber CC0) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| ![Pochi](references/previews/Pochi.png) | ![Rossi](references/previews/Rossi.jpg) | ![VRM1 Twist](assets/samples/VRM1_Constraint_Twist_Sample_preview.jpg) | ![Seed-san](assets/samples/Seed-san_preview.png) | ![Sendagaya Shibu](references/previews/Sendagaya_Shibu.jpg) | ![Vita](references/previews/Vita.jpg) |

### 2. Acuan Game Anime AAA — 5 Arketipe Tubuh (`assets/fbx/genshin_anime/` · 106 Karakter)

| Arlecchino (`Tall Female / Lady`) | Raiden Shogun (`Tall Female / Lady`) | Kamisato Ayaka (`Medium Female / Girl`) | Nahida (`Short Female / Chibi`) | Zhongli (`Tall Male`) | Kaedehara Kazuha (`Medium Male / Boy`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| ![Arlecchino](references/previews/Arlecchino.jpg) | ![Raiden Shogun](references/previews/Raiden_Shogun.jpg) | ![Kamisato Ayaka](references/previews/Kamisato_Ayaka.jpg) | ![Nahida](references/previews/Nahida.jpg) | ![Zhongli](references/previews/Zhongli.jpg) | ![Kaedehara Kazuha](references/previews/Kaedehara_Kazuha.jpg) |

### 3. Lembar Studi Anatomi, Rambut & Pembobotan Mira Sela (`references/mira-sela-studies/`)

| Perbandingan Profil (Kurumi · Rossi · Opal) | Struktur Belahan Kepala (Rossi vs Opal) | Topologi Rambut Panjang (`Pochi Hair03`) | Gradien Weight Paint (`Pochi Bobot`) |
| :---: | :---: | :---: | :---: |
| ![Profil Kurumi Rossi Opal](references/mira-sela-studies/Studi/Kurumi%20Rossi%20dan%20Opal.png) | ![Belahan Rossi Opal](references/mira-sela-studies/Studi/Rossi%20dan%20Opal%20-%20Belahan.png) | ![Pochi Hair03](references/mira-sela-studies/Studi/Pochi%20-%20Hair03.png) | ![Pochi Bobot](references/mira-sela-studies/Studi/Pochi%20-%20Bobot.png) |

---

## Ringkasan Perpustakaan Anime & Database

| Koleksi / Komponen | Jumlah | Detail Utama |
| --- | ---: | --- |
| **VRChat & MMD Benchmarks (`assets/fbx/vrchat_mmd_anime/`)** | **10 `.fbx` + 1 `.pmx`** | **Pochi v1.2.0** (9 `.fbx`: `Pochi`, `Pochi_VRM`, `Pochi_Sotai`, `Pochi_Dress`, `Hair01–03`, `DoressForm` + 85 tekstur + UV guides + 477 shape key) & **Rossi** (`Rossi.fbx` rigged 441 bone + `Rossi.pmx` + 51 tekstur NPR/SDF/Normal/LUT) |
| **Genshin Impact AAA Anime (`assets/fbx/genshin_anime/`)** | **106 `.fbx`** | 1.316 tekstur PNG (`Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Shadow_Ramp`, `MetalMap`) + `shader_materials/*.json` + 45–47 BlendShape wajah lintas 5 arketipe tubuh |
| **Anime VTuber / VRoid (`assets/fbx/vtuber_anime/`)** | **14 `.fbx`** | 210 tekstur PNG terpisah (mata, wajah, rambut, badan, pakaian) + tekstur embedded (`AvatarSample_A/B/C`, `Sendagaya_Shibu/Shino`, `Vita`, `Vivi`, `Victoria_Rubin`, `Sakurada_Fumiriya`, `Darkness_Shibu`, `HairSample_Female/Male`, `fem_vroid`, `masc_vroid`) |
| **Official VRM 1.0 Samples (`assets/samples/`)** | **2 `.vrm` + 2 `.fbx`** | `VRM1_Constraint_Twist_Sample` & `Seed-san` (MToon 1.0, SpringBone, Constraints, 18 Expressions) + 21 tekstur PNG |
| **Bundel Studi Mira Sela (`references/mira-sela-studies/`)** | **3 HTML + QA** | `Standar Model Mira.md`, `Studi Rossi dan Opal.html`, `Studi Kurumi.html`, `Studi Pochi.html`, `Studi/cek_rambut.py`, `Studi/Opal 48.csv`, 4 lembar perbandingan PNG |
| **Database Katalog Booth.pm (`database/vrm_models.sqlite`)** | **959 model** | Katalog VRM gratis Booth.pm (`362` direct `.vrm` · `116` Blender · `121` FBX · `54` VRM 1.0 · `29` ARKit 52 · `70` Quest) |

---

## Struktur Repositori

```text
vrm-blacky-refrence/
├── SKILL.md                                 # Instruksi utama lintas agent (Antigravity, Codex, Claude Code, Cursor)
├── agents/
│   └── openai.yaml                          # Metadata skill untuk OpenAI Codex
├── assets/
│   ├── samples/                             # 2 VRM 1.0 + 2 FBX resmi (VRM1_Constraint_Twist_Sample, Seed-san) + textures + LICENSES.md
│   └── fbx/
│       ├── LICENSES.md                      # Sumber & ketentuan penggunaan seluruh aset anime
│       ├── vrchat_mmd_anime/                # Pochi v1.2.0 (9 FBX + 85 tex + UV) & Rossi (PMX + rigged FBX + 51 NPR/SDF tex)
│       ├── genshin_anime/                   # 106 karakter Genshin Impact (.fbx + 1.316 textures/*.png + shader_materials/*.json + materials.json)
│       └── vtuber_anime/                    # 14 karakter VTuber/VRoid (.fbx + 210 textures/*.png + materials.json)
├── database/
│   ├── vrm_models.sqlite                    # Database SQLite + FTS5 (959 model Booth + 135 aset anime lokal)
│   ├── vrm_models.jsonl                     # Dataset JSONL portabel (959 model Booth)
│   ├── bundled_assets.json                  # Manifest lengkap 135 file .fbx/.vrm/.pmx + material/tekstur
│   └── stats.json                           # Agregasi statistik & persentil poligon
├── references/
│   ├── previews/                            # Render showcase anime untuk galeri README & inspeksi visual cepat
│   ├── fbx-library-catalog.md               # Indeks lengkap seluruh 135 aset anime + path material
│   ├── archetypes-and-benchmarks.md         # Panduan proporsi, budget poligon, shader & rig per gaya
│   ├── top-picks-by-style.md                # Kurasi model Booth terpopuler per kategori
│   ├── vrm-character-workflow.md            # Alur kerja modeling, rigging, ekspresi & QA ekspor VRM
│   ├── catalog-summary.md                   # Statistik lengkap hasil scrape Booth
│   └── mira-sela-studies/                   # Bundel studi Mira Sela (Standar Model Mira.md, 3 HTML interaktif, Studi/cek_rambut.py, CSV & PNG)
└── scripts/
    ├── query_vrm.py                         # CLI pencarian katalog, brief matcher, daftar 135 aset anime & dossier material
    ├── vrm_assets.py                        # Binary VRM inspector, local vault indexer, preview & Booth fetcher, FBX converter
    ├── build_anime_fbx_library.py           # Pipeline builder/auditor Blender headless untuk perpustakaan anime FBX
    ├── import_pochi_rossi.py                # Ekstraktor Pochi unitypackage & konverter PMX->FBX Rossi
    ├── render_readme_previews.py            # Renderer preview studio Blender headless
    └── scrape_booth_vrm.py                  # Scraper Booth.pm untuk menyegarkan database kapan saja
```

---

## Cara Pakai CLI (Python 3.10+, tanpa `pip install`)

```bash
# 1. Jelajahi 135 aset pure anime siap buka langsung (path absolut otomatis sesuai mesin)
python scripts/query_vrm.py --local-assets --q vrchat_mmd_anime
python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 25
python scripts/query_vrm.py --local-assets --ext fbx --q tall_female_lady --limit 20
python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20

# 2. Inspeksi path .fbx, semua tekstur PNG, shader JSON & parameter material satu karakter
python scripts/query_vrm.py --inspect-asset Pochi
python scripts/query_vrm.py --inspect-asset Rossi
python scripts/query_vrm.py --inspect-asset Arlecchino
python scripts/query_vrm.py --inspect-asset Sendagaya_Shibu

# 3. Cocokkan brief karakter + budget poligon + file anime lokal terdekat
python scripts/query_vrm.py --brief "karakter anime cewek rambut panjang vrm 1.0 fbx" --limit 8

# 4. Uji QA irisan rambut Blender headless (dari bundel studi Mira Sela)
blender --background --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python "references/mira-sela-studies/Studi/cek_rambut.py" -- --frames 1 24 48 --prefix "Hair • " --anchor "HairRig" --csv "audit_rambut.csv"
```

---

## Pasang ke Agent Lain

### 1. OpenAI Codex
```text
Pakai $skill-installer untuk memasang skill dari root repo https://github.com/mrblacky67/vrm-blacky-refrence dengan nama vrm-blacky-reference.
```

### 2. Google Antigravity
```powershell
git clone https://github.com/mrblacky67/vrm-blacky-refrence.git "$HOME\.gemini\config\skills\vrm-blacky-reference"
```

### 3. Claude Code
```bash
git clone https://github.com/mrblacky67/vrm-blacky-refrence.git ~/.claude/skills/vrm-blacky-reference
```

### 4. Skills CLI (Cursor, OpenCode, Codex, Claude Code, dll.)
```bash
npx skills add mrblacky67/vrm-blacky-refrence
```
