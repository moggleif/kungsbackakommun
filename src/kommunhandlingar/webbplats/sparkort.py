"""Krav: K36, K37, K38, K46, K60, K117 och K121 i docs/02-KRAV.md, ADR-0057,
ADR-0058, ADR-0059, ADR-0069, ADR-0086, ADR-0140 och ADR-0144.
Test: tests/test_lokalbehov.py, tests/test_initiativ.py, tests/test_arspann.py,
tests/test_handlingsplaner.py, tests/test_projekt.py,
tests/test_lokalbehov_kommunen.py, tests/test_sammantradets_kopplingar.py.

Ett kort per sak, under tidslinjen, som målkorten: åren, vem som står
bakom, det senaste steget, en länk till själva saken när den finns i
poolen, en remsa med årens ikoner och, under "Läs mer", hela historiken
med källans text och en länk till källans sida. Här står också det
tidslinjen och korten delar: årets ikoner, egenskaperna för urvalet och
länken till en källa, som kan vara vilket organs dokument som helst.
"""

from dataclasses import dataclass, field
from html import escape

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats import adresser
from kommunhandlingar.webbplats.projekt import Projekt
from kommunhandlingar.webbplats.punktlankar import stegets_punkt
from kommunhandlingar.webbplats.spar import Slag, Steg
from kommunhandlingar.webbplats.sparikon import ikon
from kommunhandlingar.webbplats.sparsak import Sak, vem


@dataclass(frozen=True)
class Vy:
    slag: Slag
    kommun: Kommun
    # Kommunens år (K60).
    ar: range
    # Sakernas projekt på kommunens webbplats, per namn (K46).
    projekt: dict[str, Projekt] = field(default_factory=dict)
    # Punkten på sammanträdets sida för en källa som är punktens beslut (K121).
    punkter: dict[str, str] = field(default_factory=dict)


def korten(vy: Vy, sakerna: list[Sak]) -> str:
    return (
        f'<h2 id="sakerna">{vy.slag.saker}</h2><div class="malkort">'
        + "".join(kort(vy, nr, s) for nr, s in enumerate(sakerna))
        + "</div>"
    )


def kort(vy: Vy, nr: int, sak: Sak) -> str:
    stegen = sak.steg
    borjan, slut = stegen[0].ar, stegen[-1].ar
    aren = str(borjan) if borjan == slut else f"{borjan}–{slut}"
    poster = "".join(post(vy, s) for s in reversed(stegen))
    return (
        f'<article id="sak-{nr}" {egenskaper(nr, sak)}>'
        f'<p class="markor"><span>{aren}</span>{avsandare(vy.slag, sak)}</p>'
        f"<h3>{escape(sak.namn)}</h3>{senast(vy.slag, stegen[-1])}"
        f"{planen(vy, stegen)}{projektet(vy.projekt.get(sak.namn))}{remsa(vy, stegen)}"
        f"<details><summary>Läs mer: historiken och källorna, {len(stegen)} steg"
        f"</summary><ol>{poster}</ol></details></article>"
    )


def senast(slag: Slag, steg: Steg) -> str:
    varde = f" ({escape(steg.varde)})" if steg.varde else ""
    tolkad = " <small>tolkad</small>" if steg.tolkad else ""
    return f"<p>Senast: {slag.faser[steg.fas][1]} {steg.ar}{varde}{tolkad}</p>"


def planen(vy: Vy, stegen: list[Steg]) -> str:
    kallorna = [kalla(s.kalla, vy.kommun) for s in stegen if s.fas == vy.slag.planen]
    return "".join(
        f'<p>Planen: <a href="{escape(adress)}">{escape(text)}</a></p>'
        for adress, text in kallorna
    )


# Länken till kommunens projektsida och projektets dokument i poolen,
# som ligger i projektorganets katalog (K46).
def projektet(projekt: Projekt | None) -> str:
    if not projekt:
        return ""
    tolkad = " <small>tolkad</small>" if projekt.tolkad else ""
    lank = f'<p><a href="{escape(projekt.adress)}">Kommunens projektsida</a>'
    if not projekt.dokument:
        return f"{lank}{tolkad}</p><p>Projektets dokument: inga i poolen.</p>"
    poster = "".join(
        f'<li><a href="../{escape(adress)}">{escape(titel)}</a> {datum}</li>'
        for datum, titel, adress in projekt.dokument
    )
    return (
        f"{lank}{tolkad}</p><details><summary>Projektets dokument i poolen, "
        f"{len(projekt.dokument)} st</summary><ul>{poster}</ul></details>"
    )


def avsandare(slag: Slag, sak: Sak) -> str:
    return "".join(f"<span>{escape(v)}</span>" for v in vem(slag, sak))


def remsa(vy: Vy, stegen: list[Steg]) -> str:
    falten = "".join(falt(vy, stegen, a) for a in vy.ar)
    return f'<ol class="remsa" aria-label="År för år">{falten}</ol>'


def falt(vy: Vy, stegen: list[Steg], ar: int) -> str:
    etikett = f'<small><span class="dold">{str(ar)[:2]}</span>{str(ar)[2:]}</small>'
    if not any(s.ar == ar for s in stegen):
        return f'<li class="tom" title="{ar}">{etikett}</li>'
    return f'<li title="{ar}">{arets(vy, stegen, ar)}{etikett}</li>'


def arets(vy: Vy, stegen: list[Steg], ar: int) -> str:
    return "".join(
        ikon(vy.slag, s, kalla(s.kalla, vy.kommun)) for s in stegen if s.ar == ar
    )


# Egenskaperna för målsidans skript: `slag` är faserna saken nått och
# dess märken.
def egenskaper(nr: int, sak: Sak) -> str:
    slag = " ".join([*sak.faserna, *sak.markor])
    return f'data-mal="{nr}" data-slag="{escape(slag)}"'


def post(vy: Vy, steg: Steg) -> str:
    adress, text = kalla(steg.kalla, vy.kommun)
    varde = f" ({escape(steg.varde)})" if steg.varde else ""
    tolkad = " <small>tolkad</small>" if steg.tolkad else ""
    punkt = vy.punkter.get(steg.kalla)
    till = stegets_punkt(adresser.UR_ORGANETS_KATALOG + punkt) if punkt else ""
    return (
        f"<li>{ikon(vy.slag, steg, (adress, text))} <b>{steg.ar}</b> "
        f"{vy.slag.faser[steg.fas][1]}{varde}{tolkad}<br><q>{escape(steg.text)}</q>"
        f'<br>Källa: <a href="{escape(adress)}">{escape(text)}</a>'
        f"{till}</li>"
    )


# Sidan ligger i organets katalog, bredvid de andra organens, och länken
# går till den första av källans sidor.
def kalla(kalla: str, kommun: Kommun) -> tuple[str, str]:
    dokument, sidor = kalla.split("#sida-")
    organ, _, datum, fil = dokument.split("/")
    namn = kommun.organnamn(organ)
    adress = adresser.UR_ORGANETS_KATALOG + adresser.dokumentsida(dokument)
    adress += f"#sida-{sidor.split('-')[0]}"
    sorten = fil.removesuffix(".md").split("-")[0]
    return adress, f"{namn}, {sorten} {datum}, sida {sidor.replace('-', '–')}"
