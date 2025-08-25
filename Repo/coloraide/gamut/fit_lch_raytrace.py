from __future__ import annotations
from ..gamut import Fit, clip_channels
from .fit_raytrace import RayTrace
from ..spaces import RGBish
from ..cat import WHITES
from .. import util
import math
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from ..color import Color

WHITE = util.xy_to_xyz(WHITES['2deg']['D65'])
BLACK = [0, 0, 0]


class LChRayTrace(RayTrace):
    """LCh ray trace gamut mapping class."""

    NAME = 'lch-raytrace'
    SPACE = "lch-d65"
    MIN_LIGHTNESS = 0
    MAX_LIGHTNESS = 100

    def fit(self, color: 'Color', space: str, **kwargs: Any) -> None:
        """
        Fit color into gamut using ray tracing.
        
        For LCh space, this converts to Lab, applies ray tracing, then converts back.
        """
        
        orig = color.space()
        mapcolor = color.convert(self.SPACE, norm=False) if orig != self.SPACE else color.clone().normalize(nans=False)
        
        # Get lightness
        lightness = mapcolor[0]
        
        cs = color.CS_MAP[space]
        sdr = getattr(cs, 'DYNAMIC_RANGE', 'sdr') == 'sdr'
        
        # Handle extreme lightness cases
        if sdr and (lightness >= self.MAX_LIGHTNESS or math.isclose(lightness, self.MAX_LIGHTNESS, abs_tol=1e-6)):
            clip_channels(color.update('xyz-d65', WHITE, mapcolor[-1]))
            return
        elif lightness <= self.MIN_LIGHTNESS:
            clip_channels(color.update('xyz-d65', BLACK, mapcolor[-1]))
            return
        
        # If already in gamut, return
        if mapcolor.in_gamut(space, tolerance=0):
            return
        
        # Convert to Lab for ray tracing (LCh → Lab)
        color.convert('lab-d65', in_place=True)
        
        # Get the Lab coordinates
        l_val = color[0]
        a_val = color[1]
        b_val = color[2]
        
        # Convert to the target RGB space for checking
        test_color = color.convert(space, norm=False)
        
        # If in gamut, we're done
        if test_color.in_gamut(tolerance=0):
            color.convert(orig, in_place=True)
            return
        
        # Binary search for the point on the ray that's just in gamut
        # The ray goes from (L, 0, 0) to (L, a, b)
        min_t = 0.0
        max_t = 1.0
        epsilon = 0.00001
        
        while (max_t - min_t) > epsilon:
            mid_t = (min_t + max_t) / 2
            
            # Point on the ray
            color[1] = a_val * mid_t
            color[2] = b_val * mid_t
            
            # Check if in gamut
            test_color = color.convert(space, norm=False)
            if test_color.in_gamut(tolerance=0):
                min_t = mid_t
            else:
                max_t = mid_t
        
        # Use the last good point
        color[1] = a_val * min_t
        color[2] = b_val * min_t
        
        # Clip to ensure we're in bounds
        gamutcolor = color.convert(space, norm=False)
        clip_channels(gamutcolor)
        
        # Convert back to original space
        color._hotswap(gamutcolor.convert(orig, norm=False)).normalize()
