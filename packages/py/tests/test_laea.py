from unittest import TestCase

from gridding import FR, GPS, KILOMETER, LAEA, LAEAGrid, METER, Resolution, WGS84

# EPSG Guidance Note 7-2, ETRS89 / LAEA Europe example.
EPSG_POINT = (50.0, 5.0)
EPSG_XY = (3962799.45, 2999718.85)

SAMPLES = [
    GPS(2.3522, 48.8566),
    GPS(3.0573, 50.6292),
    GPS(8.7369, 41.9192),
    GPS(-4.4861, 48.3904),
    GPS(7.2620, 43.7102),
    GPS(-1.5536, 43.4832),
]


class TestLAEA(TestCase):
    projection = LAEA(WGS84())

    def test_to_xy(self):
        x, y = self.projection.to_xy(*EPSG_POINT)
        self.assertAlmostEqual(x, EPSG_XY[0], places=2)
        self.assertAlmostEqual(y, EPSG_XY[1], places=2)

    def test_from_xy(self):
        latitude, longitude = self.projection.from_xy(*EPSG_XY)
        self.assertAlmostEqual(latitude, EPSG_POINT[0], places=7)
        self.assertAlmostEqual(longitude, EPSG_POINT[1], places=7)

    def test_round_trip(self):
        for point in SAMPLES:
            latitude, longitude = self.projection.from_xy(
                *self.projection.to_xy(point.y(), point.x())
            )
            self.assertAlmostEqual(latitude, point.y(), places=7)
            self.assertAlmostEqual(longitude, point.x(), places=7)


class TestLAEAGrid(TestCase):
    grid = LAEAGrid(Resolution(200, METER))
    grid_1km = LAEAGrid(Resolution(1, KILOMETER))

    def test_from_gps(self):
        code, tile = self.grid_1km.from_gps(GPS(EPSG_POINT[1], EPSG_POINT[0]))
        self.assertEqual(code, "CRS3035RES1000mN2999000E3962000")
        self.assertEqual(tile.to_string(), "2999.3962")
        code, tile = self.grid.from_gps(GPS(EPSG_POINT[1], EPSG_POINT[0]))
        self.assertEqual(code, "CRS3035RES200mN2999600E3962600")
        self.assertEqual(tile.to_string(), "14998.19813")

    def test_from_address(self):
        code, _ = self.grid.from_address(
            " 9, boulevard Gouvion Saint-Cyr - 75017 Paris",
            FR(filepath="../../data/fr_address_repository_test.csv"),
        )
        self.assertTrue(code.startswith("CRS3035RES200mN"))

    def test_get_tile(self):
        for point in SAMPLES:
            code, tile = self.grid.from_gps(point)
            self.assertEqual(self.grid.get_tile(code).to_string(), tile.to_string())
        with self.assertRaises(Exception):
            self.grid.get_tile("CRS3035RES1000mN2999000E3962000")
        with self.assertRaises(Exception):
            self.grid.get_tile("CRS3035RES200mN2999650E3962600")
        with self.assertRaises(Exception):
            self.grid.get_tile("WGS84|RES200m|N4499997|E0199811")

    def test_center(self):
        for point in SAMPLES:
            code, tile = self.grid.from_gps(point)
            center_code, _ = self.grid.from_gps(self.grid.center(tile))
            self.assertEqual(center_code, code)

    def test_corners(self):
        _, tile = self.grid_1km.from_gps(SAMPLES[0])
        corners = self.grid_1km.corners(tile)
        self.assertEqual(len(corners), 4)
        sw, se, ne, nw = corners
        self.assertLess(sw.y(), nw.y())
        self.assertLess(sw.x(), se.x())
        self.assertLess(se.y(), ne.y())

    def test_nesting(self):
        for point in SAMPLES:
            _, fine = self.grid.from_gps(point)
            _, coarse = self.grid_1km.from_gps(point)
            parent = self.grid.parent(fine, Resolution(1, KILOMETER))
            self.assertEqual(parent.to_string(), coarse.to_string())
            children = [
                t.to_string()
                for t in self.grid_1km.children(coarse, Resolution(200, METER))
            ]
            self.assertEqual(len(children), 25)
            self.assertIn(fine.to_string(), children)

    def test_nesting_rejected(self):
        _, tile = self.grid.from_gps(SAMPLES[0])
        with self.assertRaises(Exception):
            self.grid.parent(tile, Resolution(300, METER))
        with self.assertRaises(Exception):
            self.grid.children(tile, Resolution(1, KILOMETER))

    def test_around(self):
        _, tile = self.grid.from_gps(SAMPLES[0])
        square = self.grid.around(tile, 2)
        self.assertEqual(len(square), 25)
        self.assertEqual(square[12].to_string(), tile.to_string())
        self.assertEqual(square[0].x(), tile.x() - 2)
        self.assertEqual(square[0].y(), tile.y() - 2)
        self.assertEqual(len(self.grid.around(tile, 0)), 1)
        with self.assertRaises(Exception):
            self.grid.around(tile, -1)

    def test_tiles(self):
        south_west, north_east = GPS(2.30, 48.84), GPS(2.40, 48.88)
        tiles = {t.to_string() for t in self.grid_1km.tiles(south_west, north_east)}
        for i in range(11):
            for j in range(11):
                point = GPS(2.30 + 0.01 * i, 48.84 + 0.004 * j)
                self.assertIn(self.grid_1km.from_gps(point)[1].to_string(), tiles)
        self.assertLess(len(tiles), 60)
