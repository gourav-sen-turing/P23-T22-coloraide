from ..gamut import Fit
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from ..color import Color


class LChRayTrace(Fit):

    NAME = 'lch-raytrace'
    SPACE = "lch-d65"

    def fit(self, color: 'Color', space: str, **kwargs: Any) -> None:
        pass
