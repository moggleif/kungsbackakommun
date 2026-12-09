"""Krav: K117 i docs/02-KRAV.md, ADR-0140. Kod: src/kommunhandlingar/webbplats/
lokalbudget.py, lokalbudgetsida.py, lokalbehov_kommunen.py, sparsak.py,
oversikt.py, lokalbehovsslag.py, inlasning.py och bygg.py."""

import shutil
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

from kommunhandlingar.fel import Datafel
from kommunhandlingar.konfiguration import las as las_kommun
from kommunhandlingar.webbplats import lokalbudget, spar
from kommunhandlingar.webbplats.bygg import bygg
from kommunhandlingar.webbplats.lokalbehov_kommunen import lokalbehov_kommunen
from kommunhandlingar.webbplats.lokalbehovsslag import LOKALBEHOV
from tests.aren import aren
from tests.poolfall import dokumenten, sammanhang, skriv, tillfallig_pool
from tests.test_lokalbehov import ANDRAS, BUDGETENS, NAMNDENS, RADER, RUBRIK
from tests.test_mal import BUDGET, ROT
from tests.test_webbplats import FIXTURER, REPO, TID, exempelby

LOKALPLAN = "bun/2026/2026-06-09/handlingar.md"
LOKALPLANENS = """<!-- sida 1 -->

Investeringsbudget för nya lokaler och boenden
Plan 2027 Plan 2028
755 1 098

Hyreskostnader för nya lokaler
Plan 2027 Plan 2028
51,3 62,2
"""
BUN = f"bun,Ny förskola,2025,lokalplan,1412,1412 Idrottshall,{ANDRAS}#sida-1,\n"
KLAR = 'bun,Ny förskola,2026,klar,"2027, 2028",Plan 2027 Plan 2028,{}#sida-1,ja\n'
STEGEN = RADER + BUN + KLAR.format(LOKALPLAN)
BUDGETRUBRIK = "post,planar,mnkr,kalla,tolkad\n"
BUDGETRADER = (
    f"Investeringsbudget,2027,755,{LOKALPLAN}#sida-1,\n"
    f"Investeringsbudget,2028,1 098,{LOKALPLAN}#sida-1,\n"
    f'Hyreskostnader,2027,"51,3",{LOKALPLAN}#sida-1,ja\n'
)
POOL = dokumenten(
    {BUDGET: NAMNDENS, ANDRAS: BUDGETENS, LOKALPLAN: LOKALPLANENS}, "[ok, ok]"
)


@contextmanager
def budgeten(rader: str = BUDGETRADER, rubrik: str = BUDGETRUBRIK):
    with tillfallig_pool(rubrik, rader, POOL) as (fil, data):
        yield lokalbudget.las(fil, exempelby(), data)


def sidan() -> str:
    with tillfallig_pool(RUBRIK, STEGEN, POOL) as (fil, data):
        stegen = spar.lasare(LOKALBEHOV)(fil, exempelby(), data)
    with budgeten() as poster:
        vald = sammanhang(
            aren=aren(stegen), spar={"lokalbehov": stegen}, lokalbudget=poster
        )
    return lokalbehov_kommunen(vald)


class TestBudgetfilen(unittest.TestCase):
    def stoppas(self, rader: str, rubrik: str = BUDGETRUBRIK) -> str:
        with self.assertRaises(Datafel) as fel, budgeten(rader, rubrik):
            pass
        return str(fel.exception)

    def test_raderna_lases(self):
        with budgeten() as poster:
            self.assertEqual(len(poster), 3)
            self.assertEqual(poster[1].mnkr, "1 098")
            self.assertEqual(poster[0].budget, "2026-06-09")

    def test_fel_som_stoppar(self):
        rad = f"Investeringsbudget,2027,755,{LOKALPLAN}#sida-1,\n"
        for andrad, fel in [
            (rad.replace(",2027,", ",27,"), "'27'"),
            (rad.replace(",755,", ",sju,"), "inte ett tal"),
            (rad.replace("Investeringsbudget", ""), "tom"),
            (rad.replace("bun/", "kun/"), "'kun'"),
            (rad.replace("#sida-1", "#sida-9"), "ingen sida"),
            (rad.replace("Investeringsbudget", "Driftbudget"), "posten står inte"),
            (rad.replace(",2027,", ",2031,"), "planåret står inte"),
            (rad.replace(",755,", ",756,"), "beloppet står inte"),
            (rad.replace(",755,", ",55,"), "beloppet står inte"),
            (rad.replace(",755,", ",9,"), "beloppet står inte"),
            (rad.replace(",755,", ",51,"), "beloppet står inte"),
            (rad.replace(",\n", ",kanske\n"), "'kanske'"),
            (rad + rad, "rad 3: posten och planåret står redan"),
        ]:
            self.assertIn(fel, self.stoppas(andrad))
        self.assertIn("rubrikerna", self.stoppas(BUDGETRADER, "post,planar\n"))


