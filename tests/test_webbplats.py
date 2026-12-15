"""Krav: K7, K14 och K47 i docs/02-KRAV.md. Kod: src/kommunhandlingar/webbplats/."""

import shutil
import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from kommunhandlingar import frontmatter
from kommunhandlingar.fel import Datafel
from kommunhandlingar.konfiguration import las
from kommunhandlingar.webbplats import rakning, sidor
from kommunhandlingar.webbplats.bygg import bygg
from kommunhandlingar.webbplats.mall import KALLKOD, Mall

FIXTURER = Path(__file__).parent / "fixtures"
REPO = "https://github.com/exempel/kommunhandlingar"
TID = datetime(2026, 10, 7, 20, 15, tzinfo=UTC)

DOKUMENT = """---
kommun: exempelby
organ: {organ}
datum: {datum}
lopnr: {lopnr}
typ: {typ}
namn: {namn}
kallnyckel: sitevision:18.abc
tidigare_kallnycklar: []
arenden: null
kalla_url: {url}
sha256: 3f9a
bytes: 1000
sidor: 2
hamtad: 2026-10-06T13:40:12+00:00
konverterad: 2026-10-06T13:40:31+00:00
pipeline: kommunhandlingar 0.4.0
kvalitet: {kvalitet}
fel: {fel}
kvalitet_per_sida: {per_sida}
tal_obekraftade: {tal}
figurer: null
tolkade: null
granskad: null
---

{text}"""
TEXT = "<!-- sida 1 -->\n\nText\n\n<!-- sida 2 -->\n\nMer text\n"


def dokument(organ="fsn", datum="2024-05-02", typ="protokoll", **andra) -> str:
    falt = {
        "lopnr": "null",
        "namn": "null",
        "url": "https://exempelby.se/protokoll.pdf",
        "kvalitet": "full",
        "fel": "null",
        "per_sida": "[ok, ok]",
        "tal": "[]",
        "text": TEXT,
    } | andra
    return DOKUMENT.format(organ=organ, datum=datum, typ=typ, **falt)


def protokoll(*ar: int, kvalitet: str = "full") -> list[dict]:
    """Ett organs dokument som målsidan får dem: ett protokoll per år."""
    return [dict(datum=f"{a}-05-02", typ="protokoll", kvalitet=kvalitet) for a in ar]


def exempelby():
    return las(FIXTURER / "exempelby.toml")


class TestFrontMatter(unittest.TestCase):
    def test_falten_lases(self):
        falt = frontmatter.las(dokument(tal="[3, 5]"))
        self.assertEqual(falt["organ"], "fsn")
        self.assertEqual(falt["lopnr"], "null")
        self.assertEqual(frontmatter.lista(falt["tal_obekraftade"]), ["3", "5"])

    def test_tom_lista_och_null_ar_inga_sidor(self):
        self.assertEqual(frontmatter.lista("[]"), [])
        self.assertEqual(frontmatter.lista("null"), [])


class TestRakning(unittest.TestCase):
    def rader(self, *texter: str) -> dict:
        dok = [frontmatter.las(text) for text in texter]
        return {rad.id: rad for rad in rakning.rakna(exempelby(), dok, TID.date())}

    def test_organ_i_kommunfilens_ordning(self):
        rader = rakning.rakna(exempelby(), [], TID.date())
        self.assertEqual([rad.id for rad in rader], ["bun", "fsn"])

    def test_dokument_och_sammantraden_raknas_per_organ(self):
        rader = self.rader(
            dokument(typ="protokoll"),
            dokument(typ="kallelse"),
            dokument(datum="2024-06-01"),
            dokument(datum="2024-06-01", lopnr="2"),
        )
        self.assertEqual(rader["fsn"].sammantraden, 3)
        self.assertEqual(rader["fsn"].typer["protokoll"], 3)
        self.assertEqual(rader["fsn"].typer["kallelse"], 1)
        self.assertEqual(rader["bun"].dokument, 0)

    def test_en_fil_utan_datum_ar_inget_sammantrade(self):  # K114
        rader = self.rader(
            dokument(typ="kallelse"),
            dokument(typ="protokoll"),
            dokument(datum="2024-01-01", typ="bilaga", namn="rapport",
                     kvalitet="ej-hamtad", fel="utan-datum"),
        )  # fmt: skip
        self.assertEqual(rader["fsn"].sammantraden, 1)
        self.assertEqual(rader["fsn"].luckor, [])
        self.assertEqual(rader["fsn"].typer["bilaga"], 1)

    def test_kvalitet_och_obekraftade_sidor(self):
        rader = self.rader(
            dokument(kvalitet="ocr", tal="[1, 2]"),
            dokument(kvalitet="ej-hamtad", tal="null"),
            dokument(kvalitet="full"),
        )
        fsn = rader["fsn"]
        self.assertEqual(fsn.kvaliteter["ocr"], 1)
        self.assertEqual(fsn.kvaliteter["ej-hamtad"], 1)
        self.assertEqual(fsn.kvaliteter["full"], 1)
        self.assertEqual(fsn.obekraftade_sidor, 2)


