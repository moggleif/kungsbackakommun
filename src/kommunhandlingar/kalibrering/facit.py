"""Krav: K84 i docs/02-KRAV.md, ADR-0105, ADR-0116 och ADR-0138.
Test: tests/test_kalibrering.py.

Facit för en rad som väg H läst på en renderad textlagersida: talen i
radens tecken (`facitsida.radens_tecken`), från vänster.
Mellan två tecken står ett mellanslag när textlagret har ett, eller när
avståndet är minst 15 % av tecknets storlek större än radens vanliga
avstånd, eftersom pdfplumbers ord ibland läser ihop det som syns
åtskilt (`2021-03-2215:33:39`) och en spärrad rad har luft mellan alla
tecken. Det vanliga avståndet räknas bara när raden har minst fyra
avstånd mellan tecken intill varandra, så att ett enda synligt mellanrum
inte blir det vanliga. Ett blanksteg som börjar inne i ett synligt
tecken är inget mellanrum, eftersom en PDF ur ett kalkylark kan lägga
cellens utfyllnad ovanpå talet, så att `730` blir `7`, blanksteg, `30`
från vänster. En rad som rör en bild på sidan har inget facit,
eftersom ett tal i bilden saknas i textlagret. Inte heller en rad med en
siffra som är vriden eller spegelvänd, eller med två tecken tryckta
ovanpå varandra (`facitsida.overlagrad`), eftersom tecknens ordning från
vänster då inte är textens (`001 6002` för `100 2006`). Andra vridna
tecken, som en stående marginaltext, hoppas över. Kursiv räknas som rak.

pdfplumber läser ihop en upphöjd siffra med ordet före, så att `118²`
blir `1182`. Därför prövas tecknen för sig: raden har ett upphöjt tecken
i textlagret när en siffra står intill närmaste synliga tecken, närmare
än en teckenstorlek, och är mindre än 85 % av det eller slutar mer än
en fjärdedel av sin storlek ovanför det. Siffran jämförs bara med
tecknet intill, eftersom en rubrik i mindre stil bredvid ett datum
(`Upprättad 2016-08-16`) inte är upphöjd.

Ett mellanslag mellan tusentalen (`1 193`) är form, inte ett skiljetecken
mellan två tal, och båda motorerna tappar det ibland. Därför jämförs
läsningen också med facit utan tusentalens mellanslag (`utan_tusental`).
"""

import re
from itertools import pairwise
from statistics import median

from kommunhandlingar.kalibrering.facitsida import (
    Facitsida,
    overlagrad,
    radens_tecken,
    ror,
    skalad,
)
from kommunhandlingar.konvertering import vag_h
from kommunhandlingar.konvertering.rapid import Ruta

MINDRE = 0.85
OVER = 0.25
MELLANRUM = 0.15
INTILL = 1.0
SNETT = 0.01
SPARRAD = 4
TUSENTAL = re.compile(r"(?<!\S)-?\d{1,3}(?: \d{3})+(?=,\d|\s|$)")


def radens_tal(sida: Facitsida, ruta: Ruta) -> list[str] | None:
    if any(ror(b, skalad(ruta)) for b in sida.bilder):
        return None
    tecken = radens_tecken(sida, ruta)
    if overlagrad(sida, ruta) or any(
        t["text"].isdigit() and not rak(t) for t in tecken
    ):
        return None
    return vag_h.tal(med_mellanrum([t for t in tecken if rak(t)]))


def utan_tusental(tal: list[str]) -> list[str]:
    """Talen med tusentalens mellanslag borttagna: `1 193` blir `1193`."""
    return TUSENTAL.sub(lambda m: m[0].replace(" ", ""), " ".join(tal)).split()


def rak(tecken: dict) -> bool:
    a, b, _, d, _, _ = tecken["matrix"]
    return a > 0 and d > 0 and abs(b) <= SNETT * a


def med_mellanrum(tecken: list[dict]) -> str:
    synliga = [t for t in tecken if not t["text"].isspace()]
    avstand = [b["x0"] - a["x1"] for a, b in pairwise(synliga) if intill(a, b)]
    vanligt = max(0, median(avstand)) if len(avstand) >= SPARRAD else 0
    raden = [t for t in tecken if not borjar_i_ett_tecken(t, synliga)]
    text = [raden[0]["text"]] if raden else []
    for fore, t in pairwise(raden):
        if t["x0"] - fore["x1"] - vanligt >= MELLANRUM * t["size"]:
            text.append(" ")
        text.append(t["text"])
    return "".join(" " if t.isspace() else t for t in text)


def borjar_i_ett_tecken(blanksteg: dict, synliga: list[dict]) -> bool:
    x = blanksteg["x0"]
    return blanksteg["text"].isspace() and any(s["x0"] < x < s["x1"] for s in synliga)


def har_upphojt(sida: Facitsida, ruta: Ruta) -> bool:
    synliga = [t for t in radens_tecken(sida, ruta) if not t["text"].isspace()]
    return any(
        upphojd(a, b) or upphojd(b, a) for a, b in pairwise(synliga) if intill(a, b)
    )


def intill(a: dict, b: dict) -> bool:
    return b["x0"] - a["x1"] < INTILL * max(a["size"], b["size"])


def upphojd(siffra: dict, granne: dict) -> bool:
    return siffra["text"].isdigit() and (
        siffra["size"] < MINDRE * granne["size"]
        or siffra["bottom"] < granne["bottom"] - OVER * siffra["size"]
    )
