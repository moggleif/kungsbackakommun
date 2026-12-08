"""Krav: K117 i docs/02-KRAV.md, ADR-0140. Test: tests/test_lokalbehov_kommunen.py.

Budgeten för nya lokaler på sidan för hela kommunen: en tabell per post
med en rad per budget och en kolumn per planår, där varje belopp länkar
till källans sida.
"""

from dataclasses import dataclass
from html import escape

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats.lokalbudget import Budgetpost
from kommunhandlingar.webbplats.sparkort import kalla

FORKLARING = (
    "<p>Beloppen gäller hela lokalplanen, inte ett enskilt behov, i miljoner "
    "kronor, som de står i budgeten det år den beslutades. Varje belopp "
    "länkar till sidan i budgeten.</p>"
)


# Kolumnerna, planåren i alla posters tabeller, och kommunen som källorna
# länkar i.
@dataclass(frozen=True)
class Kolumner:
    planaren: list[int]
    kommun: Kommun


def budgeten(poster: list[Budgetpost], kommun: Kommun) -> str:
    if not poster:
        return ""
    kolumner = Kolumner(sorted({p.planar for p in poster}), kommun)
    tabeller = "".join(
        tabell(namn, [p for p in poster if p.post == namn], kolumner)
        for namn in dict.fromkeys(p.post for p in poster)
    )
    return f'<h2 id="budgeten">Budgeten för lokalplanen</h2>{FORKLARING}{tabeller}'


def tabell(namn: str, poster: list[Budgetpost], kolumner: Kolumner) -> str:
    huvud = "".join(f'<th scope="col">{a}</th>' for a in kolumner.planaren)
    budgetarna = sorted({p.budget for p in poster}, reverse=True)
    rader = "".join(
        rad(b, [p for p in poster if p.budget == b], kolumner) for b in budgetarna
    )
    return (
        f'<div class="tabell"><table class="budget"><caption>{escape(namn)}, '
        f'miljoner kronor</caption><thead><tr><th scope="col">Beslutad</th>{huvud}'
        f"</tr></thead><tbody>{rader}</tbody></table></div>"
    )


def rad(budget: str, poster: list[Budgetpost], kolumner: Kolumner) -> str:
    per_ar = {p.planar: p for p in poster}
    celler = "".join(cell(per_ar.get(a), kolumner.kommun) for a in kolumner.planaren)
    return f'<tr><th scope="row">{budget}</th>{celler}</tr>'


def cell(post: Budgetpost | None, kommun: Kommun) -> str:
    if not post:
        return "<td></td>"
    adress, text = kalla(post.kalla, kommun)
    tolkad = " <small>tolkad</small>" if post.tolkad else ""
    return (
        f'<td><a href="{escape(adress)}" title="{escape(text)}">'
        f"{escape(post.mnkr)}</a>{tolkad}</td>"
    )
