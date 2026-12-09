"""Krav: K36 och K117 i docs/02-KRAV.md, ADR-0057 och ADR-0140.
Test: tests/test_lokalbehov.py, tests/test_lokalbehov_kommunen.py.

Nämndens lokalbehov som ett slag av spår över tid: från nämndens
lokalbehov och prioriteringen till kommunens lokalplan, startbeslutet och
den utförda lokalen. Lokaler och investeringar som organet självt beslutar
om står i `investeringsslag.py`.
"""

from kommunhandlingar.webbplats import adresser
from kommunhandlingar.webbplats.spar import Slag
from kommunhandlingar.webbplats.sparformer import CIRKEL, DRAG, FYLLD, KLART, RUTER

# Sidan för hela kommunen, sedd från nämndens sida (K117).
HELA_KOMMUNEN = adresser.UR_ORGANETS_KATALOG + adresser.over_tid_i_katalogen(
    adresser.HELA_KOMMUNEN, "lokalbehov"
)

LOKALBEHOV = Slag(
    id="lokalbehov",
    kolumn="behov",
    rubrik="Lokalbehov",
    sak="Behov",
    saker="Behoven",
    antal="behov",
    faser={
        "lokalbehov": (CIRKEL, "i nämndens lokalbehov"),
        "prioritet": (FYLLD, "prioriterat"),
        "lokalplan": (
            f'<rect x="2" y="2" width="12" height="12" {DRAG}/>',
            "i lokalplanen",
        ),
        "klar": (
            f'<path d="M3.5 14.5v-13h9l-2 3 2 3h-9" {DRAG}/>',
            "ska vara klar enligt lokalplanen",
        ),
        "startbeslut": (
            '<path d="M4 2.5v11l9-5.5z" fill="currentColor"/>',
            "startbeslut",
        ),
        "pagar": (
            RUTER + '<path d="M8 1.5v13l-6.5-6.5z" fill="currentColor"/>',
            "på gång",
        ),
        "utfort": (KLART, "utfört"),
    },
    inledning=(
        "<p>Nämndens lokalbehov år för år: när de står i nämndens lokalbehov, "
        "hur de prioriteras, om de kommer in i kommunens lokalplan och vilket "
        "år lokalplanen säger att lokalen ska vara klar, får startbeslut och "
        "blir utförda. Varje ikon länkar till sidan i dokumentet "
        "som visar steget.</p>"
        f'<p>Alla nämnders lokalbehov står också på <a href="{HELA_KOMMUNEN}">'
        "en sida för hela kommunen</a>.</p>"
    ),
    metod=(
        "<p>Stegen är lästa ur poolens dokument, från vilket organ som helst: "
        "nämndens egna, budgeten, besluten om att starta projekt och "
        "redovisningen från det organ som bygger. Varje steg har en text som "
        "står på källans sida, och bygget prövar det.</p>"
        "<p>Ett behov har ett namn på sidan även när källorna kallar det olika. "
        "Där källan inte själv säger att det gäller behovet är kopplingen en "
        "bedömning och ikonen har en streckad ram. Ett år utan ikon betyder att "
        "inget steg står i poolen det året, inte att inget hände. Sidan visar "
        "vad som står var och värderar inte behoven.</p>"
        "<p>Året lokalen ska vara klar är läst ur lokalplanens tabell i "
        "budgetens PDF, där markeringen står i årets kolumn. I poolens text har "
        "markeringen ingen kolumn, så bygget prövar bara att året står på "
        "sidan. Har behovet markeringar flera år står alla.</p>"
    ),
    adr="0057-lokalbehoven-foljs-steg-for-steg-ur-alla-organs-dokument.md",
    varden={
        "prioritet": (r".+", "en prioritet"),
        "lokalplan": (r"\d+", "ett löpnummer"),
        "klar": (r"\d{4}(, \d{4})*", "ett eller flera årtal"),
    },
    siffra="prioritet",
    aktuell="lokalbehov",
)
