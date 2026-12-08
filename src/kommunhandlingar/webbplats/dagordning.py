"""Krav: K54 och K118 i docs/02-KRAV.md, ADR-0078 och ADR-0141.
Test: tests/test_dagordning.py.

Kallelsens dagordning: tabellraderna som börjar med punktens nummer, med
ärendet, beteckningen och förslaget. En rad som konverteringen skrev som
löptext ger numret och diarienumret, men varken rubrik eller förslag.
En rad utan nummer med bara ärendets cell ifylld, som "Beslutsärenden",
är rubriken för punkterna efter den: deras avsnitt. Har raden ett
klockslag, som "Paus 14:40-14:50", är den en paus och inget avsnitt.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from itertools import takewhile

from kommunhandlingar.diarienummer import UTAN_ETIKETT, normaliserat

TABELLRAD = re.compile(r"^\| (\d+)\. \| (.*?) \| (.*?) \| (.*?) \|$", re.MULTILINE)
AVSNITTSRAD = re.compile(r"^\| +\| ([^|]*?\S) \| +\| +\|$", re.MULTILINE)
LOPTEXT = re.compile(r"^(\d+)\\\. .+? (\d{4}-\d+) ", re.MULTILINE)
# Föredragandena och föredragningens tid står efter rubriken i samma cell.
# Klockslaget är ett intervall, så att en fastighetsbeteckning som `5:91 -`
# inte tas för ett. Äldre kallelser skriver `Klockan 13.00-13.30`,
# `(kl. 14.10-14.20)`, `Tid: 19:30 – 19:45` eller `ca 13.00-15.00`.
EFTER_RUBRIKEN = re.compile(
    r"Föredrag(?:ande|are)"
    r"|\(?(?i:klockan|kl\.?|tid:|ca)?\s*\d{1,2}[.:]\d{2}\s*[–-]\s*\d{1,2}[.:]\d{2}"
)
FOREDRAGANDE = re.compile(r"\s*Föredrag(?:ande|are):.*")
# Nämndernas kallelser delar numret över raderna i cellen (`GA-2026-` och
# `00059`) och skriver ibland föredragandena efter det. Äldre former, som
# `KS/2019:177`, läses som numret står (`diarienummer.UTAN_ETIKETT`).
DIARIENUMMER = re.compile(r"((?:[A-ZÅÄÖ]{1,5}-)?\d{4})[ –-]+(\d{3,6})\b")
FORSLAG = "Förslag till beslut"


@dataclass(frozen=True)
class Punkt:
    nummer: int
    rubrik: str
    diarienummer: str
    # Förslagets stycken: tomt när kallelsen inte har något, `None` när det
    # inte gick att läsa.
    forslag: tuple[str, ...] | None
    # Kallelsens rubrik för punkten, som "Beslutsärenden"; tomt utan.
    avsnitt: str = ""


def dagordning(kallelse: str) -> list[Punkt]:
    punkter, rubriker = {}, avsnitten(kallelse)
    for rad in TABELLRAD.finditer(kallelse):
        nummer, arende, beteckning, forslag = rad.groups()
        punkter[int(nummer)] = Punkt(
            int(nummer),
            rubrik(arende),
            diarienummer(beteckning),
            stycken(forslag),
            avsnittet(rubriker, rad.start()),
        )
    for rad in LOPTEXT.finditer(kallelse):
        nummer, avsnitt = int(rad[1]), avsnittet(rubriker, rad.start())
        punkter.setdefault(nummer, Punkt(nummer, "", rad[2], None, avsnitt))
    return [punkter[n] for n in sorted(punkter)]


# Avsnitten med var de börjar, i kallelsens ordning.
def avsnitten(kallelse: str) -> list[tuple[int, str]]:
    rader = (
        (r.start(), fogat(r[1].split("<br>"))) for r in AVSNITTSRAD.finditer(kallelse)
    )
    return [(start, text) for start, text in rader if not EFTER_RUBRIKEN.search(text)]


# Avsnittet som börjat närmast före raden.
def avsnittet(rubriker: list[tuple[int, str]], rad: int) -> str:
    return next((text for start, text in reversed(rubriker) if start < rad), "")


def rubrik(cell: str) -> str:
    rader = cell.split("<br>")
    text = fogat(takewhile(lambda r: not EFTER_RUBRIKEN.match(r.strip()), rader))
    return FOREDRAGANDE.sub("", text)


def diarienummer(cell: str) -> str:
    text = fogat(cell.split("<br>"))
    if traff := DIARIENUMMER.search(text):
        return f"{traff[1]}-{traff[2]}"
    aldre = UTAN_ETIKETT.search(text)
    return normaliserat(aldre[0]) if aldre else ""


# Raderna blir en text och Markdowns escapning tas bort. En rad som slutar
# med bindestreck fogas till nästa utan mellanslag; bindestrecket står
# kvar, eftersom det lika gärna kan höra till ett sammansatt ord.
def fogat(rader: Iterable[str]) -> str:
    text = ""
    for rad in (r.strip() for r in rader):
        text += rad if text.endswith("-") or not text else " " + rad
    return re.sub(r"\\(.)", r"\1", text)


# En ny rubrik "Förslag till beslut …" och en rad som slutar med punkt
# eller kolon avslutar ett stycke.
def stycken(cell: str) -> tuple[str, ...]:
    resultat, aktuellt = [], []
    for rad in (r.strip() for r in cell.split("<br>") if r.strip()):
        if rad.startswith(FORSLAG) and aktuellt:
            resultat.append(fogat(aktuellt))
            aktuellt = []
        aktuellt.append(rad)
        if rad.startswith(FORSLAG) or rad.endswith((".", ":")):
            resultat.append(fogat(aktuellt))
            aktuellt = []
    return tuple(resultat + ([fogat(aktuellt)] if aktuellt else []))
