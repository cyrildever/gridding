from unittest import TestCase

from gridding import GPS


class TestGPS(TestCase):
    def test_gps(self):
        lat = 45
        lon = 2
        gps = GPS(lon, lat)
        self.assertEqual(gps.x(), lon)
        self.assertEqual(gps.y(), lat)
