"""Krav: K84 i docs/02-KRAV.md, ADR-0105 och ADR-0138.
Test: tests/test_kalibrering.py och tests/test_facitsida.py.

Textlagret på en sida som kalibreringen mäter, och vilka av dess tecken
som hör till en rad som väg H läst. Ett tecken hör till raden när dess
mittpunkt ligger i radens ruta. Ligger mittpunkten i flera rutor hör
tecknet till den vars mitt är närmast i höjdled, eftersom RapidOCR:s
rutor kan gå in i raden ovanför.

Bara tecken som syns räknas, och ord av sådana tecken. Ett tecken syns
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

En rad där två tecken är tryckta ovanpå varandra, som ett sidnummer
`3 (4)` ovanpå en tabellcell, har inget facit (`overlagrad`), eftersom
ingen läsning kan skilja texterna åt, i en skannad sida lika lite som
här.
"""

from dataclasses import dataclass
from itertools import pairwise

import pdfplumber
from PIL import Image

from kommunhandlingar.konvertering import ordning, tesseract, vag_h
from kommunhandlingar.konvertering.rapid import Ruta

SKALA = 72 / tesseract.DPI
MORK = 128
ENFARGAT = 8


@dataclass(frozen=True)
class Facitsida:
    ord: list[dict]
    tecken: list[dict]
    bilder: list[Ruta]
    rutor: tuple[Ruta, ...] = ()  # väg H:s rader, i bildens pixlar


def las(sida: pdfplumber.page.Page, rutor: list[Ruta], bild: Image.Image) -> Facitsida:
    """Sidans facit, med `bild` renderad som i väg H och väg H:s rutor."""
    bilder = [(b["x0"], b["top"], b["x1"], b["bottom"]) for b in sida.images]
    synlig = sida.filter(
        lambda o: o.get("object_type") != "char" or syns(o, sida.bbox, bild)
    )
    return Facitsida(synlig.extract_words(), list(synlig.chars), bilder, tuple(rutor))


def syns(tecken: dict, sidan: Ruta, bild: Image.Image) -> bool:
    if not inom(tecken, sidan):
        return False
    if tecken["text"].isspace():
        return True
    band = bild.crop(mittbandet(tecken, sidan))
    bredd, pixlar = band.width, list(band.getdata())
    rader = [pixlar[i : i + bredd] for i in range(0, len(pixlar), bredd)]
    return 2 * sum(map(tackt, rader)) < len(rader)


def tackt(rad: list[int]) -> bool:
    return max(rad) < MORK and max(rad) - min(rad) <= ENFARGAT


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


def radens_tecken(sida: Facitsida, ruta: Ruta) -> list[dict]:
    pa_raden = (
        t for t in sida.tecken if inom(t, skalad(ruta)) and narmast(t, ruta, sida.rutor)
    )
    return sorted(pa_raden, key=lambda t: t["x0"])


def overlagrad(sida: Facitsida, ruta: Ruta) -> bool:
    """Om två av radens tecken är tryckta ovanpå varandra (`ordning.tacker`)."""
    pa_raden = {id(t) for t in radens_tecken(sida, ruta)}
    synliga = (t for t in sida.tecken if not t["text"].isspace())
    i_lage = sorted(
        ((i, t) for i, t in enumerate(synliga) if id(t) in pa_raden),
        key=lambda p: p[1]["x0"],
    )
    return any(ordning.tacker(a, b) for a, b in pairwise(i_lage))


def narmast(tecken: dict, ruta: Ruta, rutor: tuple[Ruta, ...]) -> bool:
    """Om ingen annan ruta med tecknets mittpunkt har sin mitt närmare."""
    mitt = (tecken["top"] + tecken["bottom"]) / 2
    egen = avstand(ruta, mitt)
    return all(egen <= avstand(r, mitt) for r in rutor if inom(tecken, skalad(r)))


def avstand(ruta: Ruta, y: float) -> float:
    return abs((ruta[1] + ruta[3]) / 2 * SKALA - y)


def tal_utanfor(sida: Facitsida, rutor: list[Ruta]) -> list[str]:
    """Talen i textlagrets ord utanför alla rader och bilder."""
    alla = [skalad(r) for r in rutor] + sida.bilder
    return [
        t
        for o in sida.ord
        if not any(inom(o, r) for r in alla)
        for t in vag_h.tal(o["text"])
    ]


def skalad(ruta: Ruta) -> Ruta:
    x0, y0, x1, y1 = (v * SKALA for v in ruta)
    return x0, y0, x1, y1


def ror(bild: Ruta, ruta: Ruta) -> bool:
    return (
        bild[0] < ruta[2]
        and ruta[0] < bild[2]
        and bild[1] < ruta[3]
        and ruta[1] < bild[3]
    )


def inom(o: dict, ruta: Ruta) -> bool:
    x, y = (o["x0"] + o["x1"]) / 2, (o["top"] + o["bottom"]) / 2
    return ruta[0] <= x <= ruta[2] and ruta[1] <= y <= ruta[3]
