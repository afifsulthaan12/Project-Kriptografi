"""Orkestrasi proses enkripsi/dekripsi: validasi masukan, pemanggilan algoritma, penyusunan hasil."""
import base64
import binascii
import re

from ciphers import (CipherError, affine, autokey, extended_vigenere, hill,
                     playfair, vigenere)
from ciphers.common import clean_alpha

from .file_manager import FileManager, safe_name
from .registry import ALGORITHMS

TEXT_CIPHERS = {"vigenere": vigenere, "autokey": autokey, "playfair": playfair,
                "affine": affine, "hill": hill}
MAX_PREVIEW_BYTES = 4096


def _decode_text(data: bytes) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return data.decode("latin-1")


def _group(text: str, size: int = 5) -> str:
    return " ".join(text[i:i + size] for i in range(0, len(text), size))


def _hexdump(data: bytes, limit: int = MAX_PREVIEW_BYTES) -> str:
    lines = []
    for off in range(0, min(len(data), limit), 16):
        chunk = data[off:off + 16]
        hx = " ".join(f"{b:02x}" for b in chunk).ljust(47)
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"{off:08x}  {hx}  |{asc}|")
    if len(data) > limit:
        lines.append(f"... ({len(data) - limit} byte lainnya tidak ditampilkan; unduh file untuk data utuh)")
    return "\n".join(lines)


def _parse_encoded(text: str, fmt: str) -> bytes:
    try:
        if fmt == "hex":
            cleaned = re.sub(r"[\s:]|0x", "", text)
            return binascii.unhexlify(cleaned)
        if fmt == "base64":
            return base64.b64decode(re.sub(r"\s+", "", text), validate=True)
    except (binascii.Error, ValueError):
        raise CipherError(f"Teks masukan bukan format {fmt.upper()} yang valid.")
    return text.encode("utf-8")


def process(fm: FileManager, algo: str, mode: str, key: str, text: str = "",
            input_format: str = "text", upload=None) -> dict:
    """upload: tuple (filename, bytes) atau None. Melempar CipherError bila validasi gagal."""
    if algo not in ALGORITHMS:
        raise CipherError("Algoritma tidak dikenal.")
    if mode not in ("encrypt", "decrypt"):
        raise CipherError("Mode harus 'encrypt' atau 'decrypt'.")
    if not key or not key.strip():
        raise CipherError("Kunci wajib diisi.")

    source_name, raw = (upload if upload else (None, None))
    if raw is None and not text:
        raise CipherError("Masukkan teks atau unggah file terlebih dahulu.")
    if raw is not None and len(raw) == 0:
        raise CipherError("File yang diunggah kosong.")
    if upload:
        fm.save_upload(raw, source_name).unlink(missing_ok=True)  # simpan sementara lalu hapus

    result = {"algorithm": ALGORITHMS[algo]["name"], "mode": mode, "key": key,
              "source": f"File: {safe_name(source_name)}" if upload else "Teks ketikan",
              "notes": []}
    base = safe_name(source_name.rsplit(".", 1)[0], "hasil") if upload else "hasil"
    suffix = "encrypted" if mode == "encrypt" else "decrypted"

    if algo == "extended":
        _run_extended(fm, result, mode, key, text, input_format, raw, source_name, base)
    else:
        module = TEXT_CIPHERS[algo]
        src = _decode_text(raw) if raw is not None else text
        letters = clean_alpha(src)
        if not letters:
            raise CipherError("Tidak ada huruf alfabet (A–Z) pada masukan untuk diproses.")
        removed = len(src) - len(letters)
        if removed:
            result["notes"].append(f"{removed} karakter non-alfabet (angka/spasi/tanda baca/lainnya) dibuang.")
        if raw is not None and b"\x00" in raw[:1024]:
            result["notes"].append("File tampak biner: hanya huruf A–Z yang diproses. "
                                   "Gunakan Extended Vigenere untuk menjaga file biner utuh.")
        out = module.encrypt(letters, key) if mode == "encrypt" else module.decrypt(letters, key)
        plain_for_details = letters if mode == "encrypt" else out
        det = _details(algo, module, key, len(letters), plain_for_details)
        if algo == "playfair" and mode == "decrypt":
            result["notes"].append("Hasil dekripsi Playfair dapat memuat huruf 'X' sisipan/padding "
                                   "yang dibuat saat enkripsi (sifat algoritma).")
        if algo == "hill" and mode == "decrypt":
            result["notes"].append("Hasil dekripsi Hill dapat memuat padding 'X' di akhir pesan.")
        result.update(input_length=len(letters), output_length=len(out), output=out,
                      output_grouped=_group(out), details=det)
        result["file_id"] = fm.save_output(out.encode("ascii"), f"{base}_{suffix}.txt")
        result["filename"] = f"{base}_{suffix}.txt"
    return result


def _details(algo, module, key, n, plain):
    if algo == "vigenere":
        return module.details(key, n)
    if algo == "autokey":
        return module.details(key, n, plain)
    if algo == "playfair":
        return module.details(key, plain)
    return module.details(key)


def _run_extended(fm, result, mode, key, text, fmt, raw, source_name, base):
    if raw is not None:
        data = raw
    elif mode == "encrypt":
        data = text.encode("utf-8")
    else:
        data = _parse_encoded(text.strip(), fmt if fmt in ("hex", "base64") else "hex")
    kb = extended_vigenere.key_bytes(key)
    out = (extended_vigenere.encrypt(data, kb) if mode == "encrypt"
           else extended_vigenere.decrypt(data, kb))
    if mode == "encrypt":
        filename = (source_name + ".enc") if source_name else f"{base}_encrypted.bin"
    else:
        filename = (source_name[:-4] if source_name and source_name.lower().endswith(".enc")
                    else (f"{source_name}.dec" if source_name else f"{base}_decrypted.bin"))
    try:
        preview_text = out.decode("utf-8")
        is_text = all(ch.isprintable() or ch in "\n\r\t" for ch in preview_text)
    except UnicodeDecodeError:
        preview_text, is_text = "", False
    if mode == "decrypt" and is_text:
        shown = preview_text[:MAX_PREVIEW_BYTES]
    else:
        shown = _hexdump(out)
    result.update(
        input_length=len(data), output_length=len(out), output=shown,
        output_kind="text" if (mode == "decrypt" and is_text) else "hex",
        output_hex=out[:MAX_PREVIEW_BYTES].hex(),
        output_base64=base64.b64encode(out[:MAX_PREVIEW_BYTES]).decode(),
        details={"Panjang kunci": f"{len(kb)} byte", "Kunci (hex)": kb.hex(),
                 "Ukuran masukan": f"{len(data)} byte", "Ukuran keluaran": f"{len(out)} byte"})
    if len(out) > MAX_PREVIEW_BYTES:
        result["notes"].append(f"Pratinjau dibatasi {MAX_PREVIEW_BYTES} byte pertama; file unduhan memuat data lengkap.")
    result["file_id"] = fm.save_output(out, filename)
    result["filename"] = safe_name(filename, "hasil.bin")
