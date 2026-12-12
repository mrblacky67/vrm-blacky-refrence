# Pure Anime 3D Library Sources & Terms (`assets/fbx/`)

Direktori ini berisi **130 file `.fbx` + 1 file `.pmx` karakter anime lengkap dengan tekstur & material** (ditambah 2 model VRM 1.0 di `assets/samples/`, total **132 `.fbx` + 2 `.vrm` + 1 `.pmx`**):

## 1. `assets/fbx/vrchat_mmd_anime/` — Pochi & Rossi (10 `.fbx` + 1 `.pmx` + 136 tekstur)
- **`Pochi/`** (*Pochi v1.2.0* oleh **Pochi by KT**, Booth `#6283622` — [halaman resmi Booth](https://pochibykt.booth.pm/items/6283622)):
  - 9 `.fbx` lengkap (`Pochi.fbx`, `Pochi_VRM.fbx`, `Pochi_Sotai.fbx`, `Pochi_Sotai_A.fbx`, `Pochi_Dress.fbx`, `Hair01.fbx`, `Hair02.fbx`, `Hair03.fbx`, `DoressForm.fbx`), 85 tekstur PNG (`BodyMask01–03`, `Hair_Mixed_AO`, `Hair03Normal`, dll.), `uv_guides/*.png`, `preview.png`, `Expressionsメニューの説明書.txt`, dan `materials.json`.
  - Ketentuan: Acuan studi pribadi / referensi proyek (patuhi syarat kreator Pochi by KT pada halaman Booth).
- **`Rossi/`** (*Rossi* oleh **茶叶味香皂** — acuan kedalaman profil wajah, komponen mata & weight paint rambut pada *Standar Model Mira*):
  - `Rossi.pmx` asli + `Rossi.fbx` rigged hasil konversi (`81.532` tris, `441` bone, `15` material), 8 tekstur diffuse (`textures/`), 43 tekstur NPR/SDF/Normal/LUT (`other_tex/`), dan `materials.json`.
  - Ketentuan: Hanya untuk studi referensi topologi, profil wajah, tekstur & rigging non-komersial.

## 2. `assets/fbx/genshin_anime/` (106 karakter anime game AAA)
- **Sumber**: [zeroruka/GI-Assets](https://github.com/zeroruka/GI-Assets/tree/main/Models/Characters) (arsip studi karakter anime Genshin Impact 5.x).
- **Isi per karakter**: `<Character>.fbx` (rigged 78–160 bone + 45–47 BlendShape wajah), `textures/*.png` (`Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Face_Shadow`, `Shadow_Ramp`, `MetalMap`), `shader_materials/*.json`, dan `materials.json`.
- **Ketentuan**: Hanya untuk referensi studi topologi, proporsi 5 arketipe tubuh anime (`Lady`/`Girl`/`Loli`/`Male`/`Boy`), teknik NPR/cel-shading, SDF face shadow, rigging, dan riset non-komersial. Hak cipta karakter asli milik HoYoverse / Cognosphere.

## 3. `assets/fbx/vtuber_anime/` (14 karakter anime VTuber / VRoid)
- **Sumber**: [madjin/vrm-samples](https://github.com/madjin/vrm-samples) (koleksi resmi sampel VRoid Studio oleh pixiv Inc.).
- **CC0 1.0 Public Domain (11 model)**: `Sendagaya_Shibu`, `Sendagaya_Shino`, `Vita`, `Vivi`, `Victoria_Rubin`, `Sakurada_Fumiriya`, `Darkness_Shibu`, `HairSample_Female`, `HairSample_Male`, `fem_vroid`, `masc_vroid`.
- **VRoid Studio Sample License (3 model)**: `AvatarSample_A`, `AvatarSample_B`, `AvatarSample_C`.
