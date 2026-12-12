# Studi Referensi Karakter Anime: Mira Sela (Rossi, Kurumi, Pochi & Audit Opal)

Bundel studi anatomi wajah, konstruksi rambut berlapis, pembobotan (skin weight), material/masker, ekspresi, serta skrip QA irisan rambut otomatis di Blender yang disusun sebagai tolok ukur praktis pembuatan karakter 3D anime berkualitas produksi.

## Daftar Berkas Studi

| Berkas | Jenis | Kegunaan Utama |
| --- | --- | --- |
| [Standar Model Mira.md](Standar%20Model%20Mira.md) | Dokumen standar teknis | Aturan numerik proporsi wajah, susunan belahan/poni/pelipis, pembobotan 3–4 bone rambut, kontrol ekspresi, dan checklist lulus revisi |
| [Studi Rossi dan Opal.html](Studi%20Rossi%20dan%20Opal.html) | Studi visual interaktif (HTML) | Perbandingan kedalaman profil wajah, rongga mata, belahan rambut, potongan mesh Opal vs Rossi |
| [Studi Kurumi.html](Studi%20Kurumi.html) | Studi visual interaktif (HTML) | Sambungan poni & pelipis (`hair.side.003`, `hair.front1.002`), transparansi alpha ujung poni, dan gerak kelopak/ekspresi |
| [Studi Pochi.html](Studi%20Pochi.html) | Studi visual interaktif (HTML) | Alur mesh rambut panjang (`Hair03`), pembagian root PhysBone/collider, uji tekuk & batas 4 bobot, masker material wajah (`BodyMask01–03`) |
| [Studi/cek_rambut.py](Studi/cek_rambut.py) | Skrip QA Blender headless | Menguji irisan BVH rambut-vs-rambut & rambut-vs-kulit lalu memproyeksikan panjang irisan terlihat (mm) dari 7 sudut ortografis ke CSV |
| [Studi/Opal 48.csv](Studi/Opal%2048.csv) | Data QA (CSV) | Contoh hasil audit 132 pasangan irisan rambut Opal pada frame 48 |
| [Studi/Kurumi Rossi dan Opal.png](Studi/Kurumi%20Rossi%20dan%20Opal.png) | Lembar perbandingan | Profil samping ketiga model acuan |
| [Studi/Rossi dan Opal - Belahan.png](Studi/Rossi%20dan%20Opal%20-%20Belahan.png) | Lembar perbandingan | Struktur belahan puncak kepala & variasi lebar helai |
| [Studi/Pochi - Hair03.png](Studi/Pochi%20-%20Hair03.png) & [Studi/Pochi - Bobot.png](Studi/Pochi%20-%20Bobot.png) | Lembar perbandingan | Topologi rambut panjang Hair03 dan transisi gradien weight paint |

## Intisari Aturan Teknis untuk Agent 3D

1. **Proporsi & Kedalaman Profil Wajah (Skala Pusat Mata → Dagu = 100):**
   - **Rossi**: bukaan mata `51 × 33`, turun ke ujung hidung `30`. Dahi masuk ke rongga mata sebelum naik ke pangkal hidung.
   - **Kurumi**: bukaan mata `48 × 42`, ujung hidung `29`.
   - **Pochi**: bukaan mata `43 × 21`, ujung hidung `35`, tetapi tetap punya cekungan rongga mata & volume kelopak yang jelas di profil.
   - **Anti-pola (Opal)**: jangan tempelkan permukaan mata datar dekat kontur luar wajah dan hindari dagu terlalu runcing. Selalu evaluasi wajah dalam material polos (tanpa rambut & tekstur) dari depan, 45° kiri/kanan, dan kedua profil terlebih dahulu.
2. **Belahan, Poni & Pelipis:**
   - Jangan kumpulkan semua akar helai di satu titik puncak dengan lebar seragam. Buat belahan pendek asimetris lalu bedakan alur poni, sisi, dan belakang.
   - Ikuti pola **Kurumi** untuk pelipis (satu bidang lebar yang bercabang ke dua ujung, atau titik batas yang berimpit `<= 0,001` dengan bobot identik bila berganti material) serta penipisan alpha halus (`0,75–0,99`) di ujung poni dekat alis.
   - Ikuti pola **Pochi `Hair03`** (`11.071` tris untuk seluruh rambut panjang) untuk membagi akar gerak: `FrontHairRoot` (`maxAngleX 5°`), `SideHairRoot` (`5°`, collider `Chest`), dan `BackHairRoot` (`40°`, radius `0,04`, collider `Spine/Hips/UpperArm`).
3. **Transisi Weight Paint Rambut (Pola Rossi):**
   - Akar tetap stabil di `Head` (`82% Head / 18% Bone1`), baurkan halus ke tengah (`18/69/13%` → `0/28/65/7%`), lalu ujung (`0/0/2/98%`) dengan 3–4 bobot ternormalisasi di kurva tekukan agar tidak patah saat kepala menoleh ±12°.
   - Waspadai pemotongan batas 4 bobot (`> 4 influences`) pada area tengkuk–bahu saat ekspor ke Unity/VRChat.
4. **Material, Mata & Ekspresi:**
   - Pisahkan kontrol putih mata, iris, kilau (*highlight*), dan bayangan kelopak agar kilau tertutup bersih saat `Blink = 100%`.
   - Pisahkan masker wajah (bayangan, emisi, lebar outline seperti `BodyMask01–03` pada Pochi) serta gunakan satu kontrol ekspresi terpadu (`Blink`, `Smile`, `Joy`) yang menggerakkan kelopak, bulu mata, sudut bibir, pipi, dan alis secara serasi.
5. **Uji QA Irisan Rambut Otomatis di Blender:**
   ```powershell
   blender --background --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python "references/mira-sela-studies/Studi/cek_rambut.py" -- --frames 1 24 48 --prefix "Hair • " --anchor "HairRig" --csv "audit_rambut.csv"
   ```
