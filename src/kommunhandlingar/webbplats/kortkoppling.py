"""Krav: K54 och K121 i docs/02-KRAV.md, ADR-0078 och ADR-0144.
Test: tests/test_kortkoppling.py.

Korten på organens sidor över tid, per diarienummer. Ett steg vars källa
är en sida i ett protokoll hör till paragrafen som täcker sidan: de som
börjar där, annars den sista som börjat före. Har sidan paragrafer med
andra diarienummer är kopplingen `tolkad`. Täcks sidan av en enda
paragraf, och den är beslutet för en punkt, länkar steget till punkten.
"""

from collections import defaultdict
from dataclasses import dataclass

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats.punktlankar import Paragrafnyckel, nyckel
from kommunhandlingar.webbplats.spar import Slag, Steg
from kommunhandlingar.webbplats.sparsak import per_sak
from kommunhandlingar.webbplats.sparsida import adress

# Paragraferna per protokoll, som i paragrafindexet.
Sidindex = dict[str, list[dict]]
# Varje slags steg i kommunen.
Spar = list[tuple[Slag, list[Steg]]]


@dataclass(frozen=True)
class Kortlank:
    adress: str
    rubrik: str
    tolkad: bool


def sidindex(paragrafer: list[dict]) -> Sidindex:
    index = defaultdict(list)
    for p in paragrafer:
        index[p["fil"].split("/", 2)[2]].append(p)
    return index


# Paragraferna som täcker källans sida. En källa över flera sidor,
# `#sida-3-5`, räknas från sin första sida.
def tacker(index: Sidindex, kalla: str) -> list[dict]:
    fil, _, sidor = kalla.partition("#sida-")
    sida = int(sidor.split("-")[0]) if sidor else 0
    fore = [p for p in index.get(fil, []) if p["sidnummer"] <= sida]
    forsta = max((p["sidnummer"] for p in fore), default=None)
    return [p for p in fore if p["sidnummer"] == forsta]


def kortlankar(kommun: Kommun, sparen: Spar, index: Sidindex):
    lankar, namnen = defaultdict(list), kommun.organnamnen()
    for slag, organ, nr, sak in alla_saker(sparen):
        sidans = f"{adress(kommun, organ, slag)}#sak-{nr}"
        rubrik = f"{slag.rubrik}, {namnen[organ]}: {sak.namn}"
        for dnr, tolkad in kopplingar(index, sak.steg).items():
            lankar[dnr].append(Kortlank(sidans, rubrik, tolkad))
    return lankar


# Sakerna med sina nummer på organets sida, i sidans ordning.
def alla_saker(sparen: Spar):
    for slag, stegen in sparen:
        for organ in dict.fromkeys(s.organ for s in stegen):
            sakerna = per_sak(slag, [s for s in stegen if s.organ == organ])
            yield from ((slag, organ, nr, sak) for nr, sak in enumerate(sakerna))


# Ett nummer är tolkat när sidan också har en paragraf utan det, och
# kopplingen är direkt om något steg är det.
def kopplingar(index: Sidindex, stegen: list[Steg]) -> dict[str, bool]:
    funna = {}
    for steg in stegen:
        paragraferna = [p["diarienummer"] for p in tacker(index, steg.kalla)]
        for dnr in {n for numren in paragraferna for n in numren}:
            tolkad = any(dnr not in numren for numren in paragraferna)
            funna[dnr] = funna.get(dnr, True) and tolkad
    return funna


# Punkten för varje källa som en enda paragraf täcker, när paragrafen är
# beslutet för en punkt (K121). `adresser` är punkternas adresser från
# webbplatsens rot, som de som lämnas tillbaka.
def punkterna(
    sparen: Spar, index: Sidindex, adresser: dict[Paragrafnyckel, str]
) -> dict[str, str]:
    kallor = {steg.kalla for _, stegen in sparen for steg in stegen}
    funna = {k: tacker(index, k) for k in kallor}
    return {
        k: adresser[nyckel(p[0])]
        for k, p in funna.items()
        if len(p) == 1 and nyckel(p[0]) in adresser
    }
