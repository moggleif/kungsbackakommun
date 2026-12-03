"""Krav: K57 i docs/02-KRAV.md, ADR-0080.
Kod: src/kommunhandlingar/adaptrar/meetingsplus.py och meetingsplus_html.py.

Sidorna under tests/fixtures/meetingsplus/ är Region Hallands, sparade
2026-11-15."""

import copy
import unittest
from datetime import date
from pathlib import Path

from kommunhandlingar.adaptrar.meetingsplus import kalla_av, las_mote, upptack
from kommunhandlingar.fel import Hamtfel, Konfigurationsfel
from kommunhandlingar.kandidat import Kallsida

SIDOR = Path(__file__).parent / "fixtures" / "meetingsplus"
BAS = "https://politik.regionhalland.se/committees"
SJUKHUS = f"{BAS}/driftnamnden-hallands-sjukhus"
SAMLING = f"{BAS}/regionfullmaktige/mote-2014-01-01"
POST = {
    "adapter": "meetingsplus",
    "sidor": {"rf": f"{BAS}/regionfullmaktige", "hs": SJUKHUS},
    "samlingsmoten": [SAMLING],
    "monster": [
        {"typ": "protokoll", "regex": r"(?P<ar>\d{4})-(?P<manad>\d{2})-(?P<dag>\d{2})"}
    ],
}
ORGAN = ["rf", "hs"]


def html(namn: str) -> str:
    return (SIDOR / namn).read_text(encoding="utf-8")


def kalla(post: dict = POST):
    return kalla_av(post, ORGAN, "kalla 1")


class TestMotessidan(unittest.TestCase):
    def setUp(self):
        self.mote = f"{SJUKHUS}/mote-2026-09-30"
        fynd = las_mote(
            kalla(), Kallsida("hs", self.mote), html("mote-2026-09-30.html")
        )
        self.kandidater, self.avvisade = fynd.kandidater, fynd.avvisade

    def test_kallelse_protokoll_och_bilagor(self):
        typer = [k.typ for k in self.kandidater]
        self.assertEqual(
            (typer.count("kallelse"), typer.count("protokoll"), typer.count("bilaga")),
            (2, 1, 7),
        )
        self.assertEqual(self.avvisade, [])

    def test_datumet_och_kallan_ar_motets(self):
        self.assertEqual({k.datum for k in self.kandidater}, {date(2026, 9, 30)})
        self.assertEqual({k.kalla for k in self.kandidater}, {self.mote})

    def test_kallnyckeln_ar_sokvagen_och_adressen_oppnar_filen(self):
        protokoll = next(k for k in self.kandidater if k.typ == "protokoll")
        sokvag = (
            "/committees/driftnamnden-hallands-sjukhus/mote-2026-09-30"
            "/protocol/protokoll-dn-hs-2026-09-30pdf"
        )
        self.assertEqual(protokoll.kallnyckel, f"meetingsplus:{sokvag}")
        self.assertEqual(
            protokoll.url,
            f"https://politik.regionhalland.se{sokvag}?downloadMode=open",
        )

    def test_filnamnet_ar_lanktexten_eller_adressens_sista_del(self):
        namn = {k.filnamn for k in self.kandidater}
        self.assertIn("Beslutsförslag uppföljning intern kontrollplan 2026.pdf", namn)
        self.assertIn("protokoll-dn-hs-2026-09-30pdf", namn)

    def test_protokollets_bilagor_bara_med_eget_filnamn(self):
        mote = f"{BAS}/driftnamnden-kollektivtrafik/mote-2023-01-20-12741"
        kandidater = las_mote(
            kalla(), Kallsida("hs", mote), html("mote-med-protokollets-bilagor.html")
        ).kandidater
        bilagor = [k for k in kandidater if k.typ == "bilaga"]
        self.assertEqual(len(bilagor), 12)
        self.assertTrue(all("/agenda/" in k.kallnyckel for k in bilagor))
        self.assertEqual({k.datum for k in kandidater}, {date(2023, 1, 20)})

    def test_en_bilaga_bara_under_protokollet_blir_en_kandidat(self):
        mote = f"{SJUKHUS}/mote-2026-01-01"
        sida = (
            '<a href="/w/mote-2026-01-01/agenda/apdf?downloadMode=open">A.pdf</a>'
            '<a href="/w/mote-2026-01-01/protocol/apdf?downloadMode=open">A.pdf</a>'
            '<a href="/w/mote-2026-01-01/protocol/bpdf?downloadMode=open">B.pdf</a>'
        )
        kandidater = las_mote(kalla(), Kallsida("hs", mote), sida).kandidater
        self.assertEqual(
            [(k.typ, k.kallnyckel) for k in kandidater],
            [
                ("bilaga", "meetingsplus:/w/mote-2026-01-01/agenda/apdf"),
                ("bilaga", "meetingsplus:/w/mote-2026-01-01/protocol/bpdf"),
            ],
        )

    def test_en_fil_som_inte_ar_pdf_blir_ingen_kandidat(self):
        sida = f'<a href="{BAS}/x/agenda/lista-xlsx?downloadMode=open">Lista.xlsx</a>'
        fynd = las_mote(kalla(), Kallsida("hs", f"{SJUKHUS}/mote-2026-01-01"), sida)
        self.assertEqual(fynd.kandidater, [])
        self.assertEqual(
            [(a.filnamn, a.orsak) for a in fynd.avvisade],
            [("Lista.xlsx", "inte en PDF")],
        )


