import sys
from contextlib import closing
import pdfplumber, pypdfium2 as pdfium
from kommunhandlingar.konvertering import ocr, radlasning, vag_h
from kommunhandlingar.kalibrering import facit, matning
pdf, nr = sys.argv[1], int(sys.argv[2])
visa = sys.argv[3] if len(sys.argv) > 3 else ""
with pdfplumber.open(pdf) as pl, closing(pdfium.PdfDocument(pdf)) as dok:
    sida_pd = dok[nr-1]
    bild = ocr.rendera(sida_pd)
    bild.save(f"ut/sida-{nr}.png")
    l = radlasning.las(bild, radlasning.tesseracts_tsv(bild))
    p = pl.pages[nr-1]
    print("mediabox", p.mediabox, "cropbox", p.cropbox, "bbox", p.bbox, "bild", bild.size)
    s = facit.las(p)
    print("tal_utanfor tesseract", l.tal_utanfor)
    for r in l.rader:
        f = facit.radens_tal(s, r.ruta)
        print("RAD", [round(v) for v in r.ruta], r.avgorande, "| rapid:", r.rapid, "| tess:", r.tesseract, "| facit:", f)
    alla = [facit.skalad(r) for r in l.rutor] + s.bilder
    for o in s.ord:
        if vag_h.tal(o["text"]) and not any(facit.inom(o, r) for r in alla):
            print("UTANFOR", o["text"], round(o["x0"]), round(o["top"]), round(o["x1"]), round(o["bottom"]))
            ch = [c for c in s.tecken if c["x0"]>=o["x0"]-0.1 and c["x1"]<=o["x1"]+0.1 and abs(c["top"]-o["top"])<1]
            for c in ch[:3]:
                print("   ", c["text"], c["fontname"], c["size"], c.get("non_stroking_color"), c.get("stroking_color"), c.get("text_render_mode", None) , c["matrix"])
    if visa:
        for r in l.rutor:
            if any(facit.inom(o, facit.skalad(r)) and visa in o["text"] for o in s.ord):
                print("RUTA", [round(v) for v in r], facit.radens_tal(s, r))
