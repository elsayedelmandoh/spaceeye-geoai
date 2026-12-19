"""Land area as the sources publish it.

The register keeps one number in square metres. Where that number came from a
published figure in acres or feddan it is an exact conversion, so the published
count is recovered from the stored value and shown next to it, instead of
reporting the conversion as a survey measurement.
"""

ACRE_M2 = 4046.8564224
FEDDAN_M2 = 4200.833

PUBLISHED_UNITS = (("acres", ACRE_M2), ("feddan", FEDDAN_M2))

# A stored area counts as a published count when it is within one square metre
# of a whole or half unit.
TOLERANCE_M2 = 1.0


def published_count(m2: float | None) -> tuple[float, str] | None:
    """The published acre or feddan count behind a stored area, or None."""

    if m2 is None:
        return None

    area = float(m2)

    for unit, size in PUBLISHED_UNITS:
        halves = area / size * 2
        rounded = round(halves)

        if rounded > 0 and abs(halves - rounded) * size / 2 <= TOLERANCE_M2:
            return rounded / 2, unit

    return None


def _count_text(count: float) -> str:
    if float(count).is_integer():
        return f"{count:,.0f}"

    return f"{count:,.1f}"


def area_phrase(m2: float | None) -> str:
    """The area as an approximate square-metre figure, with its published count."""

    if m2 is None:
        return "غير متاح"

    text = f"نحو {float(m2):,.0f} م²"

    published = published_count(m2)

    if published:
        count, unit = published
        text += f" ({_count_text(count)} {unit})"

    return text
