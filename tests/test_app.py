"""Pengujian integrasi Flask: input teks, unggah file, biner, validasi, dan unduhan."""
import io
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pathlib import Path

from app import create_app


class TestApp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        up, out = Path(self.tmp.name, "up"), Path(self.tmp.name, "out")
        self.app = create_app(up, out)
        self.c = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def post(self, **kw):
        return self.c.post("/api/process", data=kw, content_type="multipart/form-data")

    def test_pages(self):
        for url in ["/", "/cipher/vigenere", "/cipher/autokey", "/cipher/extended",
                    "/cipher/playfair", "/cipher/affine", "/cipher/hill"]:
            self.assertEqual(self.c.get(url).status_code, 200, url)
        self.assertEqual(self.c.get("/cipher/nope").status_code, 404)

    def test_text_roundtrip_all_26_letter(self):
        keys = {"vigenere": "LEMON", "autokey": "QUEENLY", "playfair": "MONARCHY",
                "affine": "5,8", "hill": "3 3 2 5"}
        for algo, key in keys.items():
            enc = self.post(algorithm=algo, mode="encrypt", key=key, text="Meet me at 9 pm, OK?").get_json()
            self.assertTrue(enc["ok"], algo)
            dec = self.post(algorithm=algo, mode="decrypt", key=key, text=enc["output"]).get_json()
            self.assertTrue(dec["ok"], algo)
            self.assertEqual(dec["output"], "MEETMEATPMOK", algo)

    def test_error_responses(self):
        r = self.post(algorithm="affine", mode="encrypt", key="2,3", text="abc")
        self.assertEqual(r.status_code, 400)
        self.assertFalse(r.get_json()["ok"])
        self.assertEqual(self.post(algorithm="hill", mode="encrypt", key="2 4 6 8", text="abc").status_code, 400)
        self.assertEqual(self.post(algorithm="vigenere", mode="encrypt", key="", text="abc").status_code, 400)
        self.assertEqual(self.post(algorithm="vigenere", mode="encrypt", key="k", text="").status_code, 400)
        self.assertEqual(self.post(algorithm="vigenere", mode="encrypt", key="k", text="123 !!").status_code, 400)
        self.assertEqual(self.post(algorithm="xx", mode="encrypt", key="k", text="a").status_code, 400)

    def test_binary_file_roundtrip_extended(self):
        rnd = random.Random(1)
        original = bytes(rnd.randrange(256) for _ in range(20000)) + bytes(range(256))
        enc = self.post(algorithm="extended", mode="encrypt", key="Kunci#Rahasia",
                        file=(io.BytesIO(original), "gambar.bin")).get_json()
        self.assertTrue(enc["ok"])
        enc_bytes = self.c.get(enc["download_url"]).data
        self.assertEqual(len(enc_bytes), len(original))
        self.assertNotEqual(enc_bytes, original)
        dec = self.post(algorithm="extended", mode="decrypt", key="Kunci#Rahasia",
                        file=(io.BytesIO(enc_bytes), enc["filename"])).get_json()
        self.assertTrue(dec["ok"])
        self.assertEqual(dec["filename"], "gambar.bin")
        self.assertEqual(self.c.get(dec["download_url"]).data, original)

    def test_extended_text_hex_roundtrip(self):
        enc = self.post(algorithm="extended", mode="encrypt", key="Minang#26", text="Halo Padang, 2026! ñ 你好").get_json()
        hexdata = enc["output_hex"]
        dec = self.post(algorithm="extended", mode="decrypt", key="Minang#26", text=hexdata,
                        input_format="hex").get_json()
        self.assertEqual(dec["output"], "Halo Padang, 2026! ñ 你好")
        dec64 = self.post(algorithm="extended", mode="decrypt", key="Minang#26", text=enc["output_base64"],
                          input_format="base64").get_json()
        self.assertEqual(dec64["output"], "Halo Padang, 2026! ñ 你好")
        bad = self.post(algorithm="extended", mode="decrypt", key="Minang#26", text="zz", input_format="hex")
        self.assertEqual(bad.status_code, 400)

    def test_text_file_upload_26_letters(self):
        enc = self.post(algorithm="vigenere", mode="encrypt", key="PADANG",
                        file=(io.BytesIO(b"Belajar kriptografi di UNP 2026!"), "pesan.txt")).get_json()
        self.assertEqual(enc["output"], "QEOAWGGKUICZDGUASOSIXNC")
        self.assertEqual(self.c.get(enc["download_url"]).data, b"QEOAWGGKUICZDGUASOSIXNC")

    def test_download_invalid_and_reset(self):
        self.assertEqual(self.c.get("/download/../../etc/passwd").status_code, 404)
        self.assertEqual(self.c.get("/download/" + "0" * 32).status_code, 404)
        enc = self.post(algorithm="vigenere", mode="encrypt", key="K", text="abc").get_json()
        self.c.post("/api/reset", json={"file_id": enc["file_id"]})
        self.assertEqual(self.c.get(enc["download_url"]).status_code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
