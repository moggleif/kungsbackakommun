"""Krav: K117 i docs/02-KRAV.md, ADR-0140. Test: tests/test_lokalbehov_kommunen.py.

Budgeten för nya lokaler på sidan för hela kommunen: en tabell per post
med en rad per budget och en kolumn per planår, där varje belopp länkar
till källans sida.
"""

from collections.abc import Callable
from functools import partial
from html import escape

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats.lokalbudget import Budgetpost
from kommunhandlingar.webbplats.sparkort import kalla

FORKLARING = (
    "<p>Beloppen gäller hela lokalplanen, inte ett enskilt behov, i miljoner "
    "kronor, som de står i budgetens handlingar inför sammanträdet. Varje "
    "belopp länkar till sidan i budgeten.</p>"
)


def budgeten(poster: list[Budgetpost], kommun: Kommun) -> str:
    if not poster:
        return ""
    planaren = sorted({p.planar for p in poster})
    lank = partial(kalla, kommun=kommun)
    tabeller = "".join(
        tabell([p for p in poster if p.post == namn], planaren, lank)
        for namn in dict.fromkeys(p.post for p in poster)
    )
    return f'<h2 id="budgeten">Budgeten för lokalplanen</h2>{FORKLARING}{tabeller}'


# `lank` ger källans adress och text, som spårsidornas `kalla`.
Lank = Callable[[str], tuple[str, str]]


def tabell(poster: list[Budgetpost], planaren: list[int], lank: Lank) -> str:
    huvud = "".join(f'<th scope="col">{a}</th>' for a in planaren)
    budgetarna = sorted({p.budget for p in poster}, reverse=True)
    rader = "".join(
        rad([p for p in poster if p.budget == b], planaren, lank) for b in budgetarna
    )
    return (
        f'<div class="tabell"><table class="budget"><caption>{escape(poster[0].post)}, '
        f'miljoner kronor</caption><thead><tr><th scope="col">Sammanträde</th>{huvud}'
        f"</tr></thead><tbody>{rader}</tbody></table></div>"
    )


def rad(poster: list[Budgetpost], planaren: list[int], lank: Lank) -> str:
    per_ar = {p.planar: p for p in poster}
    celler = "".join(cell(per_ar.get(a), lank) for a in planaren)
    return f'<tr><th scope="row">{poster[0].budget}</th>{celler}</tr>'


def cell(post: Budgetpost | None, lank: Lank) -> str:
    if not post:
        return "<td></td>"
    adress, text = lank(post.kalla)
    tolkad = " <small>tolkad</small>" if post.tolkad else ""
    return (
        f'<td><a href="{escape(adress)}" title="{escape(text)}">'
        f"{escape(post.mnkr)}</a>{tolkad}</td>"
    )
