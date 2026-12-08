"""Krav: K54 och K118 i docs/02-KRAV.md, ADR-0078 och ADR-0141.
Test: tests/test_sammantradessida.py.

Bygget av sammanträdenas sidor: kommunens paragrafer och kort per
diarienummer, och för varje sammanträde med en sida kallelsen och
handlingarna ur poolen.
"""

import json
from collections import Counter
from pathlib import Path

from kommunhandlingar import frontmatter
from kommunhandlingar.webbplats import adresser, sammantrade
from kommunhandlingar.webbplats.kortkoppling import kortlankar, sidindex
from kommunhandlingar.webbplats.mall import Mall
from kommunhandlingar.webbplats.punktlankar import nyckel
from kommunhandlingar.webbplats.punktsidor import sidor
from kommunhandlingar.webbplats.sammanhang import Sammanhang
from kommunhandlingar.webbplats.sammantrade import Arende, Mote, Underlag, per_nummer
from kommunhandlingar.webbplats.sammantradessida import Punkterna, sammantradessida
from kommunhandlingar.webbplats.slagen import SLAGEN


# `lasta` är kommunens dokument och paragrafernas rader, som bygget läst.
def underlag(
    sammanhang: Sammanhang, katalog: Path, lasta: tuple[list[dict], list[str]]
) -> Underlag:
    dokument, rader = lasta
    kommun = sammanhang.kommun
    paragraferna = [json.loads(rad) for rad in rader]
    sparen = [(s, sammanhang.underlag.stegen(s.id)) for s in SLAGEN]
    kort = kortlankar(kommun, sparen, sidindex(paragraferna))
    return Underlag(
        kommun, katalog, dokument, paragraferna, per_nummer(paragraferna), kort
    )


# Alla punkter läses först, så att varje sida kan länka till punkterna på
# de andra (K118). Bara punkterna sparas; mötets handlingar läses igen när
# dess sida skrivs.
def bygg(ut: Path, mall: Mall, underlag: Underlag) -> None:
    lasta = [
        (d, sammantrade.arenden(motet(underlag, d), underlag))
        for d in sammantrade.moten(underlag)
    ]
    alla = punktadresser(underlag.kommun.id, lasta)
    for dokumenten, arenden in lasta:
        mote = motet(underlag, dokumenten)
        html = sammantradessida(mall, mote, Punkterna(arenden, alla))
        sidfil = ut / underlag.kommun.id / sammantrade.adress(dokumenten)
        sidfil.write_text(html, encoding="utf-8")


def motet(underlag: Underlag, dokumenten: list[dict]) -> Mote:
    return Mote(
        underlag.kommun,
        dokumenten,
        forsta_text(underlag.katalog, dokumenten, "kallelse"),
        sidor(forsta_text(underlag.katalog, dokumenten, "handlingar")),
        sammantrade.egna(underlag, dokumenten),
    )


# En paragraf som är beslutet för flera punkter får ingen adress, eftersom
# det inte går att säga vilken punkt den hör till.
def punktadresser(kommun_id: str, lasta: list[tuple[list[dict], list[Arende]]]):
    funna = [
        (nyckel(a.beslut), f"{sidans(kommun_id, d)}#punkt-{a.punkt.nummer}")
        for d, arenden in lasta
        for a in arenden
        if a.beslut
    ]
    antal = Counter(n for n, _ in funna)
    return {n: adress for n, adress in funna if antal[n] == 1}


def sidans(kommun_id: str, dokumenten: list[dict]) -> str:
    return adresser.i_kommunen(kommun_id, sammantrade.adress(dokumenten))


def forsta_text(katalog: Path, dokumenten: list[dict], typ: str) -> str:
    funna = [d for d in sammantrade.ordnade(dokumenten) if d["typ"] == typ]
    if not funna:
        return ""
    fil = (katalog / funna[0]["adress"]).with_suffix(".md")
    return frontmatter.brodtext(fil.read_text(encoding="utf-8"))
