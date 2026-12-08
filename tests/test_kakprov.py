"""Krav: K116 i docs/02-KRAV.md, ADR-0139. Kod: src/kommunhandlingar/hamtning/."""

import unittest
from unittest import mock

from kommunhandlingar.fel import Hamtfel
from kommunhandlingar.hamtning.klient import Klient
from tests.test_klient import UA, MedServer, Server

PROV = {"Location": "/sida", "Set-Cookie": "TSPD_101_R0=abc; Max-Age=5; Path=/sida"}


class TestKakprov(MedServer):
    def test_provet_foljs_en_gang_med_kakan_utan_vantan(self):
        Server.svar["/sida"] = [(307, PROV, ""), (200, {}, "möte")]
        self.assertEqual(self.klient.text(self.bas + "/sida"), "möte")
        self.assertEqual(Server.kakor[-2:], [None, "TSPD_101_R0=abc"])
        self.assertEqual(Server.anrop[-1], ("/sida", UA))
        self.assertEqual(self.vantat, [5], "bara intervallet efter robots.txt")

    def test_provet_pa_robots_foljs(self):
        Server.svar["/robots.txt"] = [
            (307, {**PROV, "Location": "/robots.txt"}, ""),
            (200, {}, "User-agent: *\nDisallow: /stangd\n"),
        ]
        with self.assertRaisesRegex(Hamtfel, "^robots$"):
            self.klient.text(self.bas + "/stangd")

    def test_ett_andra_prov_foljs_inte(self):
        Server.svar["/sida"] = [(307, PROV, ""), (307, PROV, "")]
        with self.assertRaisesRegex(Hamtfel, "^http-307$"):
            self.klient.text(self.bas + "/sida")
        self.assertEqual(len(Server.anrop), 3)

    def test_omdirigering_till_annan_adress_foljs_inte(self):
        Server.svar["/sida"] = [(307, {**PROV, "Location": "/annan"}, "")]
        with self.assertRaisesRegex(Hamtfel, "^http-307$"):
            self.klient.text(self.bas + "/sida")

    def test_omdirigering_utan_kaka_foljs_inte(self):
        Server.svar["/sida"] = [(307, {"Location": "/sida"}, "")]
        with self.assertRaisesRegex(Hamtfel, "^http-307$"):
            self.klient.text(self.bas + "/sida")

    def test_flera_kakor_och_annan_procentkodning(self):
        prov = {"Location": "/m%c3%b6te%20a", "Set-Cookie": "a=1; Path=/"}
        Server.svar["/m%C3%B6te%20a"] = [(307, prov, ""), (200, {}, "ok")]
        with mock.patch.object(Server, "send_header", flera_kakor(Server.send_header)):
            self.assertEqual(self.klient.text(self.bas + "/m%C3%B6te%20a"), "ok")
        self.assertEqual(Server.kakor[-1], "a=1; b=2")

    def test_nasta_anrop_vantar_intervallet_fran_det_andra(self):
        Server.svar["/sida"] = [(307, PROV, ""), (200, {}, "a"), (200, {}, "b")]
        las_svar = Klient.las_svar

        def tar_en_sekund(klient, *argument):
            try:
                return las_svar(klient, *argument)
            finally:
                self.tid += 1

        with mock.patch.object(Klient, "las_svar", tar_en_sekund):
            self.klient.text(self.bas + "/sida")
            self.klient.text(self.bas + "/sida")
        self.assertEqual(self.vantat, [5, 5])


def flera_kakor(send_header):
    def skicka(server, namn, varde):
        send_header(server, namn, varde)
        if namn == "Set-Cookie":
            send_header(server, namn, "b=2; Max-Age=5")

    return skicka


if __name__ == "__main__":
    unittest.main()
