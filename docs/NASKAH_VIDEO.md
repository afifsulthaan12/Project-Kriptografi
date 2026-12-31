---
title: "Naskah Video Demonstrasi"
subtitle: "Aplikasi Kriptografi Klasik Berbasis Web — Project Akhir Mata Kuliah Kriptografi"
---

**Durasi target:** 8–9 menit. **Keterangan:** teks miring di dalam tanda kurung siku adalah aksi di layar; paragraf menjorok adalah kalimat yang diucapkan. Plainteks dan kunci diketik manual (tidak memakai tombol Contoh).

**Persiapan sebelum merekam:** jalankan aplikasi (`python app.py`), klik *Hapus riwayat*, siapkan satu file biner (gambar/PDF kecil) dan satu file `.txt`, zoom browser 110–125%, tutup tab dan notifikasi lain.

## 1. Pembukaan (0:00–0:40)

*[Aksi: tampilkan halaman beranda aplikasi.]*

> Assalamualaikum warahmatullahi wabarakatuh. Perkenalkan, saya Afif Sulthaan Arafaat, NIM 24343079, Program Studi Informatika, Universitas Negeri Padang. Pada video ini saya akan mendemonstrasikan Project Akhir Mata Kuliah Kriptografi, yaitu aplikasi web kriptografi klasik yang dibuat dengan Python dan Flask. Aplikasi ini mengimplementasikan enam algoritma: Vigenere standar, Auto-Key Vigenere, Extended Vigenere, Playfair, Affine, dan Hill Cipher.

## 2. Struktur Proyek (0:40–1:30)

*[Aksi: buka VS Code, tunjukkan folder satu per satu.]*

> Pertama, struktur proyeknya. Folder `ciphers` berisi logika setiap algoritma, satu file per algoritma, dan semuanya ditulis sendiri tanpa library kriptografi. Folder `services` berisi pemrosesan input dan pengelolaan file unggahan serta hasil unduhan. File `app.py` adalah backend Flask yang mengatur routing. Folder `templates` dan `static` berisi tampilan, yaitu HTML, CSS, dan JavaScript. Terakhir, folder `tests` berisi pengujian otomatis.

## 3. Menjalankan Aplikasi (1:30–2:15)

*[Aksi: buka terminal, ketik `python app.py`, lalu buka `http://127.0.0.1:5000`.]*

> Untuk menjalankannya, cukup ketik `python app.py`. Lalu kita buka alamat 127.0.0.1 port 5000 di browser. Di sebelah kiri ada menu enam algoritma, dan di tengah ada panel kerja. Setiap halaman punya mode Encrypt dan Decrypt, pilihan input teks atau file, kolom kunci, panel informasi algoritma, hasil, dan riwayat proses.

## 4. Vigenere Standar (2:15–3:15)

*[Aksi: menu Vigenere. Pilih Encrypt, ketik plainteks `Belajar kriptografi di UNP`, kunci `PADANG`, klik Proses Enkripsi.]*

> Kita mulai dari Vigenere standar. Saya ketik plainteks "Belajar kriptografi di UNP" dengan kunci PADANG. Hasilnya `QEOAWGGKUICZDGUASOSIXNC`. Perhatikan, spasi dibuang dan hanya huruf alfabet yang diproses, sesuai spesifikasi tugas. Di bawah ada rincian aliran kuncinya.

*[Aksi: klik Salin, pilih Decrypt, tempel hasil, kunci PADANG, proses.]*

> Sekarang kita dekripsi dengan kunci yang sama, dan hasilnya kembali menjadi `BELAJARKRIPTOGRAFIDIUNP`. Hasil juga bisa diunduh sebagai file lewat tombol Unduh.

## 5. Auto-Key Vigenere (3:15–3:55)

*[Aksi: menu Auto-Key. Plainteks `Project akhir kriptografi`, kunci `MERAPI`, proses.]*

> Auto-Key Vigenere adalah varian yang kuncinya tidak berulang. Kunci awal MERAPI disambung dengan plainteks itu sendiri. Hasil enkripsi "Project akhir kriptografi" adalah `BVFJTKIRYQMTDRSWBFQIIUB`. Di rincian terlihat aliran kuncinya, yaitu kunci awal diikuti huruf-huruf plainteks. Saat dekripsi, hasilnya kembali ke `PROJECTAKHIRKRIPTOGRAFI`.

## 6. Extended Vigenere (3:55–5:15)

*[Aksi: menu Extended. Plainteks `Halo Padang, 2026!`, kunci `Minang#26`, proses enkripsi, tunjukkan hex dump.]*

