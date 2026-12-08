"""Krav: K119 i docs/02-KRAV.md, ADR-0142.
Kod: src/kommunhandlingar/webbplats/att_folja.py och interpellationsslag.py."""

import unittest
from pathlib import Path

from kommunhandlingar.konfiguration import las
from kommunhandlingar.webbplats.att_folja import att_folja
from kommunhandlingar.webbplats.interpellationsslag import INTERPELLATIONER
from kommunhandlingar.webbplats.sammanhang import Kommununderlag
from kommunhandlingar.webbplats.spar import Steg, lasare

ROT = Path(__file__).resolve().parent.parent


def steg(namn: str, fas: str, datum: str, varde: str = "") -> Steg:
    kalla = f"kf/{datum[:4]}/{datum}/protokoll.md#sida-1"
    return Steg("kf", namn, int(datum[:4]), fas, varde, namn, kalla, "")


STEGEN = [
    steg("Ny fråga", "anmald", "2026-11-03", "S"),
    steg("Bordlagd fråga", "anmald", "2026-05-05", "MP"),
    steg("Bordlagd fråga", "bordlagd", "2026-06-09"),
    *[steg(f"Svar {n}", "besvarad", f"2025-0{n}-01") for n in range(1, 8)],
    steg("Avskriven fråga", "avskriven", "2026-04-14"),
    steg("Gammal fråga", "anmald", "2019-08-13", "V"),
]
# Steget genomfört 2019 står i ett senare dokument.
GENOMFORT = Steg(
    "kf",
    "Motion",
    2019,
    "genomfort",
    "",
    "Motion",
    "kf/2021/2021-08-26/handlingar.md#sida-3",
    "",
)


class TestAttFolja(unittest.TestCase):
    def setUp(self):
        underlag = Kommununderlag(range(2019, 2027), spar={"interpellationer": STEGEN})
        self.html = att_folja(underlag, "kf")

    def kolumn(self, rubrik: str) -> str:
        return self.html.split(f"<h4>{rubrik}")[1].split("</div>")[0]

    def test_nya_pagaende_och_avslutade_med_antal(self):
        self.assertIn("<h4>Nya <small>2</small>", self.html)
        self.assertIn("<h4>Pågående <small>1</small>", self.html)
        self.assertIn("<h4>Avslutade <small>8</small>", self.html)

    # Korten står i årens ordning, så 2019:s fråga och 2025:s svar kommer först.
    def test_raden_lankar_till_kortet_med_avsandare_och_senaste_steg(self):
        self.assertIn(
            '<a href="kf/interpellationer.html#sak-9">Bordlagd fråga</a> '
            "<small>(MP)</small><br><small>bordlagd 2026-06-09</small>",
            self.kolumn("Pågående"),
        )

    def test_bara_de_senaste_avslutade_star_i_listan(self):
        avslutade = self.kolumn("Avslutade")
        self.assertEqual(avslutade.count("<li>"), 5)
        self.assertLess(avslutade.index("Avskriven fråga"), avslutade.index("Svar 7"))
        self.assertNotIn("Svar 2<", avslutade)

    def test_en_ny_sak_utan_steg_det_senaste_aret_raknas_bara(self):
        nya = self.kolumn("Nya")
        self.assertNotIn("Gammal fråga", nya)
        self.assertIn("1 till utan nytt steg i poolen efter 2025-11-03.", nya)

    def test_ett_genomfort_initiativ_ar_avslutat_med_stegets_ar(self):
        underlag = Kommununderlag(range(2019, 2022), spar={"initiativ": [GENOMFORT]})
        self.assertIn(
            "<h4>Avslutade <small>1</small></h4><ol><li>"
            '<a href="kf/initiativ.html#sak-0">Motion</a><br>'
            "<small>genomfört 2019</small>",
            att_folja(underlag, "kf"),
        )

    def test_ett_organ_utan_saker_far_ingen_ruta(self):
        underlag = Kommununderlag(range(2019, 2027), spar={"interpellationer": STEGEN})
        self.assertEqual(att_folja(underlag, "ks"), "")


class TestKungsbackasInterpellationer(unittest.TestCase):
    def test_varje_rad_star_pa_kallans_sida(self):
        kommun = las(ROT / "kommuner" / "kungsbacka.toml")
        fil = ROT / "interpellationer" / "kungsbacka.csv"
        stegen = lasare(INTERPELLATIONER)(fil, kommun, ROT / "data" / "kungsbacka")
        self.assertTrue(stegen)
