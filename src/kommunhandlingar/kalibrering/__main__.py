"""Krav: K84 i docs/02-KRAV.md, ADR-0105 och ADR-0138. Test: tests/test_kalibrering.py.

`python -m kommunhandlingar.kalibrering <datakatalog> <utkatalog> [--antal N]
[--fro F] [--urval CSV]`. Väljer textlagersidor ur poolen (`urval`), eller
läser dem ur ett fryst urval, hämtar varje PDF med poolens hämtning och
kontrollerar dess sha256, mäter väg H på sidorna (`matning`) och skriver
`rader.csv` och `rapport.md` i utkatalogen. Dokumenten tas i urvalets
ordning tills `--antal` sidor är mätta. `urval.csv` i utkatalogen är de
dokument som gav mätta sidor och `RESERV` som står närmast i tur, för en
PDF som inte går att hämta när urvalet frysts (K115). Är
kravet inte uppfyllt, eller är för få sidor mätta, avslutas kommandot
med kod 1. `hamtning.toml` läses i katalogen ovanför datakatalogen, som
i ett datarepo. En PDF
vars sha256 har ändrats i källan, eller som inte går att hämta, räknas i
rapporten och mäts inte. PDF:en raderas när den är mätt (ADR-0001).
"""

import argparse
import hashlib
import sys
import tempfile
from collections.abc import Iterator
from contextlib import closing
from dataclasses import replace
from itertools import islice
from pathlib import Path
from typing import NamedTuple

import pdfplumber
import pypdfium2 as pdfium

from kommunhandlingar.fel import Hamtfel
from kommunhandlingar.hamtning import installningar
from kommunhandlingar.hamtning.klient import Klient
from kommunhandlingar.kalibrering import matning, rapport, urval
from kommunhandlingar.konvertering import radlasning

RESERV = 80


class Pdf(NamedTuple):
    pdfium: pdfium.PdfDocument
    plumber: pdfplumber.PDF


def main(argv: list[str] | None = None) -> None:
    a = argumenten(argv)
    klient = Klient(installningar.las(a.data.parent / installningar.VAR))
    resultat = rapport.Resultat(a.antal)
    prover = iter(urval.las(a.urval) if a.urval else urval.kandidater(a.data, a.fro))
    matta = mat_tills_klart(klient, prover, resultat)
    a.ut.mkdir(parents=True, exist_ok=True)
    rapport.skriv(resultat, a.ut)
    urval.skriv([*matta, *islice(prover, RESERV)], a.ut / "urval.csv")
    if not rapport.uppfyllt(resultat):
        sys.exit(1)


def mat_tills_klart(
    klient: Klient, prover: Iterator[urval.Prov], resultat: rapport.Resultat
) -> list[urval.Prov]:
    """Dokumenten som gav mätta sidor, med de sidor som prövades, i tur och
    ordning."""
    matta = []
    for prov in prover:
        kvar = resultat.antal - len(resultat.sidor)
        fore, provat = len(resultat.sidor), replace(prov, sidor=prov.sidor[:kvar])
        mat_dokument(klient, provat, resultat)
        if len(resultat.sidor) > fore:
            matta.append(provat)
        if len(resultat.sidor) >= resultat.antal:
            break
    return matta


def argumenten(argv: list[str] | None) -> argparse.Namespace:
    tolk = argparse.ArgumentParser(prog="python -m kommunhandlingar.kalibrering")
    tolk.add_argument("data", type=Path)
    tolk.add_argument("ut", type=Path)
    tolk.add_argument("--antal", type=int, default=300)
    tolk.add_argument("--fro", type=int, default=411)
    tolk.add_argument("--urval", type=Path)
    return tolk.parse_args(argv)


def mat_dokument(klient: Klient, prov: urval.Prov, resultat: rapport.Resultat):
    with tempfile.TemporaryDirectory() as katalog:
        fil = Path(katalog) / "dokument.pdf"
        try:
            klient.fil(prov.url, fil)
        except Hamtfel as fel:
            resultat.ej_matta.append((prov, f"hämtning: {fel.orsak}"))
            return
        if hashlib.sha256(fil.read_bytes()).hexdigest() != prov.sha256:
            resultat.ej_matta.append((prov, "sha256 ändrad i källan"))
            return
        mat_sidor(fil, prov, resultat)


def mat_sidor(fil: Path, prov: urval.Prov, resultat: rapport.Resultat) -> None:
    with pdfplumber.open(fil) as plumber, closing(pdfium.PdfDocument(fil)) as dok:
        utfall = {nummer: mat_sida(Pdf(dok, plumber), nummer) for nummer in prov.sidor}
    for nummer, sida in utfall.items():
        if isinstance(sida, str):
            resultat.ej_matta.append((prov, sida))
        else:
            resultat.sidor.append((prov, nummer, sida))


def mat_sida(pdf: Pdf, nummer: int) -> matning.Sidutfall | str:
    """Sidans utfall, eller varför den inte gick att mäta."""
    try:
        return matning.mat(*pdf, nummer)
    except radlasning.Fallerade:
        return f"Tesseract fallerade på sidan {nummer}"


if __name__ == "__main__":
    main()
