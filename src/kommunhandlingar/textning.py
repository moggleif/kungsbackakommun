"""Krav: K124 i docs/02-KRAV.md, ADR-0148. Test: tests/test_textning.py.

`python -m kommunhandlingar.textning <kommunfil>` hämtar textningen för
varje rad i `inspelningar/<kommun>.csv` som har en, och skriver den som
Markdown i `textningar/<kommun>/<organ>/<år>/<datum>.md`, maskad som poolen
(docs/03-ARKITEKTUR.md#textningarna). En fil med samma källa och sha256
skrivs inte om.
"""

import argparse
import hashlib
import sys
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from kommunhandlingar import frontmatter, konfiguration, personuppgifter, vtt
from kommunhandlingar.fel import Datafel, Hamtfel, Konfigurationsfel
from kommunhandlingar.hamtning import installningar
from kommunhandlingar.hamtning.hamtare import Lasare
from kommunhandlingar.hamtning.klient import Klient
from kommunhandlingar.konfiguration import Kommun
from kommunhandlingar.konvertering import markdown
from kommunhandlingar.webbplats import inspelningar
from kommunhandlingar.webbplats.inspelningar import Inspelning


@dataclass(frozen=True)
class Korning:
    rot: Path
    kommun: Kommun
    lasare: Lasare
    tid: Callable[[], datetime]


def skriv_alla(k: Korning) -> list[Path]:
    fil = k.rot / "inspelningar" / f"{k.kommun.id}.csv"
    rader = inspelningar.las(fil, k.kommun, k.rot / "data" / k.kommun.id)
    return [s for i in rader if i.textning and (s := skriv(k, i)) is not None]


def skriv(k: Korning, i: Inspelning) -> Path | None:
    sokvag = k.rot / "textningar" / k.kommun.id / i.organ / i.datum[:4]
    sokvag /= f"{i.datum}.md"
    text = k.lasare.text(i.textning)
    if sokvag.exists() and samma(sokvag, i.textning, summa(text)):
        return None
    try:
        dokumentet = dokument(k, i, text)
    except ValueError as fel:
        raise Datafel(f"{i.textning}: {fel}") from None
    sokvag.parent.mkdir(parents=True, exist_ok=True)
    sokvag.write_text(dokumentet, encoding="utf-8")
    return sokvag


def samma(sokvag: Path, kalla_url: str, sha256: str) -> bool:
    falt = frontmatter.las(sokvag.read_text(encoding="utf-8"))
    return (falt["kalla_url"], falt["sha256"]) == (kalla_url, sha256)


def dokument(k: Korning, i: Inspelning, text: str) -> str:
    repliker = vtt.repliker(text)
    alla = falt(k, i, text) | {"repliker": len(repliker)}
    huvud = "".join(f"{n}: {frontmatter.varde_av(v)}\n" for n, v in alla.items())
    rubrik = f"# {k.kommun.organnamn(i.organ)} {i.datum}, textningen\n"
    stycken = personuppgifter.maska("".join(stycke(r) for r in repliker))
    return frontmatter.GRANS + huvud + frontmatter.GRANS + "\n" + rubrik + stycken


def falt(k: Korning, i: Inspelning, text: str) -> dict:
    return {
        "kommun": k.kommun.id,
        "organ": i.organ,
        "datum": i.datum,
        "inspelning": i.adress,
        "kalla_url": i.textning,
        "sha256": summa(text),
        "bytes": len(text.encode()),
        "hamtad": k.tid().isoformat(timespec="seconds"),
        "pipeline": f"kommunhandlingar {version('kommunhandlingar')}",
    }


# Klienten ger texten avkodad, så summan och storleken är textens som UTF-8.
def summa(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def stycke(r: vtt.Replik) -> str:
    timmar, resten = divmod(r.start, 3600)
    tid = f"{timmar:02}:{resten // 60:02}:{resten % 60:02}"
    return f"\n**{tid}** {markdown.i_raden(r.text)}".rstrip() + "\n"


def main(kommunfil: Path) -> list[Path]:
    rot = kommunfil.resolve().parent.parent
    klient = Klient(installningar.las(rot / installningar.VAR))
    return skriv_alla(Korning(rot, konfiguration.las(kommunfil), klient, nu))


def nu() -> datetime:
    return datetime.now(UTC)


def argument() -> argparse.Namespace:
    tolk = argparse.ArgumentParser(prog="python -m kommunhandlingar.textning")
    tolk.add_argument("kommunfil", type=Path)
    return tolk.parse_args()


if __name__ == "__main__":
    try:
        for skriven in main(argument().kommunfil):
            print(f"Skrev {skriven}")
    except (Konfigurationsfel, Datafel, Hamtfel, FileNotFoundError) as fel:
        sys.exit(f"Stoppad: {fel}")
