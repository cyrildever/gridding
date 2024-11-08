# gridding
_Build geographical grids in Python_

![GitHub tag (latest by date)](https://img.shields.io/github/v/tag/cyrildever/gridding)
![GitHub last commit](https://img.shields.io/github/last-commit/cyrildever/gridding)
![GitHub issues](https://img.shields.io/github/issues/cyrildever/gridding)
![GitHub license](https://img.shields.io/github/license/cyrildever/gridding)
![PyPI - Version](https://img.shields.io/pypi/v/gridding)

This is a Python library implementing the "carroyage" for geographical data.

### Motivation

In order to be able to make analysis in the more granular level of the "carreau", this provides an easy reference to building custom grids by allowing to assign a unique "carreau" ID to a geographical coordinate (latitude, longitude) or a French postal address.

Indeed, the result of the computation gives the ID according to the EU directive INSPIRE in the following format:
`WGS84|RES200m|N2471400|E0486123`
that could be decomposed as a pipe-separated string with:
- the projection system, eg. `WGS84`;
- the resolution of the grid, ie. the size of the square, eg. `200m` for $200\text{ m}$;
- the bottom-left point of the grid's bounding-box defined by:
  * its latitude in decimal degrees, eg. `N2471400` for $\text{N }24.71400°$;
  * its longitude, eg. `E0486123` for $\text{E }4.86123°$.

It would need as input parameters:
- the coordinates of the initial point of the grid (by default the bottom-left point of the bounding-box covering the French metropolitan territory: $\text{N }42.332777°$ / $\text{W }4.795555$);
- the size and scale of the grid, eg. `200m`, `1km`, ...;
- the projection system (default: `WGS84`).

Below are the calculation bases.

#### <u>Latitude</u>

In `WGS84`, one degree of latitude is almost equivalent to $111\text{ km}$ everywhere on Earth.

The distance in meter, $D_{lat}$, for one degree in latitude is given by the following formula:
$$
D_{lat} = \pi \cdot \frac{a (1 - e^2)}{(1 - e^2 \sin^2(\text{latitude}))^{3/2}} \times \frac{1}{180}
$$
where
- $a$ is the semi-major axis of the Earth's ellipsoid (in `WGS84`, $a = 6378137$);
- $e$ is the excentricity of the ellipsoid, given by:
  $$
  e = \sqrt{1 - \frac{b^2}{a^2}}
  $$
  (in `WGS84`, $b = 6356752.3142$)
- $latitude$ is the latitude of the point in radians.

From here, one can compute the degree in latitude for any size of "carreau", eg. in `WGS84`, a "carreau" of height $200\text{ m} \approx 0.001796°$.

#### <u>Longitude</u>

The variation of longitude as a function of latitude is calculated by taking into account the decrease in the distance between the meridians as one moves away from the equator. This decrease is due to the fact that the Earth is spherical.

In `WGS84`, the formula that allows one to calculate the distance corresponding to a degree of longitude as a function of a latitude is the following:
$$
\Delta{longitude} = \frac{distance}{111000 \times \cos(latitude)}
$$
where
- $distance$ is the horizontal distance to convert in degrees of longitude, eg. $200$;
- $latitude$ is the starting point expressed in radians, eg. $45° = \frac{\pi}{4}$;
- you may replace $111000$ by the precise result of the latitude formula above, eg. $111131.777413777$ at latitude $N 45°$.

With those formulas, one is now able to build a full system placing any GPS coordinates into a unique "carreau". This library implements one way to do it.


### Install

```console
$ git clone https://github.com/cyrildever/gridding.git
$ cd gridding/packages/py/
$ python3 -m venv venv
$ source venv/bin/activate
$ pip install build twine
```


### Usage

```console
pip install gridding-py
```

To get the "carreau" ID from GPS coordinates:
```python
from gridding import METER, WGS84, Grid, Point, Resolution

grid = Grid(
    Point(42.332777, -4.795555),
    Resolution(200, METER),
    WGS84,
)
carreau = grid.from_gps(my_point)
print(f"This point belongs to the carreau with ID: {carreau}")
```

To get it from a French postal address:
```python
from gridding import FR

carreau = grid.from_address("9 boulevard Gouvion Saint-Cyr 75017 Paris", FR)
print(f"This address belongs to the carreau with ID: {carreau}")
```


### Tests

```console
$ pip install -e .
$ python3 -m unittest discover
```


### License

This module is distributed under a MIT license. \
See the [LICENSE](LICENSE) file.


<hr />
&copy; 2024 Cyril Dever. All rights reserved.