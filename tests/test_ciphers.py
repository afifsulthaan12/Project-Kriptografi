"""Pengujian algoritma: vektor uji baku, round-trip, dan validasi kunci."""
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ciphers import (CipherError, affine, autokey, extended_vigenere, hill,
                     playfair, vigenere)

SAMPLES = ["ATTACKATDAWN", "Kriptografi itu Menyenangkan, 100%!", "HELLO WORLD",
           "The quick brown fox jumps over the lazy dog"]


class TestVigenere(unittest.TestCase):
    def test_known_vector(self):
        self.assertEqual(vigenere.encrypt("ATTACKATDAWN", "LEMON"), "LXFOPVEFRNHR")
        self.assertEqual(vigenere.decrypt("LXFOPVEFRNHR", "LEMON"), "ATTACKATDAWN")

    def test_filters_non_alpha(self):
        self.assertEqual(vigenere.encrypt("Attack at dawn 123!", "lemon"), "LXFOPVEFRNHR")

    def test_roundtrip(self):
        for s in SAMPLES:
            for k in ("KEY", "Kripto 2026", "A", "LONGERKEYTHANTHEMESSAGEITSELF"):
                self.assertEqual(vigenere.decrypt(vigenere.encrypt(s, k), k),
                                 "".join(c for c in s.upper() if c.isalpha()))

    def test_bad_key(self):
        with self.assertRaises(CipherError):
            vigenere.encrypt("ABC", "123 !")


class TestAutokey(unittest.TestCase):
    def test_known_vector(self):
        self.assertEqual(autokey.encrypt("ATTACKATDAWN", "QUEENLY"), "QNXEPVYTWTWP")
        self.assertEqual(autokey.decrypt("QNXEPVYTWTWP", "QUEENLY"), "ATTACKATDAWN")

    def test_keystream_uses_plaintext(self):
        # keystream = QUEENLY + ATTACKA..., huruf ke-8 (A) digeser oleh 'A' (plaintext ke-1)
        self.assertEqual(autokey.encrypt("AAAAAAAA", "B"), "BAAAAAAA")

    def test_roundtrip(self):
        for s in SAMPLES:
            for k in ("K", "QUEENLY", "Kripto"):
                self.assertEqual(autokey.decrypt(autokey.encrypt(s, k), k),
                                 "".join(c for c in s.upper() if c.isalpha()))


class TestExtended(unittest.TestCase):
    def test_all_byte_values(self):
        data = bytes(range(256)) * 3
        for key in ("k", "Kripto#2026", "\u00e9\u4e2d"):
            enc = extended_vigenere.encrypt(data, key)
            self.assertEqual(len(enc), len(data))
            self.assertEqual(extended_vigenere.decrypt(enc, key), data)

    def test_random_binary(self):
        rnd = random.Random(7)
        data = bytes(rnd.randrange(256) for _ in range(5000))
        enc = extended_vigenere.encrypt(data, "secret")
        self.assertNotEqual(enc, data)
        self.assertEqual(extended_vigenere.decrypt(enc, "secret"), data)

    def test_known_value(self):
        self.assertEqual(extended_vigenere.encrypt(b"\xff\x00", b"\x01\x02"), b"\x00\x02")

    def test_empty_key(self):
        with self.assertRaises(CipherError):
            extended_vigenere.encrypt(b"abc", "")


class TestPlayfair(unittest.TestCase):
    def test_known_vector(self):
        c = playfair.encrypt("Hide the gold in the tree stump", "PLAYFAIR EXAMPLE")
        self.assertEqual(c, "BMODZBXDNABEKUDMUIXMMOUVIF")
        self.assertEqual(playfair.decrypt(c, "PLAYFAIR EXAMPLE"), "HIDETHEGOLDINTHETREXESTUMP")

    def test_matrix(self):
        m = playfair.build_matrix("PLAYFAIR EXAMPLE")
        self.assertEqual(["".join(r) for r in m],
                         ["PLAYF", "IREXM", "BCDGH", "KNOQS", "TUVWZ"])

    def test_double_letters_and_odd_length(self):
        self.assertEqual(playfair.make_digraphs("BALLOON"), ["BA", "LX", "LO", "ON"])
        self.assertEqual(playfair.make_digraphs("ABC"), ["AB", "CX"])
        self.assertEqual(playfair.make_digraphs("XX"), ["XQ", "XQ"])

    def test_roundtrip_with_padding(self):
        for s in SAMPLES + ["BALLOON", "JAJA"]:
            for k in ("MONARCHY", "Kripto", "J"):
                c = playfair.encrypt(s, k)
                self.assertEqual(len(c) % 2, 0)
                p = playfair.decrypt(c, k)
                expected = "".join(ch for ch in s.upper() if ch.isalpha()).replace("J", "I")
                self.assertEqual(p.replace("X", "").replace("Q", ""),
                                 expected.replace("X", "").replace("Q", ""))

    def test_odd_ciphertext_rejected(self):
        with self.assertRaises(CipherError):
            playfair.decrypt("ABC", "KEY")


