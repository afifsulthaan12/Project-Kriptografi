"""Mengambil screenshot otomatis (butuh: pip install playwright && playwright install chromium).
Jalankan dari folder proyek: python docs/take_screenshots.py"""
import subprocess, sys, time, tempfile, os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:5055"

CASES = [  # slug, teks, kunci (sama dengan naskah video)
    ("vigenere", "Belajar kriptografi di UNP", "PADANG"),
    ("autokey", "Project akhir kriptografi", "MERAPI"),
    ("extended", "Halo Padang, 2026!", "Minang#26"),
    ("playfair", "Hallo dunia kriptografi", "KUNCI RAHASIA"),
    ("affine", "Selamat datang di Padang", "7,3"),
    ("hill", "KRIPTO", "5 8 17 3"),
]

def run(page, slug, text, key, mode, name, enc_out=None):
    page.goto(f"{URL}/cipher/{slug}")
    if mode == "decrypt":
        page.click("label[for=mDec]")
    page.fill("#text", enc_out if mode == "decrypt" else text)
    page.fill("#key", key)
    page.click("#runBtn")
    page.wait_for_selector("#resultCard:not([hidden])")
    page.wait_for_timeout(700)
    out = page.inner_text("#output") if slug != "extended" else None
    page.screenshot(path=str(OUT / name))
    return page.evaluate("document.getElementById('output').dataset.raw"), page

def main():
    env = dict(os.environ)
    srv = subprocess.Popen([sys.executable, "-c",
        "from app import app; app.run(port=5055)"], cwd=ROOT, env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            ctx = b.new_context(viewport={"width": 1366, "height": 1300}, color_scheme="dark")
            page = ctx.new_page()
            page.goto(URL); page.wait_for_timeout(500)
            page.screenshot(path=str(OUT / "01_beranda.png"))
            for i, (slug, text, key) in enumerate(CASES, start=1):
                raw, page = run(page, slug, text, key, "encrypt", f"{slug}_enkripsi.png")
                if slug == "extended":
                    enc_hex = page.evaluate("document.getElementById('outB64').textContent")
                    enc_in = enc_hex
                    page.goto(f"{URL}/cipher/{slug}")
                    page.click("label[for=mDec]")
                    page.check("input[value=base64]", force=True)
                    page.fill("#text", enc_in); page.fill("#key", key); page.click("#runBtn")
                    page.wait_for_selector("#resultCard:not([hidden])"); page.wait_for_timeout(700)
                    page.screenshot(path=str(OUT / f"{slug}_dekripsi.png"))
                else:
                    run(page, slug, text, key, "decrypt", f"{slug}_dekripsi.png", enc_out=raw)
            # kesalahan validasi
            page.goto(f"{URL}/cipher/affine"); page.fill("#text", "Selamat datang"); page.fill("#key", "13,5")
            page.click("#runBtn"); page.wait_for_selector(".toast.err"); page.wait_for_timeout(400)
            page.screenshot(path=str(OUT / "validasi_error_affine.png"))
            # mode file (biner) pada Extended
            sample = Path(tempfile.gettempdir()) / "contoh.bin"
            sample.write_bytes(bytes(range(256)) * 4)
            page.goto(f"{URL}/cipher/extended"); page.click("[data-src=file]")
            page.set_input_files("#file", str(sample)); page.fill("#key", "Minang#26")
            page.click("#runBtn"); page.wait_for_selector("#resultCard:not([hidden])"); page.wait_for_timeout(700)
            page.screenshot(path=str(OUT / "extended_file_biner.png"))
            # mobile
            m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, color_scheme="dark")
            mp = m.new_page(); mp.goto(f"{URL}/cipher/hill")
            mp.fill("#text", "HELP"); mp.fill("#key", "3 3 2 5"); mp.click("#runBtn")
            mp.wait_for_selector("#resultCard:not([hidden])"); mp.wait_for_timeout(700)
            mp.screenshot(path=str(OUT / "mobile_hill.png"), full_page=True)
            b.close()
    finally:
        srv.terminate()

if __name__ == "__main__":
    main()
