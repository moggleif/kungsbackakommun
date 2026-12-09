"""Krav: K123 i docs/02-KRAV.md, ADR-0147. Kod: src/kommunhandlingar/webbplats/
inspelningar.py och inspelningsavsnitt.py."""

import unittest

from kommunhandlingar.fel import Datafel
from kommunhandlingar.webbplats import inspelningar
from kommunhandlingar.webbplats.inspelningar import Inspelning
from kommunhandlingar.webbplats.inspelningsavsnitt import avsnitt
from tests.poolfall import tillfallig_pool
from tests.test_webbplats import exempelby

RUBRIK = "organ,datum,plattform,adress,langd,textning,kalla\n"
KALLA = "https://exempelby.se/sandningar"
YOUTUBE = f"fsn,2024-05-02,youtube,https://www.youtube.com/watch?v=abc,,,{KALLA}\n"
MEDIAFLOW = (
    "bun,2024-06-11,mediaflow,https://live.mediaflow.com/X1,25605,"
    f"https://m.mediaflow.com/vtt/X1/1,{KALLA}\n"
)
MAPPAR = ("fsn/2024/2024-05-02/protokoll.md", "bun/2024/2024-06-11/kallelse.md")


def las(rader: str, rubrik: str = RUBRIK) -> list[Inspelning]:
    with tillfallig_pool(rubrik, rader, dict.fromkeys(MAPPAR, "")) as (fil, data):
        return inspelningar.las(fil, exempelby(), data)


class TestLasning(unittest.TestCase):
    def test_raderna_lases(self):
        youtube, mediaflow = las(YOUTUBE + MEDIAFLOW)
        self.assertEqual((youtube.organ, youtube.datum), ("fsn", "2024-05-02"))
        self.assertEqual(youtube.langd, "")
        self.assertEqual(mediaflow.langd, "25605")

    def stoppas(self, rader: str, rubrik: str = RUBRIK) -> str:
        with self.assertRaises(Datafel) as fel:
            las(rader, rubrik)
        return str(fel.exception)

    def test_fel_rubriker(self):
        self.assertIn("rubrikerna", self.stoppas(YOUTUBE, "organ,datum\n"))

    def test_okant_organ(self):
        self.assertIn("'kun'", self.stoppas(YOUTUBE.replace("fsn", "kun")))

    def test_datum_som_inte_finns_eller_har_fel_form(self):
        fel = self.stoppas(YOUTUBE.replace("2024-05-02", "20240502"))
        self.assertIn("ÅÅÅÅ-MM-DD", fel)
        fel = self.stoppas(YOUTUBE.replace("2024-05-02", "2024-02-30"))
        self.assertIn("rad 2: datumet '2024-02-30' finns inte", fel)

    def test_sammantrade_utan_mapp_i_poolen(self):
        fel = self.stoppas(YOUTUBE.replace("2024-05-02", "2024-05-03"))
        self.assertIn("ingen mapp i poolen", fel)

    def test_okand_plattform(self):
        self.assertIn("'vimeo'", self.stoppas(YOUTUBE.replace("youtube,", "vimeo,")))

    def test_adresser_som_inte_ar_https(self):
        for rad in (
            YOUTUBE.replace("https://www", "http://www"),
            MEDIAFLOW.replace("https://m.", "m."),
            YOUTUBE.replace(KALLA, ""),
        ):
            self.assertIn("https://", self.stoppas(rad))

    def test_langd_som_inte_ar_hela_sekunder(self):
        for langd in ("7:06", "²"):
            fel = self.stoppas(MEDIAFLOW.replace("25605", langd))
            self.assertIn("sekunder", fel)

    def test_samma_sammantrade_tva_ganger(self):
        self.assertIn("rad 3", self.stoppas(YOUTUBE + YOUTUBE))

    def test_fel_antal_falt(self):
        self.assertIn("rad 2", self.stoppas("fsn,2024-05-02\n"))


class TestAvsnitt(unittest.TestCase):
    def test_lank_langd_textning_och_kalla(self):
        (mediaflow,) = las(MEDIAFLOW)
        html = avsnitt(mediaflow)
        self.assertIn("<h2>Inspelningen</h2>", html)
        self.assertIn(
            '<a href="https://live.mediaflow.com/X1">Inspelningen på Mediaflow</a>',
            html,
        )
        self.assertIn("sändningen är 7 h 6 min", html)
        self.assertIn('/vtt/X1/1">Textningen</a> finns hos plattformen', html)
        self.assertIn(f'Källa: <a href="{KALLA}">', html)

    def test_utan_langd_och_textning_sags_inget_om_dem(self):
        (youtube,) = las(YOUTUBE)
        html = avsnitt(youtube)
        self.assertIn("Inspelningen på YouTube</a>.", html)
        self.assertNotIn("sändningen är", html)
        self.assertNotIn("Textningen", html)

    def test_kortare_an_en_timme_bara_minuter(self):
        (mediaflow,) = las(MEDIAFLOW.replace("25605", "2700"))
        self.assertIn("sändningen är 45 min.", avsnitt(mediaflow))

    def test_utan_inspelning_inget_avsnitt(self):
        self.assertEqual(avsnitt(None), "")
