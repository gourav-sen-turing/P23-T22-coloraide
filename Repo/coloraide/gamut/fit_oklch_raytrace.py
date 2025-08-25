from ..gamut import Fit
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from ..color import Color


class OkLChRayTrace(Fit):

    NAME = 'oklch-raytrace'
    SPACE = "oklch"

    def fit(self, color: 'Color', space: str, **kwargs: Any) -> None:
        pass
