---
title: "Laporan Pengembangan Aplikasi Kriptografi Klasik Berbasis Web"
subtitle: "Project Akhir Mata Kuliah Kriptografi — Prodi Informatika, Departemen Teknik Elektronika"
author: "Nama / NIM: ______________________"
date: "20 Desember 2026"
---

# BAB I PENDAHULUAN

## 1.1 Latar Belakang
Kriptografi klasik merupakan fondasi bagi kriptografi modern. Memahami cipher substitusi polialfabetik (Vigenere), digraf (Playfair), linear (Affine), dan berbasis matriks (Hill) membantu memahami konsep kunci, difusi, dan kelemahan analitis suatu sandi. Agar konsep tersebut dapat dicoba secara langsung, dibutuhkan aplikasi interaktif yang mengimplementasikan algoritma-algoritmanya dari prinsip dasar.

## 1.2 Rumusan Masalah
1. Bagaimana mengimplementasikan enam cipher klasik (Vigenere standar, Auto-Key Vigenere, Extended Vigenere, Playfair, Affine, Hill) tanpa library kriptografi?
2. Bagaimana menyediakan antarmuka web yang menerima teks maupun file (termasuk biner) dan menampilkan serta menyimpan hasilnya?
3. Bagaimana menjamin dekripsi mengembalikan data semula sesuai karakteristik tiap algoritma?

## 1.3 Tujuan Pengembangan
1. Membangun aplikasi web berbasis Python/Flask dengan enam algoritma kriptografi klasik.
2. Mendukung masukan teks dan file, kunci buatan pengguna, enkripsi, dekripsi, serta unduh hasil.
3. Menguji ketepatan algoritma dan validasi kunci melalui pengujian otomatis dan pengujian antarmuka.

## 1.4 Batasan Masalah
Cipher 26 huruf hanya memproses karakter A–Z (angka, spasi, tanda baca dibuang). Hanya Extended Vigenere yang memproses 256 nilai byte dan menjaga file biner. Aplikasi bersifat edukatif; cipher klasik tidak aman untuk melindungi data nyata.

## 1.5 Spesifikasi dari Dokumen Tugas
Program menerima teks atau file sembarang; mengenkripsi plainteks (cipher 26 huruf membuang angka, spasi, tanda baca); mendekripsi cipherteks; kunci dimasukkan pengguna dengan panjang bebas; framework bebas.

# BAB II LANDASAN TEORI

## 2.1 Konsep Dasar
Plainteks (P) diubah menjadi cipherteks (C) oleh fungsi enkripsi E dengan kunci K, dan dikembalikan oleh fungsi dekripsi D. Untuk alfabet 26 huruf, A–Z dipetakan ke 0–25 dan seluruh operasi dilakukan modulo 26.

## 2.2 Vigenere Cipher Standar
Setiap huruf plainteks digeser sejauh huruf kunci yang diulang secara periodik: $C_i = (P_i + K_{i \bmod m}) \bmod 26$ dan $P_i = (C_i - K_{i \bmod m}) \bmod 26$, dengan m panjang kunci.

## 2.3 Auto-Key Vigenere Cipher
Varian Vigenere dengan aliran kunci tidak berulang: kunci awal diikuti plainteks itu sendiri, $K = \text{kunci} \Vert P$. Saat dekripsi, huruf plainteks yang baru diperoleh langsung ditambahkan ke aliran kunci.

## 2.4 Extended Vigenere Cipher
Perluasan Vigenere ke 256 karakter (satu byte): $C_i = (P_i + K_{i \bmod m}) \bmod 256$, $P_i = (C_i - K_{i \bmod m}) \bmod 256$. Karena bekerja pada byte, teks apa pun dan file biner dapat diproses dan dipulihkan identik.

