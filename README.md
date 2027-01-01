# Loker Alih Daya

Direktori 83 perusahaan outsourcing (alih daya) di Indonesia beserta tautan halaman lowongannya. Pencari kerja bisa mencari posisi atau kota, menyaring menurut bidang, wilayah, dan status, lalu melamar di situs perusahaannya.

## Isi

| Berkas | Kegunaan |
| --- | --- |
| `index.html` | Sumber utama. Data, tampilan, dan skrip ada di sini |
| `logo/` | Logo 50 perusahaan, dipakai oleh `index.html` |
| `hasil/loker-alih-daya.html` | Satu file HTML, logo sudah tertanam. Bisa dibuka langsung atau diunggah ke hosting mana pun |
| `hasil/tema-blogspot.xml` | Tema untuk Blogspot |
| `alat/buat.py` | Membuat ulang isi `hasil/` dari `index.html` |

## Memasang di Blogspot

1. Buka Blogger, pilih blog, lalu menu **Tema**.
2. Klik panah di samping **Sesuaikan**, pilih **Cadangkan**, dan simpan tema lama.
3. Dari panah yang sama pilih **Pulihkan**, lalu unggah `hasil/tema-blogspot.xml`.
4. Di menu itu juga, buka **Setelan seluler** dan pilih **Desktop**. Tampilannya sudah menyesuaikan layar HP.

Beranda menampilkan direktori. Postingan dan halaman statis tetap punya halamannya sendiri, dan menu **Artikel** muncul setelah ada postingan.

Memasang tema mengganti tema lama. Gadget tema lama bisa hilang, jadi jangan lewati langkah 2.

## Mengubah data

Daftar perusahaan ada di `const P=[…]` dan contoh lowongan di `const J=[…]` dalam `index.html`. Perusahaan baru ditambahkan di akhir `P`, karena `J` memakai urutannya. Jumlah "83" dan angka status di teks halaman perlu diubah manual.

Untuk logo baru, simpan gambar persegi di `logo/`, lalu tambahkan nama perusahaan dan alamat gambarnya di `const LOGO`.

Setelah itu jalankan:

```
pip install pillow
python3 alat/buat.py
```

## Catatan

- Data per 1 Januari 2027. Lowongan bisa sudah ditutup.
- Situs ini independen dan tidak berafiliasi dengan perusahaan yang tercantum. Logo tetap milik masing-masing perusahaan.
- Huruf: Schibsted Grotesk, lisensi SIL Open Font License 1.1.
