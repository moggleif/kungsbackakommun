"""Krav: K121 i docs/02-KRAV.md, ADR-0144. Test: tests/test_att_folja.py.

Frågor till fullmäktige som ett slag av spår över tid: från frågan som
anmäls, genom debatten som bordläggs, till svaret. Faserna och avsändaren
är interpellationernas, utom att en fråga inte avskrivs.
"""

from kommunhandlingar.webbplats import interpellationsslag
from kommunhandlingar.webbplats.spar import Slag

AVSANDARE = interpellationsslag.AVSANDARE
FASERNA = {
    fas: interpellationsslag.FASERNA[fas] for fas in ("anmald", "bordlagd", "besvarad")
}

FRAGOR = Slag(
    id="fragor",
    kolumn="fraga",
    rubrik="Frågor",
    sak="Fråga",
    saker="Frågorna",
    antal="frågor",
    faser=FASERNA,
    inledning=(
        "<p>Frågor till fullmäktige år för år: vem som ställde dem, när de "
        "anmäldes, om debatten bordlades och när de besvarades. Varje ikon "
        "länkar till sidan i protokollet som visar steget.</p>"
    ),
    metod=(
        "<p>Stegen är lästa ur protokollens paragrafer om frågor. Avsändaren "
        "är partiet som källan anger vid varje steg. En fråga som anmäls och "
        "besvaras vid samma sammanträde har båda stegen på samma sida. Varje "
        "steg har en text som står på källans sida, och bygget prövar det.</p>"
        "<p>En fråga vars anmälan inte står i poolen har inget steg för den. "
        "Ett år utan ikon betyder att inget steg står i poolen det året, inte "
        "att inget hände. Sidan visar vad som står var och värderar inte "
        "svaren.</p>"
    ),
    adr="0144-fragor-och-kortens-lank-till-punkten.md",
    varden=dict.fromkeys(FASERNA, AVSANDARE),
    avsandare=tuple(FASERNA),
    avslutande=("besvarad",),
)
