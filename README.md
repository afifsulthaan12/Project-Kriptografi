# CryptoClassic – Aplikasi Kriptografi Klasik (Flask)

Project Akhir Mata Kuliah Kriptografi. Enam algoritma diimplementasikan sendiri (tanpa library kriptografi):
Vigenere standar, Auto-Key Vigenere, Extended Vigenere (256 byte), Playfair, Affine, dan Hill.

## Struktur folder
```
kripto_app/
├── app.py                    # Aplikasi Flask: routing halaman, /api/process, /api/reset, /download/<id>
├── requirements.txt          # Dependensi (Flask)
├── ciphers/                  # LOGIKA ALGORITMA (murni Python, tanpa Flask)
│   ├── common.py             #   filter huruf, invers modulo, CipherError
│   ├── vigenere.py           #   Vigenere standar 26 huruf
│   ├── autokey.py            #   Auto-Key Vigenere
│   ├── extended_vigenere.py  #   Extended Vigenere 256 byte (teks & biner)
│   ├── playfair.py           #   Playfair 5x5 + digraph/padding
│   ├── affine.py             #   Affine + validasi gcd(a,26)=1
│   └── hill.py               #   Hill n×n + validasi invers mod 26
├── services/
│   ├── registry.py           # Metadata algoritma (nama, rumus, petunjuk kunci) untuk antarmuka
│   ├── processor.py          # Validasi input, memanggil algoritma, menyusun hasil (teks/file)
│   └── file_manager.py       # Pengelolaan folder uploads/ & outputs/ (+ pembersihan otomatis)
├── templates/                # base.html, home.html, cipher.html (HTML/Jinja2)
├── public/static/css/style.css     # Desain dashboard responsif (desktop & mobile, mode terang/gelap)
├── public/static/js/app.js         # Interaksi: mode, teks/file, fetch API, toast, riwayat, reset, salin
├── uploads/  outputs/        # Berkas sementara unggahan & hasil unduhan
├── tests/                    # test_ciphers.py (algoritma), test_app.py (integrasi web & file)
└── docs/                     # LAPORAN.docx/.md, build_report.py (cover+bab), SKENARIO_VIDEO.md, screenshots/
```

## Menjalankan (langkah demi langkah)
1. Pasang Python 3.9+ (cek: `python --version`).
2. Masuk ke folder proyek: `cd kripto_app`
3. Buat virtual environment:
   - Windows: `python -m venv venv` lalu `venv\Scripts\activate`
   - Linux/macOS: `python3 -m venv venv` lalu `source venv/bin/activate`
4. Pasang dependensi: `pip install -r requirements.txt`
5. Jalankan: `python app.py`
6. Buka browser: **http://127.0.0.1:5000**

## Menjalankan pengujian
```
python -m unittest discover -s tests -v
```
(40 pengujian: vektor uji baku, round-trip, validasi kunci, file biner 20 KB, unduhan.)

## Format kunci
| Algoritma | Kunci |
|---|---|
| Vigenere / Auto-Key / Playfair | Kata/huruf bebas (hanya A–Z dipakai) |
| Extended Vigenere | Karakter bebas (UTF-8 → byte) |
| Affine | `a,b` dengan a ∈ {1,3,5,7,9,11,15,17,19,21,23,25}, contoh `5,8` |
| Hill | n² angka (`3 3 2 5`) atau n² huruf (`GYBNQKURP`), 2 ≤ n ≤ 6, det(K) relatif prima dengan 26 |

## Catatan desain
- Cipher 26 huruf hanya memproses A–Z; angka, spasi, dan tanda baca dibuang. Output berupa huruf kapital.
- Playfair: J→I; huruf kembar disisipi `X` (`Q` bila hurufnya X); pesan ganjil diberi padding `X`. Hasil dekripsi memuat `X` sisipan tersebut (sifat algoritma).
- Hill: padding `X` di akhir pesan bila panjang bukan kelipatan n.
- Extended Vigenere: dekripsi file `nama.ext.enc` menghasilkan `nama.ext` identik dengan aslinya. Cipherteks yang diketik dimasukkan dalam format Hex/Base64.
- Hanya Extended Vigenere yang menjaga file biner secara utuh; cipher 26 huruf pada file biner hanya mengambil huruf A–Z.

## Deploy ke Vercel (opsional)
1. Pasang Git dan buat akun di https://vercel.com (paket gratis/Hobby cukup).
2. Dari folder proyek: `git init`, `git add .`, `git commit -m "kripto app"`, lalu push ke repository GitHub.
3. Di Vercel: **Add New → Project → Import** repository tersebut → **Deploy**. Vercel mendeteksi Flask otomatis (entry point `app.py`), tanpa build command.
4. Alternatif lewat CLI: `npm i -g vercel`, `vercel login`, lalu `vercel --prod`.

Catatan: berkas statis ada di `public/static` (dilayani CDN Vercel); file sementara disimpan di `/tmp`; unduhan hasil dikirim langsung ke browser. Ukuran file unggahan di Vercel dibatasi (±4,5 MB), tidak seperti 16 MB saat lokal.
