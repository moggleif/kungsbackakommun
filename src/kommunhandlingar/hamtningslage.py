"""Krav: K125 i docs/02-KRAV.md, ADR-0149. Test: tests/test_hamtningslage.py.

Hämtningsläget: hur många dokument de levande källorna har, och hur många av
dem som är hämtade. Formatet står i docs/03-ARKITEKTUR.md#hämtningsläget.
"""

import json

from kommunhandlingar.konvertering.kvalitet import EJ_HAMTAD
from kommunhandlingar.poolskrivning import Steg2


def ar_hamtad(steg: Steg2, kallnyckel: str) -> bool:
    if kallnyckel in steg.pool.tidigare:
        return True
    sokvag = steg.pool.efter_nyckel.get(kallnyckel)
    return bool(sokvag) and steg.pool.efter_sokvag[sokvag]["kvalitet"] != EJ_HAMTAD


def rakna(steg: Steg2) -> dict[str, int]:
    hamtade = sum(ar_hamtad(steg, nyckel) for nyckel in steg.nycklar)
    return {"hittade": len(steg.nycklar), "hamtade": hamtade}


def skriv(steg: Steg2) -> None:
    fil = steg.data.parent / "hamtningslage" / f"{steg.kommun}.json"
    fil.parent.mkdir(exist_ok=True)
    fil.write_text(json.dumps(rakna(steg)) + "\n", encoding="utf-8")
