import sys
from contextlib import closing
import pdfplumber, pypdfium2 as pdfium
from kommunhandlingar.kalibrering import matning, rapport
for arg in sys.argv[1:]:
    pdf, nr = arg.rsplit(":", 1)
    with pdfplumber.open(pdf) as pl, closing(pdfium.PdfDocument(pdf)) as dok:
        s = matning.mat(dok, pl, int(nr))
    falska = [r for r in s.rader if r.utfall in rapport.FALSKA]
    print(pdf.split("/")[-1][:60], nr, "bekräftad" if s.bekraftad else "obekräftad", "falska:", falska if s.bekraftad else "-", [ (r.utfall, r.hur, r.rapid[:30]) for r in s.rader if r.utfall in rapport.FALSKA or r.hur=="bokstav-vid-siffra" and "/s" in r.rapid])
