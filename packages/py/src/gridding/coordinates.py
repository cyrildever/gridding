class Coordinates:
    """
    Defines the interface for a 3-D coordinate system
    """

    def x(self) -> float:
        """
        Returns the "horizontal" coordinate, eg. longitude, X, width, left/right...
        """
        pass

    def y(self) -> float:
        """
        Returns the "vertical" coordinate, eg. latitude, Y, height, top/bottom...
        """
        pass

    def z(self) -> None | float:
        """
        Returns the third dimension if any, eg. altitude, Z, depth, up/down...
        """
        pass


class GPS(Coordinates):
    """
    Implements the GPS coordinates system
    """

    def __init__(self, longitude: float, latitude: float):
        self._x = longitude
        self._y = latitude

    def x(self) -> float:
        return self._x

    def y(self) -> float:
        return self._y

    def z(self) -> None | float:
        return None


class XY(Coordinates):
    """
    Implements the X/Y coordinates system, naming the associated projection and geodesic systems (defaults to UTM with WGS84)
    """

    def __init__(self, x: float, y: float, projection="UTM", gis="WGS84"):
        self._x = x
        self._y = y
        self.projection = projection
        self.gis = gis

    def x(self) -> float:
        return self._x

    def y(self) -> float:
        return self._y

    def z(self) -> None | float:
        return None
