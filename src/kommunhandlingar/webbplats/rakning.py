"""Krav: K7, K14, K73 och K114 i docs/02-KRAV.md, ADR-0137.
Test: tests/test_webbplats.py."""

from collections import Counter
from dataclasses import dataclass
from datetime import date

from kommunhandlingar.frontmatter import lista
from kommunhandlingar.kandidat import TYPORDNING, UTAN_DATUM
from kommunhandlingar.konfiguration import Kommun, Organ
from kommunhandlingar.konvertering.kvalitet import KVALITETER
from kommunhandlingar.webbplats.luckor import Lucka, luckor, tomma_ar


@dataclass(frozen=True)
class Organrad:
    id: str
    namn: str
    sammantraden: int
    typer: Counter
    kvaliteter: Counter
    sidor: Counter
    obekraftade_sidor: int
    luckor: list[Lucka]
    tomma_ar: list[str]

    @property
    def dokument(self) -> int:
        return self.typer.total()


def okanda(dokument: dict[str, str], kommun: Kommun) -> list[str]:
    tillatna = {
        "organ": {organ.id for organ in kommun.organ},
        "typ": set(TYPORDNING),
        "kvalitet": set(KVALITETER),
    }
    return [
        f"{falt} {dokument[falt]!r}"
        for falt, varden in tillatna.items()
        if dokument[falt] not in varden
    ]


def rakna(kommun: Kommun, dokument: list[dict[str, str]], idag: date) -> list[Organrad]:
    return [
        organrad(organ, [d for d in dokument if d["organ"] == organ.id], idag)
        for organ in kommun.organ
    ]


def organrad(organ: Organ, dokument: list[dict[str, str]], idag: date) -> Organrad:
    moten = sammantraden(dokument)
    return Organrad(
        organ.id,
        organ.namn[0],
        len({(d["datum"], d["lopnr"]) for d in moten}),
        Counter(d["typ"] for d in dokument),
        Counter(d["kvalitet"] for d in dokument),
        Counter(k for d in dokument for k in lista(d["kvalitet_per_sida"])),
        sum(len(lista(d["tal_obekraftade"])) for d in dokument),
        luckor(moten, idag),
        tomma_ar(dokument),
    )


def sammantraden(dokument: list[dict[str, str]]) -> list[dict[str, str]]:
    """Ett samlingsmötes fil utan datum står under mötets datum i källan,
    men det är inget sammanträde och ger inga luckor (ADR-0137)."""
    return [d for d in dokument if d["fel"] != UTAN_DATUM]
