"""Krav: K123 i docs/02-KRAV.md, ADR-0147. Test: tests/test_inspelningar.py.

Läser `inspelningar/<kommun>.csv` och stoppar bygget med raden när den inte
går ihop med kommunfilen och poolen (docs/03-ARKITEKTUR.md#inspelningarna).
"""

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats import radfil

KOLUMNER = ["organ", "datum", "plattform", "adress", "langd", "textning", "kalla"]
# Plattformens id i filen och namnet sidan visar.
PLATTFORMAR = {"youtube": "YouTube", "mediaflow": "Mediaflow"}


@dataclass(frozen=True)
class Inspelning:
    organ: str
    datum: str
    plattform: str
    adress: str
    # Sändningens längd i hela sekunder, eller tomt.
    langd: str
    textning: str
    kalla: str


def las(fil: Path, kommun: Kommun, data: Path) -> list[Inspelning]:
    organ = radfil.organen(kommun)
    tolka_unik = radfil.unika(
        lambda rad: tolka(rad, organ, data),
        lambda i: (i.organ, i.datum),
        "sammanträdet har redan en inspelning",
    )
    return radfil.las(fil, KOLUMNER, tolka_unik)


def tolka(rad: list[str], organ: set[str], data: Path) -> Inspelning:
    i = Inspelning(*rad)
    radfil.i_kommunfilen(i.organ, organ)
    i_poolen(i, data)
    if i.plattform not in PLATTFORMAR:
        raise ValueError(f"plattformen {i.plattform!r} är okänd")
    adresserna(i)
    if i.langd and not i.langd.isdigit():
        raise ValueError(f"längden {i.langd!r} är inte hela sekunder")
    return i


# Sammanträdets mapp är <organ>/<år>/<datum>/ (ADR-0003).
def i_poolen(i: Inspelning, data: Path) -> None:
    giltigt(i.datum)
    if not (data / i.organ / i.datum[:4] / i.datum).is_dir():
        raise ValueError(f"sammanträdet {i.organ} {i.datum} har ingen mapp i poolen")


def giltigt(datum: str) -> None:
    try:
        ratt = date.fromisoformat(datum).isoformat() == datum
    except ValueError:
        ratt = False
    if not ratt:
        raise ValueError(f"datumet {datum!r} är inte ÅÅÅÅ-MM-DD")


def adresserna(i: Inspelning) -> None:
    if not (i.adress.startswith("https://") and i.kalla.startswith("https://")):
        raise ValueError("adressen och källan ska börja med https://")
    if i.textning and not i.textning.startswith("https://"):
        raise ValueError("textningen ska vara tom eller börja med https://")
