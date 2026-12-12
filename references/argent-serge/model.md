# Standar model 3D Blacky · Argent Serge

Pakai standar ini untuk menentukan kapan sebuah model sudah layak dilihat dekat, diputar dan digerakkan. Jika permintaannya hanya mengganti kain atau merapikan satu bagian, batasi perubahan di sana. Pakai bagian lain sebagai pemeriksaan regresi.

## Baca skala dan bentuk dulu

| Jarak | Pertanyaan yang harus terjawab | Tindakan bila gagal |
| --- | --- | --- |
| Satu badan pada ukuran pemakaian | Apakah kepala, pinggang, siku, tangan, lutut dan telapak terbaca sebagai satu tubuh? Apakah jubah menyatu dengan siluet? | Bandingkan posisi pusat sendi pada pose istirahat. Matikan lapisan luar untuk membedakan kesalahan anatomi dari volume pakaian. |
| Setengah badan | Di mana tudung bertumpu? Apa yang menahan kantong, bandul atau ikat pinggang? Apakah tiap bahan bisa dibedakan? | Betulkan sambungan dan arah lipatan. Kurangi ornamen yang mengaburkan garis utama. |
| Dekat dengan cahaya menyapu | Apakah serat halus mengikuti pola potongan? Adakah garis melayang, clipping, permukaan berkedip atau warna berubah? | Periksa UV, normal, tebal tepi dan respons pantulan satu per satu. Bandingkan dengan shader dasar. |

Catat skala meter, pose, satu sisi yang dijadikan acuan, objek yang boleh berubah dan target akhir. Untuk karakter baru, mulai dari tubuh utuh dan buat pakaian sebagai lapisan yang bisa disembunyikan. Jika model yang ada memakai badan termasker untuk performa, simpan sumber dan masker aslinya. Tes tiap kombinasi busana yang akan dipakai.

## Kepala dan rambut

- Bandingkan tampak depan, tiga perempat, profil dan atas dengan framing tetap. Periksa rongga mata, pipi, hidung, bibir dan transisi dagu memakai material polos. Lihat potret perspektif setelah siluet benar. Hindari mengoreksi profil dengan mengubah sudut kamera saja.
- Pisahkan putih mata, iris, kilau dan bayangan kelopak sesuai kebutuhan rig. Uji kedip penuh dan setengah, senyum, serta kedip satu sisi. Periksa kilau yang tertinggal saat mata tertutup dan bulu mata yang lepas dari kelopak.
- Bentuk massa rambut, belahan, poni dan pelipis sebelum helai kecil. Arah serat berjalan dari akar ke ujung. Hindari semua ujung menumpuk pada satu titik dan pita kilau yang terpotong di batas mesh. Periksa bagian yang tersembunyi oleh tudung.
- Bedakan akar yang saling menutup dari perpotongan yang terlihat. Tinjau hasil [audit rambut](../mira-sela-studies/Studi/cek_rambut.py) dengan render dan pose aktual. Lihat [studi wajah, poni dan bobot](../mira-sela-studies/Standar%20Model%20Mira.md) bila butuh ukuran pembanding.

## Potongan busana dan fungsi detail

Bangun dari bagian penahan ke bagian bebas. Tentukan titik tumpu, tebal tepi, arah tarikan dan bagian yang harus tetap kaku. Pada Serge, detail terang mengarahkan mata ke pengikat dan jahitan. Terapkan hierarki ini dengan warna yang dipilih pengguna.

| Bagian | Bentuk dan bahan | Uji saat dikenakan |
| --- | --- | --- |
| Bahu dan tudung | Sambungkan bukaan ke kerah atau penutup bahu. Ritsleting mengikuti garis tengah belakang. Kendalikan gelombang pada kelim dan beri lapisan dalam. | Putar kepala, tunduk, angkat bahu. Lihat celah dari belakang dan profil. Cek rambut di dalam tudung. |
| Lengan dan pinggang | Ikuti kemiringan bahu dan arah lengan. Buat manset mengelilingi bentuk lengan. Ikat panel korset ke garis pinggang dengan tepi berketebalan. | Tekuk siku dan putar badan. Periksa apakah bahu terlihat seperti bola terpisah, sisi korset menembus kulit atau sabuk melayang. |
| Rok dan jubah | Bentuk volume dari pinggang sampai kelim, termasuk arah depan–belakang. Bedakan jarak, panjang dan lipatan kain luar, lapisan dalam dan renda. Sediakan kain di balik bukaan sesuai desain. | Lihat depan, samping dan belakang saat melangkah. Pastikan lapisan tetap terbaca dan jubah tidak memotong rok. |
| Tali dan pengunci | Buat gesper, lubang, kait, dudukan batu dan jalur tali yang masuk akal. Biarkan rantai melendut di antara titik kait. Ulangi motif pada skala yang berbeda. | Pelat kaku mempertahankan bentuknya. Kantong mengikuti permukaan kain, sedangkan bandul berporos di sambungan. |
| Gelang, kaus kaki dan sepatu | Bentuk lingkar tali mengikuti penampang lokal. Bila perlu, buat lekukan kontak kecil yang berangsur hilang di tepi. Pisahkan sol, punggung sepatu, bukaan dan kaus kaki. | Angkat kaki dan tekuk pergelangan. Periksa posisi sol, lekukan yang berlebihan, gesper yang ikut gepeng, kulit tembus dan kontak lantai. |

**Pilih geometri** untuk siluet, rongga, tepi dengan paralaks, kait dan bagian bergerak. **Pilih tekstur** untuk jahitan datar, motif, serat dan butiran halus. Jika siluet kelim tampak datar, perbaiki penampang dan jarak lapisan lebih dulu. Jika bentuknya bagus tetapi permukaannya polos, gunakan [resep material Serge](README.md).

## Rig dan pemeriksaan akhir

1. **Pose dasar.** Bandingkan pose istirahat, A dan T bila tersedia. Kunci bagian yang menempel, baurkan bobot dari akar menuju bagian bebas dan periksa satu ruas pada satu waktu. Sesuaikan jumlah pengaruh dengan target ekspor. Pisahkan deformasi kain dari bagian logam yang harus kaku.
2. **Gerak.** Uji gerakan yang membebani bagian revisi. Untuk kepala, mulai sekitar 12° di kedua sisi, lanjutkan dengan gerak lebih lebar lalu berhenti. Untuk busana, angkat lengan, putar pinggang, majukan satu kaki dan tekuk lutut. Amati sepanjang transisi, bukan hanya dua pose akhir.
3. **Simulasi.** Jika diminta, uji gravitasi, redaman dan collider di lingkungan tujuan. Periksa apakah ujung kembali tenang dan tidak tersangkut setelah arah gerak dibalik. Catat terpisah bila baru menguji bone dengan keyframe.
4. **Material dan ekspor.** Periksa sampel warna, sambungan UV dan ketajaman saat kamera menjauh. Uji lagi setelah kompresi atau pemangkasan bobot. Hitung segitiga, slot material, tekstur dan bone sesuai anggaran proyek. Shader Blender memerlukan verifikasi tersendiri di VRM atau Unity.
5. **Serah terima.** Buka ulang salinan yang akan dibagikan, pastikan semua dependensi tersedia, lalu tunjukkan gambar keseluruhan dan detail yang berubah. Sebutkan target yang benar-benar diuji. Simpan model sumber, aset terbatas dan perubahan lokal yang belum disimpan secara terpisah.
