# Skenario Video Demonstrasi (target 8–9 menit)

| Menit | Adegan | Yang ditunjukkan / diucapkan |
|---|---|---|
| 0:00–0:40 | Pembukaan | Perkenalan diri, judul proyek, tujuan: aplikasi web Flask untuk 6 cipher klasik. |
| 0:40–1:30 | Struktur proyek | Tunjukkan folder `ciphers/`, `services/`, `templates/`, `static/`, `tests/`. Jelaskan pemisahan logika dan antarmuka. |
| 1:30–2:15 | Menjalankan aplikasi | Terminal: `pip install -r requirements.txt`, `python app.py`, buka `http://127.0.0.1:5000`. Tur beranda & navigasi. |
| 2:15–3:15 | Vigenere standar | Tombol *Contoh* (ATTACK AT DAWN / LEMON) → `LXFOPVEFRNHR`. Tunjukkan angka/spasi dibuang, lalu Decrypt hasilnya. |
| 3:15–3:55 | Auto-Key | Kunci QUEENLY → `QNXEPVYTWTWP`; tunjukkan rincian aliran kunci (kunci + plainteks). |
| 3:55–5:15 | Extended Vigenere | Enkripsi teks (hex/Base64). Lalu mode File: unggah gambar/PDF, unduh `.enc`, dekripsi `.enc`, bandingkan hash (`sha256sum`) file asli vs hasil → identik. |
| 5:15–6:00 | Playfair | PLAYFAIR EXAMPLE → `BMODZBXDNABEKUDMUIXMMOUVIF`; tunjukkan matriks 5×5 dan digraph; jelaskan padding X. |
| 6:00–6:40 | Affine | `5,8`; coba `2,3` → notifikasi error (a tidak relatif prima dengan 26). |
| 6:40–7:30 | Hill | `3 3 2 5` (HELP→HIAT), matriks invers; coba `2 4 6 8` → error tidak ada invers; contoh 3×3 `GYBNQKURP`. |
| 7:30–8:15 | Fitur pendukung | Unggah file teks pada cipher 26 huruf, unduh hasil, riwayat proses, tombol Reset, tampilan mobile (DevTools). |
| 8:15–9:00 | Pengujian & penutup | Jalankan `python -m unittest discover -s tests -v` (40 tes OK). Ringkas hasil dan kesimpulan. |