## 2.5 Playfair Cipher
Memakai matriks 5×5 dari kunci (huruf unik, J digabung dengan I) lalu sisa alfabet. Pesan dibagi menjadi digraf; huruf kembar dalam satu pasangan disisipi 'X', dan sisa ganjil diberi padding 'X'. Aturan enkripsi: (1) satu baris → geser satu kolom ke kanan, (2) satu kolom → geser satu baris ke bawah, (3) lainnya → tukar kolom membentuk persegi panjang. Dekripsi memakai arah sebaliknya.

## 2.6 Affine Cipher
$C = (aP + b) \bmod 26$ dan $P = a^{-1}(C - b) \bmod 26$. Invers $a^{-1}$ ada jika dan hanya jika $\gcd(a, 26) = 1$, sehingga $a \in \{1,3,5,7,9,11,15,17,19,21,23,25\}$ (12 nilai).

## 2.7 Hill Cipher
Blok n huruf dikalikan matriks kunci K berukuran n×n: $C = K P \bmod 26$. Dekripsi memakai $P = K^{-1} C \bmod 26$ dengan $K^{-1} = (\det K)^{-1}\,\mathrm{adj}(K) \bmod 26$. Matriks valid bila $\gcd(\det K \bmod 26, 26) = 1$.

# BAB III PERANCANGAN SISTEM DAN IMPLEMENTASI

## 3.1 Arsitektur
Aplikasi memakai arsitektur berlapis: (1) lapisan antarmuka (HTML/CSS/JavaScript), (2) lapisan routing Flask (`app.py`), (3) lapisan layanan (`services/`: validasi masukan, pengelolaan file), dan (4) lapisan algoritma murni (`ciphers/`) yang tidak bergantung pada Flask sehingga dapat diuji terpisah.

## 3.2 Struktur Proyek

| Berkas | Fungsi |
|---|---|
| `app.py` | Routing: halaman, `POST /api/process`, `POST /api/reset`, `GET /download/<id>` |
| `ciphers/*.py` | Implementasi enam algoritma dan utilitas (`common.py`) |
| `services/processor.py` | Validasi, pemanggilan algoritma, penyusunan hasil teks/file |
| `services/file_manager.py` | Simpan unggahan sementara, simpan hasil, pembersihan otomatis |
| `services/registry.py` | Metadata algoritma untuk navigasi dan panel informasi |
| `templates/`, `static/` | Antarmuka dashboard responsif |
| `tests/` | Pengujian algoritma dan integrasi |

## 3.3 Alur Pemrosesan
1. Pengguna memilih algoritma pada menu samping, mode (Encrypt/Decrypt), jenis input (teks/file), dan memasukkan kunci.
2. JavaScript mengirim `multipart/form-data` ke `/api/process`.
3. `processor.process` memvalidasi masukan; untuk cipher 26 huruf teks difilter hanya A–Z, untuk Extended data diperlakukan sebagai byte.
4. Algoritma dijalankan; hasil ditulis ke `outputs/` dan dikembalikan sebagai JSON (hasil, rincian kunci, catatan, tautan unduh).
5. Antarmuka menampilkan hasil, notifikasi (toast), dan riwayat proses; berkas unggahan sementara dihapus dan berkas lama dibersihkan otomatis (> 1 jam).

## 3.4 Implementasi Algoritma
- **Vigenere** — aliran kunci diulang siklik; `(p + k) % 26` / `(c − k) % 26`.
- **Auto-Key** — aliran kunci = kunci + plainteks; pada dekripsi, tiap huruf plainteks hasil dekripsi ditambahkan ke aliran kunci.
- **Extended** — kunci diubah ke byte UTF-8; `(b + k) % 256` / `(b − k) % 256` per byte. Teks diketik dikodekan UTF-8; cipherteks ditampilkan sebagai hex dump dan Base64; file diproses utuh.
- **Playfair** — pembentukan matriks 5×5, pembuatan digraf (sisip X pada huruf kembar, padding X; Q bila hurufnya X), transformasi tiga aturan. Dekripsi menolak cipherteks berpanjang ganjil atau berpasangan huruf sama.
- **Affine** — kunci `a,b`; validasi $\gcd(a,26)=1$; invers dihitung dengan Algoritma Euclid yang Diperluas.
- **Hill** — kunci n² angka atau n² huruf (2 ≤ n ≤ 6); determinan dihitung dengan ekspansi kofaktor; invers modulo 26 dengan matriks adjugate; validasi keberadaan invers; padding 'X' bila panjang bukan kelipatan n.