class TestSidan(unittest.TestCase):
    def test_alla_organs_behov_i_kommunfilens_ordning_med_organets_namn(self):
        html = sidan()
        self.assertEqual(html.count("<tr data-mal"), 3)
        self.assertEqual(html.count("<article"), 3)
        bun, fsn = html.index("Ny förskola</a>"), html.index("Idrottshall</a>")
        self.assertLess(bun, fsn)
        self.assertIn("Ny förskola</a> <small>Barn- och ungdomsnämnden</small>", html)
        self.assertIn("<span>Förskole- och skolnämnden</span>", html)

    def test_urvalet_per_organ_och_fas(self):
        html = sidan()
        self.assertIn('data-urval="organ-bun">Barn- och ungdomsnämnden', html)
        self.assertIn('data-urval="senaste">I nämndens senaste lokalbehov', html)
        self.assertIn('data-urval="lokalplan">I lokalplanen', html)
        self.assertIn('data-slag="lokalplan klar organ-bun"', html)

    def test_sammandraget_per_fas_och_organ(self):
        html = sidan()
        self.assertIn("<h3>Behov per organ</h3>", html)
        self.assertIn("<dt>Förskole- och skolnämnden</dt><dd>2</dd>", html)
        self.assertIn("<dt>i lokalplanen</dt><dd>2</dd>", html)

    def test_budgeten_per_budget_och_planar_med_kallor(self):
        html = sidan()
        tabell = html.split("<caption>Investeringsbudget")[1].split("</table>")[0]
        self.assertIn('<th scope="col">2028</th>', tabell)
        self.assertIn('<th scope="row">2026-06-09</th>', tabell)
        self.assertIn('href="../bun/2026/2026-06-09/handlingar.html#sida-1"', tabell)
        self.assertIn(">1 098</a>", tabell)
        hyra = html.split("<caption>Hyreskostnader")[1].split("</table>")[0]
        self.assertIn(">51,3</a> <small>tolkad</small></td><td></td>", hyra)

    def test_utan_budget_ingen_budgettabell(self):
        with tillfallig_pool(RUBRIK, STEGEN, POOL) as (fil, data):
            stegen = spar.lasare(LOKALBEHOV)(fil, exempelby(), data)
        html = lokalbehov_kommunen(
            sammanhang(aren=aren(stegen), spar={"lokalbehov": stegen})
        )
        self.assertNotIn('id="budgeten"', html)
        self.assertIn("<script>", html)


class TestKlar(unittest.TestCase):
    def stoppas(self, rad: str) -> str:
        with (
            self.assertRaises(Datafel) as fel,
            tillfallig_pool(RUBRIK, rad, POOL) as (
                fil,
                data,
            ),
        ):
            spar.lasare(LOKALBEHOV)(fil, exempelby(), data)
        return str(fel.exception)

    def test_aren_provas_ett_och_ett_mot_sidan(self):
        rad = KLAR.format(LOKALPLAN)
        self.assertIn("värdet står inte", self.stoppas(rad.replace("2028", "2031", 1)))
        self.assertIn(
            "inte ett eller flera årtal",
            self.stoppas(rad.replace('"2027, 2028"', "snart")),
        )
        self.assertIn(
            "värdet '' för klar", self.stoppas(rad.replace('"2027, 2028"', ""))
        )

    def test_tabellen_med_aret_per_budget(self):
        html = sidan()
        tabell = html.split('<table class="klar">')[1].split("</table>")[0]
        self.assertIn('<th scope="col">Budget 2026</th>', tabell)
        self.assertIn("Ny förskola <small>Barn- och ungdomsnämnden</small>", tabell)
        self.assertIn(">2027, 2028</a> <small>tolkad</small></td>", tabell)
        self.assertNotIn("Idrottshall", tabell)
        self.assertIn('class="fas klar"', html)


class TestBygg(unittest.TestCase):
    def bygg(self, filer: dict[str, str]) -> Path:
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        rot, ut = tmp / "repo", tmp / "ut"
        (rot / "kommuner").mkdir(parents=True)
        shutil.copy(FIXTURER / "exempelby.toml", rot / "kommuner")
        skriv(rot / "data" / "exempelby", POOL)
        skriv(rot, filer)
        bygg(rot, ut, REPO, TID)
        return ut / "exempelby"

    def test_sidan_byggs_och_lankas_fran_kommunen_och_namnden(self):
        ut = self.bygg(
            {
                "lokalbehov/exempelby.csv": RUBRIK + STEGEN,
                "lokalbudget/exempelby.csv": BUDGETRUBRIK + BUDGETRADER,
            }
        )
        html = (ut / "kommunen" / "lokalbehov.html").read_text()
        self.assertIn("1 098", html)
        oversikten = (ut.parent / "exempelby.html").read_text()
        self.assertIn(
            '<a href="exempelby/kommunen/lokalbehov.html">Hela kommunen</a>', oversikten
        )
        self.assertIn(">3 behov</a>", oversikten)
        namndens = (ut / "fsn" / "lokalbehov.html").read_text()
        self.assertIn('href="../kommunen/lokalbehov.html"', namndens)
        llms = (ut.parent / "llms.txt").read_text()
        self.assertIn("[Budgeten för nya lokaler](", llms)

    def test_utan_lokalbehov_ingen_sida_och_ingen_rad(self):
        ut = self.bygg({})
        self.assertFalse((ut / "kommunen").exists())
        self.assertNotIn("Hela kommunen", (ut.parent / "exempelby.html").read_text())

    def test_budgetfil_utan_kommunfil_stoppar_bygget(self):
        with self.assertRaises(Datafel):
            self.bygg({"lokalbudget/exempelbyn.csv": BUDGETRUBRIK + BUDGETRADER})


class TestKungsbacka(unittest.TestCase):
    def test_budgetfilen_gar_ihop_med_kommunfilen_och_poolen(self):
        kungsbacka = las_kommun(ROT / "kommuner" / "kungsbacka.toml")
        fil = ROT / "lokalbudget" / "kungsbacka.csv"
        poster = lokalbudget.las(fil, kungsbacka, ROT / "data" / "kungsbacka")
        self.assertEqual(
            {p.post for p in poster}, {"Investeringsbudget", "Hyreskostnader"}
        )
        self.assertEqual(fil.read_bytes().count(b"\r"), 0)
