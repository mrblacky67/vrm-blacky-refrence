# Standar model Mira Sela

**Acuan teknis proyek • 12 Desember 2026**  
[Studi Rossi dan Opal](Studi%20Rossi%20dan%20Opal.html) · [Studi Kurumi](Studi%20Kurumi.html) · [Studi Pochi](Studi%20Pochi.html) · [Lihat daftar irisan Opal](Studi/Opal%2048.csv)

> **Opal adalah contoh yang harus dihindari.** Gunakan gambar dan ukuran Mira Sela versi Opal hanya untuk mengenali kesalahan lama. Jangan jadikan bentuk wajah, proporsi badan, susunan rambut, material atau rig Opal sebagai pola untuk Mira berikutnya.

**Acuan teknik dan desain**

Ikuti [standar model Argent Serge](../argent-serge/model.md) untuk bentuk, busana, detail dan gerak. Gunakan [panduan kain dan kulit](../argent-serge/README.md) saat mengerjakan material. Ukuran di studi lama adalah pembanding untuk versi yang diteliti.

- **Desain** mengikuti brief terbaru. Rambut panjang platinum dan mata zaitun adalah contoh dari studi awal. Pertahankan identitas versi yang sedang direvisi.
- **Rossi** untuk kedalaman profil wajah, komponen mata dan peralihan bobot rambut.
- **Kurumi** untuk sambungan poni dan pelipis, bentuk ujung helai serta gerak kelopak.
- **Pochi** untuk alur mesh rambut panjang, pembagian gerak, masker material dan kontrol ekspresi.

Bangun bentuk Mira secara mandiri. Periksa sejak awal agar mata tidak menempel di kontur wajah, dagu tidak terlalu runcing, akar rambut tidak berkumpul di satu titik, dan ujung poni tidak menembus helai di sebelahnya.

**Untuk tahap pembentukan kepala**
Mulai dari bentuk kepala baru tanpa rambut. Periksa profil sebelum membentuk volume utama rambut. Selesaikan perpotongan yang tampak, lalu periksa ekspresi, warna, dan gerak. Tunda kostum dan latar selama penilaian bentuk.

## 1. Wajah dari depan dan samping

Di tampilan ortografis, jadikan jarak vertikal dari pusat mata ke titik terendah dagu sebesar **100**. Tentukan pusat dari batas vertikal permukaan mata pada setiap model. Ukur bukaan yang terlihat dari depan tanpa rambut. Jangan regangkan lebar model saat membandingkan.

| Pengukuran pada bentuk netral | Rossi | Opal, kesalahan lama di frame 48 | Keputusan untuk Mira |
|---|---:|---:|---|
| Lebar satu bukaan mata | 51 | 43 | Bentuk sudut luar mengikuti lengkung kelopak baru. |
| Tinggi bukaan mata | 33 | 21 | Tentukan tinggi bukaan berdasarkan iris yang terlihat dan gerak kelopak. |
| Jarak turun dari garis mata ke ujung hidung | 30 | 38 | Tentukan letak ujung hidung setelah membentuk pangkal dan rongga mata. |

Ukuran ini hasil pengamatan yang dibulatkan. Pilih proporsi akhir dengan melihat **depan, 45° dan kedua profil**. Pada Rossi, dahi beralih ke rongga mata yang masuk ke dalam. Pada Opal, permukaan mata dekat dengan garis luar wajah. Bentuk rongga, kelopak, pangkal hidung, pipi dan garis rahang sebagai satu rangkaian. Beri bibir atas dan bawah perbedaan bidang halus. Jaga lengkung dagu terbaca saat dilihat dari bawah.

**Lulus bila** profil hidung dan bibir bisa dibaca dalam material polos, mata mengikuti lengkung wajah, bulu mata menempel sepanjang kelopak, serta dagu terlihat lembut saat kepala diputar. Konfirmasi sekali lagi dalam perspektif potret dengan lensa dan jarak yang sama untuk kedua versi.

