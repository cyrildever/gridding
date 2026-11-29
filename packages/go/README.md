# gridding
_Build geographical grids in Go_

![Github tag (latest by date)](https://img.shields.io/github/v/tag/cyrildever/gridding)
![Github last commit](https://img.shields.io/github/last-commit/cyrildever/gridding)
![Github issues](https://img.shields.io/github/issues/cyrildever/gridding)

This module is the Go version of the LAEA mode of [gridding](../../README.md): square tiles in meters in the European `ETRS89-LAEA` projection (EPSG:3035), aligned on the INSPIRE grid used by the INSEE _carroyage_. Its tiles nest exactly across resolutions whose sizes divide each other (eg. 200m tiles in a 1km tile), and its tile IDs follow the INSPIRE format, eg. `CRS3035RES200mN2029800E4252400`. It gives the same projection and the same tiles as the Python package, which its tests check.

The default WGS-84 grid of the Python packages is not part of it yet.

### Usage

```console
go get github.com/cyrildever/gridding/packages/go
```

```go
import gridding "github.com/cyrildever/gridding/packages/go"

resolution, _ := gridding.ParseResolution("500m")
grid := gridding.NewLAEAGrid(resolution)
code, tile := grid.FromGPS(gridding.GPS{Longitude: -4.4861, Latitude: 48.3904})
// code: CRS3035RES500mN2913500E3255500, tile: {X: 6511, Y: 5827}
centre := grid.Center(tile)
parent, _ := grid.Parent(tile, gridding.Resolution{Size: 1, Unit: gridding.KILOMETER})
square, _ := grid.Around(tile, 2) // the 5x5 tiles centred on it
```

`LAEAGrid` also gives a tile's `Corners`, its `Children` in a finer resolution, the `Tiles` of a latitude/longitude box, and the tile of an ID (`TileOf`). `NewLAEA` is the projection itself (`ToXY`, `FromXY`).

### Tests

```console
$ cd packages/go
$ go test ./...
```

_NB: Any new publication uses the `packages/go/vX.Y.Z` tag, coherent with the latest global `vX.Y.Z` tag for the library._

### License

This module is distributed under a MIT license.\
See the [LICENSE](./LICENSE) file.


<hr />
&copy; 2026 Cyril Dever. All rights reserved.
