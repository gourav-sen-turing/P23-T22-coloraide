"""
Gamut mapping by using ray tracing.

This employs a faster approach than bisecting to reduce chroma.
"""
from __future__ import annotations
from .. import algebra as alg
from ..gamut import Fit, clip_channels
from ..spaces import Space, RGBish, HSLish, HSVish, HWBish
from ..spaces.hsl import hsl_to_srgb, srgb_to_hsl
from ..spaces.hsv import hsv_to_srgb, srgb_to_hsv
from ..spaces.hwb import hwb_to_srgb, srgb_to_hwb
from ..spaces.srgb_linear import sRGBLinear
from ..types import Vector
from typing import TYPE_CHECKING, Callable, Any
import math

if TYPE_CHECKING:  # pragma: no cover
    from ..color import Color


def coerce_to_rgb(OrigColor: type[Color], cs: Space) -> tuple[type[Color], str]:
    """Coerce cylindrical spaces to RGB for processing."""
    
    # Handle HSL-like spaces
    if isinstance(cs, HSLish):
        if cs.NAME == 'hsl':
            return OrigColor, 'srgb'
        
        # Handle HPLuv
        if cs.NAME == 'hpluv':
            # HPLuv is based on LUV which maps to sRGB
            return OrigColor, 'srgb'
        
        # Handle OkHSL/OkHSV
        if cs.NAME in ('okhsl', 'okhsv'):
            return OrigColor, 'srgb'
    
    # Handle HSV/HWB-like spaces  
    if isinstance(cs, (HSVish, HWBish)):
        return OrigColor, 'srgb'
    
    # For RGB spaces, return as-is
    if isinstance(cs, RGBish):
        return OrigColor, cs.NAME
    
    raise ValueError('Color space coercion to RGB has been disabled - cannot process {} space.'.format(cs.NAME))


def raytrace_cube(size: Vector, start: Vector, end: Vector) -> tuple[int, Vector]:
    """
    Find the intersection of a ray with the RGB cube.
    
    The ray goes from 'start' through 'end'.
    Returns the face index and intersection point.
    """
    
    # Calculate ray direction
    direction = [end[i] - start[i] for i in range(3)]
    
    # If direction is zero, no intersection
    if all(abs(d) < 1e-10 for d in direction):
        return -1, end
    
    # Check intersection with each face of the RGB cube
    # Faces: 0=min-x, 1=max-x, 2=min-y, 3=max-y, 4=min-z, 5=max-z
    best_t = float('inf')
    best_face = -1
    best_point = list(end)
    
    for axis in range(3):
        if abs(direction[axis]) < 1e-10:
            continue
            
        # Check intersection with min face (0.0)
        if direction[axis] != 0:
            t = (0.0 - start[axis]) / direction[axis]
            if t > 0 and t < best_t:
                # Calculate intersection point
                point = [start[i] + t * direction[i] for i in range(3)]
                # Check if point is within cube bounds
                valid = True
                for i in range(3):
                    if i != axis and (point[i] < -1e-10 or point[i] > size[i] + 1e-10):
                        valid = False
                        break
                if valid:
                    best_t = t
                    best_face = axis * 2
                    best_point = point
        
        # Check intersection with max face (size[axis])
        if direction[axis] != 0:
            t = (size[axis] - start[axis]) / direction[axis]
            if t > 0 and t < best_t:
                # Calculate intersection point
                point = [start[i] + t * direction[i] for i in range(3)]
                # Check if point is within cube bounds
                valid = True
                for i in range(3):
                    if i != axis and (point[i] < -1e-10 or point[i] > size[i] + 1e-10):
                        valid = False
                        break
                if valid:
                    best_t = t
                    best_face = axis * 2 + 1
                    best_point = point
    
    # Clamp the intersection point to valid ranges
    for i in range(3):
        best_point[i] = max(0.0, min(size[i], best_point[i]))
    
    return best_face, best_point


class RayTrace(Fit):
    """Gamut mapping by using ray tracing."""

    NAME = "raytrace"
    SPACE = "lch-d65"

    def fit(self, color: Color, space: str, *, lch: str | None = None, **kwargs: Any) -> None:
        """
        Fit color into the specified gamut using ray tracing.
        
        For RGB spaces, this traces from the origin through the color
        to find the intersection with the RGB cube boundary.
        """
        
        # Get the target color space
        cs = color.CS_MAP[space]
        
        # Handle RGB spaces directly
        if isinstance(cs, RGBish):
            # Work in the target RGB space
            orig = color.space()
            if orig != space:
                color.convert(space, in_place=True)
            
            coords = color.coords()
            
            # Check if already in gamut
            in_gamut = all(0 <= c <= 1 for c in coords if not math.isnan(c))
            if in_gamut:
                if orig != space:
                    color.convert(orig, in_place=True)
                return
            
            # Get the RGB cube size (1, 1, 1 for normalized RGB)
            size = [1.0, 1.0, 1.0]
            
            # For extreme cases where all channels are negative
            if all(c <= 0 for c in coords if not math.isnan(c)):
                color.update(space, [0, 0, 0], color[-1])
                if orig != space:
                    color.convert(orig, in_place=True)
                return
            
            # Create ray from origin through the color point
            origin = [0.0, 0.0, 0.0]
            
            # Replace NaN values with 0 for calculation
            target = [c if not math.isnan(c) else 0.0 for c in coords]
            
            # Find intersection with RGB cube
            face, intersection = raytrace_cube(size, origin, target)
            
            # Update color with intersection point
            color.update(space, intersection, color[-1])
            
            # Convert back to original space if needed
            if orig != space:
                color.convert(orig, in_place=True)
            
        else:
            # For non-RGB spaces, convert to sRGB, apply ray tracing, then convert back
            orig = color.space()
            
            # Try to coerce to an RGB space
            try:
                ColorClass, rgb_space = coerce_to_rgb(type(color), cs)
            except ValueError:
                # If coercion fails, just clip
                clip_channels(color)
                return
            
            # Convert to RGB space
            color.convert(rgb_space, in_place=True)
            
            # Apply ray tracing in RGB space
            self.fit(color, rgb_space, **kwargs)
            
            # Convert back
            color.convert(orig, in_place=True)
