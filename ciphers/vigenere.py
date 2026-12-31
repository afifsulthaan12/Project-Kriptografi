"""Vigenere Cipher standar (26 huruf).  E: C=(P+K) mod 26,  D: P=(C-K) mod 26."""
from .common import ALPHABET, clean_alpha, require_alpha_key

NAME = "Vigenere Cipher Standar"


def _shift(text: str, key: str, sign: int) -> str:
    data = clean_alpha(text)
    k = [ord(c) - 65 for c in require_alpha_key(key)]
    return "".join(ALPHABET[(ord(c) - 65 + sign * k[i % len(k)]) % 26]
                   for i, c in enumerate(data))


def encrypt(plaintext: str, key: str) -> str:
    return _shift(plaintext, key, +1)


def decrypt(ciphertext: str, key: str) -> str:
    return _shift(ciphertext, key, -1)


def details(key: str, data_len: int) -> dict:
    k = require_alpha_key(key)
    stream = (k * (data_len // len(k) + 1))[:data_len]
    return {"Kunci (dibersihkan)": k, "Aliran kunci": stream[:80] + ("…" if data_len > 80 else "")}
