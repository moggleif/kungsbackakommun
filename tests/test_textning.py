"""Krav: K124 i docs/02-KRAV.md, ADR-0148. Kod: src/kommunhandlingar/vtt.py och
textning.py."""

import tempfile
import unittest
from datetime import UTC, datetime
from pathlib import Path

from kommunhandlingar import frontmatter, textning, vtt
from kommunhandlingar.fel import Datafel, Hamtfel
from kommunhandlingar.textning import Korning
from kommunhandlingar.vtt import Replik
from tests.poolfall import skriv
from tests.test_webbplats import exempelby

VTT = """WEBVTT Kind: subtitles; Language: sv

NOTE en anteckning

1
16:08.270 --> 16:12.350
God morgon och *välkomna*–

2
1:02:03.900 --> 1:02:05.000
Ring 070-123 45 67.
"""
RUBRIK = "organ,datum,plattform,adress,langd,textning,kalla\n"
TEXTNING = "https://m.mediaflow.com/vtt/X1/1"
RADER = (
    f"bun,2024-06-11,mediaflow,https://live.mediaflow.com/X1,25605,{TEXTNING},"
    "https://exempelby.se/sandningar\n"
    "fsn,2024-05-02,youtube,https://www.youtube.com/watch?v=abc,,,"
    "https://exempelby.se/sandningar\n"
)
TID = datetime(2026, 12, 9, 3, 0, tzinfo=UTC)
FIL = "textningar/exempelby/bun/2024/2024-06-11.md"


class Lasare:
    def __init__(self, text: str):
        self.texten, self.adresser = text, []

    def text(self, url: str) -> str:
        self.adresser.append(url)
        return self.texten


class TestWebVTT(unittest.TestCase):
    def test_replikerna_med_tid_och_text(self):
        self.assertEqual(
            vtt.repliker(VTT),
            [
                Replik(968, "God morgon och *välkomna*–"),
                Replik(3723, "Ring 070-123 45 67."),
            ],
        )

    def test_flera_rader_blir_en_replik_och_crlf_tals(self):
        text = "WEBVTT\r\n\r\n00:01.000 --> 00:02.000\r\nEtt\r\ntvå\r\n"
        self.assertEqual(vtt.repliker(text), [Replik(1, "Ett två")])

    def test_en_bom_forst_tas_bort(self):
        text = "\ufeffWEBVTT\n\n00:01.000 --> 00:02.000\nEtt\n"
        self.assertEqual(vtt.repliker(text), [Replik(1, "Ett")])

    def test_annat_an_webvtt_stoppas(self):
        with self.assertRaisesRegex(ValueError, "WEBVTT"):
            vtt.repliker('{"status":404}')


class TestTextningen(unittest.TestCase):
    def setUp(self):
        katalog = tempfile.TemporaryDirectory()
        self.addCleanup(katalog.cleanup)
        self.rot = Path(katalog.name)
        skriv(self.rot, {"inspelningar/exempelby.csv": RUBRIK + RADER})
        skriv(self.rot / "data/exempelby", dict.fromkeys(
            ("bun/2024/2024-06-11/kallelse.md", "fsn/2024/2024-05-02/protokoll.md"), ""
        ))  # fmt: skip

    def kor(self, text: str = VTT) -> tuple[list[Path], Lasare]:
        lasare = Lasare(text)
        return textning.skriv_alla(
            Korning(self.rot, exempelby(), lasare, lambda: TID)
        ), lasare

    def test_raden_med_textning_skrivs_som_markdown(self):
        skrivna, lasare = self.kor()
        self.assertEqual(skrivna, [self.rot / FIL])
        self.assertEqual(lasare.adresser, [TEXTNING])
        text = (self.rot / FIL).read_text(encoding="utf-8")
        falt = frontmatter.las(text)
        self.assertEqual(falt["kalla_url"], TEXTNING)
        self.assertEqual(falt["inspelning"], "https://live.mediaflow.com/X1")
        self.assertEqual(falt["hamtad"], "2026-12-09T03:00:00+00:00")
        self.assertEqual(falt["bytes"], str(len(VTT.encode())))
        self.assertEqual(falt["repliker"], "2")
        self.assertTrue(falt["pipeline"].startswith("kommunhandlingar "))
        brodtext = frontmatter.brodtext(text)
        self.assertTrue(
            brodtext.startswith("\n# Barn- och ungdomsnämnden 2024-06-11, textningen\n")
        )
        self.assertIn("\n**00:16:08** God morgon och \\*välkomna\\*–\n", brodtext)
        self.assertIn("\n**01:02:03** Ring (mobilnummer borttaget).\n", brodtext)

    def test_samma_textning_skrivs_inte_om(self):
        self.kor()
        (self.rot / FIL).write_text(
            (self.rot / FIL).read_text(encoding="utf-8") + "ändrad", encoding="utf-8"
        )
        skrivna, _ = self.kor()
        self.assertEqual(skrivna, [])
        self.assertTrue((self.rot / FIL).read_text(encoding="utf-8").endswith("ändrad"))

    def test_ny_version_skrivs_om(self):
        self.kor()
        skrivna, _ = self.kor(VTT + "\n3\n2:00:00.000 --> 2:00:01.000\nTack.\n")
        self.assertEqual(skrivna, [self.rot / FIL])
        self.assertIn(
            "**02:00:00** Tack.", (self.rot / FIL).read_text(encoding="utf-8")
        )

    def test_annat_an_webvtt_stoppar_med_adressen(self):
        with self.assertRaisesRegex(Datafel, f"{TEXTNING}: .*WEBVTT"):
            self.kor("<html>")
        self.assertFalse((self.rot / FIL).exists())

    def test_en_tom_replik_far_bara_tiden(self):
        self.kor("WEBVTT\n\n00:01.000 --> 00:02.000\n")
        text = (self.rot / FIL).read_text(encoding="utf-8")
        self.assertTrue(text.endswith("\n**00:00:01**\n"))

    def test_en_adress_som_inte_gar_att_hamta_stoppar(self):
        class Trasig:
            def text(self, url: str) -> str:
                raise Hamtfel("http-404", url)

        with self.assertRaisesRegex(Hamtfel, "http-404"):
            textning.skriv_alla(Korning(self.rot, exempelby(), Trasig(), lambda: TID))
        self.assertFalse((self.rot / FIL).exists())
