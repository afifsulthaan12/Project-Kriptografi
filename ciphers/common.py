"""Utilitas bersama untuk seluruh algoritma kriptografi klasik."""
from math import gcd

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class CipherError(ValueError):
    """Kesalahan validasi kunci atau data masukan."""


def clean_alpha(text: str) -> str:
    """Ambil hanya huruf A-Z (ASCII), ubah ke huruf besar.
    Angka, spasi, dan tanda baca dibuang sesuai spesifikasi tugas."""
    return "".join(ch for ch in text.upper() if "A" <= ch <= "Z")


def mod_inverse(a: int, m: int = 26) -> int:
    """Invers perkalian a modulo m (Extended Euclid)."""
    a %= m
    if gcd(a, m) != 1:
        raise CipherError(f"{a} tidak memiliki invers modulo {m}.")
    old_r, r = a, m
    old_s, s = 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
    return old_s % m


def require_alpha_key(key: str) -> str:
    cleaned = clean_alpha(key)
    if not cleaned:
        raise CipherError("Kunci harus berisi minimal satu huruf alfabet (A-Z).")
    return cleaned
