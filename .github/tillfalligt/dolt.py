import sys
import urllib.request

import pdfplumber

URL = "https://web.archive.org/web/20200119055802id_/https://www.kungsbacka.se/globalassets/kommun-och-politik/dokument/moten-handlingar-och-protokoll/byggnadsnamndens-arbetsutskott/dagordning/2017/bnau-kallelse-2017-04-28-webb.pdf"
DPI = 300
SKALA = 72 / DPI

with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "kommunhandlingar"})) as r:
    open("k.pdf", "wb").write(r.read())

with pdfplumber.open("k.pdf") as pdf:
    for nr, sida in enumerate(pdf.pages, 1):
        bild = sida.to_image(resolution=DPI).original.convert("L")
        dolda = []
        for t in sida.chars:
            if t["text"].isspace():
                continue
            kvart = (t["bottom"] - t["top"]) / 4
            x0, y0, x1, y1 = (round(v / SKALA) for v in (t["x0"], t["top"] + kvart, t["x1"], t["bottom"] - kvart))
            band = bild.crop((x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)))
            rader = [band.crop((0, y, band.width, y + 1)).getextrema() for y in range(band.height)]
            tackta = sum(1 for lo, hi in rader if hi < 128 and hi - lo <= 8)
            if 2 * tackta >= len(rader):
                dolda.append(t)
        rader = {}
        for t in dolda:
            rader.setdefault(round(t["top"]), []).append(t)
        for top in sorted(rader):
            text = "".join(c["text"] for c in sorted(rader[top], key=lambda c: c["x0"]))
            print(f"sida {nr} y={top}: {text}")
        print(f"sida {nr}: {len(dolda)} dolda tecken")
        for rad in sida.extract_text_lines():
            print(f"  [{nr}] {round(rad['top'])}: {rad['text']}")
sys.stdout.flush()
