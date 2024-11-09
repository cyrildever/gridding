from gridding import Coordinates, GIS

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
    - its pivot: the bottom-left corner of the bounding box covered;
    - a resolution: the size and unit to use for one tile / "carreau";
    - the geodesic system to use, eg. `WGS84`
    """

    def __init__(self, pivot: Coordinates, resolution: Resolution, system: GIS):
        self.pivot = pivot
        self.resolution = resolution
        self.system = system