## 2. Belahan, poni, dan siluet

| Area | Ciri yang perlu diperbaiki di Opal | Standar revisi |
|---|---|---|
| Puncak kepala | Jalur helai bertemu di satu titik dan lebarnya hampir seragam. | Bentuk belahan pendek sedikit ke kiri. Bedakan alur poni, sisi, dan rambut belakang. Variasikan lebar dan tinggi pangkal. |
| Poni | Ujung beberapa lapis saling memotong dekat mata. | Tentukan lapisan dalam dan luar. Sembunyikan akar di bawah lapisan atas. Pertahankan ruang di atas iris saat dilihat dari depan. |
| Pelipis | Sambungan helai dapat terlihat seperti potongan mendadak. | Bentuk satu lengkungan utama yang membingkai pipi. Sisakan celah ke pipi dan telinga. Ikutkan helai kecil pada arah yang sama. |
| Belakang | Alur panjang berulang dengan jarak hampir sama. | Bentuk volume belakang dulu, lalu bagi menjadi kelompok berbeda lebar. Variasikan ujung dan jaga jarak dari bahu. |

Mulai dengan material abu-abu dan matikan garis serat. Periksa bentuk saat dilihat dari atas dan bawah. Nyalakan tekstur setelah arah pertumbuhan, ketebalan, dan sudut tumpukan sudah terbaca.

### Contoh masalah di arsip Opal

Di studi visual, pilih **Pelipis** atau **Belahan** lalu aktifkan **Potongan mesh**. Merah menandai poligon yang beririsan. Nama di bawah ini memakai awalan `Opal • ` di Outliner.

1. **Profil dan 45°** — periksa `Cameo` dengan `Sidefall`, lalu `Sidefall` dengan `Parted lock` di sisi .L dan .R.
2. **Depan dan atas** — ikuti garis `Sweep • long` dengan `Crown • layered`, lalu `Arc • right` dengan `Cameo.R`. Periksa ujung poni yang berhenti di tengah bidang lain.
3. **Belakang** — cek kelompok `Train 04` sampai `Train 09`. Perhatikan pengulangan alur yang terlalu seragam di bagian belakang.

**Lulus bila** tidak ada ujung terpotong mendadak, kulit tembus, permukaan berkedip, atau garis silang yang memutus arah rambut pada putaran kepala. Tumpukan akar yang tersembunyi bisa dipertahankan. Nilai kedalaman dan bentuk sambungan pada render sebelum memutuskan untuk memisahkan mesh.

## 3. Tekstur dan ekspresi

- **Rambut.** Rossi memiliki pemisahan bidang warna besar dan lokasi kilau yang jelas. Di Opal, 60 objek berbagi material dengan pola serat berulang. Arahkan UV dari akar ke ujung, bedakan nilai di pangkal, bawah poni dan bagian luar, lalu beri kilau lebar pada beberapa bidang. Gunakan garis halus dengan kontras rendah. Periksa sambungan UV di bawah dua arah cahaya.
- **Mata.** Rossi memisahkan putih mata, iris, kilau dan bayangan. Beri setiap bagian ini kontrol tersendiri pada material mata Mira baru. Pastikan kilau dan bayangan mengikuti arah pandang dan tertutup oleh kelopak saat berkedip.
- **Ekspresi.** Uji `Blink` dan `Smile` di 0%, 50%, 100%, lalu bersamaan. Kedipan penuh Opal sudah menutup mata. Senyumnya masih nyaris datar. Angkat sudut bibir dan gerakkan pipi secara halus. Periksa garis mulut tanpa tekstur dari depan dan profil. Pastikan ekspresi juga terbaca pada ukuran potret kecil.

## 4. Rig dan gerak

