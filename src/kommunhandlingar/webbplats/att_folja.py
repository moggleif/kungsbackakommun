"""Krav: K119 i docs/02-KRAV.md, ADR-0142. Test: tests/test_att_folja.py.

Organets ärenden att följa, överst på organets sida: för varje slag med
avslutande faser, som motionerna och interpellationerna, de nya (bara den
första fasen), de pågående och de avslutade, med senaste steget och länk
till kortet. Ett slag utan avslutande faser står inte med.
"""

from html import escape

from kommunhandlingar.webbplats import adresser
from kommunhandlingar.webbplats.inbaddning import stil
from kommunhandlingar.webbplats.sammanhang import Kommununderlag
from kommunhandlingar.webbplats.slagen import SLAGEN
from kommunhandlingar.webbplats.spar import Slag
from kommunhandlingar.webbplats.sparsak import Sak, avsandarna, per_sak

# Så många av de senast avslutade som står i listan.
AVSLUTADE = 5
LAGEN = (("nya", "Nya"), ("pagaende", "Pågående"), ("avslutade", "Avslutade"))


def att_folja(underlag: Kommununderlag, organ: str) -> str:
    delar = "".join(
        slagets(slag, organ, saker)
        for slag in SLAGEN
        if slag.avslutande and (saker := organets(underlag, slag, organ))
    )
    if not delar:
        return ""
    rubrik = "<h2>Att följa</h2>"
    return stil("folja.css") + f'<section class="att-folja">{rubrik}{delar}</section>'


def organets(underlag: Kommununderlag, slag: Slag, organ: str) -> list[Sak]:
    return per_sak(slag, [s for s in underlag.stegen(slag.id) if s.organ == organ])


# Sakernas nummer är deras ordning på slagets sida, som korten har.
def slagets(slag: Slag, organ: str, saker: list[Sak]) -> str:
    sidan = adresser.over_tid_i_katalogen(organ, slag.id)
    lagen = {id: [] for id, _ in LAGEN}
    for nr, sak in enumerate(saker):
        post = (datum(sak), rad(slag, sak, f"{sidan}#sak-{nr}"))
        lagen[laget(slag, sak)].append(post)
    grans = ett_ar_fore(max(datum(sak) for sak in saker))
    kolumner = "".join(kolumn(rubrik, lagen[id], grans) for id, rubrik in LAGEN)
    rubrik = f'<h3><a href="{escape(sidan)}">{escape(slag.rubrik)}</a></h3>'
    return f'{rubrik}<div class="lagen">{kolumner}</div>'


def laget(slag: Slag, sak: Sak) -> str:
    if set(sak.faserna) & set(slag.avslutande):
        return "avslutade"
    return "nya" if sak.faserna == [next(iter(slag.faser))] else "pagaende"


# Det senaste stegets sammanträde, ur källans katalog (ADR-0003).
def datum(sak: Sak) -> str:
    return max(s.kalla.split("/")[2][:10] for s in sak.steg)


def ett_ar_fore(datumet: str) -> str:
    return f"{int(datumet[:4]) - 1}{datumet[4:]}"


# De senaste först. Av de avslutade visas bara de senaste, och av de nya
# och pågående bara de med ett steg det senaste året i poolen; att en äldre
# sak saknar nytt steg kan vara en lucka i poolen, så den räknas bara.
def kolumn(rubrik: str, poster: list[tuple[str, str]], grans: str) -> str:
    visade = sorted(poster, reverse=True)
    if rubrik == "Avslutade":
        visade = visade[:AVSLUTADE]
    else:
        visade = [p for p in visade if p[0] >= grans]
    rader = "".join(html for _, html in visade)
    lista = f"<ol>{rader}</ol>" if rader else "<p>Inga.</p>"
    lista += aldre(rubrik, poster, grans)
    return f"<div><h4>{rubrik} <small>{len(poster)}</small></h4>{lista}</div>"


def aldre(rubrik: str, poster: list[tuple[str, str]], grans: str) -> str:
    antal = sum(1 for d, _ in poster if d < grans)
    if rubrik == "Avslutade" or not antal:
        return ""
    return f"<p><small>{antal} till utan nytt steg i poolen efter {grans}.</small></p>"


def rad(slag: Slag, sak: Sak, adress: str) -> str:
    vem = ", ".join(avsandarna(slag, sak.steg))
    fas = slag.faser[sak.steg[-1].fas][1]
    return (
        f'<li><a href="{escape(adress)}">{escape(sak.namn)}</a>'
        f"{f' <small>({escape(vem)})</small>' if vem else ''}"
        f"<br><small>{escape(fas)} {datum(sak)}</small></li>"
    )
