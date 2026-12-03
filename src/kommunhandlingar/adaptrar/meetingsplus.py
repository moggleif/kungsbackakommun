"""Krav: K57 och K114 i docs/02-KRAV.md, ADR-0080 och ADR-0137.
Test: tests/test_meetingsplus.py.

Formpipe Meetings Plus. Organets sida listar alla dess möten, och varje
mötes sida dess kallelse, protokoll och bilagor. Typen är avsnittets och
datumet mötets, utom i samlingsmötena, där ett "möte" rymmer ett helt
års protokoll och mönstren läser typ och datum ur filnamnet.
"""

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from datetime import date

from kommunhandlingar import monster, schema
from kommunhandlingar.adaptrar import meetingsplus_html
from kommunhandlingar.adaptrar.gemensamt import organsidor
from kommunhandlingar.adaptrar.meetingsplus_html import Fil, motesdatum
from kommunhandlingar.fel import Hamtfel, IngenKandidat, Konfigurationsfel
from kommunhandlingar.kandidat import UTAN_DATUM, Avvisad, Fynd, Kallsida, Kandidat

FALT = {"adapter", "sidor", "samlingsmoten", "monster"}
# Länktexten slutar på .pdf; adressens sista del på pdf, ibland med ett löpnummer.
PDF = re.compile(r"(?i)pdf(-\d+)?$")


@dataclass(frozen=True)
class Kalla:
    sidor: dict[str, str]
    samlingsmoten: tuple[str, ...]
    monster: tuple[monster.Monster, ...]


def kalla_av(post: dict, organ_id: list[str], var: str) -> Kalla:
    schema.kontrollera_falt(post, FALT, var)
    sidor = organsidor(schema.varde(post, "sidor", dict, var), organ_id, var)
    samlingar = tuple(
        samlingsmote(a, sidor, var)
        for a in schema.textlista(post, "samlingsmoten", var)
    )
    poster = schema.valfritt(post, "monster", list, var) or []
    return Kalla(
        sidor,
        samlingar,
        monster.filnamnsmonster(poster, var),
    )


def samlingsmote(adress: str, sidor: dict[str, str], var: str) -> str:
    """Mötessidan direkt under en organsida bredvid källans, skriven som
    upptäckten skriver den."""
    if not any(meetingsplus_html.under_en_organsida(adress, s) for s in sidor.values()):
        raise Konfigurationsfel(f"{var}: samlingsmötet {adress} är inget möte i källan")
    return adress.rstrip("/")


def upptack(kalla: Kalla, hamta_sida: Callable[[str], str]) -> Fynd:
    """En mötessida som inte går att hämta stoppar inte de andra (ADR-0080)."""
    fynd = Fynd()
    missade: set[tuple[str, date]] = set()
    for sida in moten(kalla, hamta_sida):
        try:
            html = hamta_sida(sida.adress)
        except Hamtfel as fel:
            missade.add((sida.organ, motesdatum(sida.adress)))
            fynd += Fynd(avvisade=[Avvisad(sida.adress, "mötessidan", fel.orsak)])
            continue
        fynd += las_mote(kalla, sida, html)
    return replace(fynd, kandidater=utan_missade_dagar(fynd.kandidater, missade))


def moten(kalla: Kalla, hamta_sida: Callable[[str], str]) -> Iterator[Kallsida]:
    """Organ för organ: organets sida hämtas när dess möten står på tur."""
    for organ, organsida in kalla.sidor.items():
        for motessida in egna_moten(kalla, organ, hamta_sida(organsida)):
            yield Kallsida(organ, motessida)


def egna_moten(kalla: Kalla, organ: str, html: str) -> list[str]:
    """Ett möte under ett annat organs sida i källan är det organets (ADR-0080)."""
    andra = {s.rstrip("/") for o, s in kalla.sidor.items() if o != organ}
    moten = meetingsplus_html.moten(html, kalla.sidor[organ])
    return [m for m in moten if m.rpartition("/")[0] not in andra]


def utan_missade_dagar(
    kandidater: list[Kandidat], missade: set[tuple[str, date]]
) -> list[Kandidat]:
    """Ett annat möte samma dag kunde annars ta det missade mötets plats i
    poolen; organets kandidater den dagen väntar till nästa körning."""
    return [k for k in kandidater if (k.organ, k.datum) not in missade]


def las_mote(kalla: Kalla, sida: Kallsida, html: str) -> Fynd:
    kandidater: list[Kandidat] = []
    avvisade: list[Avvisad] = []
    for fil in motets_filer(meetingsplus_html.filer(html, sida.adress)):
        try:
            kandidater.append(kandidat(kalla, sida, fil))
        except IngenKandidat as fel:
            avvisade.append(Avvisad(sida.adress, fil.filnamn, str(fel)))
    return Fynd(kandidater, avvisade)


def motets_filer(filer: list[Fil]) -> list[Fil]:
    """Protokollets bilagor är oftast kallelsens igen, under en annan
    adress; bara de med ett eget filnamn tas med."""
    kallelsens = {f.filnamn for f in filer if f.del_ == "bilaga"}
    return [
        f
        for f in filer
        if f.del_ != "protokollets bilaga" or f.filnamn not in kallelsens
    ]


def kandidat(kalla: Kalla, sida: Kallsida, fil: Fil) -> Kandidat:
    if not PDF.search(fil.filnamn):
        raise IngenKandidat("inte en PDF")
    typ, datum, hinder = typ_och_datum(kalla, sida.adress, fil)
    return Kandidat(
        organ=sida.organ,
        datum=datum,
        typ=typ,
        url=fil.adress,
        kalla=sida.adress,
        kallnyckel=f"meetingsplus:{fil.sokvag}",
        filnamn=fil.filnamn,
        hinder=hinder,
    )


def typ_och_datum(kalla: Kalla, motessida: str, fil: Fil) -> tuple[str, date, str]:
    if motessida in kalla.samlingsmoten:
        return ur_filnamnet(kalla, motessida, fil.filnamn)
    typ = "bilaga" if fil.del_ == "protokollets bilaga" else fil.del_
    return typ, motesdatum(motessida), ""


def ur_filnamnet(kalla: Kalla, motessida: str, filnamn: str) -> tuple[str, date, str]:
    """En fil som inget mönster daterar blir en bilaga med mötets datum,
    som steg 2 registrerar som saknad utan att hämta (ADR-0137). Ett
    mönster som matchar men inte ger ett giltigt datum avvisar filen."""
    matchar = any(m.uttryck.search(filnamn) for m in kalla.monster)
    tolkning = monster.tolka(kalla.monster, filnamn, ()) if matchar else None
    if tolkning is None or tolkning.datum is None:
        return "bilaga", motesdatum(motessida), UTAN_DATUM
    return tolkning.typ, tolkning.datum, ""
