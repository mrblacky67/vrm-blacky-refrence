# Direct-Access Pure Anime 3D Library (132 FBX + 2 VRM + 1 PMX)

Seluruh **132 file `.fbx`**, **2 file `.vrm`**, dan **1 file `.pmx`** karakter anime di bawah ini tersimpan langsung di repositori lengkap dengan tekstur PNG, manifest `materials.json`, dan shader JSON — siap dibuka langsung oleh agent di Blender, Unity, Unreal, maupun Roblox.

```bash
python scripts/query_vrm.py --local-assets --ext fbx --limit 30
python scripts/query_vrm.py --local-assets --q vrchat_mmd_anime
python scripts/query_vrm.py --local-assets --ext fbx --q genshin --limit 25
python scripts/query_vrm.py --inspect-asset Pochi
python scripts/query_vrm.py --inspect-asset Rossi
python scripts/query_vrm.py --inspect-asset Arlecchino
```

## 1. VRChat & MMD Anime Benchmarks — Pochi & Rossi (10 FBX + 1 PMX + 136 Textures)

Acuan langsung proyek Mira Sela: **Pochi v1.2.0** (9 `.fbx` lengkap termasuk `Pochi.fbx`, `Pochi_Sotai.fbx`, `Pochi_VRM.fbx`, `Hair01–03.fbx`, `Pochi_Dress.fbx`, 85 tekstur + UV guides) dan **Rossi** (`Rossi.fbx` rigged 441 bone + `Rossi.pmx` asli + 51 tekstur NPR/SDF/Normal/LUT).

| Model | Size | Tris | Bones | Expr | Mats | Tex | Height | Path & Manifest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `DoressForm.fbx` | 0.38 MB | 8,576 | 1 | 14 | 1 | 85 | 1.37m | `assets/fbx/vrchat_mmd_anime/Pochi/DoressForm.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Hair01.fbx` | 1.09 MB | 17,497 | 105 | 8 | 1 | 85 | 0.24m | `assets/fbx/vrchat_mmd_anime/Pochi/Hair01.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Hair02.fbx` | 0.83 MB | 16,964 | 4 | 6 | 1 | 85 | 0.22m | `assets/fbx/vrchat_mmd_anime/Pochi/Hair02.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Hair03.fbx` | 0.92 MB | 11,071 | 116 | 5 | 1 | 85 | 0.71m | `assets/fbx/vrchat_mmd_anime/Pochi/Hair03.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Pochi.fbx` | 10.08 MB | 69,925 | 237 | 477 | 6 | 85 | 1.55m | `assets/fbx/vrchat_mmd_anime/Pochi/Pochi.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Pochi_Dress.fbx` | 2.18 MB | 26,882 | 127 | 2 | 2 | 85 | 1.32m | `assets/fbx/vrchat_mmd_anime/Pochi/Pochi_Dress.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Pochi_Sotai.fbx` | 5.34 MB | 26,910 | 51 | 467 | 4 | 85 | 1.48m | `assets/fbx/vrchat_mmd_anime/Pochi/Pochi_Sotai.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Pochi_Sotai_A.fbx` | 5.34 MB | 26,910 | 51 | 467 | 4 | 85 | 1.48m | `assets/fbx/vrchat_mmd_anime/Pochi/Pochi_Sotai_A.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Pochi_VRM.fbx` | 3.33 MB | 62,817 | 237 | 49 | 1 | 85 | 1.55m | `assets/fbx/vrchat_mmd_anime/Pochi/Pochi_VRM.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Pochi/materials.json) |
| `Rossi.fbx` | 4.30 MB | 81,532 | 441 | 0 | 15 | 51 | 1.59m | `assets/fbx/vrchat_mmd_anime/Rossi/Rossi.fbx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Rossi/materials.json) |
| `Rossi.pmx` | 4.70 MB | 81,532 | 441 | 0 | 15 | 51 | 1.59m | `assets/fbx/vrchat_mmd_anime/Rossi/Rossi.pmx` · [materials.json](../assets/fbx/vrchat_mmd_anime/Rossi/materials.json) |

## 2. Official VRM 1.0 Anime Samples (2 FBX + 2 VRM + Materials/Textures)

Acuan standar VRM 1.0 resmi dengan MToon 1.0, SpringBone, Constraints, dan 18 Expressions.

