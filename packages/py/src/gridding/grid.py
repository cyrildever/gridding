import math

from gridding import Coordinates, GIS, GPS, WGS84

KILOMETER = "km"
METER = "m"


class Resolution:
    """
    Defines the resolution of a tile / "carreau", eg. `200m`
    """

    def __init__(self, size: int, unit: str):
        self.size = size
        if unit == KILOMETER or unit == METER:
            self.unit = unit
        else:
            raise Exception("Unknown unit")

    def to_string(self) -> str:
        """
        Returns the code to use in a tile's ID, eg. `RES200m`
        """
        return "RES%d%s" % (self.size, self.unit)


class Grid:
    """
    A Grid is defined by:
    - a resolution: the size and unit to use for one tile / "carreau";
    - its pivot: the bottom-left corner of the bounding box covered (defaults to metropolitan France's);
    - the geodesic system to use (default to `WGS84`).
    """

    def __init__(
        self, resolution: Resolution, pivot: Coordinates = None, system: GIS = None
    ):
        self.resolution = resolution
        if pivot:
            self.pivot = pivot
        else:
            # Metropolitan France bounding box's bottom-left
            self.pivot = GPS(-4.795555, 42.332777)
        if system:
            self.system = system
        else:
            self.system = WGS84()

    def from_gps(self, point: GPS) -> str:
        """
        Returns the tile ID from the passed GPS coordinates, eg. `WGS84|RES200m|N2471400|E0486123`
        """
        # First, search along latitude

        # Then, search along longitude

        # Finally, build code
        return self._get_code(point)  # DEBUG

    # Private methods

    def _get_code(self, bottom_left: GPS) -> str:
        """
        Returns the actual code using the passed bottom-left GPS coordinates of the tile

        NB: only 5 digits are kept in the decimal degree used
        """
        ns = "N" if bottom_left.y() >= 0 else "S"
        y = "%07d" % math.ceil(bottom_left.y() * 100000)
        we = "E" if bottom_left.x() >= 0 else "W"
        x = "%07d" % math.ceil(bottom_left.x() * 100000)
        return "|".join(
            [self.system.name(), self.resolution.to_string(), f"{ns}{y}", f"{we}{x}"]
        )