**Rambut.** Rossi dan Opal sama-sama punya tiga bone berantai per sisi. Di Rossi, 3.632 dari 5.164 titik yang terpengaruh bone rambut samping memiliki tiga atau empat bobot aktif, termasuk pengaruh kepala jika ada. Opal memakai maksimal dua pada mesh dasarnya. Pada Rossi, peralihan dari kepala ke bone pertama dimulai lebih tinggi.

Contoh rata-rata pengaruh sepanjang salah satu sisi rambut Rossi, dibulatkan per kelompok ketinggian. Gunakan pola peralihannya saat menilai lengkungan Mira.

| Sampel | Kepala | Bone 1 | Bone 2 | Bone 3 |
|---|---:|---:|---:|---:|
| Pangkal | 82% | 18% | 0% | 0% |
| Atas | 18% | 69% | 13% | 0% |
| Tengah | 0% | 28% | 65% | 7% |
| Ujung | 0% | 0% | 2% | 98% |

Pertahankan akar stabil. Baurkan bobot sepanjang jalur lengkung, samakan pengaruh di kedua sisi satu penampang dan normalisasi setiap titik. Tambah pengaruh hanya bila tekukan memerlukannya. Rantai samping Rossi memakai kapsul dengan massa menurun 2,25 → 1,5 → 1. Angka ini mengikuti satuan PMX. Sesuaikan respons rig Blender berdasarkan hasil gerak.

**Uji gerak.** Mulai dari pose diam. Putar kepala ke kiri dan kanan ±12°, tunduk, lalu kembali diam. Teruskan dengan putaran lebih lebar dan berhenti mendadak. Periksa bingkai per bingkai di sekitar mata, telinga, bahu dan punggung. Ujung boleh menyusul gerak kepala, lalu harus mereda. Periksa perpotongan antarhelai dan terhadap tubuh secara terpisah.

**Badan.** Buat tubuh dasar Mira secara utuh dan letakkan kostum pada objek terpisah agar bisa disembunyikan. Bandingkan panjang antarpusat sendi pada pose istirahat. Rasio paha terhadap betis sekitar 1,01 pada Rossi dan 1,19 pada Opal. Rasio lengan atas terhadap lengan bawah sekitar 1,21 dan 1,08. Tinjau letak lutut dan siku bersama siluet seluruh tubuh sebelum mengubah panjang tungkai.

Rig badan Opal memiliki 16 bone. Rossi menyediakan kendali leher, bahu, beberapa ruas tulang belakang, putaran lengan dan jari. Prioritaskan kendali leher serta bahu agar kepala bisa menoleh dengan wajar. Uji angkat bahu, putar telapak, kepal tangan, tekuk siku dan lutut. Periksa volume sendi dan tarikan kulit pada pose yang sama.

## 5. Pemeriksaan yang bisa diulang

**Arsip kesalahan Opal pada frame 48** — 59 objek rambut luar diuji tanpa `Inner cap`. Sebanyak 132 pasangan objek beririsan. Pada 82 pasangan, setidaknya satu segmen berpotensi terlihat dari salah satu dari tujuh arah. Pemeriksaan terpisah terhadap wajah, kedua telinga dan badan mendeteksi 0 pasangan yang beririsan pada frame tersebut. Uji ulang pada frame 1, 24 dan 48 menghasilkan jumlah yang sama di tiap sampel. Animasi yang tersedia mengubah T-pose ke A-pose. Gerak kepala dan respons fisika rambut saat menoleh masih perlu diuji terpisah.

[Skrip pemeriksaan Blender](Studi/cek_rambut.py) membaca mesh setelah modifier. Jalankan contoh berikut di PowerShell dari folder Mira Sela. Skrip bekerja di proses latar, tidak menyimpan file Blender dan hanya menulis CSV baru jika diminta.

```powershell
& 'D:\steam\steamapps\common\Blender\blender.exe' --background --factory-startup --disable-autoexec '.\Mira Sela - Opal.blend' --python-exit-code 1 --python '.\Studi\cek_rambut.py' -- --frames 1 24 48 --csv '.\Studi\Cek ulang Opal.csv'
```

