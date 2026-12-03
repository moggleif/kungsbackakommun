"""Krav: K2, K13, K16, K31, K45 och K114 i docs/02-KRAV.md. Test: tests/test_kandidat.py
och, för listan som steg 1 skriver och steg 2 läser, tests/test_upptack.py och
tests/test_hamta.py."""

import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

# Hindret för en fil i ett samlingsmöte som filnamnet inte daterar (ADR-0137).
UTAN_DATUM = "utan-datum"
# Ordningen inom ett organ (ADR-0010); också de typer som finns (K2).
TYPORDNING = ("protokoll", "kallelse", "bilaga", "handlingar")


@dataclass(frozen=True)
class Kandidat:
    organ: str
    datum: date
    typ: str
    url: str
    kalla: str
    kallnyckel: str
    filnamn: str
    # Ett möte i flera filer (ADR-0049): delarnas adresser i ordning.
    delar: tuple[str, ...] = ()
    # Platsens namn, när adaptern ger ett (ADR-0068).
    namn: str = ""
    # Orsakskoden när originalet inte ska hämtas, bara registreras som
    # saknat (ADR-0137).
    hinder: str = ""

    def kalla_url(self) -> str | list[str]:
        return list(self.delar) if self.delar else self.url

    def adresser(self) -> list[str]:
        return list(self.delar) or [self.url]


@dataclass(frozen=True)
class Kallsida:
    """Sidan där adaptern hittar filerna och organet de hör till."""

    organ: str
    adress: str


@dataclass(frozen=True)
class Avvisad:
    kalla: str
    filnamn: str
    orsak: str


@dataclass(frozen=True)
class Fynd:
    """Det en upptäckt ger. Noteringarna är det som hoppades över utan att
    vara en fil: en fråga arkivet inte svarade på, en sida som inte gick att
    läsa eller en tidsbudget som tog slut."""

    kandidater: list[Kandidat] = field(default_factory=list)
    avvisade: list[Avvisad] = field(default_factory=list)
    noteringar: list[str] = field(default_factory=list)

    def __add__(self, andra: "Fynd") -> "Fynd":
        return Fynd(
            self.kandidater + andra.kandidater,
            self.avvisade + andra.avvisade,
            self.noteringar + andra.noteringar,
        )


def ordna(kandidater: list[Kandidat], organordning: list[str]) -> list[Kandidat]:
    def nyckel(kandidat: Kandidat) -> tuple:
        return (
            organordning.index(kandidat.organ),
            TYPORDNING.index(kandidat.typ),
            kandidat.datum,
            kandidat.kallnyckel,
        )

    return sorted(kandidater, key=nyckel)


def ordna_bakat(kandidater: list[Kandidat], organordning: list[str]) -> list[Kandidat]:
    """Arkivets ordning (ADR-0018): det nyaste sammanträdet först, för alla organ."""

    def nyckel(kandidat: Kandidat) -> tuple:
        return (
            -kandidat.datum.toordinal(),
            organordning.index(kandidat.organ),
            TYPORDNING.index(kandidat.typ),
            kandidat.kallnyckel,
        )

    return sorted(kandidater, key=nyckel)


def lista(arbetskatalog: Path, kommun: str, arkiv: bool) -> Path:
    slag = ".arkiv" if arkiv else ""
    return arbetskatalog / f"{kommun}{slag}.kandidater.json"


def skriv(kandidater: list[Kandidat], fil: Path) -> None:
    poster = [asdict(k) | {"datum": k.datum.isoformat()} for k in kandidater]
    fil.write_text(json.dumps(poster, ensure_ascii=False, indent=1) + "\n", "utf-8")


def las(fil: Path) -> list[Kandidat]:
    poster = json.loads(fil.read_text(encoding="utf-8"))
    return [Kandidat(**p | lasta(p)) for p in poster]


def lasta(post: dict) -> dict:
    return {"datum": date.fromisoformat(post["datum"]), "delar": tuple(post["delar"])}
