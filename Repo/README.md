[![Donate via PayPal][donate-image]][donate-link]
[![Build][github-ci-image]][github-ci-link]
[![Coverage Status][codecov-image]][codecov-link]
[![PyPI Version][pypi-image]][pypi-link]
[![PyPI Downloads][pypi-down]][pypi-link]
[![PyPI - Python Version][python-image]][pypi-link]
![License][license-image-mit]

# ColorAide

## Overview

ColorAide is a pure Python, object oriented approach to colors.

```python
>>> from coloraide import Color
>>> c = Color("red")
>>> c.to_string()
'rgb(255 0 0)'
>>> c.convert('hsl').to_string()
'hsl(0 100% 50%)'
>>> c.set("lch.chroma", 30).to_string()
'rgb(173.81 114.29 97.218)'
>>> Color("blue").mix("yellow", space="lch").to_string()
'rgb(255 65.751 107.47)'
```

ColorAide particularly has a focus on the following:

- Accurate colors.

- Proper round tripping (where reasonable).

- Be generally easy to pick up for the average user.

- Support modern CSS color spaces and syntax.

- Make accessible many new and old non-CSS color spaces.

- Provide a number of useful utilities such as interpolation, color distancing, blending, gamut mapping, filters,
  correlated color temperature, color vision deficiency simulation, etc.

- Provide a plugin API to extend supported color spaces and approaches to various utilities.

- Allow users to configure defaults to their liking.

With ColorAide, you can specify a color, convert it to other color spaces, mix it with other colors, output it in
different CSS formats, and much more!

# Documentation

https://facelessuser.github.io/coloraide

## License

MIT

[github-ci-image]: https://github.com/facelessuser/coloraide/workflows/build/badge.svg?branch=main&event=push
[github-ci-link]: https://github.com/facelessuser/coloraide/actions?query=workflow%3Abuild+branch%3Amain
[codecov-image]: https://img.shields.io/codecov/c/github/facelessuser/coloraide/main.svg?logo=codecov&logoColor=aaaaaa&labelColor=333333
[codecov-link]: https://codecov.io/github/facelessuser/coloraide
[pypi-image]: https://img.shields.io/pypi/v/coloraide.svg?logo=pypi&logoColor=aaaaaa&labelColor=333333
[pypi-down]: https://img.shields.io/pypi/dm/coloraide.svg?logo=pypi&logoColor=aaaaaa&labelColor=333333
[pypi-link]: https://pypi.python.org/pypi/coloraide
[python-image]: https://img.shields.io/pypi/pyversions/coloraide?logo=python&logoColor=aaaaaa&labelColor=333333
[license-image-mit]: https://img.shields.io/badge/license-MIT-blue.svg?labelColor=333333
[donate-image]: https://img.shields.io/badge/Donate-PayPal-3fabd1?logo=paypal
[donate-link]: https://www.paypal.me/facelessuser

# Turn 1: Model B response

## Understanding of Requirements

The task requires implementing a **Ray Tracing Gamut Mapping Algorithm** that:

1. **Purpose**: Maps out-of-gamut colors back into gamut by finding the intersection of a ray with the gamut boundary
2. **Method**: Uses ray tracing instead of binary search (like the existing `lch-chroma` method)
3. **Key Differences from Binary Search**:
- Ray tracing directly calculates the intersection point with the gamut boundary
- Should be more efficient than iteratively searching with binary search
- Maintains the same lightness and hue while reducing chroma

4. **Implementation Structure**:
- Main implementation should be in `RayTrace` class in `fit_raytrace.py`
- `LChRayTrace` and `OkLChRayTrace` should delegate to or inherit from this base implementation
- Need to handle conversion between different color spaces (RGB, HSL, HSV, HWB, etc.)

5. **Expected Behavior from Tests**:
- Should handle SDR extremes (clipping to 0-100% lightness)
- Should work with non-RGB spaces by coercing them to RGB
- Should trace different "faces" of the RGB cube correctly
- Should produce specific results for test cases (though exact values may differ slightly)

## Proposed Approach

1. **Ray Tracing Algorithm**:
- Start with a color in LCh/OkLCh space
- If out of gamut, create a ray from achromatic point (chroma=0) to the current color
- Find intersection of this ray with the RGB gamut boundary
- This involves converting to RGB space and checking boundaries

2. **Key Components to Implement**:
- `raytrace_cube()`: Core function to find ray-cube intersection
- `coerce_to_rgb()`: Handle conversion of non-RGB spaces
- `RayTrace.fit()`: Main fitting logic
- `LChRayTrace.fit()` and `OkLChRayTrace.fit()`: Delegate to base or customize

3. **Performance Optimization Focus**:
- Direct calculation instead of iterative search
- Efficient vector operations
- Smart boundary checking for RGB cube

4. **Edge Cases to Handle**:
- Extreme lightness values (too dark/light)
- Undefined channels (NaN values)
- Non-RGB color spaces requiring coercion
- Different faces of the RGB cube

The implementation should be more efficient than the binary search approach while maintaining the same gamut mapping behavior. The key insight is that instead of iteratively searching for the right chroma value, we directly calculate where the ray from the achromatic axis intersects the gamut boundary.