Untuk versi lain, sesuaikan nama file dan, jika berubah, argumen `--prefix` serta `--anchor` untuk nama kelompok dan rig rambut. Nama objek kulit ada di `SKIN`. Pemeriksaan ini mengasumsikan satu unit setara satu meter.

Skrip menguji segitiga antarobjek, lalu menelusuri sinar dari titik tengah segmen perpotongan ke tujuh arah ortografis. Kolom **Maks mm** memuat estimasi panjang total garis yang terproyeksi di sudut dengan nilai terbesar. Pengujian menganggap mesh buram, melewatkan irisan di dalam satu objek, dan bisa melewatkan sebagian segmen yang tertutup. Nilai nol di satu sudut hanya berlaku untuk sampel tersebut. Bandingkan hasil dengan tampilan material akhir.

### Bukti untuk tiap revisi

- [ ] Potret netral dari depan, 45° kiri dan kanan, kedua profil, atas dan belakang dengan kamera dan pencahayaan terjaga.
- [ ] Profil wajah tanpa rambut, lalu potret dengan semua rambut. Bandingkan versi polos dan bertekstur.
- [ ] Kedip dan senyum setengah serta penuh. Uji gerak kepala dan deformasi tubuh sesuai tahap yang diubah.
- [ ] Catat pasangan yang sudah diperbaiki, tumpukan yang sengaja dipertahankan dan sudut yang belum diuji.
- [ ] Catat jumlah segitiga dasar dan setelah modifier. Rambut Opal memiliki 36.320 segitiga dasar dan 139.214 di viewport. Pertahankan subdivisi jika perbedaannya terbaca pada siluet atau lengkungan saat bergerak.

---

**Sumber studi lokal** — `C:\Users\haikal\Downloads\Rossi\Rossi.pmx` oleh 茶叶味香皂 dan `Mira Sela - Opal.blend` pada Blender 5.3.1. Perbandingan warna memakai tekstur dasar PMX dengan pencahayaan Blender. Rumus shader dan respons fisika dalam gim belum diverifikasi. Gaya rambut, bentuk wajah dan kontrol Mira dikembangkan tersendiri. Studi ini tidak memindahkan aset Rossi ke file Mira.

---

## 6. Acuan tambahan dari Kurumi

[Buka studi interaktif Kurumi](Studi%20Kurumi.html) · [Bandingkan ketiga model dari samping](Studi/Kurumi%20Rossi%20dan%20Opal.png)

Rossi tetap menjadi acuan untuk garis wajah, pemisahan komponen mata dan pembauran bobot pada helai panjang. Gunakan Kurumi untuk merancang sambungan pada poni, bentuk rambut di pelipis dan gerak ekspresi tiap sisi. Gunakan bentuk poni dan garis rahang dari desain pilihan pengguna.

### Teknik Kurumi untuk Mira baru

1. **Pelipis.** Hindari perpotongan yang terlihat di antara `Cameo.L`, `Sidefall.L` dan `Parted lock.L` pada Opal. Di Kurumi, `hair.side.003_hair_0` berbentuk satu bidang lebar yang bercabang menjadi dua ujung. Uji bentuk serupa untuk lengkung pendek di pipi Mira. Tempatkan rambut panjang ke bahu pada jalur lebih dalam dengan ruang gerak sendiri. Cek juga sisi kanan.
2. **Poni.** Dua mesh `hair.front1.002` bertemu di 17 pasang titik. Seluruh pasangan berimpit dalam toleransi 0,001 unit koordinat dasar dan memiliki bobot bone yang sama. Jika poni Mira berpindah material di tengah helai, gunakan satu mesh dengan dua slot material atau cocokkan koordinat dan bobot pada batas yang dipisah. Uji satu tekukan pada setiap arah. Pastikan tidak ada celah dan shading tidak patah.
3. **Tekstur.** Pada atlas 2.048 × 2.048 Kurumi, 280 dari 296 titik sampel UV di pusat segitiga `hair.opa` memiliki alpha di bawah 0,99. Nilai terendah sekitar 0,75. Di bagian atas yang menyambung hanya 23 dari 594. Uji penipisan serupa di ujung yang melewati alis. Pertahankan bagian utama tetap padat. Putar kamera untuk memeriksa urutan transparansi.
4. **Puncak dan siluet.** Bentuk garis belahan lebih dulu. Pertahankan bidang belakang yang lebar di bawah belahan seperti pada Kurumi, lalu sisipkan sejumlah kecil helai lepas. Matikan garis tepi dan tekstur ketika memeriksa siluet. Lihat lagi dengan tekstur dan cahaya dari arah berbeda.

