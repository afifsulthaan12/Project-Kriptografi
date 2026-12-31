"""Membuat LAPORAN.docx: cover (cover_template.docx) + daftar isi + Bab I-V (tiap BAB mulai halaman baru).
Butuh: pandoc, python-docx.  Jalankan dari folder docs:  python build_report.py"""
import re, shutil, subprocess, zipfile
from pathlib import Path
from docx import Document

HERE = Path(__file__).resolve().parent
COVER = HERE / "cover_template.docx"
COVER_TITLE_1 = "PROJECT AKHIR KRIPTOGRAFI"
COVER_TITLE_2 = "Aplikasi Kriptografi Klasik Berbasis Web (Vigenere, Auto-Key, Extended Vigenere, Playfair, Affine, dan Hill Cipher)"

# 1) setiap Heading 1 (BAB) mulai di halaman baru
d = Document(HERE / "ref.docx")
for s in d.styles:
    if s.name.lower() == "heading 1":
        s.paragraph_format.page_break_before = True
d.save(HERE / "ref.docx")

# 2) isi laporan tanpa blok judul (diganti cover)
md = (HERE / "LAPORAN.md").read_text(encoding="utf-8")
md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
(HERE / "_body.md").write_text(md, encoding="utf-8")
subprocess.run(["pandoc", "_body.md", "-o", "_body.docx", "--reference-doc=ref.docx", "--toc", "--toc-depth=2",
                "-M", "toc-title=DAFTAR ISI", "-M", "lang=id"], cwd=HERE, check=True)

# 3) ambil isi cover dari template
with zipfile.ZipFile(COVER) as z:
    cdoc = z.read("word/document.xml").decode("utf8")
    crels = z.read("word/_rels/document.xml.rels").decode("utf8")
    logo = z.read("word/media/image1.png")
rid = re.search(r'r:embed="([^"]+)"', cdoc).group(1)
body = re.search(r"<w:body>(.*)</w:body>", cdoc, re.S).group(1)
body = re.sub(r"<w:sectPr.*?</w:sectPr>", "", body, flags=re.S)

def retext(match_text, new_first):
    global body
    paras = re.findall(r"<w:p[ >].*?</w:p>", body, re.S)
    p = next(p for p in paras if match_text in p)
    runs = list(re.finditer(r"(<w:t[^>]*>)([^<]*)(</w:t>)", p))
    q, last = p, 0
    out = []
    for i, m in enumerate(runs):
        out.append(p[last:m.start()])
        out.append(m.group(1) + (new_first if i == 0 else "") + m.group(3))
        last = m.end()
    out.append(p[last:])
    body = body.replace(p, "".join(out))

retext("TUGAS MAKALAH", COVER_TITLE_1)
retext("Prinsip", COVER_TITLE_2)
body = body.replace(f'r:embed="{rid}"', 'r:embed="rIdCoverLogo"')
body = re.sub(r'(<wp:docPr id=")\d+', r"\g<1>9001", body)
body = re.sub(r'\s(?:w14|w15|wp14):\w+="[^"]*"', "", body)
body = re.sub(r'\sw:rsid\w*="[^"]*"', "", body)
PAGEBREAK = '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'

# 4) gabungkan ke dokumen pandoc
src, out = HERE / "_body.docx", HERE / "LAPORAN.docx"
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml":
            x = data.decode("utf8")
            x = re.sub(r"(<w:body>)", lambda m: m.group(1) + body + PAGEBREAK, x, count=1)
            data = x.encode("utf8")
        elif item.filename == "word/_rels/document.xml.rels":
            x = data.decode("utf8").replace(
                "</Relationships>",
                '<Relationship Id="rIdCoverLogo" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/cover_logo.png"/></Relationships>')
            data = x.encode("utf8")
        elif item.filename == "word/settings.xml":
            x = data.decode("utf8")
            if "updateFields" not in x:
                x = re.sub(r"(<w:settings[^>]*>)", r'\1<w:updateFields w:val="true"/>', x, count=1)
            data = x.encode("utf8")
        zout.writestr(item, data)
    zout.writestr("word/media/cover_logo.png", logo)
for t in ("_body.md", "_body.docx"):
    (HERE / t).unlink(missing_ok=True)
print("OK ->", out)
