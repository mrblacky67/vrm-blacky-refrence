# Pure Anime FBX Library Sources & Terms (`assets/fbx/`)

Direktori ini berisi **120 karakter anime `.fbx` + material + tekstur** (ditambah 2 model VRM 1.0 di `assets/samples/`, total **122 model anime `.fbx`**):

## 1. `assets/fbx/genshin_anime/` (106 karakter anime game AAA)
- **Sumber**: [zeroruka/GI-Assets](https://github.com/zeroruka/GI-Assets/tree/main/Models/Characters) (arsip studi karakter anime Genshin Impact 5.x).
- **Isi per karakter**: `<Character>.fbx` (rigged 78–160 bone + 45–47 BlendShape wajah), `textures/*.png` (`Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Face_Shadow`, `Shadow_Ramp`, `MetalMap`), `shader_materials/*.json`, dan `materials.json`.
- **Ketentuan**: **Hanya untuk referensi studi topologi, proporsi 5 arketipe tubuh anime (`Lady`/`Girl`/`Loli`/`Male`/`Boy`), teknik NPR/cel-shading, SDF face shadow, rigging, dan riset non-komersial.** Hak cipta karakter asli milik HoYoverse / Cognosphere — jangan dipakai atau didistribusikan untuk produk komersial.

## 2. `assets/fbx/vtuber_anime/` (14 karakter anime VTuber / VRoid)
- **Sumber**: [madjin/vrm-samples](https://github.com/madjin/vrm-samples) (koleksi resmi sampel VRoid Studio oleh pixiv Inc.).
- **CC0 1.0 Public Domain (11 model)**: `Sendagaya_Shibu`, `Sendagaya_Shino`, `Vita`, `Vivi`, `Victoria_Rubin`, `Sakurada_Fumiriya`, `Darkness_Shibu`, `HairSample_Female`, `HairSample_Male`, `fem_vroid`, `masc_vroid`.
- **VRoid Studio Sample License (3 model)**: `AvatarSample_A`, `AvatarSample_B`, `AvatarSample_C` — bebas dipakai, dimodifikasi, dan didistribusikan sesuai [VRoid Studio Sample Models Conditions of Use](https://vroid.pixiv.help/hc/en-us/articles/4402614652569-Do-VRoid-Studio-s-sample-models-come-with-conditions-of-use-).
- **Isi per karakter**: `<Slug>.fbx` (rigged 54-bone Humanoid, tekstur embedded), `textures/*.png` (atlas mata, wajah, kulit, rambut, pakaian terpisah), dan `materials.json`.
