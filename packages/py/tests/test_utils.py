from unittest import TestCase

from gridding import hash, normalize, Normalizer, string2bytearray


class TestUtils(TestCase):
    def test_normalize(self):
        dictionary = Normalizer().dictionary
        normalized = normalize(
            " 9, boulevard Gouvion Saint-Cyr - 75017 Paris.", dictionary
        )
        self.assertEqual(normalized, "9 bd gouvion st cyr 75017 paris")
        normalized = normalize(
            """
24bis, boulevar GOUVION ST-CYR
75000 PARIS Cedex 17
""",
            dictionary,
        )
        self.assertEqual(normalized, "24 b bd gouvion st cyr 75000 paris")

    def test_normalize_abbreviations(self):
        dictionary = Normalizer().dictionary
        cases = {
            "12 chem. des Vignes": "12 ch vignes",
            "3 Chaussée Jules César": "3 chs jules cesar",
            "3 chau. Jules César": "3 chs jules cesar",
            "8 Cr Mirabeau": "8 crs mirabeau",
            "Parvis de la Défense": "prv defense",
            "10 Montée du Commandant Charcot": "10 mte cdt charcot",
            "4 mnt du Cdt Charcot": "4 mte cdt charcot",
            "Promenade des Anglais": "prom anglais",
            "1 av du Gen. Leclerc": "1 av gal leclerc",
            "5 Fg St Honoré": "5 fbg st honore",
            "5 faub. Saint-Honoré": "5 fbg st honore",
            "2 boul. du Maréchal Foch": "2 bd mal foch",
            "Esplanade du Docteur Roux": "esp dr roux",
            "1 rondpoint de la Paix": "1 rpt paix",
            "1 rdpt de la Paix": "1 rpt paix",
        }
        for address, expected in cases.items():
            with self.subTest(address=address):
                self.assertEqual(normalize(address, dictionary), expected)

    def test_hash(self):
        hashed = hash(string2bytearray("This is a test"))
        hex = hashed.hex()
        self.assertEqual(
            hex, "c7be1ed902fb8dd4d48997c6452f5d7e509fbcdbe2808b16bcf4edce4c07d14e"
        )
