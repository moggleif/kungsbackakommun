"""Krav: K54 och K118 i docs/02-KRAV.md, ADR-0078 och ADR-0141.
Kod: src/kommunhandlingar/webbplats/dagordning.py."""

import unittest

from kommunhandlingar.webbplats.dagordning import Punkt, dagordning, rubrik

RAD = "| {} | {} | {} | {} |"
FORSLAG_1 = [
    "Förslag till beslut i kommunfullmäktige",
    "Kommunfullmäktige godkänner",
    "delårsrapporten.",
    "Förslag till beslut i kommunstyrelsen",
    "Kommunstyrelsen uppmanar",
    "nämnderna.",
]
RUBRIK_1 = "Delårsrapport för<br>Exempelby kommun<br>13.00–13.45<br>En Föredragande"
FORSLAG_3 = "Förslag till beslut i kommunfullmäktige<br>Taxan gäller från 1 januari"
KALLELSE = "\n".join(
    [
        RAD.format("", "Ärende", "Beteckning", "Förslag"),
        "| --- | --- | --- | --- |",
        RAD.format("", "Beslutsärenden", "", ""),
        RAD.format("1.", RUBRIK_1, "2026-00543", "<br>".join(FORSLAG_1)),
        RAD.format(
            "2.", "Svar på Kärnkrafts-<br>utredningens remiss", "2026-00534", ""
        ),
        RAD.format(
            "3.", "Taxa för VA-<br>verksamhet 2027 \\*", "2026-00124", FORSLAG_3
        ),
        "",
        "35\\. Fastställande av skattesats och 2025-00785 Förslag till beslut",
    ]
)


class TestDagordning(unittest.TestCase):
    def setUp(self):
        self.punkter = dagordning(KALLELSE)

    def test_punkterna_i_ordning_med_beteckningen(self):
        self.assertEqual([p.nummer for p in self.punkter], [1, 2, 3, 35])
        self.assertEqual(self.punkter[0].diarienummer, "2026-00543")

    def test_rubriken_slutar_fore_foredragningens_tid(self):
        self.assertEqual(self.punkter[0].rubrik, "Delårsrapport för Exempelby kommun")

    def test_ett_avstavat_ord_fogas_ihop_och_escapningen_tas_bort(self):
        self.assertEqual(
            self.punkter[1].rubrik, "Svar på Kärnkrafts-utredningens remiss"
        )
        self.assertEqual(self.punkter[2].rubrik, "Taxa för VA-verksamhet 2027 *")

    def test_forslaget_i_stycken_med_rubrikerna_for_sig(self):
        self.assertEqual(
            self.punkter[0].forslag,
            (
                "Förslag till beslut i kommunfullmäktige",
                "Kommunfullmäktige godkänner delårsrapporten.",
                "Förslag till beslut i kommunstyrelsen",
                "Kommunstyrelsen uppmanar nämnderna.",
            ),
        )
        self.assertEqual(self.punkter[2].forslag[-1], "Taxan gäller från 1 januari")

    def test_en_punkt_utan_forslag_har_inga_stycken(self):
        self.assertEqual(self.punkter[1].forslag, ())

    def test_en_punkt_i_loptext_har_varken_rubrik_eller_forslag(self):
        self.assertEqual(
            self.punkter[3], Punkt(35, "", "2025-00785", None, "Beslutsärenden")
        )


AVSNITT = "\n".join(
    [
        RAD.format("1.", "Svar på interpellation", "2026-00001", ""),
        RAD.format("", "Beslutsärenden", "", ""),
        RAD.format("", "Val av justerare", "", "Ordinarie<br>En Ledamot"),
        RAD.format("2.", "Taxa", "2026-00002", ""),
        RAD.format("", "Paus 14:40-14:50", "", ""),
        RAD.format("", "Lunch<br>Kl 11:35-12:05", "", ""),
        "",
        "<!-- sida 2 -->",
        "",
        RAD.format("3.", "Budget", "2026-00003", ""),
        RAD.format("", "Interpellations- och<br>frågedebatt", "", ""),
        RAD.format("4.", "Svar på fråga", "2026-00004", ""),
        "",
        "5\\. Budget för 2026-00005 Förslag till beslut",
    ]
)


class TestAvsnitten(unittest.TestCase):
    def test_rubrikerna_ocksa_for_loptext_men_inte_pauserna_eller_justeringen(self):
        self.assertEqual(
            [p.avsnitt for p in dagordning(AVSNITT)],
            [
                "",
                "Beslutsärenden",
                "Beslutsärenden",
                "Interpellations- och frågedebatt",
                "Interpellations- och frågedebatt",
            ],
        )


NAMND = "\n".join(
    [
        RAD.format("1.", "Val av justerare", "", ""),
        RAD.format(
            "2.",
            "Årsrapport<br>Föredragande: En<br>Tjänsteperson<br>17.30-17.45",
            "GA-2026-<br>00059",
            "",
        ),
        RAD.format(
            "3.",
            "Uppföljning april",
            "TE-2026-<br>00368,<br>Föredragande:<br>En Person,<br>17:35 – 18:00",
            "",
        ),
        RAD.format("4.", "Förhandsbesked", "BN-2026<br>001234", ""),
        RAD.format("5.", "Anmälan", "BN-2026–<br>000170", ""),
        RAD.format("6.", "Ärendelista<br>Kl. 17:05-17:45", "VN-2026-00012", ""),
        RAD.format("7.", "Information Föredragare: En<br>Person", "", ""),
        RAD.format("8.", "BUKÄRR 5:90 och BUKÄRR<br>5:91 - Förhandsbesked", "", ""),
        RAD.format("9.", "Taxa", "KS/2019:177", ""),
    ]
)


class TestNamndernasKallelser(unittest.TestCase):
    def setUp(self):
        self.punkter = dagordning(NAMND)

    def test_diarienumret_ur_en_delad_cell(self):
        self.assertEqual(
            [p.diarienummer for p in self.punkter],
            [
                "",
                "GA-2026-00059",
                "TE-2026-00368",
                "BN-2026-001234",
                "BN-2026-000170",
                "VN-2026-00012",
                "",
                "",
                "KS/2019:177",
            ],
        )

    def test_rubriken_slutar_fore_foredragandena_och_klockslaget(self):
        self.assertEqual(self.punkter[1].rubrik, "Årsrapport")
        self.assertEqual(self.punkter[5].rubrik, "Ärendelista")
        self.assertEqual(self.punkter[6].rubrik, "Information")

    def test_aldre_kallelsers_klockslag_avslutar_rubriken(self):
        celler = [
            "Årsredovisning<br>Klockan 13.00-13.30",
            "Lokalplan<br>(kl. 14.10-14.20)",
            "Spadtag<br>Tid: 19:30 – 19:45",
            "Civilt försvar<br>ca 13.00-15.00",
            "Justering<br>Kl.14.00-14.05",
        ]
        self.assertEqual(
            [rubrik(c) for c in celler],
            ["Årsredovisning", "Lokalplan", "Spadtag", "Civilt försvar", "Justering"],
        )

    def test_en_fastighetsbeteckning_ar_inget_klockslag(self):
        self.assertEqual(
            self.punkter[7].rubrik, "BUKÄRR 5:90 och BUKÄRR 5:91 - Förhandsbesked"
        )
