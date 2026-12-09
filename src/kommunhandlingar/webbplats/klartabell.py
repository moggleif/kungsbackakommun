"""Krav: K120 i docs/02-KRAV.md, ADR-0143. Test: tests/test_lokalbehov_kommunen.py.

Tabellen på sidan för hela kommunen med året varje behov ska vara klart
enligt lokalplanen: en rad per behov som har steget `klar`, i sidans
ordning, och en kolumn per budget, så att det syns hur året flyttas
mellan budgetarna. Varje år länkar till källans sida.
"""

from html import escape

from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.webbplats.spar import Steg
from kommunhandlingar.webbplats.sparkort import kalla
from kommunhandlingar.webbplats.sparsak import Sak

FAS = "klar"
FORKLARING = (
    "<p>Året lokalen ska vara klar enligt lokalplanen i varje budget, behov "
    "för behov. Ett tomt fält betyder att behovet inte står med året i "
    "poolens lokalplaner. Året är läst ur lokalplanens tabell, och bygget "
    "prövar bara att det står på källans sida. <small>tolkad</small> betyder "
    "att året inte står som ett kryss i tabellen utan är tolkat ur sidan.</p>"
)


def klartabell(sakerna: list[Sak], kommun: Kommun) -> str:
    med = [s for s in sakerna if FAS in s.faserna]
    if not med:
        return ""
    aren = sorted({st.ar for s in med for st in s.steg if st.fas == FAS})
    huvud = "".join(f'<th scope="col">Budget {a}</th>' for a in aren)
    rader = "".join(rad(s, aren, kommun) for s in med)
    return (
        f'<h2 id="klar">När lokalerna ska vara klara</h2>{FORKLARING}'
        '<div class="tabell"><table class="klar"><thead><tr>'
        f'<th scope="col">Behov</th>{huvud}</tr></thead><tbody>{rader}</tbody>'
        "</table></div>"
    )


def rad(sak: Sak, aren: list[int], kommun: Kommun) -> str:
    per_ar = {st.ar: st for st in sak.steg if st.fas == FAS}
    celler = "".join(cell(per_ar.get(a), kommun) for a in aren)
    return (
        f'<tr><th scope="row">{escape(sak.namn)} <small>{escape(sak.organnamn)}'
        f"</small></th>{celler}</tr>"
    )


def cell(steg: Steg | None, kommun: Kommun) -> str:
    if not steg:
        return "<td></td>"
    adress, text = kalla(steg.kalla, kommun)
    tolkad = " <small>tolkad</small>" if steg.tolkad else ""
    return (
        f'<td><a href="{escape(adress)}" title="{escape(text)}">'
        f"{escape(steg.varde)}</a>{tolkad}</td>"
    )
