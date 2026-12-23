"""Sunucu tarafında SVG grafik üreten saf fonksiyonlar (JavaScript gerekmez) - Issue #30."""
import math
from html import escape

PALETTE = ["#0052cc", "#de350b", "#36b37e", "#ff991f", "#6554c0", "#00b8d9", "#7a869a"]


def _svg(width, height, body, label):
    """Ortak SVG sarmalayıcı; erişilebilirlik için role ve aria-label ekler."""
    return (f'<svg viewBox="0 0 {width} {height}" width="{width}" role="img" '
            f'aria-label="{escape(label)}" xmlns="http://www.w3.org/2000/svg">{body}</svg>')


def pie_svg(items, label="Pasta grafik"):
    """items: [(etiket, değer)]. Toplam 0 ise boş metin döner."""
    items = [(n, v) for n, v in items if v > 0]
    total = sum(v for _, v in items)
    if not total:
        return ""
    cx = cy = 90
    r = 80
    parts, angle = [], -math.pi / 2
    for i, (_, v) in enumerate(items):
        color = PALETTE[i % len(PALETTE)]
        if len(items) == 1:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')
            break
        sweep = 2 * math.pi * v / total
        x1, y1 = cx + r * math.cos(angle), cy + r * math.sin(angle)
        x2, y2 = cx + r * math.cos(angle + sweep), cy + r * math.sin(angle + sweep)
        large = 1 if sweep > math.pi else 0
        parts.append(f'<path d="M{cx},{cy} L{x1:.2f},{y1:.2f} A{r},{r} 0 {large} 1 '
                     f'{x2:.2f},{y2:.2f} Z" fill="{color}"/>')
        angle += sweep
    for i, (name, v) in enumerate(items):
        y = 30 + i * 24
        parts.append(f'<rect x="200" y="{y - 11}" width="14" height="14" '
                     f'fill="{PALETTE[i % len(PALETTE)]}"/>')
        pct = round(100 * v / total)
        parts.append(f'<text class="ct" x="222" y="{y}" font-size="13">'
                     f'{escape(str(name))}: {v} (%{pct})</text>')
    height = max(180, 40 + 24 * len(items))
    return _svg(440, height, "".join(parts), label)


def bar_svg(items, label="Çubuk grafik", width=440):
    """Yatay çubuk grafik. items: [(etiket, değer)]. Boşsa boş metin döner."""
    if not items:
        return ""
    mx = max(v for _, v in items) or 1
    left, row = 130, 28
    parts = []
    for i, (name, v) in enumerate(items):
        y = 6 + i * row
        w = (width - left - 40) * v / mx
        parts.append(f'<text class="ct" x="0" y="{y + 15}" font-size="13">'
                     f'{escape(str(name))[:18]}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{w:.1f}" height="18" rx="3" '
                     f'fill="{PALETTE[0]}"/>')
        parts.append(f'<text class="ct" x="{left + w + 6:.1f}" y="{y + 14}" '
                     f'font-size="13">{v}</text>')
    return _svg(width, 12 + row * len(items), "".join(parts), label)


def line_svg(labels, series, label="Çizgi grafik", width=640, height=230):
    """Çizgi grafik. labels: x etiketleri; series: [(ad, [değerler])]."""
    if not labels or not any(any(vals) for _, vals in series):
        return ""
    left, right, top, bottom = 34, 10, 14, 52
    pw, ph = width - left - right, height - top - bottom
    ymax = max(max(vals) for _, vals in series) or 1
    n = len(labels)

    def xy(i, v):
        """i. noktanın SVG koordinatlarını döndürür."""
        x = left + (pw * i / (n - 1) if n > 1 else pw / 2)
        return x, top + ph - ph * v / ymax

    parts = []
    for k in range(0, int(ymax) + 1, max(1, math.ceil(ymax / 4))):
        _, y = xy(0, k)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" '
                     f'stroke="currentColor" opacity="0.15"/>')
        parts.append(f'<text class="ct" x="{left - 6}" y="{y + 4:.1f}" font-size="11" '
                     f'text-anchor="end">{k}</text>')
    step = max(1, math.ceil(n / 8))
    for i in range(0, n, step):
        x, _ = xy(i, 0)
        parts.append(f'<text class="ct" x="{x:.1f}" y="{top + ph + 16}" font-size="11" '
                     f'text-anchor="middle">{escape(str(labels[i]))}</text>')
    for k, (name, vals) in enumerate(series):
        color = PALETTE[k % len(PALETTE)]
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (xy(i, v) for i, v in enumerate(vals)))
        parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>')
        for i, v in enumerate(vals):
            if v:
                x, y = xy(i, v)
                parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{color}"/>')
        lx = left + k * 150
        parts.append(f'<rect x="{lx}" y="{height - 16}" width="12" height="12" fill="{color}"/>')
        parts.append(f'<text class="ct" x="{lx + 18}" y="{height - 6}" font-size="12">'
                     f'{escape(str(name))}</text>')
    return _svg(width, height, "".join(parts), label)
