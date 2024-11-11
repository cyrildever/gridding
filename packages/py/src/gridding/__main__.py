import argparse

from gridding import GPS, Grid, Resolution


def main(args):
    """
    Get a tile ID from GPS coordinates

    Arguments
    ---------
    -x --longitude: float
        the longitude in decimal degrees
    -y --latitude: float
        the latitude in decimal degrees
    -r --resolution: str
        the grid resolution, eg. `200m`

    Usage
    -----
    $ python -m gridding -x -2.342808 -y 48.877198 -r 200m
    """
    resolution = Resolution.FromString(args.resolution)
    grid = Grid(resolution)
    longitude = float(args.longitude.replace(",", "."))
    latitude = float(args.latitude.replace(",", "."))
    print(grid.from_gps(GPS(longitude, latitude)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-x", "--longitude", help="The longitude in decimal degrees", required=True
    )
    parser.add_argument(
        "-y", "--latitude", help="The latitude in decimal degrees", required=True
    )
    parser.add_argument(
        "-r", "--resolution", help="The grid resolution, eg. '200m'", required=True
    )
    args = parser.parse_args()

    main(args)
