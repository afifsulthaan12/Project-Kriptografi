"""Playfair Cipher (matriks 5x5, J digabung dengan I)."""
from .common import CipherError, clean_alpha, require_alpha_key

NAME = "Playfair Cipher"
FILLER = "X"
ALT_FILLER = "Q"  # dipakai bila pasangan 'XX' perlu disisipi


def build_matrix(key: str) -> list:
    seen, letters = set(), []
    for ch in require_alpha_key(key).replace("J", "I") + "ABCDEFGHIKLMNOPQRSTUVWXYZ":
        if ch not in seen:
            seen.add(ch)
            letters.append(ch)
    return [letters[i:i + 5] for i in range(0, 25, 5)]


def _positions(matrix):
    return {ch: (r, c) for r, row in enumerate(matrix) for c, ch in enumerate(row)}


def make_digraphs(plaintext: str) -> list:
    """Bagi plainteks menjadi pasangan; huruf kembar dipisah filler, sisa ganjil diberi padding."""
    text = clean_alpha(plaintext).replace("J", "I")
    pairs, i = [], 0
    while i < len(text):
        a = text[i]
        if i + 1 < len(text) and text[i + 1] != a:
            pairs.append(a + text[i + 1])
            i += 2
        else:
            pairs.append(a + (ALT_FILLER if a == FILLER else FILLER))
            i += 1
    return pairs


def _transform(pairs: list, matrix, step: int) -> str:
    pos = _positions(matrix)
    out = []
    for pair in pairs:
        (r1, c1), (r2, c2) = pos[pair[0]], pos[pair[1]]
        if r1 == r2:
            out.append(matrix[r1][(c1 + step) % 5] + matrix[r2][(c2 + step) % 5])
        elif c1 == c2:
            out.append(matrix[(r1 + step) % 5][c1] + matrix[(r2 + step) % 5][c2])
        else:
            out.append(matrix[r1][c2] + matrix[r2][c1])
    return "".join(out)


def encrypt(plaintext: str, key: str) -> str:
    matrix = build_matrix(key)
    return _transform(make_digraphs(plaintext), matrix, +1)


def decrypt(ciphertext: str, key: str) -> str:
    matrix = build_matrix(key)
    c = clean_alpha(ciphertext).replace("J", "I")
    if len(c) % 2:
        raise CipherError("Panjang cipherteks Playfair harus genap (jumlah huruf sekarang ganjil).")
    pairs = [c[i:i + 2] for i in range(0, len(c), 2)]
    if any(p[0] == p[1] for p in pairs):
        raise CipherError("Cipherteks Playfair tidak valid: ada pasangan dengan dua huruf sama.")
    return _transform(pairs, matrix, -1)


def details(key: str, plaintext: str = "") -> dict:
    m = build_matrix(key)
    info = {"Matriks kunci 5x5": "\n".join(" ".join(r) for r in m)}
    if plaintext:
        info["Pasangan huruf (digraph)"] = " ".join(make_digraphs(plaintext))
    return info
