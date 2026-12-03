"""Krav: K84 i docs/02-KRAV.md, ADR-0105 och ADR-0138.
Test: tests/test_kalibrering.py och tests/test_synligt.py.

Textlagret på en sida som kalibreringen mäter, och vilka av dess tecken
som hör till en rad som väg H läst. Ett tecken eller ord hör till raden
när dess mitt i sidled ligger i radens ruta och minst en tredjedel av
dess höjd ligger i rutan (`pa_raden`), eftersom pdfplumber räknar
tecknens ruta ur typsnittets mått, och i en del typsnitt ritas tecknet
ovanför den. Hör ett tecken till flera rutor hör det till den vars mitt
är närmast i höjdled, eftersom RapidOCR:s rutor kan gå in i raden
ovanför.

Bara tecken som syns räknas (`synligt`), och ord av sådana tecken.

En rad där två tecken är tryckta ovanpå varandra, som ett sidnummer
`3 (4)` ovanpå en tabellcell, har inget facit (`overlagrad`), eftersom
ingen läsning kan skilja texterna åt, i en skannad sida lika lite som
här.
"""

from dataclasses import dataclass
from itertools import pairwise

import pdfplumber
from PIL import Image

from kommunhandlingar.kalibrering import synligt
from kommunhandlingar.kalibrering.synligt import inom
from kommunhandlingar.konvertering import ordning, vag_h
from kommunhandlingar.konvertering.rapid import Ruta

SKALA = synligt.SKALA


@dataclass(frozen=True)
class Facitsida:
    ord: list[dict]
    tecken: list[dict]
    bilder: list[Ruta]
    rutor: tuple[Ruta, ...]  # väg H:s rader, i bildens pixlar


def las(sida: pdfplumber.page.Page, rutor: list[Ruta], bild: Image.Image) -> Facitsida:
    """Sidans facit, med `bild` renderad som i väg H och väg H:s rutor."""
    bilder = [(b["x0"], b["top"], b["x1"], b["bottom"]) for b in sida.images]
    yta = synligt.yta(sida)
    synlig = sida.filter(
        lambda o: o.get("object_type") != "char" or synligt.syns(o, yta, bild)
    )
    return Facitsida(synlig.extract_words(), list(synlig.chars), bilder, tuple(rutor))


def radens_tecken(sida: Facitsida, ruta: Ruta) -> list[dict]:
    radens = (
        t
        for t in sida.tecken
        if pa_raden(t, skalad(ruta)) and narmast(t, ruta, sida.rutor)
    )
    return sorted(radens, key=lambda t: t["x0"])


def overlagrad(sida: Facitsida, ruta: Ruta) -> bool:
    """Om två av radens tecken är tryckta ovanpå varandra (`ordning.tacker`)."""
    radens = {id(t) for t in radens_tecken(sida, ruta)}
    synliga = (t for t in sida.tecken if not t["text"].isspace())
    i_lage = sorted(
        ((i, t) for i, t in enumerate(synliga) if id(t) in radens),
        key=lambda p: p[1]["x0"],
    )
    return any(ordning.tacker(a, b) for a, b in pairwise(i_lage))


def narmast(tecken: dict, ruta: Ruta, rutor: tuple[Ruta, ...]) -> bool:
    """Om ingen annan ruta med tecknets mittpunkt har sin mitt närmare."""
    mitt = (tecken["top"] + tecken["bottom"]) / 2
    egen = avstand(ruta, mitt)
    return all(egen <= avstand(r, mitt) for r in rutor if pa_raden(tecken, skalad(r)))


def pa_raden(o: dict, ruta: Ruta) -> bool:
    x = (o["x0"] + o["x1"]) / 2
    inne = min(o["bottom"], ruta[3]) - max(o["top"], ruta[1])
    return ruta[0] <= x <= ruta[2] and 3 * inne >= o["bottom"] - o["top"]


def avstand(ruta: Ruta, y: float) -> float:
    return abs((ruta[1] + ruta[3]) / 2 * SKALA - y)


def tal_utanfor(sida: Facitsida, rutor: list[Ruta]) -> list[str]:
    """Talen i textlagrets ord utanför alla rader och bilder."""
    raderna = [skalad(r) for r in rutor]
    return [
        t
        for o in sida.ord
        if not any(pa_raden(o, r) for r in raderna)
        and not any(inom(o, b) for b in sida.bilder)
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
