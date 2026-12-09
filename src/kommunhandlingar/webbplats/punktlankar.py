"""Krav: K118 och K121 i docs/02-KRAV.md, ADR-0141 och ADR-0144.
Test: tests/test_sammantradets_kopplingar.py.

Länkarna från en punkt till punkten på ett annat sammanträdes sida, där
paragrafen är punktens beslut, och vad länkarna utgår från (`Lankar`).
Länkarna till handlingarna och protokollen står i `punktkort.py`. Ett
förslag som hänvisar till en paragraf med datum och nummer,
`KS 2026-08-25, § 188`, länkar dit när paragrafen finns i punktens
historik.
"""

import re
from dataclasses import dataclass
from html import escape

# En paragraf i ett protokoll, `(fil, paragraf)`, som i paragrafindexet.
Paragrafnyckel = tuple[str, int]
HANVISNING = re.compile(r"(\d{4}-\d{2}-\d{2}),? ?§ ?(\d+)")


@dataclass(frozen=True)
class Lankar:
    # Från sidan till webbplatsens rot.
    rot: str
    # Handlingarnas sida, från webbplatsens rot; tomt utan handlingar.
    handlingar: str
    organnamn: dict[str, str]
    # Punkten på sitt sammanträdes sida, från webbplatsens rot, för varje
    # paragraf som är beslutet för en enda punkt.
    adresser: dict[Paragrafnyckel, str]


def nyckel(p: dict) -> Paragrafnyckel:
    return p["fil"], p["paragraf"]


def punktens(p: dict, lankar: Lankar) -> str:
    adress = lankar.adresser.get(nyckel(p))
    if not adress:
        return ""
    nummer = adress.rpartition("#punkt-")[2]
    return f' <small><a href="{escape(lankar.rot + adress)}">punkt {nummer}</a></small>'


# Länken från ett steg på ett kort till punkten vars beslut steget är (K121).
def stegets_punkt(adress: str) -> str:
    nummer = adress.rpartition("#punkt-")[2]
    return f', <a href="{escape(adress)}">punkt {nummer} på sammanträdets sida</a>'


# Texten med varje hänvisning till en paragraf i historiken som länk,
# till punkten om paragrafen är en punkts beslut och annars till protokollet.
# Har två organ samma datum och paragraf länkas hänvisningen inte, eftersom
# organet inte läses.
def med_hanvisningar(text: str, historik: list[dict], lankar: Lankar) -> str:
    delar, slut = [], 0
    for traff in HANVISNING.finditer(text):
        if adress := hanvisad(traff, historik, lankar):
            lank = f'<a href="{escape(adress)}">{escape(traff[0])}</a>'
            delar += [escape(text[slut : traff.start()]), lank]
            slut = traff.end()
    return "".join(delar) + escape(text[slut:])


def hanvisad(traff: re.Match, historik: list[dict], lankar: Lankar) -> str:
    datum, nummer = traff[1], int(traff[2])
    funna = [p for p in historik if (p["datum"], p["paragraf"]) == (datum, nummer)]
    if len(funna) != 1:
        return ""
    return lankar.rot + lankar.adresser.get(nyckel(funna[0]), funna[0]["sida"])
