"""Krav: K118 i docs/02-KRAV.md, ADR-0141.
Test: tests/test_sammantradets_kopplingar.py.

Dagordningen i kallelsens avsnitt: först en översikt med en rad per
punkt, som länkar till punkten och visar beslutets paragraf, och sedan
punkterna under avsnittens rubriker. En punkt före kallelsens första
rubrik står utan rubrik.
"""

from html import escape
from itertools import groupby

from kommunhandlingar.webbplats.punktkort import punktkort, rubriken
from kommunhandlingar.webbplats.punktlankar import Lankar
from kommunhandlingar.webbplats.sammantrade import Arende


def avsnitten(arenden: list[Arende]) -> list[tuple[str, list[Arende]]]:
    return [(a, list(g)) for a, g in groupby(arenden, lambda a: a.punkt.avsnitt)]


def oversikten(arenden: list[Arende]) -> str:
    delar = "".join(
        rubrik(namn, "p") + "<ol>" + "".join(rad(a) for a in grupp) + "</ol>"
        for namn, grupp in avsnitten(arenden)
    )
    return f'<nav class="punktlista" aria-label="Punkterna">{delar}</nav>'


def rad(arende: Arende) -> str:
    nummer = arende.punkt.nummer
    beslut = f" <small>§ {arende.beslut['paragraf']}</small>" if arende.beslut else ""
    return (
        f'<li><span>{nummer}</span><a href="#punkt-{nummer}">'
        f"{escape(rubriken(arende))}</a>{beslut}</li>"
    )


def punkterna(arenden: list[Arende], lankar: Lankar) -> str:
    return "".join(
        rubrik(namn, "h3")
        + '<div class="malkort punkter">'
        + "".join(punktkort(a, lankar) for a in grupp)
        + "</div>"
        for namn, grupp in avsnitten(arenden)
    )


def rubrik(namn: str, tagg: str) -> str:
    return f'<{tagg} class="avsnitt">{escape(namn)}</{tagg}>' if namn else ""
