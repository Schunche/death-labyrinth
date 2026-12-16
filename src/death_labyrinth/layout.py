from death_labyrinth.constants import MIN_INTEGER_SCALE

Rect = tuple[float, float, float, float]
Size = tuple[float, float]
Placement = tuple[float, float, float]


def fit(content: Size, area: Rect) -> Placement:
    content_w, content_h = content
    x, y, w, h = area
    scale = min(w / content_w, h / content_h)
    if scale >= MIN_INTEGER_SCALE:
        scale = int(scale)
    return (
        x + (w - content_w * scale) / 2,
        y + (h - content_h * scale) / 2,
        scale,
    )
