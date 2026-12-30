"""Phông nền của giao diện, vẽ bằng SVG nên sắc nét ở mọi kích thước và không cần tải ảnh.

Mỗi kiểu gồm: tên, màu nhấn chính, màu nhấn phụ, màu phủ khung (đều là "r, g, b"), và cảnh nền.
"""
import base64
import json
import random

DEFAULT_BACKGROUND = 'night'
WIDTH, HEIGHT = 1600, 1000


def _ridge(rng, base, height, color, roughness=0.55):
    """A mountain silhouette built by midpoint displacement."""
    points = [rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3)]
    scale = 1.0
    for _ in range(6):
        scale *= roughness
        middle = [(a + b) / 2 + rng.uniform(-scale, scale) for a, b in zip(points, points[1:])]
        points = [p for pair in zip(points, middle) for p in pair] + [points[-1]]
    step = WIDTH / (len(points) - 1)
    line = ' '.join(f'L{i * step:.0f} {base - y * height:.0f}' for i, y in enumerate(points))
    return f'<path fill="{color}" d="M0 {HEIGHT} {line} L{WIDTH} {HEIGHT}Z"/>'


def _pines(rng, base, color, count, low, high):
    shapes = []
    for i in range(count):
        x = (i + rng.uniform(0.1, 0.9)) * WIDTH / count
        h = rng.uniform(low, high)
        y = base + rng.uniform(-14, 14)
        for level, (top, bottom, width) in enumerate(((0, .45, .13), (.22, .72, .19), (.45, 1, .25))):
            shapes.append(f'M{x:.0f} {y - h * (1 - top):.0f}l{h * width:.0f} {h * (bottom - top):.0f}h{-2 * h * width:.0f}z')
    return f'<path fill="{color}" d="{"".join(shapes)}"/><path fill="{color}" d="M0 {base - 6}H{WIDTH}V{HEIGHT}H0Z"/>'


def _stars(rng, count, limit):
    return ''.join(
        f'<circle cx="{rng.uniform(0, WIDTH):.0f}" cy="{rng.uniform(0, limit):.0f}" r="{rng.uniform(.6, 1.7):.1f}" '
        f'fill="#fff" opacity="{rng.uniform(.25, .85):.2f}"/>' for _ in range(count))


def _svg(sky, body, defs=''):
    stops = ''.join(f'<stop offset="{offset}" stop-color="{color}"/>' for offset, color in sky)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="xMidYMid slice">'
            f'<defs><linearGradient id="s" x2="0" y2="1">{stops}</linearGradient>{defs}</defs>'
            f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#s)"/>{body}</svg>')


