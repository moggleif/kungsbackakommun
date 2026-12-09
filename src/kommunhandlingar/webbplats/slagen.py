"""Krav: K36–K38, K42–K44, K59, K119 och K121 i docs/02-KRAV.md.
Test: tests/test_navigering.py.

Alla slag av spår över tid, i flikarnas och kolumnernas ordning. Ett
organ får ett slags sida när kommunen har en fil för slaget med rader för
organet (K39).
"""

from kommunhandlingar.webbplats.detaljplansslag import DETALJPLANER
from kommunhandlingar.webbplats.fragorslag import FRAGOR
from kommunhandlingar.webbplats.granskningsslag import GRANSKNINGAR
from kommunhandlingar.webbplats.handlingsplansslag import HANDLINGSPLANER
from kommunhandlingar.webbplats.initiativslag import INITIATIV
from kommunhandlingar.webbplats.interpellationsslag import INTERPELLATIONER
from kommunhandlingar.webbplats.investeringsslag import INVESTERINGAR
from kommunhandlingar.webbplats.lokalbehovsslag import LOKALBEHOV
from kommunhandlingar.webbplats.overenskommelseslag import OVERENSKOMMELSER
from kommunhandlingar.webbplats.redovisningsslag import REDOVISNINGAR
from kommunhandlingar.webbplats.remissslag import REMISSER

SLAGEN = (
    LOKALBEHOV,
    INVESTERINGAR,
    INITIATIV,
    INTERPELLATIONER,
    FRAGOR,
    HANDLINGSPLANER,
    REDOVISNINGAR,
    DETALJPLANER,
    GRANSKNINGAR,
    REMISSER,
    OVERENSKOMMELSER,
)
