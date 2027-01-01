# Portal TAD Indonesia

Portal untuk tenaga alih daya (TAD) di seluruh Indonesia: 83 perusahaan outsourcing dan halaman lowongannya, hak TAD menurut UU 27/2026, UMP 2027 di 38 provinsi, UMK 2027 di 229 kabupaten dan kota, penghitung lembur dan THR, tanya jawab, serta cara melapor.

## Isi

| Berkas | Kegunaan |
| --- | --- |
| `index.html` | Sumber utama. Semua perubahan dilakukan di sini |
| `logo/` | Logo 50 perusahaan |
| `gambar/og.png` | Gambar pratinjau saat tautan dibagikan |
| `hasil/tema-blogspot.xml` | Tema Blogspot, cukup dipasang sekali |
| `hasil/blogspot.js` | Isi terbaru yang dibaca tema Blogspot |
| `hasil/tempel-di-blogspot.html` | Kode yang ditempel sekali di postingan Blogspot |
| `hasil/pasang.js` | Isi terbaru yang dibaca kode tempel itu |
| `hasil/portal-tad.html` | Satu file HTML dengan logo di dalamnya |
| `alat/buat.py` | Membuat isi folder `hasil/` |
| `alat/periksa_tautan.py` | Memeriksa semua tautan di situs |
| `.github/workflows/tautan.yml` | Menjalankan pemeriksa tautan setiap Senin |
| `.github/workflows/perbarui.yml` | Menjalankan `alat/buat.py` setiap ada perubahan |

## Memasang di Blogspot

Pilih salah satu cara.

**Cara 1: satu postingan, tema blog tetap.** Cocok untuk blog yang sudah punya artikel lain.

1. Buka postingan di Blogger, ganti ke **Tampilan HTML**, hapus isi lamanya.
2. Tempel isi `hasil/tempel-di-blogspot.html`, lalu **Perbarui**.

Postingan itu menampilkan portal satu layar penuh dan selalu mengambil isi terbaru dari GitHub.

**Cara 2: seluruh blog menjadi portal.**

1. Buka Blogger, menu **Tema**, klik panah di samping **Sesuaikan**, lalu **Cadangkan**.
2. Dari panah yang sama pilih **Pulihkan**, lalu unggah `hasil/tema-blogspot.xml`.
3. Buka **Setelan seluler** dan pilih **Desktop**.

Setelah tema ini terpasang, perubahan di GitHub ikut tampil di Blogspot tanpa memasang tema lagi. Syaratnya repositori ini tetap publik. Kalau GitHub sedang tidak bisa dibuka, Blogspot memakai isi yang tersimpan di dalam tema.

## Mengubah isi

Buka `index.html`, lalu ubah bagian yang perlu:

- `const P=[…]` daftar perusahaan. Tambahkan di akhir, karena `J` memakai urutannya.
- `const J=[…]` contoh lowongan.
- `const UMP=[…]` upah minimum provinsi, `const UMK=…` upah minimum kabupaten dan kota.
- `<section … id="hak">` hak TAD, `id="tanya"` tanya jawab, `id="aman"` tips dan cara melapor.

Simpan. GitHub membuat ulang isi `hasil/` dalam beberapa menit.

## Catatan

- Data, upah minimum, dan aturan diperiksa 1 Januari 2027. Aturan turunan UU 27/2026 masih menyusul.
- Ringkasan hukum di sini bukan nasihat hukum.
- Situs independen, tidak berafiliasi dengan pemerintah atau perusahaan yang tercantum. Logo milik masing-masing perusahaan.
- Huruf: Schibsted Grotesk, lisensi SIL Open Font License 1.1.