| Kelompok rambut Kurumi | Mesh warna | Segitiga warna | Mesh garis tepi | Segitiga garis tepi |
|---|---:|---:|---:|---:|
| Dasar · kakusi | 1 | 1.500 | 0 | 0 |
| Belakang · back | 2 | 6.816 | 1 | 5.128 |
| Samping · side | 5 | 3.792 | 4 | 3.248 |
| Poni · front | 6 | 2.214 | 2 | 1.362 |
| Helai lepas · hane | 4 | 1.422 | 2 | 1.280 |
| Ikatan · tail | 1 | 2.520 | 1 | 2.624 |
| **Total** | **19** | **18.264** | **10** | **13.642** |

Pembagian di atas mengikuti objek FBX. Beberapa ujung berada pada satu objek. Ada 27 pasangan yang beririsan pada 18 mesh warna luar setelah mengecualikan lapisan dasar dan garis tepi. Jumlah pasangan bergantung pada cara mesh dibagi. Nilai keberhasilan dari kelancaran kontur dan kestabilan batas saat bergerak.

### Bobot dan ekspresi

Kurumi memiliki 40 bone berbobot khusus rambut. Rantai poni terdiri dari lima jalur dengan dua atau tiga bone, pelipis dua jalur dengan dua bone, belakang tujuh jalur dengan tiga bone, dan ikatan dua jalur dengan dua bone. Sebagian titik juga dipengaruhi kepala, leher atau tulang belakang.

Pada `hair.side.003`, rata-rata pengaruh kepala di dua perlima bagian teratas mencapai 100%. Di bagian keempat, pengaruh kepala dan dua bone samping sekitar **30% / 48% / 22%**. Di bagian terbawah, sekitar **0% / 8% / 92%**. Sampel dihitung dalam lima rentang tinggi yang sama. Untuk Mira, pertahankan akar yang stabil dan uji perpindahan bobot sebelum ujung bercabang. Biarkan rambut panjang punya rantai yang cukup untuk melengkung sampai ujung.

| Uji manual Kurumi | Kanal pada mesh 0 dan 1 | Kanal bulu mata pada mesh 7 | Pemeriksaan untuk Mira |
|---|---:|---:|---|
| Setengah kedip | 29 pada 50% | 1 pada 50% | Ujung garis mata tetap menyentuh kelopak. |
| Kedip penuh | 29 | 1 | Iris dan kilau tertutup. |
| Kedip satu sisi | 38 atau 39 | 7 atau 8 sesuai sisi | Kelopak sebelahnya tetap netral. |
| Mulut terbuka | 23 | Netral | Sudut bibir, tepi bukaan dan bagian dalam mulut bergerak serasi. |

Nomor mengikuti akhiran nama `Channel` di FBX. Pasangan ini diuji manual di Blender. Gunakan satu kontrol per ekspresi Mira yang mengatur beberapa bagian wajah sekaligus.

