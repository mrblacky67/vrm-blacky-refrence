# Kain dan kulit · Mira Sela Argent Serge

Tujuannya mempertahankan warna dasar sambil membuat respons permukaan terbaca lewat arah benang, relief dan pantulan. Sampel mandiri di bawah memakai mesh, pose, kamera dan lampu yang sama. Bagian kiri berupa twill gelap, bagian tengah batiste gading dan bagian kanan kain ungu. Gesper tetap logam. Klik gambar untuk melihat detail penuh.

| Permukaan awal | Setelah penerapan Serge |
| :---: | :---: |
| [![Kain dan tali awal](base.png)](base.png) | [![Tenunan dan butiran kulit](finish.png)](finish.png) |

[Standar bentuk dan gerak](model.md) · [Skrip material](../../scripts/serge_materials.py) · [Contoh pilihan material](sample.json)

## Pilih bahan menurut fungsi

| Bagian | Preset | Jarak benang | Hal yang perlu dijaga |
| --- | --- | --- | --- |
| Badan gaun dan lengan | `dress` | 1,46 mm | Tenunan diagonal mengikuti arah potongan. Pertahankan atlas dan bayangan lipatan. |
| Tudung dan panel luar gelap | `hood` | 1,43 mm | Tonjolan lebih rendah agar area terang di samping ritsleting tetap lembut. |
| Jubah dan lapisan dalam | `cape`, `lining` | 1,55 / 1,38 mm | Jaga perbedaan pantulan kedua sisi kain. |
| Korset gading dan panel depan | `ivory`, `tabard` | 1,22 / 1,19 mm | Anyaman halus. Jahitan dan tali harus lebih jelas dari serat. |
| Tepi, lipit, lapisan tipis, pita | `edging`, `taffeta`, `voile`, `satin` | 1,07 / 1,19 / 1,06 / 1,22 mm | Bedakan kerapatan dan kilau. Pertahankan alfa, ketebalan dan potongan yang sudah ada. |
| Tali, panel kulit, sabuk | `leather` | Butiran 3D | Kombinasikan pori dan lekukan kecil. Biarkan pengait dan tepi yang dipoles punya material sendiri. |

Angka ini adalah titik awal pada skala Mira. Sesuaikan dengan skala fisik karakter dan jarak kamera. Gunakan bahan independen bila panel pada satu objek perlu arah atau ukuran benang berbeda.

## Cara menerapkan di Blender

Gunakan Blender dengan Python dan NumPy bawaannya. Pengujian dilakukan di **Blender 5.3.1**. Jalankan perintah dari root skill. Ganti `blender` dengan lokasi executable jika dibutuhkan.

1. Periksa nama objek dan material yang benar-benar terpasang. Buat salinan [sample.json](sample.json) dan sesuaikan. Satu entri per objek, satu pasangan nama material dan preset per bahan. Semua slot berulang dengan material yang sama pada objek itu ikut diproses, termasuk slot yang dipakai Solidify. Hindari memasukkan kulit tubuh, rambut, iris, logam dan permata.
2. Gunakan mesh lokal dengan satu pengguna data, slot bertipe `DATA` dan satu Principled BSDF yang mengendalikan setiap bahan tujuan. Periksa shader bercabang secara manual. Untuk node grup MToon, lilToon atau shader khusus, gunakan resep di bawah sesuai sistem shader yang tersedia.
3. Cek skala unit scene dan UV. Kolom `uv` menunjuk UV sumber, default-nya UV aktif. Skrip membuat salinan metrik baru bernama `Serge • cloth (m)` sambil mempertahankan UV aktif dan UV render asli. Kulit memakai atribut posisi lokal `Serge_leather_rest` yang ikut deformasi.
4. Jalankan pemeriksaan dahulu. Tanpa `--output`, skrip hanya memeriksa rencana. Pilih nama file baru untuk penerapan. Skrip akan menolak tujuan yang sudah ada.

```bash
blender -b --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python scripts/serge_materials.py -- --plan "bahan.json"
blender -b --factory-startup --disable-autoexec "model.blend" --python-exit-code 1 --python scripts/serge_materials.py -- --plan "bahan.json" --output "model-serge.blend"
```

**Baca hasil cek UV.** Untuk setiap objek, skrip membandingkan luas segitiga kain dengan luas UV, kemudian menghitung persentil 5 dan 95 dari skala peregangan dua sumbu. Nilai dekat 1 menandakan skala konsisten. `CHECK UV` muncul di luar rentang panduan 0,65–1,50. Sebagai contoh, pada tudung Selene UV awal menghasilkan 0,41–3,40. Lihat bagian puncak dan sekitar ritsleting sebelum menerima hasil.

