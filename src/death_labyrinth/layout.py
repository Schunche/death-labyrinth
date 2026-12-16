def fit(
    content_w: float, content_h: float, x: float, y: float, w: float, h: float
) -> tuple[float, float, float]:
    scale = min(w / content_w, h / content_h)
    if scale >= 2:
        scale = int(scale)
    return x + (w - content_w * scale) / 2, y + (h - content_h * scale) / 2, scale