| Model | Size | Tris | Bones | Expr | Mats | Tex | Height | Path & Manifest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Seed-san.fbx` | 5.90 MB | 45,138 | 51 | 18 | 17 | 8 | 1.58m | `assets/samples/Seed-san.fbx` · [materials.json](../assets/samples/Seed-san_materials/materials.json) |
| `VRM1_Constraint_Twist_Sample.fbx` | 3.10 MB | 36,550 | 54 | 18 | 13 | 13 | 1.61m | `assets/samples/VRM1_Constraint_Twist_Sample.fbx` · [materials.json](../assets/samples/VRM1_Constraint_Twist_Sample_materials/materials.json) |

## 3. Anime VTuber / VRoid Collection (14 FBX + 210 PNG Textures + Materials)

Karakter anime VTuber perempuan, laki-laki, gothic, base body, serta studi topologi rambut (`HairSample_Female` / `HairSample_Male`).

| Model | Size | Tris | Bones | Expr | Mats | Tex | Height | Path & Manifest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `AvatarSample_A.fbx` | 1.94 MB | 24,934 | 54 | 15 | 17 | 17 | 1.61m | `assets/fbx/vtuber_anime/AvatarSample_A/AvatarSample_A.fbx` · [materials.json](../assets/fbx/vtuber_anime/AvatarSample_A/materials.json) |
| `AvatarSample_B.fbx` | 2.14 MB | 28,372 | 54 | 15 | 19 | 19 | 1.58m | `assets/fbx/vtuber_anime/AvatarSample_B/AvatarSample_B.fbx` · [materials.json](../assets/fbx/vtuber_anime/AvatarSample_B/materials.json) |
| `AvatarSample_C.fbx` | 1.96 MB | 27,068 | 54 | 14 | 14 | 14 | 1.76m | `assets/fbx/vtuber_anime/AvatarSample_C/AvatarSample_C.fbx` · [materials.json](../assets/fbx/vtuber_anime/AvatarSample_C/materials.json) |
| `Darkness_Shibu.fbx` | 2.36 MB | 33,838 | 54 | 15 | 15 | 15 | 1.65m | `assets/fbx/vtuber_anime/Darkness_Shibu/Darkness_Shibu.fbx` · [materials.json](../assets/fbx/vtuber_anime/Darkness_Shibu/materials.json) |
| `fem_vroid.fbx` | 2.07 MB | 19,432 | 54 | 14 | 9 | 9 | 1.58m | `assets/fbx/vtuber_anime/fem_vroid/fem_vroid.fbx` · [materials.json](../assets/fbx/vtuber_anime/fem_vroid/materials.json) |
| `HairSample_Female.fbx` | 2.02 MB | 27,148 | 54 | 15 | 14 | 14 | 1.67m | `assets/fbx/vtuber_anime/HairSample_Female/HairSample_Female.fbx` · [materials.json](../assets/fbx/vtuber_anime/HairSample_Female/materials.json) |
| `HairSample_Male.fbx` | 1.83 MB | 24,938 | 54 | 14 | 14 | 14 | 1.81m | `assets/fbx/vtuber_anime/HairSample_Male/HairSample_Male.fbx` · [materials.json](../assets/fbx/vtuber_anime/HairSample_Male/materials.json) |
| `masc_vroid.fbx` | 2.09 MB | 19,434 | 54 | 14 | 9 | 9 | 1.74m | `assets/fbx/vtuber_anime/masc_vroid/masc_vroid.fbx` · [materials.json](../assets/fbx/vtuber_anime/masc_vroid/materials.json) |
| `Sakurada_Fumiriya.fbx` | 2.38 MB | 39,628 | 54 | 14 | 17 | 17 | 1.92m | `assets/fbx/vtuber_anime/Sakurada_Fumiriya/Sakurada_Fumiriya.fbx` · [materials.json](../assets/fbx/vtuber_anime/Sakurada_Fumiriya/materials.json) |
| `Sendagaya_Shibu.fbx` | 2.32 MB | 34,475 | 54 | 15 | 17 | 17 | 1.62m | `assets/fbx/vtuber_anime/Sendagaya_Shibu/Sendagaya_Shibu.fbx` · [materials.json](../assets/fbx/vtuber_anime/Sendagaya_Shibu/materials.json) |
| `Sendagaya_Shino.fbx` | 2.31 MB | 31,291 | 54 | 15 | 17 | 17 | 1.65m | `assets/fbx/vtuber_anime/Sendagaya_Shino/Sendagaya_Shino.fbx` · [materials.json](../assets/fbx/vtuber_anime/Sendagaya_Shino/materials.json) |
| `Victoria_Rubin.fbx` | 2.25 MB | 29,008 | 54 | 15 | 16 | 16 | 1.74m | `assets/fbx/vtuber_anime/Victoria_Rubin/Victoria_Rubin.fbx` · [materials.json](../assets/fbx/vtuber_anime/Victoria_Rubin/materials.json) |
| `Vita.fbx` | 2.11 MB | 26,210 | 54 | 15 | 16 | 16 | 1.71m | `assets/fbx/vtuber_anime/Vita/Vita.fbx` · [materials.json](../assets/fbx/vtuber_anime/Vita/materials.json) |
| `Vivi.fbx` | 2.10 MB | 25,914 | 54 | 15 | 16 | 16 | 1.41m | `assets/fbx/vtuber_anime/Vivi/Vivi.fbx` · [materials.json](../assets/fbx/vtuber_anime/Vivi/materials.json) |

## 4. Genshin Impact AAA Anime Game Collection (106 FBX + 1,316 PNG Textures + Shader JSONs)

106 karakter anime game AAA lintas 5 arketipe tubuh (`tall_female_lady`, `medium_female_girl`, `chibi_short_female`, `tall_male`, `medium_male_boy`), lengkap dengan 45–47 BlendShape wajah, `Diffuse`, `Lightmap`, `Normalmap`, `FaceLightmap` SDF, `Shadow_Ramp`, `MetalMap`, dan `shader_materials/*.json`.

| Model | Size | Tris | Bones | Expr | Mats | Tex | Height | Path & Manifest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Aether.fbx` | 1.16 MB | 17,856 | 88 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Aether/Aether.fbx` · [materials.json](../assets/fbx/genshin_anime/Aether/materials.json) |
| `Albedo.fbx` | 1.27 MB | 19,759 | 87 | 47 | 5 | 10 | 1.70m | `assets/fbx/genshin_anime/Albedo/Albedo.fbx` · [materials.json](../assets/fbx/genshin_anime/Albedo/materials.json) |
| `Alhatham.fbx` | 1.72 MB | 28,113 | 114 | 47 | 5 | 13 | 1.90m | `assets/fbx/genshin_anime/Alhatham/Alhatham.fbx` · [materials.json](../assets/fbx/genshin_anime/Alhatham/materials.json) |
| `Aloy.fbx` | 1.36 MB | 22,373 | 95 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Aloy/Aloy.fbx` · [materials.json](../assets/fbx/genshin_anime/Aloy/materials.json) |
| `Amber.fbx` | 1.08 MB | 15,513 | 78 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Amber/Amber.fbx` · [materials.json](../assets/fbx/genshin_anime/Amber/materials.json) |
| `Arataki_Itto.fbx` | 1.53 MB | 25,864 | 114 | 47 | 4 | 10 | 1.90m | `assets/fbx/genshin_anime/Arataki_Itto/Arataki_Itto.fbx` · [materials.json](../assets/fbx/genshin_anime/Arataki_Itto/materials.json) |
| `Arlecchino.fbx` | 1.83 MB | 31,112 | 111 | 47 | 5 | 13 | 1.80m | `assets/fbx/genshin_anime/Arlecchino/Arlecchino.fbx` · [materials.json](../assets/fbx/genshin_anime/Arlecchino/materials.json) |
| `Asmoday.fbx` | 1.95 MB | 32,394 | 160 | 45 | 7 | 14 | 3.16m | `assets/fbx/genshin_anime/Asmoday/Asmoday.fbx` · [materials.json](../assets/fbx/genshin_anime/Asmoday/materials.json) |
| `Baizhu.fbx` | 1.29 MB | 17,653 | 109 | 47 | 5 | 12 | 1.90m | `assets/fbx/genshin_anime/Baizhu/Baizhu.fbx` · [materials.json](../assets/fbx/genshin_anime/Baizhu/materials.json) |
| `Barbara.fbx` | 1.22 MB | 19,103 | 96 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Barbara/Barbara.fbx` · [materials.json](../assets/fbx/genshin_anime/Barbara/materials.json) |
| `Beidou.fbx` | 1.38 MB | 18,523 | 110 | 47 | 6 | 10 | 1.70m | `assets/fbx/genshin_anime/Beidou/Beidou.fbx` · [materials.json](../assets/fbx/genshin_anime/Beidou/materials.json) |
| `Bennett.fbx` | 1.23 MB | 19,751 | 80 | 47 | 5 | 10 | 1.70m | `assets/fbx/genshin_anime/Bennett/Bennett.fbx` · [materials.json](../assets/fbx/genshin_anime/Bennett/materials.json) |
| `Candace.fbx` | 1.49 MB | 24,513 | 114 | 47 | 5 | 13 | 1.80m | `assets/fbx/genshin_anime/Candace/Candace.fbx` · [materials.json](../assets/fbx/genshin_anime/Candace/materials.json) |
| `Charlotte.fbx` | 1.56 MB | 26,196 | 102 | 47 | 3 | 13 | 1.70m | `assets/fbx/genshin_anime/Charlotte/Charlotte.fbx` · [materials.json](../assets/fbx/genshin_anime/Charlotte/materials.json) |
| `Chasca.fbx` | 2.07 MB | 34,812 | 136 | 47 | 5 | 16 | 1.80m | `assets/fbx/genshin_anime/Chasca/Chasca.fbx` · [materials.json](../assets/fbx/genshin_anime/Chasca/materials.json) |
| `Chevreuse.fbx` | 1.75 MB | 29,983 | 110 | 47 | 4 | 13 | 1.70m | `assets/fbx/genshin_anime/Chevreuse/Chevreuse.fbx` · [materials.json](../assets/fbx/genshin_anime/Chevreuse/materials.json) |
| `Childe.fbx` | 1.35 MB | 19,113 | 81 | 47 | 6 | 13 | 1.90m | `assets/fbx/genshin_anime/Childe/Childe.fbx` · [materials.json](../assets/fbx/genshin_anime/Childe/materials.json) |
| `Chiori.fbx` | 1.75 MB | 30,300 | 104 | 47 | 6 | 11 | 1.70m | `assets/fbx/genshin_anime/Chiori/Chiori.fbx` · [materials.json](../assets/fbx/genshin_anime/Chiori/materials.json) |
| `Chongyun.fbx` | 1.09 MB | 16,440 | 79 | 47 | 5 | 10 | 1.70m | `assets/fbx/genshin_anime/Chongyun/Chongyun.fbx` · [materials.json](../assets/fbx/genshin_anime/Chongyun/materials.json) |
| `Citlali.fbx` | 2.05 MB | 34,214 | 128 | 52 | 4 | 14 | 1.70m | `assets/fbx/genshin_anime/Citlali/Citlali.fbx` · [materials.json](../assets/fbx/genshin_anime/Citlali/materials.json) |
| `Clorinde.fbx` | 1.90 MB | 30,142 | 108 | 47 | 5 | 13 | 1.90m | `assets/fbx/genshin_anime/Clorinde/Clorinde.fbx` · [materials.json](../assets/fbx/genshin_anime/Clorinde/materials.json) |
| `Collei.fbx` | 1.46 MB | 24,403 | 101 | 47 | 5 | 13 | 1.60m | `assets/fbx/genshin_anime/Collei/Collei.fbx` · [materials.json](../assets/fbx/genshin_anime/Collei/materials.json) |
| `Cyno.fbx` | 1.90 MB | 28,732 | 130 | 47 | 8 | 21 | 1.80m | `assets/fbx/genshin_anime/Cyno/Cyno.fbx` · [materials.json](../assets/fbx/genshin_anime/Cyno/materials.json) |
| `Dainsleif.fbx` | 1.17 MB | 17,834 | 100 | 47 | 6 | 16 | 1.90m | `assets/fbx/genshin_anime/Dainsleif/Dainsleif.fbx` · [materials.json](../assets/fbx/genshin_anime/Dainsleif/materials.json) |
| `Dehya.fbx` | 1.87 MB | 28,508 | 102 | 47 | 4 | 13 | 1.80m | `assets/fbx/genshin_anime/Dehya/Dehya.fbx` · [materials.json](../assets/fbx/genshin_anime/Dehya/materials.json) |
| `Diluc.fbx` | 1.25 MB | 19,765 | 85 | 47 | 4 | 10 | 1.90m | `assets/fbx/genshin_anime/Diluc/Diluc.fbx` · [materials.json](../assets/fbx/genshin_anime/Diluc/materials.json) |
| `Diona.fbx` | 1.17 MB | 17,799 | 83 | 47 | 4 | 10 | 1.30m | `assets/fbx/genshin_anime/Diona/Diona.fbx` · [materials.json](../assets/fbx/genshin_anime/Diona/materials.json) |
| `Dori.fbx` | 1.47 MB | 24,453 | 108 | 47 | 4 | 13 | 1.40m | `assets/fbx/genshin_anime/Dori/Dori.fbx` · [materials.json](../assets/fbx/genshin_anime/Dori/materials.json) |
| `Emilie.fbx` | 1.93 MB | 32,059 | 122 | 47 | 6 | 13 | 1.73m | `assets/fbx/genshin_anime/Emilie/Emilie.fbx` · [materials.json](../assets/fbx/genshin_anime/Emilie/materials.json) |
| `Eula.fbx` | 1.44 MB | 21,840 | 105 | 47 | 6 | 14 | 1.70m | `assets/fbx/genshin_anime/Eula/Eula.fbx` · [materials.json](../assets/fbx/genshin_anime/Eula/materials.json) |
| `Faruzan.fbx` | 1.66 MB | 27,490 | 113 | 47 | 5 | 12 | 1.60m | `assets/fbx/genshin_anime/Faruzan/Faruzan.fbx` · [materials.json](../assets/fbx/genshin_anime/Faruzan/materials.json) |
| `Fischl.fbx` | 1.16 MB | 17,807 | 89 | 47 | 6 | 10 | 1.60m | `assets/fbx/genshin_anime/Fischl/Fischl.fbx` · [materials.json](../assets/fbx/genshin_anime/Fischl/materials.json) |
| `Freminet.fbx` | 1.89 MB | 32,121 | 103 | 47 | 6 | 17 | 1.70m | `assets/fbx/genshin_anime/Freminet/Freminet.fbx` · [materials.json](../assets/fbx/genshin_anime/Freminet/materials.json) |
| `Furina.fbx` | 2.17 MB | 44,162 | 111 | 47 | 7 | 15 | 1.80m | `assets/fbx/genshin_anime/Furina/Furina.fbx` · [materials.json](../assets/fbx/genshin_anime/Furina/materials.json) |
| `Gaming.fbx` | 2.03 MB | 35,750 | 112 | 47 | 5 | 14 | 1.71m | `assets/fbx/genshin_anime/Gaming/Gaming.fbx` · [materials.json](../assets/fbx/genshin_anime/Gaming/materials.json) |
| `Ganyu.fbx` | 1.31 MB | 20,025 | 92 | 47 | 6 | 10 | 1.60m | `assets/fbx/genshin_anime/Ganyu/Ganyu.fbx` · [materials.json](../assets/fbx/genshin_anime/Ganyu/materials.json) |
| `Gorou.fbx` | 1.34 MB | 22,179 | 80 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Gorou/Gorou.fbx` · [materials.json](../assets/fbx/genshin_anime/Gorou/materials.json) |
| `Hu_Tao.fbx` | 1.33 MB | 20,411 | 113 | 47 | 4 | 10 | 1.60m | `assets/fbx/genshin_anime/Hu_Tao/Hu_Tao.fbx` · [materials.json](../assets/fbx/genshin_anime/Hu_Tao/materials.json) |
| `Iansan.fbx` | 1.85 MB | 30,962 | 131 | 47 | 5 | 13 | 1.40m | `assets/fbx/genshin_anime/Iansan/Iansan.fbx` · [materials.json](../assets/fbx/genshin_anime/Iansan/materials.json) |
| `IlCapitano.fbx` | 1.89 MB | 33,426 | 117 | 0 | 4 | 12 | 2.10m | `assets/fbx/genshin_anime/IlCapitano/IlCapitano.fbx` · [materials.json](../assets/fbx/genshin_anime/IlCapitano/materials.json) |
| `IlDotorre.fbx` | 1.42 MB | 24,577 | 101 | 17 | 5 | 13 | 1.90m | `assets/fbx/genshin_anime/IlDotorre/IlDotorre.fbx` · [materials.json](../assets/fbx/genshin_anime/IlDotorre/materials.json) |
| `Jean.fbx` | 1.26 MB | 18,597 | 95 | 47 | 4 | 10 | 1.80m | `assets/fbx/genshin_anime/Jean/Jean.fbx` · [materials.json](../assets/fbx/genshin_anime/Jean/materials.json) |
| `Kachina.fbx` | 1.96 MB | 35,014 | 106 | 50 | 5 | 18 | 1.40m | `assets/fbx/genshin_anime/Kachina/Kachina.fbx` · [materials.json](../assets/fbx/genshin_anime/Kachina/materials.json) |
| `Kaedehara_Kazuha.fbx` | 1.24 MB | 19,181 | 99 | 47 | 5 | 10 | 1.70m | `assets/fbx/genshin_anime/Kaedehara_Kazuha/Kaedehara_Kazuha.fbx` · [materials.json](../assets/fbx/genshin_anime/Kaedehara_Kazuha/materials.json) |
| `Kaeya.fbx` | 1.26 MB | 19,055 | 86 | 47 | 5 | 10 | 1.90m | `assets/fbx/genshin_anime/Kaeya/Kaeya.fbx` · [materials.json](../assets/fbx/genshin_anime/Kaeya/materials.json) |
| `Kamisato_Ayaka.fbx` | 1.42 MB | 23,343 | 114 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Kamisato_Ayaka/Kamisato_Ayaka.fbx` · [materials.json](../assets/fbx/genshin_anime/Kamisato_Ayaka/materials.json) |
| `Kamisato_Ayato.fbx` | 1.56 MB | 25,611 | 115 | 47 | 5 | 10 | 1.90m | `assets/fbx/genshin_anime/Kamisato_Ayato/Kamisato_Ayato.fbx` · [materials.json](../assets/fbx/genshin_anime/Kamisato_Ayato/materials.json) |
| `Kaveh.fbx` | 1.60 MB | 27,447 | 111 | 47 | 4 | 14 | 1.90m | `assets/fbx/genshin_anime/Kaveh/Kaveh.fbx` · [materials.json](../assets/fbx/genshin_anime/Kaveh/materials.json) |
| `Keqing.fbx` | 1.36 MB | 19,924 | 101 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Keqing/Keqing.fbx` · [materials.json](../assets/fbx/genshin_anime/Keqing/materials.json) |
| `Kinich.fbx` | 1.94 MB | 31,297 | 123 | 47 | 4 | 16 | 1.70m | `assets/fbx/genshin_anime/Kinich/Kinich.fbx` · [materials.json](../assets/fbx/genshin_anime/Kinich/materials.json) |
| `Kirara.fbx` | 1.67 MB | 29,397 | 113 | 47 | 5 | 13 | 1.70m | `assets/fbx/genshin_anime/Kirara/Kirara.fbx` · [materials.json](../assets/fbx/genshin_anime/Kirara/materials.json) |
| `Klee.fbx` | 1.20 MB | 18,959 | 84 | 47 | 4 | 10 | 1.40m | `assets/fbx/genshin_anime/Klee/Klee.fbx` · [materials.json](../assets/fbx/genshin_anime/Klee/materials.json) |
| `Kujou_Sara.fbx` | 1.34 MB | 20,621 | 110 | 47 | 5 | 11 | 1.90m | `assets/fbx/genshin_anime/Kujou_Sara/Kujou_Sara.fbx` · [materials.json](../assets/fbx/genshin_anime/Kujou_Sara/materials.json) |
| `Kuki_Shinobu.fbx` | 1.48 MB | 24,344 | 103 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Kuki_Shinobu/Kuki_Shinobu.fbx` · [materials.json](../assets/fbx/genshin_anime/Kuki_Shinobu/materials.json) |
| `La_Signora.fbx` | 1.34 MB | 22,240 | 126 | 47 | 5 | 11 | 2.30m | `assets/fbx/genshin_anime/La_Signora/La_Signora.fbx` · [materials.json](../assets/fbx/genshin_anime/La_Signora/materials.json) |
| `Lan_Yan.fbx` | 2.19 MB | 39,341 | 131 | 47 | 6 | 18 | 1.60m | `assets/fbx/genshin_anime/Lan_Yan/Lan_Yan.fbx` · [materials.json](../assets/fbx/genshin_anime/Lan_Yan/materials.json) |
| `Layla.fbx` | 1.62 MB | 27,557 | 108 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Layla/Layla.fbx` · [materials.json](../assets/fbx/genshin_anime/Layla/materials.json) |
| `Linette.fbx` | 1.79 MB | 29,474 | 109 | 47 | 6 | 13 | 1.60m | `assets/fbx/genshin_anime/Linette/Linette.fbx` · [materials.json](../assets/fbx/genshin_anime/Linette/materials.json) |
| `Lisa.fbx` | 1.37 MB | 20,115 | 98 | 47 | 5 | 10 | 1.80m | `assets/fbx/genshin_anime/Lisa/Lisa.fbx` · [materials.json](../assets/fbx/genshin_anime/Lisa/materials.json) |
| `Lumine.fbx` | 1.25 MB | 17,577 | 104 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Lumine/Lumine.fbx` · [materials.json](../assets/fbx/genshin_anime/Lumine/materials.json) |
| `Lyney.fbx` | 1.65 MB | 27,752 | 106 | 47 | 5 | 13 | 1.70m | `assets/fbx/genshin_anime/Lyney/Lyney.fbx` · [materials.json](../assets/fbx/genshin_anime/Lyney/materials.json) |
| `Mavuika.fbx` | 2.72 MB | 47,776 | 134 | 47 | 10 | 29 | 1.90m | `assets/fbx/genshin_anime/Mavuika/Mavuika.fbx` · [materials.json](../assets/fbx/genshin_anime/Mavuika/materials.json) |
| `Mika.fbx` | 1.39 MB | 22,137 | 97 | 47 | 4 | 13 | 1.70m | `assets/fbx/genshin_anime/Mika/Mika.fbx` · [materials.json](../assets/fbx/genshin_anime/Mika/materials.json) |
| `Mona.fbx` | 1.32 MB | 20,688 | 104 | 47 | 5 | 11 | 1.70m | `assets/fbx/genshin_anime/Mona/Mona.fbx` · [materials.json](../assets/fbx/genshin_anime/Mona/materials.json) |
| `Mualani.fbx` | 2.05 MB | 35,633 | 138 | 49 | 7 | 18 | 1.90m | `assets/fbx/genshin_anime/Mualani/Mualani.fbx` · [materials.json](../assets/fbx/genshin_anime/Mualani/materials.json) |
| `Naganohara_Yoimiya.fbx` | 1.36 MB | 21,139 | 97 | 47 | 6 | 10 | 1.70m | `assets/fbx/genshin_anime/Naganohara_Yoimiya/Naganohara_Yoimiya.fbx` · [materials.json](../assets/fbx/genshin_anime/Naganohara_Yoimiya/materials.json) |
| `Nahida.fbx` | 1.65 MB | 29,711 | 102 | 47 | 6 | 13 | 1.30m | `assets/fbx/genshin_anime/Nahida/Nahida.fbx` · [materials.json](../assets/fbx/genshin_anime/Nahida/materials.json) |
| `Navia.fbx` | 1.84 MB | 31,821 | 105 | 47 | 5 | 13 | 1.80m | `assets/fbx/genshin_anime/Navia/Navia.fbx` · [materials.json](../assets/fbx/genshin_anime/Navia/materials.json) |
| `Neuvillette.fbx` | 2.05 MB | 32,861 | 147 | 47 | 8 | 20 | 3.50m | `assets/fbx/genshin_anime/Neuvillette/Neuvillette.fbx` · [materials.json](../assets/fbx/genshin_anime/Neuvillette/materials.json) |
| `Nilou.fbx` | 1.57 MB | 26,796 | 127 | 47 | 5 | 13 | 1.70m | `assets/fbx/genshin_anime/Nilou/Nilou.fbx` · [materials.json](../assets/fbx/genshin_anime/Nilou/materials.json) |
| `Ningguang.fbx` | 1.40 MB | 19,554 | 110 | 47 | 6 | 10 | 1.80m | `assets/fbx/genshin_anime/Ningguang/Ningguang.fbx` · [materials.json](../assets/fbx/genshin_anime/Ningguang/materials.json) |
| `Noelle.fbx` | 1.38 MB | 19,778 | 103 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Noelle/Noelle.fbx` · [materials.json](../assets/fbx/genshin_anime/Noelle/materials.json) |
| `Ororon.fbx` | 1.94 MB | 31,098 | 128 | 47 | 5 | 12 | 1.90m | `assets/fbx/genshin_anime/Ororon/Ororon.fbx` · [materials.json](../assets/fbx/genshin_anime/Ororon/materials.json) |
| `Paimon.fbx` | 0.90 MB | 12,844 | 57 | 49 | 5 | 16 | 0.90m | `assets/fbx/genshin_anime/Paimon/Paimon.fbx` · [materials.json](../assets/fbx/genshin_anime/Paimon/materials.json) |
| `Qiqi.fbx` | 1.29 MB | 19,696 | 97 | 47 | 5 | 11 | 1.40m | `assets/fbx/genshin_anime/Qiqi/Qiqi.fbx` · [materials.json](../assets/fbx/genshin_anime/Qiqi/materials.json) |
| `Raiden_Shogun.fbx` | 1.42 MB | 21,618 | 112 | 47 | 5 | 10 | 1.80m | `assets/fbx/genshin_anime/Raiden_Shogun/Raiden_Shogun.fbx` · [materials.json](../assets/fbx/genshin_anime/Raiden_Shogun/materials.json) |
| `Razor.fbx` | 1.19 MB | 17,522 | 103 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Razor/Razor.fbx` · [materials.json](../assets/fbx/genshin_anime/Razor/materials.json) |
| `Rosaria.fbx` | 1.24 MB | 18,978 | 95 | 47 | 6 | 10 | 1.80m | `assets/fbx/genshin_anime/Rosaria/Rosaria.fbx` · [materials.json](../assets/fbx/genshin_anime/Rosaria/materials.json) |
| `Sangonomiya_Kokomi.fbx` | 1.36 MB | 22,566 | 120 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Sangonomiya_Kokomi/Sangonomiya_Kokomi.fbx` · [materials.json](../assets/fbx/genshin_anime/Sangonomiya_Kokomi/materials.json) |
| `Sayu.fbx` | 1.41 MB | 22,936 | 107 | 47 | 5 | 11 | 1.30m | `assets/fbx/genshin_anime/Sayu/Sayu.fbx` · [materials.json](../assets/fbx/genshin_anime/Sayu/materials.json) |
| `Scaramouche.fbx` | 1.42 MB | 24,088 | 93 | 47 | 5 | 11 | 1.70m | `assets/fbx/genshin_anime/Scaramouche/Scaramouche.fbx` · [materials.json](../assets/fbx/genshin_anime/Scaramouche/materials.json) |
| `Sethos.fbx` | 1.80 MB | 30,025 | 110 | 47 | 4 | 13 | 1.70m | `assets/fbx/genshin_anime/Sethos/Sethos.fbx` · [materials.json](../assets/fbx/genshin_anime/Sethos/materials.json) |
| `Shenhe.fbx` | 1.32 MB | 21,254 | 103 | 47 | 5 | 10 | 1.80m | `assets/fbx/genshin_anime/Shenhe/Shenhe.fbx` · [materials.json](../assets/fbx/genshin_anime/Shenhe/materials.json) |
| `Shikanoin_Heizou.fbx` | 1.46 MB | 23,997 | 105 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Shikanoin_Heizou/Shikanoin_Heizou.fbx` · [materials.json](../assets/fbx/genshin_anime/Shikanoin_Heizou/materials.json) |
| `Sigewinne.fbx` | 1.46 MB | 25,895 | 96 | 47 | 4 | 13 | 1.40m | `assets/fbx/genshin_anime/Sigewinne/Sigewinne.fbx` · [materials.json](../assets/fbx/genshin_anime/Sigewinne/materials.json) |
| `Skirk.fbx` | 1.78 MB | 29,177 | 114 | 47 | 6 | 17 | 1.66m | `assets/fbx/genshin_anime/Skirk/Skirk.fbx` · [materials.json](../assets/fbx/genshin_anime/Skirk/materials.json) |
| `Sucrose.fbx` | 1.34 MB | 20,284 | 100 | 47 | 4 | 10 | 1.60m | `assets/fbx/genshin_anime/Sucrose/Sucrose.fbx` · [materials.json](../assets/fbx/genshin_anime/Sucrose/materials.json) |
| `Thoma.fbx` | 1.28 MB | 18,719 | 88 | 47 | 5 | 10 | 1.90m | `assets/fbx/genshin_anime/Thoma/Thoma.fbx` · [materials.json](../assets/fbx/genshin_anime/Thoma/materials.json) |
| `Tighnari.fbx` | 1.49 MB | 23,921 | 99 | 47 | 5 | 13 | 1.80m | `assets/fbx/genshin_anime/Tighnari/Tighnari.fbx` · [materials.json](../assets/fbx/genshin_anime/Tighnari/materials.json) |
| `Varesa.fbx` | 1.91 MB | 32,728 | 121 | 52 | 5 | 19 | 1.70m | `assets/fbx/genshin_anime/Varesa/Varesa.fbx` · [materials.json](../assets/fbx/genshin_anime/Varesa/materials.json) |
| `Venti.fbx` | 1.29 MB | 20,173 | 108 | 47 | 4 | 10 | 1.70m | `assets/fbx/genshin_anime/Venti/Venti.fbx` · [materials.json](../assets/fbx/genshin_anime/Venti/materials.json) |
| `Wanderer.fbx` | 1.73 MB | 30,523 | 111 | 47 | 4 | 12 | 1.70m | `assets/fbx/genshin_anime/Wanderer/Wanderer.fbx` · [materials.json](../assets/fbx/genshin_anime/Wanderer/materials.json) |
| `Wriothesley.fbx` | 2.43 MB | 38,920 | 138 | 47 | 5 | 20 | 1.90m | `assets/fbx/genshin_anime/Wriothesley/Wriothesley.fbx` · [materials.json](../assets/fbx/genshin_anime/Wriothesley/materials.json) |
| `Xiangling.fbx` | 1.15 MB | 19,515 | 78 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Xiangling/Xiangling.fbx` · [materials.json](../assets/fbx/genshin_anime/Xiangling/materials.json) |
| `Xianyun.fbx` | 1.76 MB | 29,888 | 104 | 47 | 5 | 13 | 1.89m | `assets/fbx/genshin_anime/Xianyun/Xianyun.fbx` · [materials.json](../assets/fbx/genshin_anime/Xianyun/materials.json) |
| `Xiao.fbx` | 1.29 MB | 20,319 | 92 | 47 | 7 | 12 | 1.70m | `assets/fbx/genshin_anime/Xiao/Xiao.fbx` · [materials.json](../assets/fbx/genshin_anime/Xiao/materials.json) |
| `Xilonen.fbx` | 2.12 MB | 35,289 | 142 | 47 | 7 | 19 | 1.86m | `assets/fbx/genshin_anime/Xilonen/Xilonen.fbx` · [materials.json](../assets/fbx/genshin_anime/Xilonen/materials.json) |
| `Xingqiu.fbx` | 1.17 MB | 17,861 | 93 | 47 | 4 | 10 | 1.60m | `assets/fbx/genshin_anime/Xingqiu/Xingqiu.fbx` · [materials.json](../assets/fbx/genshin_anime/Xingqiu/materials.json) |
| `Xinyan.fbx` | 1.22 MB | 19,010 | 86 | 47 | 5 | 11 | 1.60m | `assets/fbx/genshin_anime/Xinyan/Xinyan.fbx` · [materials.json](../assets/fbx/genshin_anime/Xinyan/materials.json) |
| `Yae_Miko.fbx` | 1.52 MB | 24,848 | 114 | 47 | 5 | 10 | 1.80m | `assets/fbx/genshin_anime/Yae_Miko/Yae_Miko.fbx` · [materials.json](../assets/fbx/genshin_anime/Yae_Miko/materials.json) |
| `Yanfei.fbx` | 1.29 MB | 20,502 | 95 | 47 | 4 | 10 | 1.60m | `assets/fbx/genshin_anime/Yanfei/Yanfei.fbx` · [materials.json](../assets/fbx/genshin_anime/Yanfei/materials.json) |
| `YaoYao.fbx` | 1.54 MB | 26,945 | 102 | 47 | 4 | 13 | 1.30m | `assets/fbx/genshin_anime/YaoYao/YaoYao.fbx` · [materials.json](../assets/fbx/genshin_anime/YaoYao/materials.json) |
| `Yelan.fbx` | 1.47 MB | 22,724 | 105 | 47 | 6 | 10 | 1.75m | `assets/fbx/genshin_anime/Yelan/Yelan.fbx` · [materials.json](../assets/fbx/genshin_anime/Yelan/materials.json) |
| `Yumemizuki_Mizuki.fbx` | 1.83 MB | 33,758 | 129 | 50 | 5 | 16 | 1.70m | `assets/fbx/genshin_anime/Yumemizuki_Mizuki/Yumemizuki_Mizuki.fbx` · [materials.json](../assets/fbx/genshin_anime/Yumemizuki_Mizuki/materials.json) |
| `Yun_Jin.fbx` | 1.42 MB | 23,080 | 115 | 47 | 5 | 10 | 1.60m | `assets/fbx/genshin_anime/Yun_Jin/Yun_Jin.fbx` · [materials.json](../assets/fbx/genshin_anime/Yun_Jin/materials.json) |
| `Zhongli.fbx` | 1.11 MB | 16,538 | 96 | 47 | 5 | 10 | 1.90m | `assets/fbx/genshin_anime/Zhongli/Zhongli.fbx` · [materials.json](../assets/fbx/genshin_anime/Zhongli/materials.json) |