def _glow(name, color, strength):
    return (f'<radialGradient id="{name}"><stop offset="0" stop-color="{color}" stop-opacity="{strength}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def _night():
    rng = random.Random(11)
    aurora = ('<path fill="url(#a)" d="M0 330C260 160 470 420 760 250S1290 90 1600 230V430C1300 300 1080 520 790 440S250 420 0 560Z"/>')
    return _svg(
        ((0, '#080d24'), (.4, '#1a2357'), (.58, '#54478f'), (.74, '#a8648f'), (1, '#c98a8a')),
        _stars(rng, 130, 520) + aurora
        + '<circle cx="1240" cy="455" r="340" fill="url(#m)"/><circle cx="1240" cy="455" r="64" fill="#f3efe0"/>'
          '<circle cx="1222" cy="440" r="12" fill="#d9d4c4"/><circle cx="1260" cy="472" r="8" fill="#d9d4c4"/>'
        + _ridge(rng, 660, 300, '#5a4a8c') + _ridge(rng, 750, 240, '#372f6b') + _ridge(rng, 830, 180, '#1b1d47')
        + _pines(rng, 930, '#0a1029', 46, 70, 170),
        _glow('m', '#cdd6ff', .5)
        + '<linearGradient id="a" x2="1"><stop offset="0" stop-color="#34e0b0" stop-opacity=".05"/>'
          '<stop offset=".45" stop-color="#3fe0b8" stop-opacity=".34"/><stop offset="1" stop-color="#8b7bff" stop-opacity=".2"/></linearGradient>')


def _dawn():
    rng = random.Random(27)
    return _svg(
        ((0, '#1d1638'), (.35, '#54305f'), (.58, '#a84f63'), (.75, '#e08a5b'), (1, '#f0b76d')),
        _stars(rng, 40, 260)
        + '<circle cx="1080" cy="640" r="420" fill="url(#m)"/><circle cx="1080" cy="640" r="70" fill="#ffe3b0"/>'
        + _ridge(rng, 690, 260, '#8b4562') + _ridge(rng, 760, 230, '#5b2f52') + _ridge(rng, 850, 170, '#331d3d')
        + _pines(rng, 945, '#190f24', 40, 60, 150),
        _glow('m', '#ffd391', .75))


def _forest():
    rng = random.Random(5)
    mist = ''.join(f'<rect y="{y}" width="{WIDTH}" height="170" fill="url(#f)"/>' for y in (520, 640, 770))
    return _svg(
        ((0, '#0c1f22'), (.4, '#1f4a48'), (.75, '#5f8f80'), (1, '#9dbba2')),
        '<circle cx="420" cy="180" r="480" fill="url(#m)"/>'
        + _ridge(rng, 560, 300, '#3c6f68') + _pines(rng, 690, '#28554f', 60, 70, 150)
        + mist + _pines(rng, 820, '#163a37', 44, 110, 230) + _pines(rng, 960, '#0a2021', 30, 150, 320),
        _glow('m', '#e6f3d2', .4)
        + '<linearGradient id="f" x2="0" y2="1"><stop offset="0" stop-color="#cfe6d6" stop-opacity="0"/>'
          '<stop offset=".5" stop-color="#cfe6d6" stop-opacity=".2"/><stop offset="1" stop-color="#cfe6d6" stop-opacity="0"/></linearGradient>')


def _graphite():
    rng = random.Random(3)
    columns, rows = 8, 5
    grid = [[(x * WIDTH / columns + (rng.uniform(-70, 70) if 0 < x < columns else 0),
              y * HEIGHT / rows + (rng.uniform(-70, 70) if 0 < y < rows else 0)) for x in range(columns + 1)]
            for y in range(rows + 1)]
    facets = []
    for y in range(rows):
        for x in range(columns):
            a, b, c, d = grid[y][x], grid[y][x + 1], grid[y + 1][x + 1], grid[y + 1][x]
            for corners in ((a, b, c), (a, c, d)):
                light = 24 + 62 * (1 - (x + y) / (columns + rows)) + rng.uniform(-13, 15)
                color = f'#{int(light):02x}{int(light * 1.04):02x}{int(light * 1.12):02x}'
                path = 'L'.join(f'{px:.0f} {py:.0f}' for px, py in corners)
                facets.append(f'<path fill="{color}" stroke="{color}" d="M{path}Z"/>')
    return _svg(((0, '#33363d'), (1, '#17181c')), ''.join(facets)
                + '<circle cx="1350" cy="80" r="620" fill="url(#m)"/>', _glow('m', '#ffb45c', .2))


BACKGROUNDS = {
    'night': ('Đêm sói', '139, 156, 255', '94, 234, 196', '12, 16, 42', _night),
    'dawn': ('Bình minh', '255, 158, 112', '255, 205, 130', '34, 18, 40', _dawn),
    'forest': ('Rừng sương', '110, 214, 176', '214, 232, 160', '8, 28, 29', _forest),
    'graphite': ('Than chì', '255, 180, 92', '226, 232, 240', '18, 19, 23', _graphite),
}


def background_css():
    rules = []
    for key, (_label, accent, second, panel, draw) in BACKGROUNDS.items():
        image = base64.b64encode(draw().encode('utf-8')).decode('ascii')
        rules.append(
            f'html[data-bg="{key}"] {{ --accent: {accent}; --accent2: {second}; --panel: {panel}; '
            f'--scene: url("data:image/svg+xml;base64,{image}"); }}\n'
            f'.bg-swatch[data-bg-id="{key}"] {{ background-image: url("data:image/svg+xml;base64,{image}"); }}')
    return '\n'.join(rules)


def load_background(path):
    try:
        saved = json.loads(path.read_text(encoding='utf-8')).get('background')
    except (OSError, ValueError, AttributeError):
        return DEFAULT_BACKGROUND
    return saved if isinstance(saved, str) and saved in BACKGROUNDS else DEFAULT_BACKGROUND
