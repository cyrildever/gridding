class Coordinates:
    """
    Defines the interface for a 3-D coordinate system
    """

    def x(self) -> float:
        """
        Returns the "horizontal" coordinate, eg. longitude, X, width, ...
        """
        pass

    def y(self) -> float:
        """
        Returns the "vertical" coordinate, eg. latitude, Y, height, ...
        """
        pass

    def z(self) -> None | float:
        """
        Returns the third dimension if any, eg. altitude, Z, depth, ...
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
