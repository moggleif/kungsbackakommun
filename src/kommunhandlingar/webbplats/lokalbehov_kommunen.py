"""Krav: K117 och K120 i docs/02-KRAV.md, ADR-0140 och ADR-0143.
Test: tests/test_lokalbehov_kommunen.py.

Sidan om lokalbehoven för hela kommunen: överst budgeten för nya lokaler
(`lokalbudgetsida.py`) och året varje behov ska vara klart enligt
lokalplanen (`klartabell.py`), sedan alla organs behov organ för organ
i kommunfilens ordning, med organets namn, i samma sammandrag, tidslinje och
kort som på nämndens sida (`sparsida.py`). Urvalet har ett val per organ,
och "senaste" gäller varje nämnds eget senaste lokalbehov.
"""

from collections import Counter
from dataclasses import replace

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats import adresser, ram
from kommunhandlingar.webbplats.bygge import Bygge
from kommunhandlingar.webbplats.inbaddning import skript, stil
from kommunhandlingar.webbplats.klartabell import klartabell
from kommunhandlingar.webbplats.lokalbehovsslag import LOKALBEHOV
from kommunhandlingar.webbplats.lokalbudgetsida import budgeten
from kommunhandlingar.webbplats.mall import sida
from kommunhandlingar.webbplats.maltexter import AREN
from kommunhandlingar.webbplats.meny import kommunens
from kommunhandlingar.webbplats.sammanhang import Sammanhang
from kommunhandlingar.webbplats.spar import Steg
from kommunhandlingar.webbplats.sparkort import Vy, korten
from kommunhandlingar.webbplats.sparsak import Sak, per_sak
from kommunhandlingar.webbplats.sparsammandrag import per_fas, ruta
from kommunhandlingar.webbplats.sparsida import tidslinje

ADR = "0140-lokalbehoven-for-hela-kommunen.md"
KLAR_ADR = "0143-aret-lokalen-ska-vara-klar.md"
RUBRIK = "Lokalbehov för hela kommunen"
INLEDNING = (
    "<p>Alla nämnders lokalbehov på en sida, nämnd för nämnd, med budgeten "
    "för kommunens lokalplan överst och året varje lokal ska vara klar "
    "enligt lokalplanen. Varje behov står också på sin nämnds "
    "sida, och varje ikon och belopp länkar till sidan i dokumentet som "
    "visar det.</p>"
)
METOD = (
    "<p>Behoven är desamma som på nämndernas sidor. Urvalet "
    "<q>I nämndens senaste lokalbehov</q> visar de behov som står i varje "
    "nämnds senaste lokalbehov, vilket år det än är. Budgetens belopp är "
    "lästa ur kommunens budget. Bygget prövar att posten, planåret och "
    "beloppet står på källans sida, men inte att de står i samma rad och "
    "kolumn. Året lokalen ska vara klar är läst ur lokalplanens tabell, "
    "och bygget prövar bara att året står på källans sida.</p>"
)


def adress(kommun: Kommun) -> str:
    return adresser.hela_kommunen(kommun.id, LOKALBEHOV.id)


def skriv(bygge: Bygge, sammanhang: Sammanhang) -> None:
    if sammanhang.underlag.stegen(LOKALBEHOV.id):
        (bygge.ut / adress(sammanhang.kommun)).parent.mkdir(exist_ok=True)
        bygge.skriv(adress(sammanhang.kommun), lokalbehov_kommunen(sammanhang))


def lokalbehov_kommunen(sammanhang: Sammanhang) -> str:
    kommun = sammanhang.kommun
    sakerna = organ_for_organ(kommun, sammanhang.underlag.stegen(LOKALBEHOV.id))
    innehall = (
        stil("mal.css", "spar.css")
        + INLEDNING
        + ram.om_sidan(METOD + AREN, LOKALBEHOV.adr, ADR, KLAR_ADR)
        + budgeten(sammanhang.underlag.lokalbudget, kommun)
        + klartabell(sakerna, kommun)
        + behoven(sammanhang.vy(LOKALBEHOV), sakerna)
        + skript("mal.js")
    )
    rubrik = kommunens(sammanhang.mall.kommuner, RUBRIK, kommun)
    return sida(sammanhang.mall, adress(kommun), rubrik, innehall)


def behoven(vy: Vy, sakerna: list[Sak]) -> str:
    return (
        '<h2 id="behoven">Nämndernas lokalbehov</h2>'
        + sammandrag(sakerna)
        + urval(vy.kommun, sakerna)
        + tidslinje(vy, sakerna)
        + korten(vy, sakerna)
    )


def organ_for_organ(kommun: Kommun, stegen: list[Steg]) -> list[Sak]:
    sakerna = []
    for organ in kommun.organ:
        egna = per_sak(LOKALBEHOV, [s for s in stegen if s.organ == organ.id])
        namn, marke = kommun.organnamn(organ.id), organmarke(organ.id)
        sakerna += [replace(s, organnamn=namn, markor=[*s.markor, marke]) for s in egna]
    return sakerna


def organmarke(organ: str) -> str:
    return f"organ-{organ}"


def sammandrag(sakerna: list[Sak]) -> str:
    per_organ = Counter(s.organnamn for s in sakerna)
    rubrik = f"{LOKALBEHOV.antal.capitalize()} per organ"
    rutor = per_fas(LOKALBEHOV, sakerna) + ruta(
        rubrik, list(per_organ.items()), f"{LOKALBEHOV.antal} per organ"
    )
    return f'<div class="sammandrag">{rutor}</div>'


def urval(kommun: Kommun, sakerna: list[Sak]) -> str:
    faser = [(f, betyder.capitalize()) for f, (_, betyder) in LOKALBEHOV.faser.items()]
    organen = dict.fromkeys(s.steg[0].organ for s in sakerna)
    return ram.urval(
        [("alla", "Alla"), ("senaste", "I nämndens senaste lokalbehov")]
        + faser[1:]
        + [(organmarke(o), kommun.organnamn(o)) for o in organen]
    )
