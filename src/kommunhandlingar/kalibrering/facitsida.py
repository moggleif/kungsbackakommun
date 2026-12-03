"""Krav: K84 i docs/02-KRAV.md, ADR-0105 och ADR-0138. Test: tests/test_kalibrering.py.

Textlagret på en sida som kalibreringen mäter, och vilka av dess tecken
som hör till en rad som väg H läst. Ett tecken hör till raden när dess
mittpunkt ligger i radens ruta. Ligger mittpunkten i flera rutor hör
tecknet till den vars mitt är närmast i höjdled, eftersom RapidOCR:s
rutor kan gå in i raden ovanför. Tecken och ord utanför sidan räknas
inte, eftersom de inte syns: en PDF ur ett uppslag kan ha grannsidans
sidnummer till vänster om sidan.
"""

from dataclasses import dataclass

import pdfplumber

from kommunhandlingar.konvertering import tesseract, vag_h
from kommunhandlingar.konvertering.rapid import Ruta

SKALA = 72 / tesseract.DPI


@dataclass(frozen=True)
class Facitsida:
    ord: list[dict]
    tecken: list[dict]
    bilder: list[Ruta]
    rutor: tuple[Ruta, ...] = ()  # väg H:s rader, i bildens pixlar


def las(sida: pdfplumber.page.Page, rutor: list[Ruta]) -> Facitsida:
    bilder = [(b["x0"], b["top"], b["x1"], b["bottom"]) for b in sida.images]
    ord_ = [o for o in sida.extract_words() if inom(o, sida.bbox)]
    tecken = [t for t in sida.chars if inom(t, sida.bbox)]
    return Facitsida(ord_, tecken, bilder, tuple(rutor))


def radens_tecken(sida: Facitsida, ruta: Ruta) -> list[dict]:
    pa_raden = (
        t for t in sida.tecken if inom(t, skalad(ruta)) and narmast(t, ruta, sida.rutor)
    )
    return sorted(pa_raden, key=lambda t: t["x0"])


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