## 3.5 Validasi Kunci

| Algoritma | Aturan validasi |
|---|---|
| Vigenere, Auto-Key, Playfair | Minimal satu huruf A–Z |
| Extended | Kunci tidak kosong |
| Affine | Tepat dua bilangan bulat; gcd(a, 26) = 1 |
| Hill | Jumlah elemen kuadrat sempurna 4–36; tidak campuran huruf/angka; invers mod 26 ada |

## 3.6 Perancangan Antarmuka
Desain dashboard dengan sidebar enam algoritma, panel masukan (pilihan Encrypt/Decrypt, tab Teks/File, kolom kunci), panel informasi algoritma, panel hasil (metadata, catatan, keluaran, tombol Salin dan Unduh, rincian kunci), serta tabel riwayat proses. Tata letak responsif: pada layar sempit sidebar menjadi menu geser. Mode gelap mengikuti pengaturan sistem.

# BAB IV HASIL IMPLEMENTASI DAN PENGUJIAN

## 4.1 Tampilan Aplikasi

![Halaman beranda](screenshots/01_beranda.png){width=100%}

## 4.2 Pengujian Algoritma
Pengujian dijalankan dengan `python -m unittest discover -s tests -v`: **40 pengujian, seluruhnya lulus**. Vektor uji berasal dari contoh baku literatur.

| Algoritma | Plainteks | Kunci | Cipherteks | Hasil dekripsi |
|---|---|---|---|---|
| Vigenere | ATTACKATDAWN | LEMON | LXFOPVEFRNHR | ATTACKATDAWN |
| Auto-Key | ATTACKATDAWN | QUEENLY | QNXEPVYTWTWP | ATTACKATDAWN |
| Extended | `Kriptografi` | `Kunci` | hex `96e7d7d3ddbadce0c4cfb4` | `Kriptografi` |
| Playfair | Hide the gold in the tree stump | PLAYFAIR EXAMPLE | BMODZBXDNABEKUDMUIXMMOUVIF | HIDETHEGOLDINTHETREXESTUMP |
| Affine | AFFINE CIPHER | 5,8 | IHHWVCSWFRCP | AFFINECIPHER |
| Hill 2×2 | HELP | 3 3 2 5 | HIAT | HELP |
| Hill 3×3 | ACT | GYBNQKURP | POH | ACT |

Selain vektor uji baku, pengujian melalui antarmuka (screenshot pada subbab 4.4, tampilan mode gelap) memakai contoh berikut:

| Algoritma | Plainteks | Kunci | Cipherteks | Hasil dekripsi |
|---|---|---|---|---|
| Vigenere | Belajar kriptografi di UNP | PADANG | QEOAWGGKUICZDGUASOSIXNC | BELAJARKRIPTOGRAFIDIUNP |
| Auto-Key | Project akhir kriptografi | MERAPI | BVFJTKIRYQMTDRSWBFQIIUB | PROJECTAKHIRKRIPTOGRAFI |
| Extended | Halo Padang, 2026! | Minang#26 | hex `95cadad08eb7849697bbd09a81a097556857` | Halo Padang, 2026! |
| Playfair | Hallo dunia kriptografi | KUNCI RAHASIA | SHFZETEKCKRUBKQMQEAHLN | HALXLODUNIAKRIPTOGRAFI |
| Affine | Selamat datang di Padang | 7,3 | ZFCDJDGYDGDQTYHEDYDQT | SELAMATDATANGDIPADANG |
| Hill 2×2 | KRIPTO | 5 8 17 3 | ENEZZB | KRIPTO |