class TestSamlingsmoten(unittest.TestCase):
    def test_typ_och_datum_ur_filnamnet(self):
        fynd = las_mote(kalla(), Kallsida("rf", SAMLING), html("samlingsmote.html"))
        self.assertEqual({k.typ for k in fynd.kandidater}, {"protokoll"})
        self.assertEqual(
            [k.datum for k in fynd.kandidater],
            [date(2014, 4, 16), date(2014, 6, 18), date(2014, 10, 8),
             date(2014, 11, 5), date(2014, 12, 10)],
        )  # fmt: skip
        self.assertEqual({k.hinder for k in fynd.kandidater}, {""})
        self.assertEqual(fynd.avvisade, [])

    def test_en_fil_utan_datum_blir_en_bilaga_som_inte_hamtas(self):  # K114
        sida = f'<a href="{SAMLING}/agenda/manualpdf?downloadMode=open">Manual.pdf</a>'
        fynd = las_mote(kalla(), Kallsida("rf", SAMLING), sida)
        self.assertEqual(fynd.avvisade, [])
        [fil] = fynd.kandidater
        self.assertEqual(
            (fil.typ, fil.datum, fil.hinder, fil.filnamn),
            ("bilaga", date(2014, 1, 1), "utan-datum", "Manual.pdf"),
        )

    def test_ett_datum_som_inte_finns_blir_ingen_kandidat(self):
        sida = f'<a href="{SAMLING}/agenda/ppdf?downloadMode=open">P 2014-31-08.pdf</a>'
        fynd = las_mote(kalla(), Kallsida("rf", SAMLING), sida)
        self.assertEqual(fynd.kandidater, [])
        self.assertIn("datumet finns inte", fynd.avvisade[0].orsak)


class TestUpptack(unittest.TestCase):
    def test_organsidan_och_varje_mote_hamtas(self):
        mote = f"{SJUKHUS}/mote-2026-09-30"
        sidor = {
            POST["sidor"]["rf"]: "",
            SJUKHUS: f'<a href="{mote}">Möte</a>',
            mote: html("mote-2026-09-30.html"),
        }
        kandidater = upptack(kalla(), sidor.__getitem__).kandidater
        self.assertEqual(len(kandidater), 10)
        self.assertEqual({k.organ for k in kandidater}, {"hs"})

    def test_ett_mote_som_inte_gar_att_hamta_stoppar_bara_sin_dag(self):
        moten = [f"{SJUKHUS}/mote-2026-09-30", f"{SJUKHUS}/mote-2026-09-30-1"]
        moten.append(f"{SJUKHUS}/mote-2026-10-01")
        sidor = {
            POST["sidor"]["rf"]: "",
            SJUKHUS: "".join(f'<a href="{m}">Möte</a>' for m in moten),
            moten[1]: protokollet(moten[1]),
            moten[2]: protokollet(moten[2]),
        }

        def hamta(adress: str) -> str:
            if adress not in sidor:
                raise Hamtfel("anslutning", adress)
            return sidor[adress]

        fynd = upptack(kalla(), hamta)
        self.assertEqual([k.datum for k in fynd.kandidater], [date(2026, 10, 1)])
        self.assertEqual(
            [(a.kalla, a.filnamn, a.orsak) for a in fynd.avvisade],
            [(moten[0], "mötessidan", "anslutning")],
        )


def protokollet(mote: str) -> str:
    return f'<a href="{mote}/protocol/ppdf?downloadMode=open">Öppna protokoll</a>'


class TestKallan(unittest.TestCase):
    def test_samlingsmote_utan_organsida_stoppar(self):
        for adress in (
            "https://annan.se/committees/regionstyrelsen/mote-2013-01-01",
            f"{BAS}/arkiv/regionstyrelsen/mote-2013-01-01",
        ):
            post = copy.deepcopy(POST)
            post["samlingsmoten"] = [adress]
            with self.subTest(adress), self.assertRaises(Konfigurationsfel):
                kalla(post)

    def test_samlingsmote_under_en_annan_organsida_bredvid(self):
        post = copy.deepcopy(POST)
        post["samlingsmoten"] = [f"{BAS}/regionens-revisorer/mote-2018-01-01"]
        self.assertEqual(len(kalla(post).samlingsmoten), 1)

    def test_samlingsmotet_skrivs_som_upptackten_skriver_det(self):
        post = copy.deepcopy(POST)
        post["samlingsmoten"] = [f"{SAMLING}/"]
        self.assertEqual(kalla(post).samlingsmoten, (SAMLING,))

    def test_samlingsmote_som_inte_ar_ett_mote_under_organsidan_stoppar(self):
        for adress in (f"{SAMLING}/agenda", f"{BAS}/regionfullmaktige/arkiv"):
            post = copy.deepcopy(POST)
            post["samlingsmoten"] = [adress]
            with self.subTest(adress), self.assertRaises(Konfigurationsfel):
                kalla(post)

    def test_okant_falt_och_okant_organ_stoppar(self):
        for andring in ({"rubrik": "x"}, {"sidor": {"okand": SJUKHUS}}):
            with self.subTest(andring), self.assertRaises(Konfigurationsfel):
                kalla(copy.deepcopy(POST) | andring)

    def test_samlingsmoten_och_monster_kan_utelamnas(self):
        post = {"adapter": "meetingsplus", "sidor": {"hs": SJUKHUS}}
        self.assertEqual(kalla(post).samlingsmoten, ())
