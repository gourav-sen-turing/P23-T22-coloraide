from .fit_raytrace import RayTrace


class OkLChRayTrace(RayTrace):
    """OkLCh ray tracing gamut mapping class."""

    NAME = 'oklch-raytrace'
    SPACE = "oklch"
