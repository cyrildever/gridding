import math

from gridding import GIS, GPS, LAEA, PostalAddress, Tile, WGS84

KILOMETER = "km"
METER = "m"


class Resolution:
    """
    Defines the resolution of a tile / "carreau", eg. `200m`
    """

    @staticmethod
    def FromString(value: str):
        if "km" in value:
            unit = KILOMETER
        else:
            unit = METER
        size = int(value.replace(unit, ""))
        return Resolution(size, unit)

    def __init__(self, size: int, unit: str):
        self.size = size
        if unit == KILOMETER or unit == METER:
            self.unit = unit
        else:
            raise Exception("Unknown unit")

    def to_string(self) -> str:
        """
        :return string: The code to use in a tile's ID, eg. `RES200m`
        """
        return "RES%d%s" % (self.size, self.unit)


class Grid:
    """
    A Grid is defined by:
    - a resolution: the size and unit to use for one tile / "carreau";
    - its pivot: the bottom-left corner of the bounding box covered (defaults to metropolitan France's);
    - the geodesic system to use (defaults to `WGS84`).
    """

    def __init__(
        self,
        resolution: Resolution,
        pivot: GPS = GPS(-5.151110, 41.316666),
        system: GIS = WGS84(),
    ):
        self.resolution = resolution
        self.pivot = pivot
        self.system = system

    def from_address(self, address: str, repository: PostalAddress) -> tuple[str, Tile]:
        """
        Builds the tile informations (code, coordinate) from the passed full address,
        eg. code: `WGS84|RES200m|N2471400|E0486123`, coordinate: `1234.4567`

        :param address: The postal address to use
        :param repository: The `PostalAddress` instance
        :return tuple: The carreau and the tile instance
        """
        point = repository.address2gps(address)
        return self.from_gps(point)

    def from_gps(self, point: GPS) -> tuple[str, Tile]:
        """
        Builds the tile informations (code, coordinate) from the passed GPS coordinates,
        eg. code: `WGS84|RES200m|N2471400|E0486123`, coordinate: `1234.4567`

        :param point: The coordinates to use
        :type point: GPS
        :return: The carreau ID and the tile instance
        :rtype: tuple[str, Tile]
        """
        side = self.__get_side_in_meters()

        # First, search along latitude
        current_y = self.pivot.y()
        previous_y = current_y
        y = 0
        if current_y <= point.y():
            up = self.system.delta_latitude(side, current_y)
            current_y += up
            while point.y() >= self.__rounded_coord(current_y):
                previous_y = current_y
                current_y += up
                up = self.system.delta_latitude(side, current_y)
                y += 1
        else:
            down = self.system.delta_latitude(side, current_y)
            current_y -= down
            y -= 1
            while point.y() <= self.__rounded_coord(current_y):
                current_y -= down
                down = self.system.delta_latitude(side, current_y)
                y -= 1
            previous_y = current_y

        # Then, search along longitude
        current_x = self.pivot.x()
        previous_x = current_x
        x = 0
        if current_x <= point.x():
            right = self.system.delta_longitude(side, current_x, current_y)
            current_x += right
            while point.x() >= self.__rounded_coord(current_x):
                previous_x = current_x
                current_x += right
                x += 1
        else:
            left = self.system.delta_longitude(side, current_x, current_y)
            current_x -= left
            x -= 1
            while point.x() <= self.__rounded_coord(current_x):
                current_x -= left
                x -= 1
            previous_x = current_x

        # Finally, build code and coordinate
        return self.__get_code(GPS(previous_x, previous_y)), Tile(x, y)

    def get_tile(self, from_carreau: str) -> Tile:
        """
        Build the tile from the passed carreau ID in the current grid

        :param from_carreau: The carreau code/ID
        :type from_carreau: str
        :return: The tile instance
        :rtype: Tile
        """
        if not from_carreau.startswith(self.system.name()):
            raise Exception("Invalid GIS")
        parts = from_carreau.split("|")
        latitude = float(parts[2][1:]) / (
            -100000.0 if parts[2].startswith("S") else 100000.0
        )
        longitude = float(parts[3][1:]) / (
            -100000.0 if parts[3].startswith("W") else 100000.0
        )
        point = GPS(longitude, latitude)
        carreau, tile = self.from_gps(point)
        if carreau == from_carreau:
            return tile
        else:
            raise Exception("Impossible case")

    # Private methods

    def __get_code(self, bottom_left: GPS) -> str:
        """
        Returns the actual code using the passed bottom-left GPS coordinates of the tile

        NB: only 5 digits are kept in the decimal degree used
        """
        ns = "N" if bottom_left.y() >= 0 else "S"
        y = str("%08.5f" % abs(self.__rounded_coord(bottom_left.y()))).replace(".", "")
        we = "E" if bottom_left.x() >= 0 else "W"
        x = str("%08.5f" % abs(self.__rounded_coord(bottom_left.x()))).replace(".", "")
        return "|".join(
            [self.system.name(), self.resolution.to_string(), f"{ns}{y}", f"{we}{x}"]
        )

    def __rounded_coord(self, x_or_y: float) -> float:
        """
        Return the computed 5-digit coordinate
        """
        coord = abs(x_or_y * 100000)
        sign = -1 if x_or_y < 0 else 1
        return (
            float(
                "%07d"
                % (sign * (math.ceil(coord) if x_or_y < 0 else math.floor(coord)))
            )
            / 100000
        )

    def __get_side_in_meters(self) -> float:
        """
        Returns the grid side size in meters
        """
        if self.resolution.unit == KILOMETER:
            return self.resolution.size * 1000.0
        else:
            return self.resolution.size


