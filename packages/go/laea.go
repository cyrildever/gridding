// Package gridding builds square tiles, or "carreaux", aligned on the European INSPIRE grid: the LAEA mode of gridding,
// square tiles in meters in the ETRS89-LAEA projection (EPSG:3035), as used by the INSEE "carroyage".
package gridding

import (
	"math"
)

// The WGS-84 ellipsoid
const (
	WGS84_A = 6378137.0
	WGS84_B = 6356752.3142
)

// LAEA is the Lambert azimuthal equal-area projection on an ellipsoid, ETRS89-LAEA Europe (EPSG:3035) by default
type LAEA struct {
	phi0, lambda0, fe, fn   float64
	e, e2, qp, rq, beta0, d float64
}

// NewLAEA returns the ETRS89-LAEA Europe projection: centre 52°N 10°E, false easting 4,321,000 m, false northing 3,210,000 m, on WGS-84
func NewLAEA() *LAEA {
	return NewLAEAWith(WGS84_A, WGS84_B, 52, 10, 4321000, 3210000)
}

// NewLAEAWith returns the projection of an ellipsoid of semi-axes `a` and `b` centred on (latitude0, longitude0), with its false easting and northing
func NewLAEAWith(a, b, latitude0, longitude0, falseEasting, falseNorthing float64) *LAEA {
	p := &LAEA{phi0: radians(latitude0), lambda0: radians(longitude0), fe: falseEasting, fn: falseNorthing}
	p.e = math.Sqrt(1 - b*b/(a*a))
	p.e2 = p.e * p.e
	p.qp = p.q(math.Pi / 2)
	p.rq = a * math.Sqrt(p.qp/2)
	p.beta0 = math.Asin(p.q(p.phi0) / p.qp)
	sinPhi0 := math.Sin(p.phi0)
	p.d = a * math.Cos(p.phi0) / (math.Sqrt(1-p.e2*sinPhi0*sinPhi0) * p.rq * math.Cos(p.beta0))
	return p
}

// ToXY projects a point, its latitude and longitude in degrees, to its easting `x` and northing `y` in meters
func (p *LAEA) ToXY(latitude, longitude float64) (x, y float64) {
	beta := math.Asin(p.q(radians(latitude)) / p.qp)
	dl := radians(longitude) - p.lambda0
	b := p.rq * math.Sqrt(2/(1+math.Sin(p.beta0)*math.Sin(beta)+math.Cos(p.beta0)*math.Cos(beta)*math.Cos(dl)))
	x = p.fe + b*p.d*math.Cos(beta)*math.Sin(dl)
	y = p.fn + (b/p.d)*(math.Cos(p.beta0)*math.Sin(beta)-math.Sin(p.beta0)*math.Cos(beta)*math.Cos(dl))
	return
}

// FromXY is the latitude and longitude in degrees of a point of the projection
func (p *LAEA) FromXY(x, y float64) (latitude, longitude float64) {
	dx, dy := x-p.fe, y-p.fn
	rho := math.Hypot(dx/p.d, p.d*dy)
	if rho == 0 {
		return degrees(p.phi0), degrees(p.lambda0)
	}
	c := 2 * math.Asin(rho/(2*p.rq))
	beta := math.Asin(math.Cos(c)*math.Sin(p.beta0) + p.d*dy*math.Sin(c)*math.Cos(p.beta0)/rho)
	lambda := p.lambda0 + math.Atan2(dx*math.Sin(c), p.d*rho*math.Cos(p.beta0)*math.Cos(c)-p.d*p.d*dy*math.Sin(p.beta0)*math.Sin(c))
	e4 := p.e2 * p.e2
	e6 := e4 * p.e2
	phi := beta +
		(p.e2/3+31*e4/180+517*e6/5040)*math.Sin(2*beta) +
		(23*e4/360+251*e6/3780)*math.Sin(4*beta) +
		(761*e6/45360)*math.Sin(6*beta)
	return degrees(phi), degrees(lambda)
}

func (p *LAEA) q(phi float64) float64 {
	s := math.Sin(phi)
	return (1 - p.e2) * (s/(1-p.e2*s*s) - (1/(2*p.e))*math.Log((1-p.e*s)/(1+p.e*s)))
}

func radians(d float64) float64 { return d * math.Pi / 180 }

func degrees(r float64) float64 { return r * 180 / math.Pi }
