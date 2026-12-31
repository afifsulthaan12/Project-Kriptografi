"""Extended Vigenere Cipher: bekerja pada byte (256 karakter ASCII/biner).
E: C=(P+K) mod 256,  D: P=(C-K) mod 256.  Data biner dipertahankan utuh."""
from .common import CipherError

NAME = "Extended Vigenere Cipher"


def key_bytes(key) -> bytes:
    kb = key if isinstance(key, (bytes, bytearray)) else key.encode("utf-8")
    if not kb:
        raise CipherError("Kunci tidak boleh kosong.")
    return bytes(kb)


def _shift(data: bytes, key, sign: int) -> bytes:
    k = key_bytes(key)
    n = len(k)
    return bytes((b + sign * k[i % n]) % 256 for i, b in enumerate(data))


def encrypt(data: bytes, key) -> bytes:
    return _shift(data, key, +1)


def decrypt(data: bytes, key) -> bytes:
    return _shift(data, key, -1)
