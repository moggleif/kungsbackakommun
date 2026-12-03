"""Krav: K84 i docs/02-KRAV.md, ADR-0105 och ADR-0138. Test: tests/test_kalibrering.py.

Urvalet av textlagersidor att kalibrera väg H på. En sida kan väljas när
den har textlager (`ok`), inte har obekräftade tal och har minst 15 tal i
poolens text. Dokumentet ska vara en enda PDF på högst 20 MB. Dokumenten
blandas med ett fast frö, så att samma urval går att ta om, och högst tre
sidor tas ur varje dokument, slumpade bland de som kan väljas. En PDF som
flera dokument pekar på tas en gång. Kalibreringen tar dokumenten i tur
och ordning tills tillräckligt många sidor är mätta, så att en PDF som
inte går att hämta ersätts av nästa.

Urvalet kan också läsas ur en CSV med en rad per dokument (`las`), som
kalibreringen skriver (`skriv`). Så frysts ett urval: dess sidor ändras
inte när poolen ändras, så att kalibreringen i en PR bara mäter det som
koden ändrat.
"""

import csv
import random
import re
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from kommunhandlingar import frontmatter, pool
from kommunhandlingar.konvertering import vag_h

MINST_TAL = 15
STORST = 20_000_000
PER_DOKUMENT = 3
SIDMARKERING = re.compile(r"^<!-- sida (\d+) -->$", re.MULTILINE)


@dataclass(frozen=True)
class Prov:
    fil: str
    url: str
    sha256: str
    sidor: list[int]


def kandidater(data: Path, fro: int) -> Iterator[Prov]:
    """Dokumenten som kan ge sidor, i fröets ordning, en gång per PDF."""
    dokument = list(pool.dokumenten(data))
    random.Random(fro).shuffle(dokument)
    sedda = set()
    for fil, falt, text in dokument:
        namn = str(fil.relative_to(data))
        sidor = valda(falt, text, random.Random(f"{fro}:{namn}"))
        if sidor and falt["sha256"] not in sedda:
            sedda.add(falt["sha256"])
            yield Prov(namn, falt["kalla_url"], falt["sha256"], sidor)


def valda(falt: dict, text: str, slump: random.Random) -> list[int]:
    """Dokumentets slumpade sidor, eller inga när det inte kan ge några."""
    if falt["kalla_url"].startswith(("[", "null")):
        return []
    if falt["bytes"] == "null" or int(falt["bytes"]) > STORST:
        return []
    sidor = mojliga(falt, frontmatter.brodtext(text))
    return sorted(slump.sample(sidor, min(PER_DOKUMENT, len(sidor))))


def mojliga(falt: dict[str, str], brodtext: str) -> list[int]:
    kvalitet = frontmatter.lista(falt["kvalitet_per_sida"])
    obekraftade = {int(s) for s in frontmatter.lista(falt["tal_obekraftade"])}
    delar = SIDMARKERING.split(brodtext)[1:]
    texter = {int(n): t for n, t in zip(delar[::2], delar[1::2], strict=True)}
    return [
        n
        for n, k in enumerate(kvalitet, 1)
        if k == "ok"
        and n not in obekraftade
        and len(vag_h.tal(texter.get(n, ""))) >= MINST_TAL
    ]


def las(fil: Path) -> list[Prov]:
    with fil.open(encoding="utf-8", newline="") as f:
        return [
            Prov(r["fil"], r["url"], r["sha256"], [int(n) for n in r["sidor"].split()])
            for r in csv.DictReader(f)
        ]


def skriv(prover: list[Prov], fil: Path) -> None:
    with fil.open("w", encoding="utf-8", newline="") as f:
        skrivare = csv.writer(f)
        skrivare.writerow(["fil", "url", "sha256", "sidor"])
        skrivare.writerows(
            [p.fil, p.url, p.sha256, " ".join(map(str, p.sidor))] for p in prover
        )