class TestAffine(unittest.TestCase):
    def test_known_vector(self):
        self.assertEqual(affine.encrypt("AFFINE CIPHER", "5,8"), "IHHWVCSWFRCP")
        self.assertEqual(affine.decrypt("IHHWVCSWFRCP", "5,8"), "AFFINECIPHER")

    def test_roundtrip_all_valid_a(self):
        for a in (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25):
            for b in (0, 1, 13, 25, 40):
                for s in SAMPLES:
                    k = f"{a},{b}"
                    self.assertEqual(affine.decrypt(affine.encrypt(s, k), k),
                                     "".join(c for c in s.upper() if c.isalpha()))

    def test_invalid_a(self):
        for a in (2, 4, 13, 26, 0):
            with self.assertRaises(CipherError):
                affine.encrypt("ABC", f"{a},3")

    def test_bad_format(self):
        for k in ("5", "a,b", "1,2,3", ""):
            with self.assertRaises(CipherError):
                affine.encrypt("ABC", k)


class TestHill(unittest.TestCase):
    def test_known_vectors(self):
        self.assertEqual(hill.encrypt("HELP", "3 3 2 5"), "HIAT")
        self.assertEqual(hill.decrypt("HIAT", "3 3 2 5"), "HELP")
        self.assertEqual(hill.encrypt("ACT", "GYBNQKURP"), "POH")
        self.assertEqual(hill.decrypt("POH", "GYBNQKURP"), "ACT")

    def test_inverse_matrix(self):
        self.assertEqual(hill.inverse_matrix([[3, 3], [2, 5]]), [[15, 17], [20, 9]])

    def test_roundtrip_with_padding(self):
        for s in SAMPLES:
            for k in ("3 3 2 5", "6 24 1 13 16 10 20 17 15", "GYBNQKURP"):
                p = "".join(c for c in s.upper() if c.isalpha())
                d = hill.decrypt(hill.encrypt(s, k), k)
                self.assertTrue(d.startswith(p))
                self.assertEqual(set(d[len(p):]), set() if len(d) == len(p) else {"X"})

    def test_4x4(self):
        k = "1 0 0 0 0 1 0 0 0 0 1 0 1 2 3 1"
        self.assertEqual(hill.decrypt(hill.encrypt("ABCDEFGH", k), k), "ABCDEFGH")

    def test_non_invertible(self):
        for k in ("2 4 6 8", "1 2 2 4"):  # det genap / det=0
            with self.assertRaises(CipherError):
                hill.encrypt("HELP", k)
        with self.assertRaises(CipherError):
            hill.encrypt("HELP", "13 0 0 1")  # det 13 tidak relatif prima dgn 26

    def test_bad_size(self):
        for k in ("1 2 3", "1 2 3 4 5", "ABC", ""):
            with self.assertRaises(CipherError):
                hill.encrypt("HELP", k)

    def test_ciphertext_length(self):
        with self.assertRaises(CipherError):
            hill.decrypt("ABC", "3 3 2 5")


class TestContohAntarmuka(unittest.TestCase):
    """Contoh yang dipakai pada screenshot laporan dan naskah video."""

    def test_vektor_contoh(self):
        cases = [
            (vigenere, "Belajar kriptografi di UNP", "PADANG", "QEOAWGGKUICZDGUASOSIXNC", "BELAJARKRIPTOGRAFIDIUNP"),
            (autokey, "Project akhir kriptografi", "MERAPI", "BVFJTKIRYQMTDRSWBFQIIUB", "PROJECTAKHIRKRIPTOGRAFI"),
            (playfair, "Hallo dunia kriptografi", "KUNCI RAHASIA", "SHFZETEKCKRUBKQMQEAHLN", "HALXLODUNIAKRIPTOGRAFI"),
            (affine, "Selamat datang di Padang", "7,3", "ZFCDJDGYDGDQTYHEDYDQT", "SELAMATDATANGDIPADANG"),
            (hill, "KRIPTO", "5 8 17 3", "ENEZZB", "KRIPTO"),
        ]
        for mod, plain, key, cipher, back in cases:
            self.assertEqual(mod.encrypt(plain, key), cipher, mod.__name__)
            self.assertEqual(mod.decrypt(cipher, key), back, mod.__name__)

    def test_extended_contoh(self):
        enc = extended_vigenere.encrypt("Halo Padang, 2026!".encode(), "Minang#26")
        self.assertEqual(enc.hex(), "95cadad08eb7849697bbd09a81a097556857")
        self.assertEqual(extended_vigenere.decrypt(enc, "Minang#26"), b"Halo Padang, 2026!")

    def test_filter_non_alfabet(self):
        self.assertEqual(vigenere.encrypt("Belajar 123 kriptografi, di UNP!", "PADANG"), "QEOAWGGKUICZDGUASOSIXNC")

    def test_autokey_aliran_kunci(self):
        # huruf ke-7 cipherteks = plainteks ke-7 (T) digeser oleh plainteks ke-1 (P): T+P = I
        self.assertEqual(autokey.encrypt("Project akhir kriptografi", "MERAPI")[6], "I")

    def test_playfair_digraf(self):
        self.assertEqual(playfair.make_digraphs("Hallo"), ["HA", "LX", "LO"])
        self.assertEqual(playfair.make_digraphs("UNP"), ["UN", "PX"])

    def test_kunci_tidak_valid(self):
        with self.assertRaises(CipherError):
            affine.encrypt("Selamat", "13,5")
        with self.assertRaises(CipherError):
            hill.encrypt("KRIPTO", "4 2 6 3")  # det = 0


if __name__ == "__main__":
    unittest.main(verbosity=2)
