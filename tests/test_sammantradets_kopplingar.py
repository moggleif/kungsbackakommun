"""Krav: K118 och K121 i docs/02-KRAV.md, ADR-0141 och ADR-0144.
Kod: punktoversikt.py, punktlankar.py, sammantradesbygge.py, kortkoppling.py
och sparkort.py i src/kommunhandlingar/webbplats/."""

import unittest

from kommunhandlingar.webbplats.bygg import bygg
from kommunhandlingar.webbplats.dagordning import Punkt
from kommunhandlingar.webbplats.sammantrade import Arende
from kommunhandlingar.webbplats.sammantradesbygge import punktadresser
from tests.test_dokumentindex import Index
from tests.test_webbplats import REPO, TID, dokument

RAD = "| {} | {} | {} | {} |"
HUVUD = [RAD.format("", "Ärende", "Beteckning", "Förslag"), "| --- | --- | --- | --- |"]
FORSLAG = "Förslag till beslut<br>FSN 2024-03-01, § 9<br>Nämnden godkänner<br>behovet."
KALLELSE = "\n".join(
    [
        *HUVUD,
        RAD.format("1.", "Val av ordförande", "2024-00030", ""),
        RAD.format("", "Beslutsärenden", "", ""),
        RAD.format("", "Paus 14:40-14:50", "", ""),
        RAD.format("2.", "Ny skola", "2024-00012", FORSLAG),
    ]
)
PROTOKOLL = """<!-- sida 1 -->

§ 4 Dnr FSN-2024-00012
Ny skola

Beslut

Nämnden godkänner behovet.
"""
TIDIGARE_KALLELSE = "\n".join([*HUVUD, RAD.format("7.", "Behovet", "2024-00012", "")])
TIDIGARE = "<!-- sida 1 -->\n\n§ 9 Dnr FSN-2024-00012\nBehovet anmäls\n"
SPAR = (
    "organ,arende,ar,fas,varde,text,kalla,tolkad\n"
    "fsn,Behovet,2024,beredning,,Behovet anmäls,"
    "fsn/2024/2024-03-01/protokoll.md#sida-1,\n"
)


class TestKopplingarna(Index):
    def bygg(self) -> str:
        self.spara("kallelse.md", dokument(typ="kallelse", text=KALLELSE))
        self.spara("protokoll.md", dokument(text=PROTOKOLL))
        tidigare = self.rot / "data" / "exempelby" / "fsn" / "2024" / "2024-03-01"
        tidigare.mkdir(parents=True)
        for typ, text in (("kallelse", TIDIGARE_KALLELSE), ("protokoll", TIDIGARE)):
            (tidigare / f"{typ}.md").write_text(
                dokument(datum="2024-03-01", typ=typ, text=text, per_sida="[ok]"),
                encoding="utf-8",
            )
        bygg(self.rot, self.ut, REPO, TID)
        sidan = self.ut / "exempelby" / "fsn" / "2024" / "2024-05-02.html"
        return sidan.read_text(encoding="utf-8")

    def test_punkterna_under_kallelsens_rubriker_men_inte_pausen(self):
        html = self.bygg()
        self.assertIn('<h3 class="avsnitt">Beslutsärenden</h3>', html)
        self.assertNotIn("Paus", html)
        self.assertLess(html.index('id="punkt-1"'), html.index("Beslutsärenden</h3>"))
        self.assertLess(html.index("Beslutsärenden</h3>"), html.index('id="punkt-2"'))

    def test_oversikten_lankar_till_punkterna_och_visar_beslutet(self):
        oversikt = self.bygg().split('<nav class="punktlista"')[1].split("</nav>")[0]
        self.assertIn(
            '<span>1</span><a href="#punkt-1">Val av ordförande</a></li>', oversikt
        )
        self.assertIn('<p class="avsnitt">Beslutsärenden</p>', oversikt)
        self.assertIn("Ny skola</a> <small>§ 4</small>", oversikt)

    def test_historiken_lankar_till_punkten_pa_det_andra_sammantradet(self):
        self.assertIn(
            'Behovet anmäls <small><a href="../../../exempelby/fsn/2024/'
            '2024-03-01.html#punkt-7">punkt 7</a></small>',
            self.bygg(),
        )

    def test_forslagets_hanvisning_lankar_till_paragrafens_punkt(self):
        self.assertIn(
            '<blockquote>FSN <a href="../../../exempelby/fsn/2024/2024-03-01.html'
            '#punkt-7">2024-03-01, § 9</a> Nämnden godkänner behovet.</blockquote>',
            self.bygg(),
        )

    def test_kortets_steg_lankar_till_punkten_vars_beslut_det_ar(self):
        (self.rot / "initiativ").mkdir()
        (self.rot / "initiativ" / "exempelby.csv").write_text(SPAR, encoding="utf-8")
        self.bygg()
        sidan = self.ut / "exempelby" / "fsn" / "initiativ.html"
        self.assertIn(
            'sida 1</a>, <a href="../fsn/2024/2024-03-01.html#punkt-7">'
            "punkt 7 på sammanträdets sida</a></li>",
            sidan.read_text(encoding="utf-8"),
        )

    def test_en_hanvisning_utan_paragraf_i_historiken_star_som_text(self):
        self.spara("kallelse.md", dokument(typ="kallelse", text=KALLELSE))
        bygg(self.rot, self.ut, REPO, TID)
        sidan = self.ut / "exempelby" / "fsn" / "2024" / "2024-05-02.html"
        self.assertIn("FSN 2024-03-01, § 9 Nämnden", sidan.read_text(encoding="utf-8"))

    def test_en_hanvisning_utan_punkt_lankar_till_protokollet(self):
        self.bygg()
        (self.rot / "data/exempelby/fsn/2024/2024-03-01/kallelse.md").unlink()
        bygg(self.rot, self.ut, REPO, TID)
        sidan = self.ut / "exempelby" / "fsn" / "2024" / "2024-05-02.html"
        self.assertIn(
            '<a href="../../../exempelby/fsn/2024/2024-03-01/protokoll.html#sida-1">'
            "2024-03-01, § 9</a>",
            sidan.read_text(encoding="utf-8"),
        )


class TestPunktadresser(unittest.TestCase):
    def test_en_paragraf_som_ar_beslut_for_flera_punkter_far_ingen_adress(self):
        delad, egen = {"fil": "a.md", "paragraf": 3}, {"fil": "a.md", "paragraf": 4}
        arenden = [arende(1, delad), arende(2, delad), arende(3, egen), arende(4, None)]
        dokumenten = [{"organ": "ks", "adress": "ks/2026/2026-01-20/kallelse.md"}]
        self.assertEqual(
            punktadresser("exempelby", [(dokumenten, arenden)]),
            {("a.md", 4): "exempelby/ks/2026/2026-01-20.html#punkt-3"},
        )


def arende(nummer: int, beslut: dict | None) -> Arende:
    return Arende(Punkt(nummer, "", "", ()), "", None, (), beslut, [], [])
