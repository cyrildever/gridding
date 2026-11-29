package gridding_test

import (
	"math"
	"testing"

	gridding "github.com/cyrildever/gridding/packages/go"
)

// EPSG Guidance Note 7-2, ETRS89 / LAEA Europe example
var (
	epsgPoint = [2]float64{50.0, 5.0}
	epsgXY    = [2]float64{3962799.45, 2999718.85}
)

var samples = []gridding.GPS{
	{Longitude: 2.3522, Latitude: 48.8566},
	{Longitude: 3.0573, Latitude: 50.6292},
	{Longitude: 8.7369, Latitude: 41.9192},
	{Longitude: -4.4861, Latitude: 48.3904},
	{Longitude: 7.2620, Latitude: 43.7102},
	{Longitude: -1.5536, Latitude: 43.4832},
}

// Computed by gridding in Python (LAEA, LAEAGrid of 500m): latitude, longitude, x, y, carreau
var python = []struct {
	lat, lng, x, y float64
	code           string
}{
	{48.8566, 2.3522, 3760771.8648, 2889484.8019, "CRS3035RES500mN2889000E3760500"},
	{48.3904, -4.4861, 3255601.0458, 2913655.9396, "CRS3035RES500mN2913500E3255500"},
	{41.9192, 8.7369, 4215838.0214, 2091535.1489, "CRS3035RES500mN2091500E4215500"},
	{43.7102, 7.262, 4099841.4907, 2293046.2255, "CRS3035RES500mN2293000E4099500"},
	{50.6292, 3.0573, 3830590.0988, 3080766.8435, "CRS3035RES500mN3080500E3830500"},
	{43.4832, -1.5536, 3388091.4356, 2335865.0500, "CRS3035RES500mN2335500E3388000"},
	{44.541178, -2.882517, 3300928.5158, 2469338.6356, "CRS3035RES500mN2469000E3300500"},
	{47.714064, -4.035187, 3274438.8135, 2833151.8829, "CRS3035RES500mN2833000E3274000"},
	{46.598055, 0.275627, 3577559.6947, 2658198.2434, "CRS3035RES500mN2658000E3577500"},
	{41.96259, 2.359305, 3686505.8746, 2127611.2353, "CRS3035RES500mN2127500E3686500"},
	{41.763708, 1.274592, 3594496.9525, 2115481.5975, "CRS3035RES500mN2115000E3594000"},
	{42.077598, -3.766519, 3184940.9803, 2212300.1842, "CRS3035RES500mN2212000E3184500"},
}

func near(a, b, tolerance float64) bool { return math.Abs(a-b) <= tolerance }

func res(t *testing.T, value string) gridding.Resolution {
	t.Helper()
	r, err := gridding.ParseResolution(value)
	if err != nil {
		t.Fatal(err)
	}
	return r
}

func TestLAEA(t *testing.T) {
	p := gridding.NewLAEA()
	x, y := p.ToXY(epsgPoint[0], epsgPoint[1])
	if !near(x, epsgXY[0], 0.01) || !near(y, epsgXY[1], 0.01) {
		t.Errorf("ToXY: got %f, %f", x, y)
	}
	lat, lng := p.FromXY(epsgXY[0], epsgXY[1])
	if !near(lat, epsgPoint[0], 1e-7) || !near(lng, epsgPoint[1], 1e-7) {
		t.Errorf("FromXY: got %f, %f", lat, lng)
	}
	for _, s := range samples {
		lat, lng := p.FromXY(p.ToXY(s.Latitude, s.Longitude))
		if !near(lat, s.Latitude, 1e-7) || !near(lng, s.Longitude, 1e-7) {
			t.Errorf("round trip of %v: got %f, %f", s, lat, lng)
		}
	}
}

func TestPython(t *testing.T) {
	p := gridding.NewLAEA()
	g := gridding.NewLAEAGrid(res(t, "500m"))
	for _, c := range python {
		x, y := p.ToXY(c.lat, c.lng)
		if !near(x, c.x, 1e-3) || !near(y, c.y, 1e-3) {
			t.Errorf("%f, %f: got %f, %f, Python %f, %f", c.lat, c.lng, x, y, c.x, c.y)
		}
		if code, _ := g.FromGPS(gridding.GPS{Longitude: c.lng, Latitude: c.lat}); code != c.code {
			t.Errorf("%f, %f: got %s, Python %s", c.lat, c.lng, code, c.code)
		}
	}
}

func TestResolution(t *testing.T) {
	if r := res(t, "1km"); r.Meters() != 1000 || r.Unit != gridding.KILOMETER {
		t.Errorf("1km: got %v", r)
	}
	if r := res(t, "200m"); r.Meters() != 200 {
		t.Errorf("200m: got %v", r)
	}
	if _, err := gridding.ParseResolution("abc"); err == nil {
		t.Error("abc: no error")
	}
}

