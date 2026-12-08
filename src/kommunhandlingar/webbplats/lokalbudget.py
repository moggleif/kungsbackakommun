"""Krav: K117 i docs/02-KRAV.md, ADR-0140. Test: tests/test_lokalbehov_kommunen.py.

Läser budgetfilen för nya lokaler, `lokalbudget/<kommun>.csv`: en rad per
post och planår med beloppet i miljoner kronor och en sida i ett dokument
i poolen som källa. Posten, planåret och beloppet prövas mot källans
sidor, beloppet som ett helt tal; att beloppet hör till posten och
planåret går inte att pröva utan tabellens kolumner. Budgetens år är
källans datum (docs/03-ARKITEKTUR.md#lokalbehoven-för-hela-kommunen).
"""

import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.sidmarkor import sidorna
from kommunhandlingar.webbplats import radfil
from kommunhandlingar.webbplats.kallprov import (
    KALLA,
    Sidlasare,
    jamforbar,
    provbar,
    sidnummer,
)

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

    # Källans sammanträde.
    @property
    def budget(self) -> str:
        return self.kalla.split("/")[2]


def las(fil: Path, kommun: Kommun, data: Path) -> list[Budgetpost]:
    organen, sidtext = radfil.organen(kommun), Sidlasare(data)
    tolka_unik = radfil.unika(
        lambda rad: tolka(rad, organen, sidtext),
        lambda p: (p.post, p.planar, p.budget),
        "posten och planåret står redan för samma sammanträde",
    )
    return radfil.las(fil, KOLUMNER, tolka_unik)


def tolka(rad: list[str], organen: set[str], sidtext: Sidlasare) -> Budgetpost:
    post = Budgetpost(rad[0], radfil.ar(rad[1]), *rad[2:])
    kontrollera(post)
    radfil.i_kommunfilen(post.organ, organen)
    prova_sidan(post, sidtext(post.kalla, post.organ))
    prova_beloppet(post, ordagrann(sidtext.data, post.kalla))
    return post


def kontrollera(post: Budgetpost) -> None:
    if not post.post:
        raise ValueError("posten får inte vara tom")
    if not BELOPP.fullmatch(post.mnkr):
        raise ValueError(f"beloppet {post.mnkr!r} är inte ett tal")
    radfil.tolkad(post.tolkad)


def prova_sidan(post: Budgetpost, sidan: str) -> None:
    for falt, varde in (("posten", post.post), ("planåret", str(post.planar))):
        if provbar(varde) not in sidan:
            raise ValueError(f"{falt} står inte på {post.kalla}")


# Beloppet står som ett eget tal, inte som en del av ett annat.
def prova_beloppet(post: Budgetpost, sidan: str) -> None:
    if not re.search(rf"(?<![\d,]){re.escape(post.mnkr)}(?!,?\d)", sidan):
        raise ValueError(f"beloppet står inte på {post.kalla}")


# Källans sidor med mellanrummen kvar, så att ett tal går att skilja från
# talen bredvid. Sidlasare har redan prövat att sidorna finns.
def ordagrann(data: Path, kalla: str) -> str:
    traff = KALLA.fullmatch(kalla)
    dokumentet = ordagranna_sidor(data / traff["dokument"])
    return " ".join(dokumentet[n] for n in sidnummer(traff))


@cache
def ordagranna_sidor(fil: Path) -> dict[str, str]:
    return {nr: jamforbar(text) for nr, text in sidorna(fil.read_text("utf-8")).items()}
