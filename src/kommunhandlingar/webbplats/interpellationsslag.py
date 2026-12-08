"""Krav: K119 i docs/02-KRAV.md, ADR-0142. Test: tests/test_att_folja.py.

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

INTERPELLATIONER = Slag(
    id="interpellationer",
    kolumn="interpellation",
    rubrik="Interpellationer",
    sak="Interpellation",
    saker="Interpellationerna",
    antal="interpellationer",
    faser={
        "anmald": (CIRKEL, "anmäld"),
        "bordlagd": (TIMGLAS, "bordlagd"),
        "besvarad": (BUBBLA, "besvarad"),
        "avskriven": (FYLLD + KRYSS, "avskriven"),
    },
    inledning=(
        "<p>Interpellationer år för år: vem som ställde dem, när de anmäldes, "
        "om debatten bordlades och när de besvarades eller avskrevs. Varje "
        "ikon länkar till sidan i protokollet som visar steget.</p>"
    ),
    metod=(
        "<p>Stegen är lästa ur protokollen. Avsändaren står som partiet "
        "källan skriver efter ledamotens namn, eller partilös där källan "
        "skriver (-). Varje steg har en text som står på källans sida, och "
        "bygget prövar det.</p>"
        "<p>En interpellation som anmäldes under en punkt för flera nya "
        "motioner och interpellationer har inget eget steg för anmälan. Ett "
        "år utan ikon betyder att inget steg står i poolen det året, inte "
        "att inget hände. Sidan visar vad som står var och värderar inte "
        "svaren.</p>"
    ),
    adr="0142-motioner-och-interpellationer-att-folja.md",
    varden={"anmald": (r".+", "en avsändare")},
    avsandare="anmald",
    avslutande=("besvarad", "avskriven"),
)