class LAEAGrid:
    """
    An optional grid aligned on the European INSPIRE grid, ie. square tiles in meters in the `ETRS89-LAEA` projection (EPSG:3035), as used by the INSEE "carroyage".

    Its tiles nest exactly across resolutions whose sizes divide each other (eg. 200m tiles in a 1km tile), and its tile IDs follow the INSPIRE format, eg. `CRS3035RES200mN2029800E4252400`.
    A tile's `x` (column) and `y` (row) are absolute indices from the projection's origin, increasing eastwards and northwards.
    """

    CODE_PREFIX = "CRS3035"

    def __init__(self, resolution: Resolution):
        self.resolution = resolution
        self.size = LAEAGrid.SizeInMeters(resolution)
        self.projection = LAEA(WGS84())

    @staticmethod
    def SizeInMeters(resolution: Resolution) -> int:
        """
        :return: The side of a tile in meters for the passed resolution
        :rtype: int
        """
        return resolution.size * (1000 if resolution.unit == KILOMETER else 1)

    def from_address(self, address: str, repository: PostalAddress) -> tuple[str, Tile]:
        """
        Builds the tile informations (code, tile) from the passed full address

        :param address: The postal address to use
        :param repository: The `PostalAddress` instance
        :return tuple: The carreau ID and the tile instance
        """
        point = repository.address2gps(address)
        return self.from_gps(point)

    def from_gps(self, point: GPS) -> tuple[str, Tile]:
        """
        Builds the tile informations (code, tile) from the passed GPS coordinates, eg. code: `CRS3035RES200mN2029800E4252400`

        :param point: The coordinates to use
        :type point: GPS
        :return: The carreau ID and the tile instance
        :rtype: tuple[str, Tile]
        """
        x, y = self.projection.to_xy(point.y(), point.x())
        tile = Tile(math.floor(x / self.size), math.floor(y / self.size))
        return self.get_code(tile), tile

    def get_code(self, tile: Tile) -> str:
        """
        :return: The carreau ID of the passed tile
        :rtype: str
        """
        return "%sRES%dmN%dE%d" % (
            self.CODE_PREFIX,
            self.size,
            int(tile.y()) * self.size,
            int(tile.x()) * self.size,
        )

    def get_tile(self, from_carreau: str) -> Tile:
        """
        Build the tile from the passed carreau ID in the current grid

        :param from_carreau: The carreau code/ID
        :type from_carreau: str
        :return: The tile instance
        :rtype: Tile
        """
        prefix = "%sRES%dmN" % (self.CODE_PREFIX, self.size)
        if not from_carreau.startswith(prefix) or "E" not in from_carreau[len(prefix) :]:
            raise Exception("Invalid carreau for this grid")
        northing, easting = from_carreau[len(prefix) :].split("E", 1)
        n, e = int(northing), int(easting)
        if n % self.size != 0 or e % self.size != 0:
            raise Exception("Invalid carreau for this grid")
        return Tile(e // self.size, n // self.size)

    def center(self, tile: Tile) -> GPS:
        """
        :return: The GPS coordinates of the center of the passed tile
        :rtype: GPS
        """
        return self.__to_gps(
            (int(tile.x()) + 0.5) * self.size, (int(tile.y()) + 0.5) * self.size
        )

    def corners(self, tile: Tile) -> list[GPS]:
        """
        :return: The GPS coordinates of the corners of the passed tile, in the south-west, south-east, north-east, north-west order
        :rtype: list[GPS]
        """
        x0, y0 = int(tile.x()) * self.size, int(tile.y()) * self.size
        x1, y1 = x0 + self.size, y0 + self.size
        return [
            self.__to_gps(x0, y0),
            self.__to_gps(x1, y0),
            self.__to_gps(x1, y1),
            self.__to_gps(x0, y1),
        ]

    def parent(self, tile: Tile, resolution: Resolution) -> Tile:
        """
        :param tile: A tile of this grid
        :param resolution: The coarser resolution, whose size must be a multiple of this grid's
        :return: The tile of the coarser resolution containing the passed tile
        :rtype: Tile
        """
        factor = self.__factor(LAEAGrid.SizeInMeters(resolution), self.size)
        return Tile(int(tile.x()) // factor, int(tile.y()) // factor)

    def children(self, tile: Tile, resolution: Resolution) -> list[Tile]:
        """
        :param tile: A tile of this grid
        :param resolution: The finer resolution, whose size must divide this grid's
        :return: The tiles of the finer resolution covering the passed tile, rows from south to north, columns from west to east
        :rtype: list[Tile]
        """
        factor = self.__factor(self.size, LAEAGrid.SizeInMeters(resolution))
        x0, y0 = int(tile.x()) * factor, int(tile.y()) * factor
        return [
            Tile(x0 + col, y0 + row) for row in range(factor) for col in range(factor)
        ]

    def around(self, tile: Tile, radius: int) -> list[Tile]:
        """
        :param tile: The central tile
        :param radius: The number of tiles on each side, eg. `2` for a 5x5 square
        :return: The (2 x radius + 1)² tiles of the square centered on the passed tile, rows from south to north, columns from west to east
        :rtype: list[Tile]
        """
        if radius < 0:
            raise Exception("Invalid radius")
        x, y = int(tile.x()), int(tile.y())
        return [
            Tile(x + col, y + row)
            for row in range(-radius, radius + 1)
            for col in range(-radius, radius + 1)
        ]

    def tiles(self, south_west: GPS, north_east: GPS) -> list[Tile]:
        """
        :param south_west: The south-west corner of a latitude/longitude box
        :param north_east: The north-east corner of a latitude/longitude box
        :return: The tiles intersecting the box's footprint in the projection, rows from south to north, columns from west to east
        :rtype: list[Tile]
        """
        # The box's edges are curves in the projection: sample them to bound its footprint.
        steps = 64
        xs, ys = [], []
        for i in range(steps + 1):
            lon = south_west.x() + (north_east.x() - south_west.x()) * i / steps
            lat = south_west.y() + (north_east.y() - south_west.y()) * i / steps
            for la, lo in (
                (south_west.y(), lon),
                (north_east.y(), lon),
                (lat, south_west.x()),
                (lat, north_east.x()),
            ):
                x, y = self.projection.to_xy(la, lo)
                xs.append(x)
                ys.append(y)
        x0, x1 = math.floor(min(xs) / self.size), math.floor(max(xs) / self.size)
        y0, y1 = math.floor(min(ys) / self.size), math.floor(max(ys) / self.size)
        return [Tile(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]

    # Private methods

    def __factor(self, coarse: int, fine: int) -> int:
        if coarse < fine or coarse % fine != 0:
            raise Exception("Resolutions do not nest")
        return coarse // fine

    def __to_gps(self, x: float, y: float) -> GPS:
        latitude, longitude = self.projection.from_xy(x, y)
        return GPS(longitude, latitude)
