from .fit_raytrace import RayTrace


class LChRayTrace(RayTrace):
    """LCh ray tracing gamut mapping class."""

    NAME = 'lch-raytrace'
    SPACE = "lch-d65"
