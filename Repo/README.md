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


# Turn 1: Model A response

## Analysis and Understanding

### Current State
The ray tracing gamut mapping implementations (`fit_raytrace.py`, `fit_oklch_raytrace.py`, `fit_lch_raytrace.py`) are currently stub implementations that don't perform any actual gamut mapping. They all contain `pass` statements in their `fit` methods.

### What Ray Tracing Gamut Mapping Should Do
Based on the failing tests and research into gamut mapping algorithms, ray tracing gamut mapping appears to:

1. **Cast rays from a color point toward the gamut boundary** - The algorithm should trace rays from out-of-gamut colors toward the RGB cube boundaries to find intersection points
2. **Find the closest in-gamut color** - Rather than just reducing chroma like chroma-based methods, it finds where the ray from the original color intersects the gamut boundary
3. **Preserve hue better** - Ray tracing should maintain hue more accurately than chroma reduction methods
4. **Support multiple passes** - The tool reference suggests it supports multiple "traces" or passes for refinement

### Expected Behavior from Tests
The failing tests show these patterns:
- `oklch(30% .4 10)` → `oklch(0.3 0.11997 9.9994)` (lightness preserved, chroma reduced, hue nearly preserved)
- `oklch(90% .4 60)` → `oklch(0.9 0.06469 59.901)` (similar pattern)
- `oklch(90% .4 150)` → `oklch(0.9 0.18155 150)` (different final chroma based on direction)

The algorithm appears to:
1. Keep lightness mostly constant
2. Reduce chroma to bring the color into gamut
3. Make minimal hue adjustments
4. The final chroma varies significantly based on the hue angle (different gamut boundaries)

### Key Components Needed

1. **Ray tracing logic**: Cast rays from out-of-gamut colors toward RGB cube faces
2. **Intersection calculation**: Find where rays hit gamut boundaries
3. **Face detection**: Identify which RGB cube face(s) the ray intersects
4. **Vector math**: Calculate ray directions and intersection points
5. **Multi-pass refinement**: Support multiple traces for better accuracy

### Proposed Approach

1. **Implement the base `RayTrace` class** in `fit_raytrace.py` with the core ray tracing logic
2. **Implement `raytrace_cube` function** to handle RGB cube intersection calculations
3. **Extend for OkLCh and LCh** by inheriting from the base class with appropriate color space parameters
4. **Support parameters** like `traces` for multi-pass refinement
5. **Handle edge cases** like extreme lightness values (following pattern from chroma methods)

The algorithm would:
- Convert colors to the appropriate cylindrical color space (LCh or OkLCh)
- For out-of-gamut colors, cast rays from the color toward the RGB gamut boundary
- Calculate intersection points with RGB cube faces
- Select the intersection that minimizes perceptual distance
- Support multiple refinement passes for better accuracy

This approach should maintain the same interface as other gamut mapping methods while providing the performance improvements mentioned in the PR description through more efficient ray tracing calculations compared to iterative bisection methods.