## 4.3 Pengujian Fungsional dan Validasi

| No | Skenario | Hasil |
|:-----:|------------------------------------------------|----------------------------------------|
| 1 | Round-trip lima cipher 26 huruf dengan contoh pada tabel subbab 4.2 dan banyak teks/kunci lain | Dekripsi = plainteks (huruf saja) ✓ |
| 2 | Angka/spasi/tanda baca dibuang: `Belajar 123 kriptografi, di UNP!` (Vigenere, kunci PADANG) | `QEOAWGGKUICZDGUASOSIXNC` ✓ |
| 3 | Auto-Key memakai plainteks sebagai kunci: `Project akhir kriptografi`, kunci MERAPI | Huruf ke-7 cipherteks (`I`) dihasilkan dari T + P, yaitu plainteks ke-1 sebagai kunci ✓ |
| 4 | Extended: seluruh 256 nilai byte, 3 kunci | Identik ✓ |
| 5 | Extended: file biner acak 20 KB + 0–255 lewat API | File dekripsi identik dengan asli, nama asli pulih ✓ |
| 6 | Extended: `Halo Padang, 2026!` (kunci Minang#26) dalam Hex/Base64, termasuk karakter Unicode | Pulih ✓; hex tidak valid → error ✓ |
| 7 | Playfair: huruf kembar `Hallo`, ganjil `UNP`, dan `XX` | Digraf HA LX LO; UN PX; XQ XQ ✓ |
| 8 | Playfair: cipherteks berpanjang ganjil ditolak | Error ✓ |
| 9 | Affine: a ∈ {2,4,13,26,0}, termasuk kunci `13,5` pada `Selamat datang di Padang` | Ditolak ✓; 12 nilai a valid lolos round-trip ✓ |
| 10 | Hill: det genap (`2 4 6 8`), det 0 (`4 2 6 3`), det 13, ukuran bukan kuadrat | Ditolak dengan pesan jelas ✓ |
| 11 | Hill 2×2 (`KRIPTO`, kunci `5 8 17 3` → `ENEZZB`), 3×3, 4×4 | Round-trip ✓ (padding X di akhir bila perlu) |
| 12 | Kunci/teks kosong, algoritma tak dikenal, path traversal unduhan | HTTP 400/404 ✓ |
| 13 | Unggah file teks `Belajar kriptografi di UNP 2026!` pada Vigenere (kunci PADANG) | File hasil dapat diunduh, isinya `QEOAWGGKUICZDGUASOSIXNC` ✓ |

## 4.4 Screenshot Hasil Enkripsi dan Dekripsi

### Vigenere Cipher
![Enkripsi Vigenere](screenshots/vigenere_enkripsi.png){width=100%}

![Dekripsi Vigenere](screenshots/vigenere_dekripsi.png){width=100%}

### Auto-Key Vigenere Cipher
![Enkripsi Auto-Key](screenshots/autokey_enkripsi.png){width=100%}

![Dekripsi Auto-Key](screenshots/autokey_dekripsi.png){width=100%}

### Extended Vigenere Cipher
![Enkripsi Extended (teks)](screenshots/extended_enkripsi.png){width=100%}

![Dekripsi Extended (Base64)](screenshots/extended_dekripsi.png){width=100%}

![Enkripsi file biner (Extended)](screenshots/extended_file_biner.png){width=100%}

### Playfair Cipher
![Enkripsi Playfair](screenshots/playfair_enkripsi.png){width=100%}

![Dekripsi Playfair](screenshots/playfair_dekripsi.png){width=100%}

### Affine Cipher
![Enkripsi Affine](screenshots/affine_enkripsi.png){width=100%}

![Dekripsi Affine](screenshots/affine_dekripsi.png){width=100%}

### Hill Cipher
![Enkripsi Hill](screenshots/hill_enkripsi.png){width=100%}

![Dekripsi Hill](screenshots/hill_dekripsi.png){width=100%}

## 4.5 Pembahasan
Seluruh enam algoritma menghasilkan cipherteks yang sama dengan vektor uji literatur dan dapat didekripsi kembali. Pada Playfair dan Hill, hasil dekripsi memuat karakter padding 'X' karena informasi panjang asli tidak disimpan dalam cipherteks; ini sifat algoritma, bukan kesalahan implementasi, dan ditampilkan sebagai catatan pada antarmuka. Hanya Extended Vigenere yang memulihkan file biner secara utuh karena bekerja pada byte; cipher 26 huruf sesuai spesifikasi hanya memproses huruf A–Z.

## 4.6 Kolom Penilaian
Tabel berikut mengikuti format Kolom Penilaian pada dokumen tugas. Kolom "Berhasil" diisi berdasarkan hasil pengujian pada subbab 4.2 dan 4.3.

| No | Spek | Berhasil (✓) | Kurang Berhasil (✓) | Keterangan |
|:------:|------------------------|:-----------:|:-------------:|------------------------------------------|
| 1 | Vigenere Cipher standard (26 huruf alfabet) | ✓ | | Enkripsi dan dekripsi sesuai vektor uji (ATTACKATDAWN, kunci LEMON). Angka, spasi, dan tanda baca dibuang. |
| 2 | Varian Vigenere Cipher standard (26 huruf alfabet): Auto-Key Vigenere Cipher | ✓ | | Aliran kunci = kunci awal + plainteks; sesuai vektor uji (kunci QUEENLY). |
| 3 | Extended Vigenere Cipher (256 karakter ASCII) | ✓ | | Seluruh 256 nilai byte diuji; file biner hasil dekripsi identik dengan file asli. |
| 4 | Playfair Cipher (26 huruf alfabet) | ✓ | | Matriks 5×5 (J=I), huruf kembar dan padding X ditangani. Hasil dekripsi memuat X sisipan (sifat algoritma). |
| 5 | Affine Cipher (26 huruf alfabet) | ✓ | | Kunci a,b divalidasi (gcd(a,26)=1); kunci tidak valid ditolak dengan pesan kesalahan. |
| 6 | Hill Cipher (26 huruf alfabet) | ✓ | | Matriks n×n (2–6) divalidasi, termasuk invers modulo 26. Padding X di akhir pesan. |

# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan
1. Enam cipher klasik berhasil diimplementasikan dari prinsip dasar dan berjalan benar untuk enkripsi dan dekripsi.
2. Aplikasi web Flask mendukung input teks maupun file, kunci buatan pengguna, tampilan hasil langsung, unduhan, reset, notifikasi, dan riwayat.
3. Validasi kunci (relatif prima pada Affine, invers matriks pada Hill, panjang genap pada Playfair) dan 40 pengujian otomatis menunjukkan implementasi andal.
4. Extended Vigenere memulihkan file biner identik dengan aslinya.

## 5.2 Saran
1. Menambahkan visualisasi langkah per huruf (tabel tabula recta, perkalian matriks).
2. Menambahkan fitur kriptanalisis (uji Kasiski, indeks koinsidensi) untuk tujuan pembelajaran.
3. Menyimpan panjang pesan asli sehingga padding Playfair/Hill dapat dihapus otomatis.
4. Penerapan pada produksi memerlukan WSGI server (mis. gunakan Gunicorn/Waitress) dan pembatasan laju permintaan; cipher klasik tidak boleh dipakai untuk data sensitif nyata.

# DAFTAR PUSTAKA
1. Stallings, W. *Cryptography and Network Security: Principles and Practice*. Pearson.
2. Munir, R. *Kriptografi*. Penerbit Informatika, Bandung.
3. Menezes, A., van Oorschot, P., Vanstone, S. *Handbook of Applied Cryptography*. CRC Press.
4. Dokumentasi Flask: https://flask.palletsprojects.com
