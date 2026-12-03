"""Krav: K84, ADR-0138. Kod: src/kommunhandlingar/kalibrering/synligt.py
och facitsida.las."""

import unittest
from types import SimpleNamespace

import pdfplumber
from PIL import Image, ImageDraw

from kommunhandlingar.kalibrering import facitsida, synligt
from tests.kalibreringsfall import VAG_H, fixturens_bild, tecken


class Synligt(unittest.TestCase):
    def test_tecken_som_inte_syns_raknas_inte(self):
        """Tecknen står 40–50 punkter ned, med mittbandet på pixel 177–198:
        bläck, en tjock penna, ljust, mörkt på en stapel, nedre halvan under
        pennan, genomstruket och utanför sidan."""
        bild = Image.new("L", (400, 400), 255)
        ritning = ImageDraw.Draw(bild)
        ritning.line((50, 170, 50, 200), fill=0, width=4)
        ritning.rectangle((80, 172, 110, 203), fill=0)
        ritning.rectangle((250, 172, 290, 203), fill=100)
        ritning.rectangle((290, 172, 320, 190), fill=0)
        ritning.line((300, 191, 300, 203), fill=0, width=3)
        ritning.line((330, 186, 360, 186), fill=0, width=2)
        ritning.line((340, 175, 340, 200), fill=0, width=3)
        ritning.line((265, 175, 265, 200), fill=88, width=3)
        sidan = (0, 0, 96, 96)
        synlig, overstruken = tecken("1", 10, 10, 50), tecken("7", 20, 10, 50)
        self.assertTrue(synligt.syns(synlig, sidan, bild))
        self.assertFalse(synligt.syns(overstruken, sidan, bild))
        self.assertTrue(synligt.syns(tecken("2", 50, 10, 50), sidan, bild))
        self.assertTrue(synligt.syns(tecken("3", 62, 10, 50), sidan, bild))
        self.assertFalse(synligt.syns(tecken("4", 70, 10, 50), sidan, bild))
        self.assertTrue(synligt.syns(tecken("5", 80, 10, 50), sidan, bild))
        self.assertFalse(synligt.syns(tecken("8", -40, 10, 50), sidan, bild))
        self.assertTrue(synligt.syns(tecken(" ", 20, 10, 50), sidan, bild))

    def test_las_tar_bara_med_det_som_syns(self):
        with pdfplumber.open(VAG_H) as plumber:
            pdfsida = plumber.pages[0]
            svart = Image.new("L", (2480, 3508), 0)
            overstruket = facitsida.las(pdfsida, [], svart)
            sida = facitsida.las(pdfsida, [], fixturens_bild())
            alla = pdfsida.chars
        self.assertTrue(all(t["text"].isspace() for t in overstruket.tecken))
        self.assertEqual(overstruket.ord, [])
        self.assertEqual(len(sida.tecken), len(alla))

    def test_sidan_ar_cropbox_i_tecknens_koordinater(self):
        sida = SimpleNamespace(cropbox=(50, 40, 550, 750), mediabox=(0, 0, 600, 800))
        self.assertEqual(synligt.yta(sida), (50, 50, 550, 760))


if __name__ == "__main__":
    unittest.main()
