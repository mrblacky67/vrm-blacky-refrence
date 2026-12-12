# VRM Blacky Reference

Cross-agent skill & perpustakaan referensi karakter 3D **pure anime** (VRM, VRChat, VTuber, dan game anime bergaya Genshin Impact / HSR) siap akses langsung oleh AI agent:

- **122 file biner `.fbx` karakter anime rigged + 1.547 tekstur PNG + 122 `materials.json` + 2 file `.vrm` VRM 1.0** langsung di repositori (`assets/fbx/genshin_anime/`, `assets/fbx/vtuber_anime/`, `assets/samples/`),
- **Bundel studi teknis karakter anime Mira Sela** (`Standar Model Mira.md`, 3 studi visual interaktif `Studi Rossi dan Opal.html`, `Studi Kurumi.html`, `Studi Pochi.html`, lembar perbandingan, data CSV, dan skrip QA irisan rambut Blender `cek_rambut.py`),
- **Database lokal 959 model karakter 3D VRM gratis Booth.pm** (SQLite FTS5 + JSONL + CLI pencari + binary VRM inspector + local vault indexer).

[**Buka SKILL.md**](SKILL.md) · [**Katalog 122 Anime FBX + Material**](references/fbx-library-catalog.md) · [**Studi Mira Sela (Rossi/Kurumi/Pochi)**](references/mira-sela-studies/README.md) · [**Standar Model Mira**](references/mira-sela-studies/Standar%20Model%20Mira.md) · [**Arketipe & Benchmark 3D**](references/archetypes-and-benchmarks.md) · [**Pilihan Booth per Gaya**](references/top-picks-by-style.md) · [**Workflow VRM**](references/vrm-character-workflow.md)

---

## Ringkasan Perpustakaan Anime & Database

| Koleksi / Komponen | Jumlah | Detail Utama |
| --- | ---: | --- |
| **Genshin Impact AAA Anime (`assets/fbx/genshin_anime/`)** | **106 `.fbx`** | 1.316 tekstur PNG (`Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Shadow_Ramp`, `MetalMap`) + `shader_materials/*.json` + 45–47 BlendShape wajah lintas 5 arketipe tubuh (`Lady`, `Girl`, `Loli`, `Male`, `Boy`) |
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
│       ├── LICENSES.md                      # Sumber & ketentuan penggunaan aset anime
│       ├── genshin_anime/                   # 106 karakter Genshin Impact (.fbx + 1.316 textures/*.png + shader_materials/*.json + materials.json)
│       └── vtuber_anime/                    # 14 karakter VTuber/VRoid (.fbx + 210 textures/*.png + materials.json)
├── database/
│   ├── vrm_models.sqlite                    # Database SQLite + FTS5 (959 model Booth + 124 aset anime lokal)
│   ├── vrm_models.jsonl                     # Dataset JSONL portabel (959 model Booth)
│   ├── bundled_assets.json                  # Manifest lengkap 124 file .fbx/.vrm + material/tekstur
│   └── stats.json                           # Agregasi statistik & persentil poligon
├── references/
│   ├── fbx-library-catalog.md               # Indeks lengkap seluruh 122 file .fbx anime + path material
│   ├── archetypes-and-benchmarks.md         # Panduan proporsi, budget poligon, shader & rig per gaya
│   ├── top-picks-by-style.md                # Kurasi model Booth terpopuler per kategori
│   ├── vrm-character-workflow.md            # Alur kerja modeling, rigging, ekspresi & QA ekspor VRM
│   ├── catalog-summary.md                   # Statistik lengkap hasil scrape Booth
│   └── mira-sela-studies/                   # Bundel studi Mira Sela (Standar Model Mira.md, 3 HTML interaktif, Studi/cek_rambut.py, CSV & PNG)
└── scripts/
    ├── query_vrm.py                         # CLI pencarian katalog, brief matcher, daftar 122 anime FBX & dossier material
    ├── vrm_assets.py                        # Binary VRM inspector, local vault indexer, preview & Booth fetcher, FBX converter
    ├── build_anime_fbx_library.py           # Pipeline builder/auditor Blender headless untuk perpustakaan anime FBX
    └── scrape_booth_vrm.py                  # Scraper Booth.pm untuk menyegarkan database kapan saja
```

---

## Cara Pakai CLI (Python 3.10+, tanpa `pip install`)

```bash
# 1. Daftar 122 file .fbx pure anime + material (path absolut otomatis sesuai mesin)
python scripts/query_vrm.py --local-assets --ext fbx --limit 25
python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 25
python scripts/query_vrm.py --local-assets --ext fbx --q tall_female_lady --limit 20
python scripts/query_vrm.py --local-assets --ext fbx --q vtuber --limit 20

# 2. Inspeksi path .fbx, semua tekstur PNG, shader JSON & parameter material satu karakter
python scripts/query_vrm.py --inspect-asset Arlecchino
python scripts/query_vrm.py --inspect-asset Furina --json
python scripts/query_vrm.py --inspect-asset Sendagaya_Shibu

# 3. Cocokkan brief karakter + budget poligon + file anime lokal terdekat
python scripts/query_vrm.py --brief "karakter anime cewek rambut panjang vrm 1.0 fbx" --limit 8

# 4. Inspeksi struktur internal biner .vrm
python scripts/vrm_assets.py inspect-file assets/samples/VRM1_Constraint_Twist_Sample.vrm

# 5. Indeks koleksi .vrm/.fbx/.pmx/.blend/.zip pribadi di PC (mis. Downloads: Rossi/Kurumi/Pochi)
python scripts/vrm_assets.py index-local --extract "C:\Users\nama\Downloads"

# 6. Uji QA irisan rambut Blender headless (dari bundel studi Mira Sela)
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

---

## Catatan Sumber & Lisensi

- `assets/samples/` & `assets/fbx/vtuber_anime/` berlisensi terbuka (`VRM Public License 1.0`, `CC0 1.0`, `VRoid Studio Sample License`).
- `assets/fbx/genshin_anime/` bersumber dari [zeroruka/GI-Assets](https://github.com/zeroruka/GI-Assets) khusus untuk referensi studi anatomi, topologi, material NPR/SDF, dan rigging non-komersial (hak cipta karakter asli milik HoYoverse).
- `database/vrm_models.sqlite` hanya menyimpan metadata publik & link resmi katalog gratis Booth.pm. Folder `assets/local/` dan `assets/previews/` di-`.gitignore`.
