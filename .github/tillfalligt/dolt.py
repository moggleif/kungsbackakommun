import sys
import urllib.request

import pdfplumber

URLER = [
    "https://web.archive.org/web/20170722080525id_/http://www.kungsbacka.se/Global/Kommun%20och%20politik/Dokument/M%c3%b6ten,%20handlingar%20och%20protokoll/Byggnadsn%c3%a4mnden/Dagordning/2017/BN%20kallelse%202017-05-11-Webb.pdf",
    "https://web.archive.org/web/20170722074637id_/http://www.kungsbacka.se/Global/Kommun%20och%20politik/Dokument/M%c3%b6ten,%20handlingar%20och%20protokoll/Byggnadsn%c3%a4mnden/Protokoll/2017/BN%20protokoll%202017-05-11%20-%20Webb.pdf",
    "https://web.archive.org/web/20170721232718id_/http://www.kungsbacka.se/Global/Kommun%20och%20politik/Dokument/M%c3%b6ten,%20handlingar%20och%20protokoll/Kultur%20och%20Turism/Handlingar/2017/KT%20170419_%c3%a4rendehandlingar.pdf",
]
DPI = 300
SKALA = 72 / DPI

import time
for dok, URL in enumerate(URLER):
  time.sleep(5)
  print("DOKUMENT", dok)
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