class TestSidor(unittest.TestCase):
    def statussida(self, *texter: str) -> str:
        kommun = exempelby()
        dok = [frontmatter.las(text) for text in texter]
        mall = Mall([kommun], REPO, TID)
        return sidor.statussida(mall, kommun, dok)

    def test_organ_utan_dokument_star_med(self):
        html = self.statussida(dokument())
        self.assertIn("Barn- och ungdomsnämnden", html)
        self.assertIn("inget hämtat än", html)

    def test_sammanfattningen(self):
        html = self.statussida(dokument(datum="2023-02-01"), dokument())
        self.assertIn("Dokument: 2", html)
        self.assertIn("2023-02-01", html)
        self.assertIn("2024-05-02", html)

    def test_tom_pool(self):
        html = self.statussida()
        self.assertIn("Dokument: 0", html)
        self.assertEqual(html.count("inget hämtat än"), 6)

    def test_meny_sidfot_och_tid_pa_varje_sida(self):
        mall = Mall([exempelby()], REPO, TID)
        for html, rot in ((sidor.startsida(mall), ""), (self.statussida(), "../")):
            self.assertIn(f'href="{rot}index.html"', html)
            self.assertIn(f'href="{rot}exempelby/status.html"', html)
            self.assertIn(f'href="{REPO}"', html)
            self.assertIn("2026-10-07 20:15 UTC", html)
            self.assertIn(f'För AI-chattar: <a href="{rot}llms.txt">llms.txt</a>', html)

    def test_luckorna_per_organ_med_kallor(self):
        html = self.statussida(
            dokument(typ="kallelse"),
            dokument(typ="protokoll"),
            dokument(datum="2024-06-01", typ="protokoll"),
        )
        self.assertIn('<td class="tal">1</td></tr>', html)
        self.assertIn('<a href="https://exempelby.se/fsn">mötessidan</a>', html)
        self.assertIn("<li>2024-06-01: kallelse och handlingar saknas</li>", html)
        self.assertNotIn("Inga luckor", html)

    def test_dokumentationen_lankas_i_kodens_repo_och_datat_i_poolens(self):
        html = self.statussida()
        self.assertIn(f'href="{KALLKOD}/blob/main/docs/03-ARKITEKTUR.md', html)
        self.assertIn(f'Data: <a href="{REPO}">', html)
        self.assertIn(f'Källkod: <a href="{KALLKOD}">', html)

    def test_poolen_i_kodens_repo_lankas_en_gang(self):
        html = sidor.startsida(Mall([exempelby()], KALLKOD, TID))
        self.assertIn(f'Källkod och data: <a href="{KALLKOD}">', html)
        self.assertNotIn("Data:", html)

    def test_ar_utan_dokument_star_per_organ(self):
        html = self.statussida(dokument(datum="2021-05-02"), dokument())
        self.assertIn("<p>År utan dokument: 2022, 2023.</p>", html)
        self.assertNotIn("Inga luckor", html)

    def test_inga_luckor(self):
        self.assertIn("<p>Inga luckor.</p>", self.statussida(dokument()))

    def test_text_ur_poolen_escapas(self):
        html = self.statussida(dokument(datum="<script>"))
        # Sidan har inget eget skript (temats kommer från Giffå, ADR-0083), och
        # text ur poolen får inte bli ett.
        self.assertEqual(html.count("<script>"), 0)


class TestBygg(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.rot, self.ut = Path(tmp.name) / "repo", Path(tmp.name) / "ut"
        (self.rot / "kommuner").mkdir(parents=True)
        shutil.copy(FIXTURER / "exempelby.toml", self.rot / "kommuner")

    def spara(self, text: str) -> None:
        mote = self.rot / "data" / "exempelby" / "fsn" / "2024" / "2024-05-02"
        mote.mkdir(parents=True)
        (mote / "protokoll.md").write_text(text, encoding="utf-8")

    def test_webbplatsen_byggs_ur_kommunfilerna_och_poolen(self):
        self.spara(dokument())
        bygg(self.rot, self.ut, REPO, TID)
        start = (self.ut / "index.html").read_text()
        self.assertIn(
            "<title>Handlingar och protokoll – Exempelby kommun</title>", start
        )
        self.assertIn("<h1>Handlingar och protokoll</h1>", start)
        self.assertIn('<table class="oversikt">', start)
        self.assertIn('class="sajtnamn" href="index.html" aria-current="page"', start)
        status = (self.ut / "exempelby" / "status.html").read_text()
        self.assertIn("Dokument: 1", status)
        self.assertIn("<title>Poolens status – Exempelby kommun</title>", status)

    def test_med_flera_kommuner_listar_startsidan_dem(self):
        shutil.copy(FIXTURER / "exempelby.toml", self.rot / "kommuner" / "andraby.toml")
        bygg(self.rot, self.ut, REPO, TID)
        start = (self.ut / "index.html").read_text()
        self.assertIn('<a href="andraby.html">', start)
        self.assertNotIn('<table class="oversikt">', start)

    def test_okant_organ_typ_eller_kvalitet_stoppar_bygget(self):
        self.spara(dokument(organ="nedlagd", typ="beslut", kvalitet="bra"))
        with self.assertRaisesRegex(
            Datafel, r"protokoll\.md.*'nedlagd'.*'beslut'.*'bra'"
        ):
            bygg(self.rot, self.ut, REPO, TID)
