"""Auto-Key Vigenere Cipher (26 huruf).
Aliran kunci = kunci awal + plainteks itu sendiri (dipotong sepanjang pesan)."""
from .common import ALPHABET, clean_alpha, require_alpha_key

NAME = "Auto-Key Vigenere Cipher"


def encrypt(plaintext: str, key: str) -> str:
    p = clean_alpha(plaintext)
    stream = (require_alpha_key(key) + p)[:len(p)]
    return "".join(ALPHABET[(ord(a) - 65 + ord(b) - 65) % 26] for a, b in zip(p, stream))


def decrypt(ciphertext: str, key: str) -> str:
    c = clean_alpha(ciphertext)
    stream = list(require_alpha_key(key))
    out = []
    for i, ch in enumerate(c):
        # aliran kunci ke-i sudah diketahui: kunci awal, lalu plainteks hasil dekripsi
        p = ALPHABET[(ord(ch) - ord(stream[i])) % 26]
        out.append(p)
        stream.append(p)
    return "".join(out)


def details(key: str, data_len: int, plaintext: str = "") -> dict:
    k = require_alpha_key(key)
    stream = (k + plaintext)[:data_len]
    return {"Kunci awal": k, "Aliran kunci (kunci + plainteks)": stream[:80] + ("…" if data_len > 80 else "")}
