"""Krav: K125 i docs/02-KRAV.md, ADR-0149.
Kod: src/kommunhandlingar/hamtningslage.py och hamta.py."""

import json

from tests.test_hamta_kommando import DEL, Kommandofall


class TestHamtningslaget(Kommandofall):
    def lage(self) -> dict[str, int]:
        fil = self.rot / "hamtningslage" / "exempelby.json"
        return json.loads(fil.read_text(encoding="utf-8"))

    def test_alla_hittade_ar_hamtade(self):
        self.kor()
        self.assertEqual(self.lage(), {"hittade": 3, "hamtade": 3})

    def test_det_som_inte_gick_att_hamta_ar_hittat_men_inte_hamtat(self):
        self.klient.filer["u1"] = "fel:http-404"
        self.kor()
        self.assertEqual(self.lage(), {"hittade": 3, "hamtade": 2})

    def test_efter_en_del_raknas_det_som_vantar_som_hittat(self):
        self.kor("--del", str(DEL), klocka=self.efter_forsta)
        self.assertEqual(self.lage(), {"hittade": 3, "hamtade": 1})

    def byt_till_tidigare(self):
        md = next((self.rot / "data").rglob("protokoll.md"))
        text = md.read_text(encoding="utf-8")
        nya = text.replace("kallnyckel: s:1\n", "kallnyckel: s:9\n").replace(
            "tidigare_kallnycklar: []\n", "tidigare_kallnycklar: [s:1]\n"
        )
        md.write_text(nya, encoding="utf-8")

    def test_en_tidigare_kallnyckel_ar_hamtad(self):
        self.kor()
        self.byt_till_tidigare()
        self.klient.anrop.clear()
        self.kor()
        self.assertEqual(self.klient.anrop, [])
        self.assertEqual(self.lage(), {"hittade": 3, "hamtade": 3})

    def test_en_tidigare_kallnyckel_for_ett_ohamtat_dokument_ar_inte_hamtad(self):
        self.klient.filer["u1"] = "fel:http-404"
        self.kor()
        self.byt_till_tidigare()
        self.kor()
        self.assertEqual(self.lage(), {"hittade": 3, "hamtade": 2})

    def test_arkivet_skriver_inget_lage(self):
        self.kor("--arkiv")
        self.assertFalse((self.rot / "hamtningslage").exists())