**Batas pengukuran** — Pada Kurumi, lebar dan tinggi bukaan mata sekitar 48 × 42, dengan ujung hidung 29 satuan di bawah mata untuk skala 100. Pusat iris digunakan sebagai acuan Kurumi dan bagian depan dagu dipisahkan dari leher saat mengukur. Gunakan perbedaan terhadap Rossi (51 × 33 dan 30) serta Opal (43 × 21 dan 38) untuk menilai gaya. Prioritaskan bidang profil dan kelopak terlebih dahulu.

**Sumber** — `C:\Users\haikal\Downloads\Kurumi_(FX_Fighter_Kurumi-chan)\Kurumi_(FX_Fighter_Kurumi-chan).fbx`. Impor pose aktif di Blender 5.3.1 menghasilkan perbedaan skala dan posisi antarbagian. Studi memakai susunan koordinat dasar, normal, UV, kelompok bobot dan shape key dari FBX. Material ditata ulang untuk inspeksi. Animasi, simulasi fisika dan tampilan shader asli belum terverifikasi.

## 7. Pochi · Bentuk wajah dan gerak rambut panjang

[Buka studi interaktif](Studi%20Pochi.html) · [Bandingkan empat profil](Studi%20Pochi.html#7-1) · [Lihat peralihan bobot](Studi%20Pochi.html#3-1) · [Lihat uji tekuk](Studi%20Pochi.html#4-1) · [Periksa selisih empat bobot](Studi%20Pochi.html#4-3)

**Keputusan pada studi awal Mira.** Versi ini menguji rambut platinum, belahan pendek asimetris, ujung yang melengkung di pipi, mata zaitun dan dagu lembut. Dari Pochi ambil cara menyusun bidang rambut panjang dan memisahkan geraknya. Gunakan Rossi untuk mengecek profil dan distribusi bobot, serta Kurumi untuk batas lapisan dan gerak kelopak.

### Profil dan ekspresi

Pada skala mata ke dagu 100, bukaan mata Pochi sekitar **43 × 21**, hampir sama dengan Opal. Ujung hidung turun sekitar **35** satuan pada Pochi dan **38** pada Opal. Tampak samping memperlihatkan perbedaan yang lebih penting. Di Pochi, dahi masuk ke rongga mata sebelum naik ke pangkal hidung, sedangkan pada Opal tepi mata masih dekat dengan kontur luar. Urutan revisi berikut memperjelas uji mata di bagian 1.

1. Sembunyikan poni. Bentuk rongga, volume kelopak, pangkal hidung dan transisi bibir ke dagu. Periksa dari depan, 45° dan kedua profil.
2. Tentukan bukaan mata dari desain pilihan pengguna. Cek iris dan bulu mata saat setengah kedip.
3. Cek mulut sendiri, lalu tambahkan respons pipi, mata dan alis. Di FBX Pochi, kombinasi yang diuji memakai `mouth_joy`, `eye_smile` dan `eyebrow_joy`. Di VRM, preset Joy mengaitkan tiga target terpisah. Pisahkan pengatur bentuk wajah dari ekspresi harian.

Mesh kepala `Body` di Pochi_Sotai.fbx memuat 6.445 titik dan 375 entri shape key di luar Basis, termasuk pengatur proporsi dan label. `HeadHairOFF` mengubah 223 titik pada lapisan pendek di kulit kepala. Di Mira, periksa garis rambut dengan lapisan dasar aktif dan nonaktif agar akar yang menembus kulit mudah ditemukan.

### Hair03 dan pembagian gerak

Hair03 memakai satu objek mesh dengan 6.575 titik, 5.425 quad dan 221 segitiga, setara 11.071 segitiga setelah triangulasi. Ada 32 bagian terpisah menurut koneksi tepi dan 28 jika titik seposisi dikelompokkan secara virtual pada enam desimal dalam ruang dunia. Satu objek masih bisa menampung banyak helai. Pilih pemisahan berdasarkan arah gerak dan kebutuhan penyuntingan.

| Akar di FBX | Cabang langsung | Bone per cabang | maxAngleX PC | Radius PC | Collider tertaut |
|---|---:|---|---:|---:|---|
| FrontHairRoot | 11 | 5 jalur × 2, 6 jalur × 4 | 5° | 0 | Tidak ada |
| SideHairRoot | 2 | 2 jalur × 4 | 5° | 0,02 | Chest |
| BackHairRoot | 10 | 8 jalur × 8, 2 jalur × 11 | 40° | 0,04 | Spine, Hips, Upper Arm.L dan Upper Arm.R |

Angka PC berasal dari `Prefab/PC/04_Pochi_HairSet/Hair03.prefab`. Hitung akar unik. Kontrol samping bernama `SideRoot` di prefab. Di FBX, `SideHair_L.004` berada di bawah `BackHairRoot`. Periksa hubungan induk ketika menentukan kelompok. Sesuaikan radius dan sudut dengan ukuran serta ruang bebas Mira.

**Uji manual di Blender.** Saat `BackHairRoot` diputar 0°, 6° dan 12° terhadap sumbu X dunia, median perpindahan 472 titik ujung berturut-turut 0, 63,2 dan 126,2 mm. Sebanyak 2.188 titik bagian atas tetap stabil. Pada rotasi terpisah −5°, perpindahan maksimum poni 12,0 mm dan samping 29,8 mm. Sudut yang sama menghasilkan jarak berbeda karena panjang dan bobot helai berbeda.

**Uji pembatasan bobot.** Dalam FBX impor, 1.616 titik memiliki lebih dari empat pengaruh dengan bobot setidaknya 0,001. Pada salinan uji, pengaruh lebih kecil dibuang dan empat pengaruh terkuat dinormalisasi. Selisih posisi maksimum terhadap mesh asli sekitar 0,002 mm saat diam dan 3,62 mm saat akar belakang diputar 12°. Sebanyak 133 titik berbeda lebih dari 1 mm di area tengkuk hingga bahu. Uji ini mengukur risiko jika bobot disederhanakan. Hasil aktual di Unity perlu diperiksa setelah impor.

### Pemeriksaan revisi Mira

- **Puncak dan pelipis.** Ikuti arah quad dari belahan ke ujung. Periksa dari atas dan profil agar helai samping tidak saling menembus seperti Cameo dan Sidefall pada Opal. Saat akar belakang digerakkan, puncak dan poni harus stabil.
- **Tengkuk.** Uji satu kelompok tiap kali. Bandingkan versi kerja dan versi ekspor pada tekukan yang sama. Putar kepala, tunduk dan angkat bahu. Cari lipatan tajam, ujung yang menerobos bahu, serta celah yang baru terbuka saat bergerak.
- **Material.** Di Hair03, warna dasar memuat kilau lebar. Material PC memakai `Hair_Mixed_AO.png` untuk batas bayangan dan `Hair03Normal.png` dengan kekuatan 0,02. Di wajah, `BodyMask01`, `02` dan `03` mengatur kekuatan bayangan, emisi dan lebar garis tepi. Beri Mira kontrol terpisah untuk ketiga fungsi ini. Periksa serat dari akar ke ujung dan tutup kilau iris saat kedip penuh.

**Sumber dan batas studi.** Folder `C:\Users\haikal\Downloads\PochibyKT_Pochi_1.2.0\PochibyKT_Pochi_1.2.0`. Mesh, material dan prefab PC berasal dari `PochibyKT_Pochi_1.2.0.unitypackage`. Berkas terpisah `PochibyKT_Pochi_VRM_1.0.0.vrm` memiliki satu grup pegas pada `SkirtRoot`. Pengaturan gerak rambut di tabel khusus untuk prefab PC. Render serta uji pose dibuat di Blender 5.3.1. Simulasi PhysBone, kontak dinamis dan shader Unity belum diuji.
