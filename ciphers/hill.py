"""Hill Cipher (26 huruf), matriks kunci n x n (2 <= n <= 6).
Kunci dapat berupa n*n bilangan (dipisah spasi/koma) atau n*n huruf (diisi per baris).
Padding 'X' ditambahkan bila panjang pesan bukan kelipatan n."""
import re
from math import gcd, isqrt

from .common import ALPHABET, CipherError, clean_alpha, mod_inverse

NAME = "Hill Cipher"
MIN_N, MAX_N = 2, 6
PAD = "X"


def parse_key(key: str) -> list:
    tokens = [t for t in re.split(r"[\s,;]+", key.strip()) if t]
    if not tokens:
        raise CipherError("Kunci Hill tidak boleh kosong.")
    if all(re.fullmatch(r"-?\d+", t) for t in tokens):
        values = [int(t) % 26 for t in tokens]
    else:
        letters = clean_alpha(key)
        if re.search(r"\d", key):
            raise CipherError("Kunci Hill harus berisi semua angka atau semua huruf, tidak campuran.")
        values = [ord(c) - 65 for c in letters]
    n = isqrt(len(values))
    if n * n != len(values) or not MIN_N <= n <= MAX_N:
        raise CipherError(f"Kunci harus membentuk matriks persegi n×n dengan {MIN_N} ≤ n ≤ {MAX_N} "
                          f"(jumlah elemen n²: 4, 9, 16, ...). Jumlah elemen saat ini: {len(values)}.")
    return [values[i * n:(i + 1) * n] for i in range(n)]


def _minor(m, i, j):
    return [row[:j] + row[j + 1:] for k, row in enumerate(m) if k != i]


def determinant(m) -> int:
    if len(m) == 1:
        return m[0][0]
    return sum((-1) ** j * m[0][j] * determinant(_minor(m, 0, j)) for j in range(len(m)))


def inverse_matrix(m) -> list:
    """Invers matriks modulo 26 memakai adjugate: K^-1 = det^-1 * adj(K)."""
    n = len(m)
    det = determinant(m) % 26
    if gcd(det, 26) != 1:
        raise CipherError(f"Matriks kunci tidak memiliki invers modulo 26 (det = {det}, "
                          "harus relatif prima dengan 26). Gunakan matriks kunci lain.")
    inv_det = mod_inverse(det)
    return [[(inv_det * (-1) ** (i + j) * determinant(_minor(m, j, i))) % 26 for j in range(n)]
            for i in range(n)]


def _apply(text: str, matrix) -> str:
    n = len(matrix)
    out = []
    for i in range(0, len(text), n):
        block = [ord(c) - 65 for c in text[i:i + n]]
        for row in matrix:
            out.append(ALPHABET[sum(r * b for r, b in zip(row, block)) % 26])
    return "".join(out)


def encrypt(plaintext: str, key: str) -> str:
    m = parse_key(key)
    inverse_matrix(m)  # validasi invers sebelum memproses
    p = clean_alpha(plaintext)
    p += PAD * (-len(p) % len(m))
    return _apply(p, m)


def decrypt(ciphertext: str, key: str) -> str:
    m = parse_key(key)
    inv = inverse_matrix(m)
    c = clean_alpha(ciphertext)
    if len(c) % len(m):
        raise CipherError(f"Panjang cipherteks ({len(c)}) harus kelipatan ukuran matriks ({len(m)}).")
    return _apply(c, inv)


def details(key: str) -> dict:
    m = parse_key(key)
    inv = inverse_matrix(m)
    fmt = lambda mat: "\n".join(" ".join(f"{v:2d}" for v in row) for row in mat)
    return {"Ukuran matriks": f"{len(m)}×{len(m)}", "Matriks kunci K": fmt(m),
            "det(K) mod 26": str(determinant(m) % 26), "Invers K⁻¹ mod 26": fmt(inv)}
