"""Krav: K123 i docs/02-KRAV.md, ADR-0147. Test: tests/test_inspelningar.py.

Avsnittet om inspelningen på sammanträdets sida: länken med plattformens
namn, sändningens längd, textningen och källan, när filen har dem.
"""

from html import escape

from kommunhandlingar.webbplats.inspelningar import PLATTFORMAR, Inspelning


# De flesta organ sänds inte, så ett sammanträde utan inspelning får inget.
def avsnitt(i: Inspelning | None) -> str:
    if i is None:
        return ""
    lank = lankad(i.adress, f"Inspelningen på {PLATTFORMAR[i.plattform]}")
    langd = f", sändningen är {timmar(int(i.langd))}" if i.langd else ""
    kalla = f" Källa: {lankad(i.kalla, 'sidan som listar inspelningarna')}."
    return f"<h2>Inspelningen</h2><p>{lank}{langd}.{textning(i)}{kalla}</p>"


def textning(i: Inspelning) -> str:
    if not i.textning:
        return ""
    return f" {lankad(i.textning, 'Textningen')} finns hos plattformen som WebVTT."


def lankad(adress: str, text: str) -> str:
    return f'<a href="{escape(adress)}">{escape(text)}</a>'


def timmar(sekunder: int) -> str:
    h, minuter = divmod(sekunder // 60, 60)
    return f"{h} h {minuter} min" if h else f"{minuter} min"
