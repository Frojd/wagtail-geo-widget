import re
from typing import Dict, Optional

coordinate_ptrn = r"(-?[0-9\.]{1,}(?:[eE][-+]?[0-9]+)?)"
geos_ptrn = re.compile(
    r"^SRID=([0-9]{1,});POINT\s?\(" + coordinate_ptrn + r"\s" + coordinate_ptrn + r"\)$"
)


def geosgeometry_str_to_struct(value: str) -> Optional[Dict]:
    """
    Parses a geosgeometry string into struct.

    Example:
        SRID=5432;POINT(12.0 13.0)
    Returns:
        >> [5432, 12.0, 13.0]
    """

    result = geos_ptrn.match(value)

    if not result:
        return None

    return {
        "srid": result.group(1),
        "x": result.group(2),
        "y": result.group(3),
    }
