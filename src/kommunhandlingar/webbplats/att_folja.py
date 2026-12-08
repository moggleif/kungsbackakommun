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
LAGEN = ("nya", "pagaende", "avslutade")
# En sak i en kolumn: senaste datumet, numret på slagets sida och raden.
Post = tuple[str, int, str]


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
    lagen = {id: [] for id in LAGEN}
    for nr, sak in enumerate(saker):
        post = (datum(sak), nr, rad(slag, sak, f"{sidan}#sak-{nr}"))
        lagen[laget(slag, sak)].append(post)
    grans = ett_ar_fore(max(datum(sak) for sak in saker))
    kolumner = (
        aktuella("Nya", lagen["nya"], grans)
        + aktuella("Pågående", lagen["pagaende"], grans)
        + avslutade(lagen["avslutade"])
    )
    rubrik = f'<h3><a href="{escape(sidan)}">{escape(slag.rubrik)}</a></h3>'
    return f'{rubrik}<div class="lagen">{kolumner}</div>'


def laget(slag: Slag, sak: Sak) -> str:
    if set(sak.faserna) & set(slag.avslutande):
        return "avslutade"
    return "nya" if sak.faserna == [next(iter(slag.faser))] else "pagaende"


# Det senaste stegets sammanträde, ur källans katalog (ADR-0003). Står
# steget i ett senare dokument än året det togs, är det året datumet.
def datum(sak: Sak) -> str:
    steg = sak.steg[-1]
    kallans = steg.kalla.split("/")[2][:10]
    return kallans if kallans.startswith(str(steg.ar)) else str(steg.ar)


def ett_ar_fore(datumet: str) -> str:
    return f"{int(datumet[:4]) - 1}{datumet[4:]}"


# Av de nya och pågående visas bara de med ett steg det senaste året i
# poolen; att en äldre sak saknar nytt steg kan vara en lucka i poolen,
# så den räknas bara.
def aktuella(rubrik: str, poster: list[Post], grans: str) -> str:
    visade = [p for p in sorted(poster, reverse=True) if p[0] >= grans]
    lista = lista_av(visade, "Inga det senaste året.")
    if antal := len(poster) - len(visade):
        lista += (
            f"<p><small>{antal} till utan nytt steg i poolen efter {grans}.</small></p>"
        )
    return ruta(rubrik, len(poster), lista)


def avslutade(poster: list[Post]) -> str:
    visade = sorted(poster, reverse=True)[:AVSLUTADE]
    return ruta("Avslutade", len(poster), lista_av(visade, "Inga."))


def lista_av(poster: list[Post], tom: str) -> str:
    rader = "".join(html for *_, html in poster)
    return f"<ol>{rader}</ol>" if rader else f"<p>{tom}</p>"


def ruta(rubrik: str, antal: int, innehall: str) -> str:
    return f"<div><h4>{rubrik} <small>{antal}</small></h4>{innehall}</div>"


def rad(slag: Slag, sak: Sak, adress: str) -> str:
    vem = ", ".join(avsandarna(slag, sak.steg))
    fas = slag.faser[sak.steg[-1].fas][1]
    return (
        f'<li><a href="{escape(adress)}">{escape(sak.namn)}</a>'
        f"{f' <small>({escape(vem)})</small>' if vem else ''}"
        f"<br><small>{escape(fas)} {datum(sak)}</small></li>"
    )
