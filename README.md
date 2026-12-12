# VRM Blacky Reference

Cross-agent skill & database referensi lokal berisi **959 model karakter 3D VRM gratis** yang di-scrape langsung dari katalog `3D Characters` [Booth.pm](https://booth.pm/en/browse/3D%20Characters?max_price=0&tags%5B%5D=VRM) (SFW, `0 JPY`), dilengkapi SQLite FTS5, JSONL portabel, CLI pencari tanpa dependensi eksternal, serta panduan teknis pembuatan karakter 3D (proporsi, budget poligon empiris, topologi, rig Humanoid/SpringBone/PhysBones, shader MToon/lilToon, dan ARKit 52 PerfectSync).

[**Buka SKILL.md**](SKILL.md) · [**Pilihan Referensi per Gaya**](references/top-picks-by-style.md) · [**Arketipe & Benchmark 3D**](references/archetypes-and-benchmarks.md) · [**Workflow Karakter VRM**](references/vrm-character-workflow.md) · [**Ringkasan Katalog**](references/catalog-summary.md)

---

## Ringkasan Database

| Metrik | Jumlah |
| --- | ---: |
| Total model VRM 3D Character gratis terverifikasi | **959** |
| Unduhan langsung `.vrm` (`vrm_direct`) | **362** |
| Menyertakan / mendukung file Blender (`.blend`) | **116** |
| Menyertakan `.fbx` / `.unitypackage` / `.pmx` | **121** / **98** / **60** |
| VRM 1.0 Native | **54** |
| ARKit 52 PerfectSync Ready | **29** |
| Quest / Android Lightweight | **70** |
| Median budget segitiga empiris (114 sampel terukur) | **24,920 tris** (`2,776` low-poly · `9,044` chibi · `28,000` anime) |

---

## Struktur Repositori

```text
vrm-blacky-refrence/
├── SKILL.md                             # Instruksi utama lintas agent (Antigravity, Codex, Claude Code, Cursor)
├── agents/
│   └── openai.yaml                      # Metadata skill untuk OpenAI Codex
├── database/
│   ├── vrm_models.sqlite                # Database SQLite + FTS5 siap query instan
│   ├── vrm_models.jsonl                 # Dataset JSONL portabel (1 model per baris)
│   └── stats.json                       # Agregasi statistik, tag, & persentil poligon
├── references/
│   ├── archetypes-and-benchmarks.md     # Panduan proporsi, budget poligon, shader & rig per gaya
│   ├── top-picks-by-style.md            # Tabel kurasi model terpopuler per kategori & kemampuan
│   ├── vrm-character-workflow.md        # Alur kerja modeling, rigging, ekspresi & QA ekspor VRM
│   └── catalog-summary.md               # Statistik lengkap hasil scrape terbaru
└── scripts/
    ├── query_vrm.py                     # CLI pencarian cepat & brief matcher (Python stdlib)
    └── scrape_booth_vrm.py              # Scraper Booth.pm untuk menyegarkan database kapan saja
```

---

## Cara Pakai CLI Pencarian

Tidak perlu `pip install` — cukup Python 3.10+:

```bash
# Cocokkan brief karakter (ID / EN / JP) dan dapatkan rekomendasi budget poligon
python scripts/query_vrm.py --brief "chibi anime witch low poly blender" --limit 8

# Cari model non-VRoid yang menyertakan .blend untuk studi langsung di Blender
python scripts/query_vrm.py --format blend --exclude-vroid --limit 15

# Cari model ringan (<= 10.000 tris) untuk proyek low-poly / PS1-PS2 / Quest
python scripts/query_vrm.py --max-polys 10000 --sort wishes --limit 15

# Cari model VRM 1.0, ARKit 52, atau lisensi CC0
python scripts/query_vrm.py --vrm 1.0 --limit 10
python scripts/query_vrm.py --rig ARKit_PerfectSync --limit 10
python scripts/query_vrm.py --license CC0 --limit 10

# Lihat dossier lengkap (spesifikasi, semua URL preview, daftar file gratis, lisensi)
python scripts/query_vrm.py --inspect 3853613

# Perbarui database langsung dari Booth.pm
python scripts/scrape_booth_vrm.py --workers 8
```

---

## Pasang ke Agent Lain

### 1. OpenAI Codex
```text
Pakai $skill-installer untuk memasang skill dari root repo https://github.com/mrblacky67/vrm-blacky-refrence dengan nama vrm-blacky-reference.
```
Lalu di sesi baru:
```text
Pakai $vrm-blacky-reference untuk cari referensi VRM low-poly .blend dan susun budget poligon serta rig karakter baru.
```

### 2. Google Antigravity
Clone ke direktori skill global Antigravity:
```powershell
git clone https://github.com/mrblacky67/vrm-blacky-refrence.git "$HOME\.gemini\config\skills\vrm-blacky-reference"
```
Atau masukkan ke workspace proyek di `.agents/skills/vrm-blacky-reference/`.

### 3. Claude Code
```bash
git clone https://github.com/mrblacky67/vrm-blacky-refrence.git ~/.claude/skills/vrm-blacky-reference
```

### 4. Skills CLI (Cross-Agent: Cursor, OpenCode, Codex, Claude Code, dll.)
```bash
npx skills add mrblacky67/vrm-blacky-refrence
```

---

## Catatan Lisensi Aset

Repositori ini **hanya menyimpan metadata katalog publik, ringkasan teknis, dan tautan ke halaman resmi Booth.pm** — tidak mendistribusikan ulang file `.vrm`/`.blend`/`.fbx` milik kreator. Selalu periksa ketentuan lisensi (`VN3`, `CC0`, `commercial_ok`, `redistribute_no`) pada halaman Booth masing-masing kreator sebelum mengunduh atau mengadaptasi aset.
