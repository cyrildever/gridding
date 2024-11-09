from unittest import TestCase

from gridding import KILOMETER, METER, GPS, Grid, Resolution


class TestGrid(TestCase):
    def test_from_gps(self):
        grid = Grid(Resolution(200, METER))
        code = grid.from_gps(GPS(2, 45))
        self.assertEqual(code, "WGS84|RES200m|N4499871|E0199838")
        close_point = grid.from_gps(GPS(2.0005, 45.0005))
        self.assertEqual(code, close_point)
        close_point = grid.from_gps(GPS(1.9995, 44.9995))
        self.assertEqual(code, close_point)
        with self.assertRaises(Exception):
            grid.from_gps(GPS(-10, -5))


class TestResolution(TestCase):
    def test_to_string(self):
        res = Resolution(200, METER)
        self.assertEqual(res.to_string(), "RES200m")
        res = Resolution(1, KILOMETER)
        self.assertEqual(res.to_string(), "RES1km")
        with self.assertRaises(Exception):
            Resolution(56, "dl")
