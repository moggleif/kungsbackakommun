"""Krav: K54, K118, K121 och K123 i docs/02-KRAV.md, ADR-0078, ADR-0141,
ADR-0144 och ADR-0147.
Test: tests/test_sammantradessida.py och tests/test_sammantradets_kopplingar.py.

Bygget av sammanträdenas sidor: kommunens paragrafer och kort per
diarienummer, och för varje sammanträde med en sida kallelsen och
handlingarna ur poolen.
"""

import json
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path, PurePosixPath

from kommunhandlingar import frontmatter
from kommunhandlingar.webbplats import adresser, sammantrade
from kommunhandlingar.webbplats.inspelningar import Inspelning
from kommunhandlingar.webbplats.kortkoppling import (
    Spar,
    kortlankar,
    punkterna,
    sidindex,
)
from kommunhandlingar.webbplats.mall import Mall
from kommunhandlingar.webbplats.punktlankar import Paragrafnyckel, nyckel
from kommunhandlingar.webbplats.punktsidor import sidor
from kommunhandlingar.webbplats.sammanhang import Sammanhang
from kommunhandlingar.webbplats.sammantrade import Arende, Mote, Underlag
from kommunhandlingar.webbplats.sammantradessida import (
    Punkterna,
    sammantradessida,
    sidans_adress,
)
from kommunhandlingar.webbplats.slagen import SLAGEN


# `lasta` är kommunens dokument och paragrafernas rader, som bygget läst.
def underlag(
    sammanhang: Sammanhang, katalog: Path, lasta: tuple[list[dict], list[str]]
) -> Underlag:
    dokument, rader = lasta
    paragraferna = [json.loads(rad) for rad in rader]
    kort = kortlankar(sammanhang.kommun, sparen(sammanhang), sidindex(paragraferna))
    inspelade = {(i.organ, i.datum): i for i in sammanhang.underlag.inspelningar}
    numren = per_nummer(paragraferna)
    return Underlag(
        sammanhang.kommun, katalog, dokument, paragraferna, numren, kort, inspelade
    )


def per_nummer(paragrafer: list[dict]) -> dict[str, list[dict]]:
    index = defaultdict(list)
    for p in paragrafer:
        for nummer in p["diarienummer"]:
            index[nummer].append(p)
    return index


def sparen(sammanhang: Sammanhang) -> Spar:
    return [(s, sammanhang.underlag.stegen(s.id)) for s in SLAGEN]


# Alla punkter läses först, så att varje sida kan länka till punkterna på
# de andra (K118). Bara punkterna sparas; mötets handlingar läses igen när
# dess sida skrivs. Punkternas adresser lämnas tillbaka.
def bygg(ut: Path, mall: Mall, underlag: Underlag) -> dict[Paragrafnyckel, str]:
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
    return alla


# Sammanhanget med punkten, från kommunens katalog, för varje källa i
# korten på sidorna över tid som är en punkts beslut (K121).
def med_punkter(
    sammanhang: Sammanhang, underlag: Underlag, alla: dict[Paragrafnyckel, str]
) -> Sammanhang:
    funna = punkterna(sparen(sammanhang), sidindex(underlag.paragrafer), alla)
    rot = adresser.i_kommunen(underlag.kommun.id, "")
    punkter = {kalla: adress.removeprefix(rot) for kalla, adress in funna.items()}
    return replace(sammanhang, punkter=punkter)


def motet(underlag: Underlag, dokumenten: list[dict]) -> Mote:
    return Mote(
        underlag.kommun,
        dokumenten,
        forsta_text(underlag.katalog, dokumenten, "kallelse"),
        sidor(forsta_text(underlag.katalog, dokumenten, "handlingar")),
        sammantrade.egna(underlag, dokumenten),
        inspelning(underlag, dokumenten),
    )


# En paragraf som är beslutet för flera punkter får ingen adress, eftersom
# det inte går att säga vilken punkt den hör till.
def punktadresser(
    kommun_id: str, lasta: list[tuple[list[dict], list[Arende]]]
) -> dict[Paragrafnyckel, str]:
    funna = [
        (nyckel(a.beslut), f"{sidans_adress(kommun_id, d)}#punkt-{a.punkt.nummer}")
        for d, arenden in lasta
        for a in arenden
        if a.beslut
    ]
    antal = Counter(n for n, _ in funna)
    return {n: adress for n, adress in funna if antal[n] == 1}


# Filen har sammanträdets datum, och en mapp med löpnummer får ingen.
def inspelning(underlag: Underlag, dokumenten: list[dict]) -> Inspelning | None:
    mappen = PurePosixPath(sammantrade.mappen(dokumenten[0])).name
    return underlag.inspelningar.get((dokumenten[0]["organ"], mappen))


def forsta_text(katalog: Path, dokumenten: list[dict], typ: str) -> str:
    funna = [d for d in sammantrade.ordnade(dokumenten) if d["typ"] == typ]
    if not funna:
        return ""
    fil = (katalog / funna[0]["adress"]).with_suffix(".md")
    return frontmatter.brodtext(fil.read_text(encoding="utf-8"))
