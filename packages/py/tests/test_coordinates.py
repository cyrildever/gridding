from unittest import TestCase

from gridding import GPS, XY


class TestCoordinates(TestCase):
    def test_gps(self):
        lat = 45
        lon = 2
        gps = GPS(lon, lat)
        self.assertEqual(gps.x(), lon)
        self.assertEqual(gps.y(), lat)

    def test_xy(self):
        x = 123456.7
        y = 890123.4
        xy = XY(x, y)
        self.assertEqual(xy.x(), x)
        self.assertEqual(xy.y(), y)
        self.assertEqual(xy.projection, "UTM")
        self.assertEqual(xy.gis, "WGS84")
