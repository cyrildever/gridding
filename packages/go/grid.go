package gridding

import (
	"errors"
	"fmt"
	"math"
	"strconv"
	"strings"
)

// Units of a resolution
const (
	KILOMETER = "km"
	METER     = "m"
)

// CODE_PREFIX starts the INSPIRE ID of every tile of the grid
const CODE_PREFIX = "CRS3035"

// ErrNotNested is returned when two resolutions do not nest
var ErrNotNested = errors.New("resolutions do not nest")

// GPS is a point by its longitude and latitude in degrees
type GPS struct {
	Longitude float64
	Latitude  float64
}

// Tile is a tile of a grid by its absolute column (X, eastwards) and row (Y, northwards) from the projection's origin
type Tile struct {
	X int
	Y int
}

// String writes a tile as `<row>.<column>`, as gridding does in Python and TypeScript
func (t Tile) String() string {
	return fmt.Sprintf("%d.%d", t.Y, t.X)
}

// Resolution is the side of a tile, eg. 200m or 1km
type Resolution struct {
	Size int
	Unit string
}

// ParseResolution reads a resolution such as `200m` or `1km`
func ParseResolution(value string) (Resolution, error) {
	unit := METER
	if strings.Contains(value, KILOMETER) {
		unit = KILOMETER
	}
	size, err := strconv.Atoi(strings.TrimSuffix(value, unit))
	if err != nil || size <= 0 {
		return Resolution{}, fmt.Errorf("invalid resolution: %s", value)
	}
	return Resolution{Size: size, Unit: unit}, nil
}

// Meters is the side of a tile of the resolution in meters
func (r Resolution) Meters() int {
	if r.Unit == KILOMETER {
		return r.Size * 1000
	}
	return r.Size
}

// LAEAGrid is a grid aligned on the European INSPIRE grid, ie. square tiles in meters in the ETRS89-LAEA projection (EPSG:3035):
// its tiles nest exactly across resolutions whose sizes divide each other (eg. 200m tiles in a 1km tile), and its tile IDs follow the INSPIRE format, eg. `CRS3035RES200mN2029800E4252400`
type LAEAGrid struct {
	Resolution Resolution
	Size       int
	Projection *LAEA
}

// NewLAEAGrid returns the grid of a resolution
func NewLAEAGrid(resolution Resolution) *LAEAGrid {
	return &LAEAGrid{Resolution: resolution, Size: resolution.Meters(), Projection: NewLAEA()}
}

// FromGPS is the tile holding a point and its INSPIRE ID, eg. `CRS3035RES200mN2029800E4252400`
func (g *LAEAGrid) FromGPS(point GPS) (string, Tile) {
	x, y := g.Projection.ToXY(point.Latitude, point.Longitude)
	tile := Tile{X: int(math.Floor(x / float64(g.Size))), Y: int(math.Floor(y / float64(g.Size)))}
	return g.Code(tile), tile
}

// Code is the INSPIRE ID of a tile
func (g *LAEAGrid) Code(tile Tile) string {
	return fmt.Sprintf("%sRES%dmN%dE%d", CODE_PREFIX, g.Size, tile.Y*g.Size, tile.X*g.Size)
}

// TileOf is the tile of an INSPIRE ID of this grid
func (g *LAEAGrid) TileOf(code string) (Tile, error) {
	prefix := fmt.Sprintf("%sRES%dmN", CODE_PREFIX, g.Size)
	rest, ok := strings.CutPrefix(code, prefix)
	if !ok {
		return Tile{}, errors.New("invalid carreau for this grid")
	}
	northing, easting, ok := strings.Cut(rest, "E")
	if !ok {
		return Tile{}, errors.New("invalid carreau for this grid")
	}
	n, errN := strconv.Atoi(northing)
	e, errE := strconv.Atoi(easting)
	if errN != nil || errE != nil || n%g.Size != 0 || e%g.Size != 0 {
		return Tile{}, errors.New("invalid carreau for this grid")
	}
	return Tile{X: e / g.Size, Y: n / g.Size}, nil
}

// Center is the point at the centre of a tile
func (g *LAEAGrid) Center(tile Tile) GPS {
	return g.toGPS((float64(tile.X)+0.5)*float64(g.Size), (float64(tile.Y)+0.5)*float64(g.Size))
}