> Extended Vigenere bekerja pada 256 nilai byte, jadi bisa memproses teks apa pun, termasuk angka dan tanda baca, bahkan file biner. Hasil enkripsi teks ditampilkan sebagai hex dump dan Base64, karena cipherteksnya berupa byte biasa. Hex-nya diawali `95 ca da d0 8e b7`.

*[Aksi: klik tab File, unggah gambar atau PDF kecil, kunci `Minang#26`, proses, klik Unduh.]*

> Sekarang file biner. Saya unggah sebuah gambar dan enkripsi. Hasilnya berupa file dengan akhiran `.enc`, ukurannya sama dengan aslinya.

*[Aksi: unggah file `.enc` tadi, pilih Decrypt, kunci sama, unduh hasilnya, lalu buka file hasilnya.]*

> Lalu saya dekripsi file `.enc` tadi dengan kunci yang sama. File hasilnya sama persis dengan aslinya, nama dan ukurannya kembali seperti semula, dan gambarnya terbuka normal. Ini membuktikan data biner terjaga utuh.

## 7. Playfair (5:15–6:00)

*[Aksi: menu Playfair. Plainteks `Hallo dunia kriptografi`, kunci `KUNCI RAHASIA`, proses.]*

> Playfair memakai matriks 5×5 yang dibuat dari kunci, dengan huruf J digabung ke I. Saya pakai kunci "KUNCI RAHASIA" dan pesan "Hallo dunia kriptografi", hasilnya `SHFZETEKCKRUBKQMQEAHLN`. Di rincian terlihat matriks kunci dan pembagian pasangan huruf. Huruf kembar pada "hallo" dipisah dengan sisipan X, sehingga pasangannya HA, LX, LO. Karena itu hasil dekripsinya, `HALXLODUNIAKRIPTOGRAFI`, memuat huruf X sisipan, dan ini memang sifat algoritma Playfair.

## 8. Affine (6:00–6:40)

*[Aksi: menu Affine. Plainteks `Selamat datang di Padang`, kunci `7,3`, proses. Lalu ganti kunci ke `13,5` dan proses.]*

> Affine memakai kunci dua angka, a dan b, dengan rumus C sama dengan a kali P tambah b, modulo 26. Dengan kunci 7,3, hasil "Selamat datang di Padang" adalah `ZFCDJDGYDGDQTYHEDYDQT`. Sekarang saya coba kunci a sama dengan 13. Muncul notifikasi error, karena 13 tidak relatif prima dengan 26, sehingga tidak punya invers dan tidak bisa didekripsi. Aplikasi memvalidasinya.

## 9. Hill Cipher (6:40–7:30)

*[Aksi: menu Hill. Plainteks `KRIPTO`, kunci `5 8 17 3`, proses, buka rincian. Lalu coba kunci `4 2 6 3`.]*

> Hill Cipher memakai matriks kunci. Saya masukkan empat angka, `5 8 17 3`, yang membentuk matriks 2×2. Pesan "KRIPTO" menjadi `ENEZZB`. Di rincian terlihat matriks kunci, determinannya, yaitu 9, dan matriks inversnya modulo 26. Sekarang saya coba matriks `4 2 6 3`. Aplikasi menolaknya karena determinannya nol, sehingga tidak punya invers. Kunci juga bisa berupa huruf, misalnya sembilan huruf untuk matriks 3×3.

## 10. Fitur Pendukung (7:30–8:15)

*[Aksi: di Vigenere, unggah file `.txt`. Tunjukkan tombol Unduh, tabel Riwayat, tombol Reset. Tekan F12 lalu ikon HP untuk tampilan mobile.]*

> Selain itu, untuk cipher 26 huruf kita juga bisa mengunggah file teks, dan hasilnya diunduh sebagai file. Setiap proses tercatat di tabel riwayat. Tombol Reset mengosongkan input dan hasil. Tampilannya juga responsif: ketika saya perkecil ke ukuran layar HP, menu samping berubah menjadi menu geser.

## 11. Pengujian dan Penutup (8:15–9:00)

*[Aksi: di terminal jalankan `python -m unittest discover -s tests -v`, tunjukkan hasil OK.]*

> Terakhir, pengujian. Saya jalankan pengujian otomatis, dan seluruh 40 tes lulus. Pengujian mencakup vektor uji baku, round-trip enkripsi dan dekripsi, validasi kunci Affine dan Hill, serta file biner pada Extended Vigenere.
>
> Kesimpulannya, keenam algoritma berhasil diimplementasikan, enkripsi dan dekripsi berjalan benar, dan aplikasi mendukung input teks maupun file. Demikian demonstrasi dari saya. Terima kasih, wassalamualaikum warahmatullahi wabarakatuh.
