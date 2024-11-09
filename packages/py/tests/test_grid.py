from unittest import TestCase

from gridding import KILOMETER, METER, GPS, Grid, Resolution, WGS84


class TestGrid(TestCase):
    def test_from_gps(self):
        grid = Grid(Resolution(200, METER))
        self.assertEqual(grid._get_code(GPS(2, 45)), "WGS84|RES200m|N4500000|E0200000")


class TestResolution(TestCase):
    def test_to_string(self):
        res = Resolution(200, METER)
        self.assertEqual(res.to_string(), "RES200m")
        res = Resolution(1, KILOMETER)
        self.assertEqual(res.to_string(), "RES1km")
        with self.assertRaises(Exception):
            Resolution(56, "dl")
