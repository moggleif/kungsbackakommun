"""Krav: K84 i docs/02-KRAV.md och ADR-0138. Test: tests/test_synligt.py.

Vilka av textlagrets tecken som syns i sidbilden som väg H läser. Ett tecken syns
inte när det står utanför sidan, eller när minst hälften av
pixelraderna i mittbandet av dess ruta, den mellersta hälften i höjdled,
är enfärgat mörka i sidbilden: ingen pixel ljusare än 128, och högst 8
gråtoner mellan den ljusaste och den mörkaste. En PDF ur ett uppslag
kan ha grannsidans sidnummer till vänster om sidan, och en överstrykning
med en tjock penna lämnar texten kvar i textlagret under sig, ibland
med siffrornas nedre halva synlig under pennan. Ett tunt streck genom
texten täcker färre rader och räknas inte. Ett tecken vars ruta är ljus
räknas, eftersom en upphöjd siffra kan stå ovanför sin ruta, och vit
text på mörk botten har ljusa pixlar. Mörk text på en nästan lika mörk
stapel i ett diagram räknas också, eftersom den syns i färg. Ett
blanksteg räknas alltid, eftersom mellanrummen hör till raden.
Sidan är dess CropBox, den del som renderas.
"""

import pdfplumber
from PIL import Image

from kommunhandlingar.konvertering import tesseract
from kommunhandlingar.konvertering.rapid import Ruta

SKALA = 72 / tesseract.DPI
MORK = 128
ENFARGAT = 8


def syns(tecken: dict, sidan: Ruta, bild: Image.Image) -> bool:
    if not inom(tecken, sidan):
        return False
    if tecken["text"].isspace():
        return True
    band = bild.crop(mittbandet(tecken, sidan))
    rader = [band.crop((0, y, band.width, y + 1)) for y in range(band.height)]
    return 2 * sum(tackt(r.getextrema()) for r in rader) < len(rader)


def tackt(rad: tuple[int, int]) -> bool:
    morkast, ljusast = rad
    return ljusast < MORK and ljusast - morkast <= ENFARGAT


def yta(sida: pdfplumber.page.Page) -> Ruta:
    """Sidans CropBox, den del som renderas, i tecknens koordinater."""
    x0, y0, x1, y1 = sida.cropbox
    mx0, _, _, my1 = sida.mediabox
    return x0 - mx0, my1 - y1, x1 - mx0, my1 - y0


def mittbandet(tecken: dict, sidan: Ruta) -> tuple[int, int, int, int]:
    """Den mellersta hälften av tecknets ruta i sidbildens pixlar, minst en
    pixel stor."""
    kvart = (tecken["bottom"] - tecken["top"]) / 4
    x0, y0, x1, y1 = (
        round(v / SKALA)
        for v in (
            tecken["x0"] - sidan[0],
            tecken["top"] + kvart - sidan[1],
            tecken["x1"] - sidan[0],
            tecken["bottom"] - kvart - sidan[1],
        )
    )
    return x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)


def inom(o: dict, ruta: Ruta) -> bool:
    x, y = (o["x0"] + o["x1"]) / 2, (o["top"] + o["bottom"]) / 2
    return ruta[0] <= x <= ruta[2] and ruta[1] <= y <= ruta[3]