- Bila UV berupa panel persegi panjang yang dinormalisasi, isi `"metres_per_uv": [0.677, 0.133]` untuk bidang selebar 67,7 cm dan setinggi 13,3 cm yang mengisi satu unit U dan V. Gunakan angka sesuai ukuran aktual.
- Bila regangan berbeda di tiap pulau UV, buat UV kain tambahan pada salinan mesh. Potong sepanjang jahitan, buka silinder pada sisi tersembunyi, pisahkan tudung dari penutup bahu dan sejajarkan arah benang dengan panelnya. Samakan skala pulau tanpa merusak atlas dasar. Cantumkan nama UV kain itu di rencana. Faktor global tidak bisa meluruskan pulau yang terpilin.
- Jika peta UV sudah berkoordinat meter, pakai `"metres_per_uv": [1, 1]`. Bila suatu bahan hanya muncul lewat modifier tanpa bidang acuan pada mesh dasar, siapkan pemetaan manual. Periksa juga sisi balik setelah modifier.

## Resep shader dan kendali

- **Twill 2/2.** Benang lungsi melintas di atas dua benang lalu di bawah dua. Geser per baris agar terbentuk diagonal. **Batiste** bergantian satu per satu. Beri variasi kecil pada jarak dan serat, lalu tambahkan variasi pantulan berskala beberapa sentimeter untuk menghindari pola mekanis.
- Tiap pola memakai 64 benang per arah pada tile 1024 × 1024 berulang, dikemas sebagai data `Non-Color`. Kanal R memodulasi warna di sekitar nilai netral 0,5, G untuk tinggi bump, B untuk roughness. Ini peta data khusus, jangan pasang sebagai normal map RGB. Satu tile menutup `64 × Thread mm / 1000` meter.
- Salin material untuk pasangan sumber dan preset. Pertahankan koneksi warna, roughness dan normal lama sebagai input. Jika emisi menggunakan output yang sama dengan warna dasar, teruskan hasil warna yang sama ke emisi. Pertahankan AO, metallic, alpha dan masker yang sudah ada. Gunakan posisi istirahat untuk kulit agar pola tidak bergeser saat karakter bergerak.
- Di Shader Editor, cari node ungu **SERGE**. `Amount` mengatur campuran efek (0 untuk pembanding awal, 1 untuk preset). `Thread mm` mengatur jarak, `Dye variation` kontras warna, `Relief` kedalaman dan `Roughness variation` sebaran kilau. Kulit menyediakan `Amount`. Jika bahan tampak seperti plastik beranyam, kecilkan relief dan kontras kilau sebelum mengubah warna.

## Jalankan contoh mandiri

[Skrip contoh](../../scripts/serge_sample.py) membuat panel kain, tali, jahitan dan gesper dari nol. Pilih direktori baru untuk contoh. Jalankan tiga perintah berikut untuk menghasilkan gambar awal dan akhir.

```bash
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python scripts/serge_sample.py -- serge-demo
blender -b --factory-startup --disable-autoexec serge-demo/cloth-source.blend --python-exit-code 1 --python scripts/serge_materials.py -- --plan references/argent-serge/sample.json --output serge-demo/cloth-finish.blend
blender -b --factory-startup --disable-autoexec serge-demo/cloth-finish.blend -o //fabric-finish -f 1
```

Harapkan dua mesh, empat salinan material dan dua peta baru yang dikemas. Bandingkan `fabric-base.png` dan `fabric-finish0001.png`. Pada tali, periksa apakah butiran mengikuti permukaan hingga tepi tanpa masuk ke gesper.

## Uji hasil

- Bandingkan bahan dengan `Amount` 0 dan 1 dalam cahaya, kamera, eksposur dan transformasi warna yang sama. Ukur rata-rata RGB pada beberapa area datar yang memuat banyak benang. Kalau semua area makin terang atau gelap, cek nilai tengah peta dan faktor perkalian. Perubahan kilau di sudut tertentu memang diharapkan.
- Geser cahaya melintasi bahu. Periksa sambungan tekstur dan area miring dari dekat. Mundurkan kamera ke jarak permainan dan periksa moiré, kerlip dan garis yang menutupi detail besar. Kurangi kontras frekuensi tinggi bila perlu.
- Uji setelah pose berubah dan setelah membuka ulang file. Skrip mengemas peta yang dibuatnya. Periksa dependensi lama secara terpisah. Untuk VRM atau Unity, pindahkan hasil ke peta atau shader yang didukung target, periksa konvensi normal, lalu bandingkan tangkapan di runtime. Render Blender hanya membuktikan hasil di Blender.
