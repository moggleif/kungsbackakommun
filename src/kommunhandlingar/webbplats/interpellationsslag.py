"""Krav: K119 och K121 i docs/02-KRAV.md, ADR-0142 och ADR-0144.
Test: tests/test_att_folja.py.

Interpellationer som ett slag av spår över tid: från interpellationen som
anmäls, genom debatten som bordläggs, till svaret eller att den avskrivs.
"""

from kommunhandlingar.webbplats.spar import Slag
from kommunhandlingar.webbplats.sparformer import (
    BUBBLA,
    CIRKEL,
    FYLLD,
    KRYSS,
    TIMGLAS,
)

# Varje steg har partiet som källan anger vid steget (K121).
AVSANDARE = (r".+", "en avsändare")
FASERNA = {
    "anmald": (CIRKEL, "anmäld"),
    "bordlagd": (TIMGLAS, "bordlagd"),
    "besvarad": (BUBBLA, "besvarad"),
    "avskriven": (FYLLD + KRYSS, "avskriven"),
}

INTERPELLATIONER = Slag(
    id="interpellationer",
    kolumn="interpellation",
    rubrik="Interpellationer",
    sak="Interpellation",
    saker="Interpellationerna",
    antal="interpellationer",
    faser=FASERNA,
    inledning=(
        "<p>Interpellationer år för år: vem som ställde dem, när de anmäldes, "
        "om debatten bordlades och när de besvarades eller avskrevs. Varje "
        "ikon länkar till sidan i protokollet som visar steget.</p>"
    ),
    metod=(
        "<p>Stegen är lästa ur protokollen. Avsändaren är partiet som källan "
        "anger vid varje steg, eller partilös där källan skriver (-). Varje "
        "steg har en text som står på källans sida, och bygget prövar det.</p>"
        "<p>En interpellation vars anmälan inte står i poolen har inget "
        "steg för den. Ett år utan ikon betyder att inget steg står i poolen "
        "det året, inte att inget hände. Sidan visar vad som står var och "
        "värderar inte svaren.</p>"
    ),
    adr="0142-motioner-och-interpellationer-att-folja.md",
    varden=dict.fromkeys(FASERNA, AVSANDARE),
    avsandare=tuple(FASERNA),
    avslutande=("besvarad", "avskriven"),
)
