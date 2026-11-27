import math

from gridding import GIS


class Projection:
    """
    Defines the interface to a projection system, eg. `UTM` or `Lambert93`
    """

    def from_xy(self, x: float, y: float) -> tuple[float, float]:
        """
        :param x: The X coordinate
        :type x: float
        :param y: The Y coordinate
        :type y: float
        :return: The latitude and longitude expressed in decimal degrees
        :rtype: tuple[float, float]
        """
        pass

    def to_xy(self, latitude: float, longitude: float) -> tuple[float, float]:
        """
        :param latitude: The latitude expressed in degrees
        :type latitude: float
        :param longitude: The longitude expressed in degrees
        :type longitude: float
        :return: The X and Y coordinates
        :rtype: tuple[float, float]
        """
        pass


class UTM(Projection):
    """
    Implementation of the Universal Transverse Mercator (UTM) projection
    """

    def __init__(self, gis: GIS):
        self.gis = gis

    def from_xy(self, x, y):
        return super().from_xy(x, y)  # TODO

    def to_xy(self, latitude: float, longitude: float) -> tuple[float, float]:
        phi = math.radians(latitude)
        lmbda = math.radians(longitude)
        e2 = math.pow(self.gis.get_e(), 2)
        N = self.gis.get_a() / math.sqrt(1 - e2 * math.pow(math.sin(phi), 2))
        T = math.pow(math.tan(phi), 2)
        C = e2 * math.pow(math.cos(phi), 2) / (1 - e2)
        A = (lmbda - self.gis.get_lambda0(longitude)) * math.cos(phi)
        e4 = math.pow(self.gis.get_e(), 4)
        e6 = math.pow(self.gis.get_e(), 6)
        M = self.gis.get_a() * (
            (1 - e2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * phi
            - (3 * e2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * math.sin(2 * phi)
            + (15 * e4 / 256 + 45 * e6 / 1024) * math.sin(4 * phi)
            - (35 * e6 / 3072) * math.sin(6 * phi)
        )
        x = (
            self.gis.get_k0()
            * (
                N
                * (
                    A
                    + (1 - T + C) * math.pow(A, 3) / 6
                    + (5 - 18 * T + math.pow(T, 2) + 72 * C - 58 * e2)
                    * math.pow(A, 5)
                    / 120
                )
            )
            + 500000
        )
        y = self.gis.get_k0() * (
            M
            + N
            * math.tan(phi)
            * (
                math.pow(A, 2) / 2
                + (5 - T + 9 * C + 4 * math.pow(C, 2)) * math.pow(A, 4) / 24
                + (61 - 58 * T + math.pow(T, 2) + 600 * C - 330 * e2)
                * math.pow(A, 6)
                / 720
            )
        )
        y = y if latitude > 0 else y + 10000000
        return x, y


class LAEA(Projection):
    """
    Implementation of the ellipsoidal Lambert Azimuthal Equal Area projection, defaulting to the European `ETRS89-LAEA` (EPSG:3035) used by the INSPIRE grids and the INSEE "carroyage"
    """

    def __init__(
        self,
        gis: GIS,
        latitude0: float = 52.0,
        longitude0: float = 10.0,
        false_easting: float = 4321000.0,
        false_northing: float = 3210000.0,
    ):
        self.gis = gis
        self.phi0 = math.radians(latitude0)
        self.lambda0 = math.radians(longitude0)
        self.fe = false_easting
        self.fn = false_northing
        a = gis.get_a()
        self.e = gis.get_e()
        self.e2 = self.e * self.e
        self.qp = self.__q(math.pi / 2)
        self.rq = a * math.sqrt(self.qp / 2)
        self.beta0 = math.asin(self.__q(self.phi0) / self.qp)
        self.d = (
            a
            * math.cos(self.phi0)
            / (
                math.sqrt(1 - self.e2 * math.pow(math.sin(self.phi0), 2))
                * self.rq
                * math.cos(self.beta0)
            )
        )

    def from_xy(self, x: float, y: float) -> tuple[float, float]:
        dx = x - self.fe
        dy = y - self.fn
        rho = math.sqrt(math.pow(dx / self.d, 2) + math.pow(self.d * dy, 2))
        if rho == 0:
            return math.degrees(self.phi0), math.degrees(self.lambda0)
        c = 2 * math.asin(rho / (2 * self.rq))
        beta = math.asin(
            math.cos(c) * math.sin(self.beta0)
            + self.d * dy * math.sin(c) * math.cos(self.beta0) / rho
        )
        lmbda = self.lambda0 + math.atan2(
            dx * math.sin(c),
            self.d * rho * math.cos(self.beta0) * math.cos(c)
            - math.pow(self.d, 2) * dy * math.sin(self.beta0) * math.sin(c),
        )
        e4 = self.e2 * self.e2
        e6 = e4 * self.e2
        phi = (
            beta
            + (self.e2 / 3 + 31 * e4 / 180 + 517 * e6 / 5040) * math.sin(2 * beta)
            + (23 * e4 / 360 + 251 * e6 / 3780) * math.sin(4 * beta)
            + (761 * e6 / 45360) * math.sin(6 * beta)
        )
        return math.degrees(phi), math.degrees(lmbda)

    def to_xy(self, latitude: float, longitude: float) -> tuple[float, float]:
        beta = math.asin(self.__q(math.radians(latitude)) / self.qp)
        dl = math.radians(longitude) - self.lambda0
        b = self.rq * math.sqrt(
            2
            / (
                1
                + math.sin(self.beta0) * math.sin(beta)
                + math.cos(self.beta0) * math.cos(beta) * math.cos(dl)
            )
        )
        x = self.fe + b * self.d * math.cos(beta) * math.sin(dl)
        y = self.fn + (b / self.d) * (
            math.cos(self.beta0) * math.sin(beta)
            - math.sin(self.beta0) * math.cos(beta) * math.cos(dl)
        )
        return x, y

    def __q(self, phi: float) -> float:
        sin_phi = math.sin(phi)
        return (1 - self.e2) * (
            sin_phi / (1 - self.e2 * sin_phi * sin_phi)
            - (1 / (2 * self.e))
            * math.log((1 - self.e * sin_phi) / (1 + self.e * sin_phi))
        )
