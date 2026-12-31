"""Affine Cipher (26 huruf).  E: C=(a*P+b) mod 26,  D: P=a^-1 (C-b) mod 26.
Format kunci: dua bilangan bulat 'a,b' (a harus relatif prima dengan 26)."""
import re
from math import gcd

from .common import ALPHABET, CipherError, clean_alpha, mod_inverse

NAME = "Affine Cipher"


def parse_key(key: str):
    parts = [p for p in re.split(r"[\s,;]+", key.strip()) if p]
    if len(parts) != 2:
        raise CipherError("Kunci Affine harus berupa dua bilangan bulat: a,b (contoh: 5,8).")
    try:
        a, b = int(parts[0]), int(parts[1])
    except ValueError:
        raise CipherError("Kunci Affine harus berupa bilangan bulat: a,b (contoh: 5,8).")
    if gcd(a % 26, 26) != 1:
        raise CipherError(f"Nilai a={a} tidak relatif prima dengan 26. "
                          "Pilih a dari {1,3,5,7,9,11,15,17,19,21,23,25}.")
    return a % 26, b % 26


def encrypt(plaintext: str, key: str) -> str:
    a, b = parse_key(key)
    return "".join(ALPHABET[(a * (ord(c) - 65) + b) % 26] for c in clean_alpha(plaintext))


def decrypt(ciphertext: str, key: str) -> str:
    a, b = parse_key(key)
    inv = mod_inverse(a)
    return "".join(ALPHABET[(inv * (ord(c) - 65 - b)) % 26] for c in clean_alpha(ciphertext))


def details(key: str) -> dict:
    a, b = parse_key(key)
    return {"a": str(a), "b": str(b), "a⁻¹ mod 26": str(mod_inverse(a)),
            "Rumus enkripsi": f"C = ({a}·P + {b}) mod 26",
            "Rumus dekripsi": f"P = {mod_inverse(a)}·(C − {b}) mod 26"}