func TestFromGPS(t *testing.T) {
	point := gridding.GPS{Longitude: epsgPoint[1], Latitude: epsgPoint[0]}
	code, tile := gridding.NewLAEAGrid(res(t, "1km")).FromGPS(point)
	if code != "CRS3035RES1000mN2999000E3962000" || tile.String() != "2999.3962" {
		t.Errorf("1km: got %s, %s", code, tile)
	}
	code, tile = gridding.NewLAEAGrid(res(t, "200m")).FromGPS(point)
	if code != "CRS3035RES200mN2999600E3962600" || tile.String() != "14998.19813" {
		t.Errorf("200m: got %s, %s", code, tile)
	}
}

func TestTileOfAndCenter(t *testing.T) {
	g := gridding.NewLAEAGrid(res(t, "200m"))
	for _, s := range samples {
		code, tile := g.FromGPS(s)
		back, err := g.TileOf(code)
		if err != nil || back != tile {
			t.Errorf("TileOf(%s): got %v, %v", code, back, err)
		}
		if centre, _ := g.FromGPS(g.Center(tile)); centre != code {
			t.Errorf("Center of %s: in %s", code, centre)
		}
	}
	for _, bad := range []string{"CRS3035RES1000mN2999000E3962000", "CRS3035RES200mN2999650E3962600", "WGS84|RES200m|N4499997|E0199811"} {
		if _, err := g.TileOf(bad); err == nil {
			t.Errorf("TileOf(%s): no error", bad)
		}
	}
}

func TestCorners(t *testing.T) {
	g := gridding.NewLAEAGrid(res(t, "1km"))
	_, tile := g.FromGPS(samples[0])
	sw, se, ne, nw := func(c [4]gridding.GPS) (gridding.GPS, gridding.GPS, gridding.GPS, gridding.GPS) {
		return c[0], c[1], c[2], c[3]
	}(g.Corners(tile))
	if !(sw.Latitude < nw.Latitude && sw.Longitude < se.Longitude && se.Latitude < ne.Latitude) {
		t.Errorf("corners out of order: %v %v %v %v", sw, se, ne, nw)
	}
}

func TestNesting(t *testing.T) {
	fine, coarse := gridding.NewLAEAGrid(res(t, "200m")), gridding.NewLAEAGrid(res(t, "1km"))
	for _, s := range samples {
		_, f := fine.FromGPS(s)
		_, c := coarse.FromGPS(s)
		parent, err := fine.Parent(f, res(t, "1km"))
		if err != nil || parent != c {
			t.Errorf("Parent of %v: got %v, %v, want %v", f, parent, err, c)
		}
		children, err := coarse.Children(c, res(t, "200m"))
		if err != nil || len(children) != 25 {
			t.Fatalf("Children of %v: %d, %v", c, len(children), err)
		}
		found := false
		for _, child := range children {
			found = found || child == f
		}
		if !found {
			t.Errorf("%v not among the children of %v", f, c)
		}
	}
	_, tile := fine.FromGPS(samples[0])
	if _, err := fine.Parent(tile, res(t, "300m")); err == nil {
		t.Error("Parent of 300m: no error")
	}
	if _, err := fine.Children(tile, res(t, "1km")); err == nil {
		t.Error("Children of 1km: no error")
	}
}

func TestAround(t *testing.T) {
	g := gridding.NewLAEAGrid(res(t, "200m"))
	_, tile := g.FromGPS(samples[0])
	square, err := g.Around(tile, 2)
	if err != nil || len(square) != 25 || square[12] != tile || square[0].X != tile.X-2 || square[0].Y != tile.Y-2 {
		t.Errorf("Around 2: %v, %v", square, err)
	}
	if one, _ := g.Around(tile, 0); len(one) != 1 {
		t.Errorf("Around 0: %v", one)
	}
	if _, err := g.Around(tile, -1); err == nil {
		t.Error("Around -1: no error")
	}
}

func TestTiles(t *testing.T) {
	g := gridding.NewLAEAGrid(res(t, "1km"))
	tiles := map[gridding.Tile]bool{}
	for _, tile := range g.Tiles(gridding.GPS{Longitude: 2.30, Latitude: 48.84}, gridding.GPS{Longitude: 2.40, Latitude: 48.88}) {
		tiles[tile] = true
	}
	for i := 0; i <= 10; i++ {
		for j := 0; j <= 10; j++ {
			_, tile := g.FromGPS(gridding.GPS{Longitude: 2.30 + 0.01*float64(i), Latitude: 48.84 + 0.004*float64(j)})
			if !tiles[tile] {
				t.Errorf("%v missing", tile)
			}
		}
	}
	if len(tiles) >= 60 {
		t.Errorf("%d tiles", len(tiles))
	}
}