// Corners of a tile, in the south-west, south-east, north-east, north-west order
func (g *LAEAGrid) Corners(tile Tile) [4]GPS {
	x0, y0 := float64(tile.X*g.Size), float64(tile.Y*g.Size)
	x1, y1 := x0+float64(g.Size), y0+float64(g.Size)
	return [4]GPS{g.toGPS(x0, y0), g.toGPS(x1, y0), g.toGPS(x1, y1), g.toGPS(x0, y1)}
}

// Parent is the tile of a coarser resolution, whose size must be a multiple of this grid's, holding a tile
func (g *LAEAGrid) Parent(tile Tile, resolution Resolution) (Tile, error) {
	factor, err := nest(resolution.Meters(), g.Size)
	if err != nil {
		return Tile{}, err
	}
	return Tile{X: floorDiv(tile.X, factor), Y: floorDiv(tile.Y, factor)}, nil
}

// Children are the tiles of a finer resolution, whose size must divide this grid's, covering a tile, rows from south to north, columns from west to east
func (g *LAEAGrid) Children(tile Tile, resolution Resolution) ([]Tile, error) {
	factor, err := nest(g.Size, resolution.Meters())
	if err != nil {
		return nil, err
	}
	x0, y0 := tile.X*factor, tile.Y*factor
	out := make([]Tile, 0, factor*factor)
	for row := 0; row < factor; row++ {
		for col := 0; col < factor; col++ {
			out = append(out, Tile{X: x0 + col, Y: y0 + row})
		}
	}
	return out, nil
}

// Around is the (2 x radius + 1)² tiles of the square centred on a tile, rows from south to north, columns from west to east
func (g *LAEAGrid) Around(tile Tile, radius int) ([]Tile, error) {
	if radius < 0 {
		return nil, errors.New("invalid radius")
	}
	out := make([]Tile, 0, (2*radius+1)*(2*radius+1))
	for row := -radius; row <= radius; row++ {
		for col := -radius; col <= radius; col++ {
			out = append(out, Tile{X: tile.X + col, Y: tile.Y + row})
		}
	}
	return out, nil
}

// Tiles intersecting the footprint in the projection of a latitude/longitude box, rows from south to north, columns from west to east
func (g *LAEAGrid) Tiles(southWest, northEast GPS) []Tile {
	// The box's edges are curves in the projection: they are sampled to bound its footprint
	const steps = 64
	minX, minY, maxX, maxY := math.Inf(1), math.Inf(1), math.Inf(-1), math.Inf(-1)
	for i := 0; i <= steps; i++ {
		lon := southWest.Longitude + (northEast.Longitude-southWest.Longitude)*float64(i)/steps
		lat := southWest.Latitude + (northEast.Latitude-southWest.Latitude)*float64(i)/steps
		for _, p := range [][2]float64{{southWest.Latitude, lon}, {northEast.Latitude, lon}, {lat, southWest.Longitude}, {lat, northEast.Longitude}} {
			x, y := g.Projection.ToXY(p[0], p[1])
			minX, maxX = math.Min(minX, x), math.Max(maxX, x)
			minY, maxY = math.Min(minY, y), math.Max(maxY, y)
		}
	}
	size := float64(g.Size)
	x0, x1 := int(math.Floor(minX/size)), int(math.Floor(maxX/size))
	y0, y1 := int(math.Floor(minY/size)), int(math.Floor(maxY/size))
	out := make([]Tile, 0, (x1-x0+1)*(y1-y0+1))
	for y := y0; y <= y1; y++ {
		for x := x0; x <= x1; x++ {
			out = append(out, Tile{X: x, Y: y})
		}
	}
	return out
}

func (g *LAEAGrid) toGPS(x, y float64) GPS {
	latitude, longitude := g.Projection.FromXY(x, y)
	return GPS{Longitude: longitude, Latitude: latitude}
}

func nest(coarse, fine int) (int, error) {
	if coarse < fine || coarse%fine != 0 {
		return 0, ErrNotNested
	}
	return coarse / fine, nil
}

// floorDiv divides towards minus infinity, as Python's `//` does
func floorDiv(a, b int) int {
	q := a / b
	if (a%b != 0) && ((a < 0) != (b < 0)) {
		q--
	}
	return q
}
