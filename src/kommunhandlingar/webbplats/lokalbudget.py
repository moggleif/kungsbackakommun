"""Krav: K117 i docs/02-KRAV.md, ADR-0140. Test: tests/test_lokalbehov_kommunen.py.

Läser budgetfilen för nya lokaler, `lokalbudget/<kommun>.csv`: en rad per
post och planår med beloppet i miljoner kronor och en sida i ett dokument
i poolen som källa. Posten, planåret och beloppet prövas mot källans
sidor. Budgetens år är källans datum
(docs/03-ARKITEKTUR.md#lokalbehoven-för-hela-kommunen).
"""

import re
from dataclasses import dataclass
from pathlib import Path

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats import radfil
from kommunhandlingar.webbplats.kallprov import Sidlasare, provbar

KOLUMNER = ["post", "planar", "mnkr", "kalla", "tolkad"]
# Ett belopp som källan skriver det, som `1 098` eller `51,3`.
BELOPP = re.compile(r"-?\d{1,3}( \d{3})*(,\d+)?")


@dataclass(frozen=True)
class Budgetpost:
    post: str
    planar: int
    mnkr: str
    kalla: str
    tolkad: str

    @property
    def organ(self) -> str:
        return self.kalla.split("/", 1)[0]

    # Budgetens datum, källans sammanträde.
    @property
    def budget(self) -> str:
        return self.kalla.split("/")[2]


def las(fil: Path, kommun: Kommun, data: Path) -> list[Budgetpost]:
    organen, sidtext = radfil.organen(kommun), Sidlasare(data)
    tolka_unik = radfil.unika(
        lambda rad: tolka(rad, organen, sidtext),
        lambda p: (p.post, p.planar, p.kalla.split("#")[0]),
        "posten och planåret står redan ur samma dokument",
    )
    return radfil.las(fil, KOLUMNER, tolka_unik)


def tolka(rad: list[str], organen: set[str], sidtext: Sidlasare) -> Budgetpost:
    post = Budgetpost(rad[0], radfil.ar(rad[1]), *rad[2:])
    kontrollera(post)
    radfil.i_kommunfilen(post.organ, organen)
    prova_sidan(post, sidtext(post.kalla, post.organ))
    return post


def kontrollera(post: Budgetpost) -> None:
    if not post.post:
        raise ValueError("posten får inte vara tom")
    if not BELOPP.fullmatch(post.mnkr):
        raise ValueError(f"beloppet {post.mnkr!r} är inte ett tal")
    radfil.tolkad(post.tolkad)


def prova_sidan(post: Budgetpost, sidan: str) -> None:
    falten = (("posten", post.post), ("planåret", str(post.planar)))
    for falt, varde in (*falten, ("beloppet", post.mnkr)):
        if provbar(varde) not in sidan:
            raise ValueError(f"{falt} står inte på {post.kalla}")
