"""Krav: K125 i docs/02-KRAV.md, ADR-0149. Test: tests/test_hamtningslage.py.

Hämtningsläget: hur många dokument de levande källorna har, och hur många av
dem som är hämtade. Formatet står i docs/03-ARKITEKTUR.md#hämtningsläget.
"""

import json

from kommunhandlingar import frontmatter
from kommunhandlingar.arkivluckor import hel
from kommunhandlingar.pool import Pool
from kommunhandlingar.poolskrivning import Steg2


def hamtade(pool: Pool) -> set[str]:
    """Källnycklarna, också de tidigare, för varje dokument som är hämtat."""
    nycklar = set()
    for falt in filter(hel, pool.efter_sokvag.values()):
        nycklar.add(falt["kallnyckel"])
        nycklar.update(frontmatter.lista(falt["tidigare_kallnycklar"]))
    return nycklar


def skriv(steg: Steg2) -> None:
    antal = len(steg.nycklar & hamtade(steg.pool))
    fil = steg.data.parent / "hamtningslage" / f"{steg.kommun}.json"
    fil.parent.mkdir(exist_ok=True)
    lage = {"hittade": len(steg.nycklar), "hamtade": antal}
    fil.write_text(json.dumps(lage) + "\n", encoding="utf-8")
