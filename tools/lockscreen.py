"""128x64 lock screen: side-view Raccy over a dimmed city.

The firmware draws the clock itself on top of this image, bottom-left:
time baseline y=64 (15 px tall), date baseline y=48. Keep that area white.
"""
import images

HEIGHT = 56          # Raccy's height on screen
RIGHT, BOTTOM = 126, 62
HORIZON = 38         # background stays above this line

WHITE, GREY, BLACK = 0, 1, 2


def tone(r, g, b):
    """Same three-tone look as the desktop sprite; None is background."""
    if min(r, g, b) > 238:
        return None
    lum = .2126 * r + .7152 * g + .0722 * b
    if g > 180 and b > 180 and r < 150:      # neon cyan
        return WHITE
    if r > 225 and g < 90:                   # bright red
        return WHITE
    if r > 110 and g < 80:                   # visor and dark red
        return GREY
    if r > 150 and g > 120 and b < 110:      # drink
        return GREY
    if lum > 150:
        return WHITE
    return BLACK if lum < 60 else GREY


def sprite():
    """Downsample the source; each target pixel takes its dominant tone."""
    rows = images.read_png(images.ART / "raccy_side.png")
    width, height = len(rows[0]), len(rows)
    tones = {}

    def at(x, y):
        color = rows[y][x][:3]
        if color not in tones:
            tones[color] = tone(*color)
        return tones[color]

    used_y = [y for y in range(height)
              if any(at(x, y) is not None for x in range(0, width, 4))]
    used_x = [x for x in range(width)
              if any(at(x, y) is not None for y in range(0, height, 4))]
    left, top = used_x[0], used_y[0]
    cell = (used_y[-1] + 1 - top) / HEIGHT
    columns = round((used_x[-1] + 1 - left) / cell)

    result = []
    for j in range(HEIGHT):
        line = []
        for i in range(columns):
            count = {}
            for sy in range(5):
                for sx in range(5):
                    x = int(left + (i + (sx + .5) / 5) * cell)
                    y = int(top + (j + (sy + .5) / 5) * cell)
                    value = at(min(x, width - 1), min(y, height - 1))
                    count[value] = count.get(value, 0) + 1
            line.append(max(count, key=count.get))
        result.append(line)
    outline_glass(result, left, top, cell)
    return result


def outline_glass(art, left, top, cell):
    """The drink melts into the snout in 1-bit, so redraw it as a glass."""
    x0, x1 = round((236 - left) / cell), round((341 - left) / cell)
    y0, y1 = round((704 - top) / cell), round((833 - top) / cell)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            art[y][x] = BLACK if edge else WHITE if y <= y0 + 2 else GREY


def city():
    """Sparse dots only, so Raccy and the clock stay in front."""
    screen = [[0] * 128 for _ in range(64)]

    def dot(x, y):
        if 0 <= x < 128 and 0 <= y < 64:
            screen[y][x] = 1

    # Striped sun behind the skyline.
    for y in range(4, HORIZON):
        for x in range(30, 76):
            if (x - 52) ** 2 + (y - 26) ** 2 <= 21 ** 2:
                if not (y > 18 and y % 4 == 0) and (x + 2 * y) % 4 == 0:
                    dot(x, y)

    # Buildings: (left, width, top). Outline dotted, body very light.
    for left, size, top in ((0, 9, 24), (10, 7, 17), (18, 11, 28), (30, 6, 21),
                            (37, 10, 31), (50, 8, 25), (59, 12, 33),
                            (72, 7, 19), (80, 11, 27), (94, 8, 15),
                            (103, 12, 23), (116, 12, 29)):
        for y in range(top, HORIZON):
            for x in range(left, left + size):
                screen[y][x] = 0
                edge = x in (left, left + size - 1) or y == top
                if edge and (x + y) % 2 == 0:
                    dot(x, y)
                elif (x - left) % 3 == 2 and (y - top) % 4 == 2:
                    dot(x, y)

    for x, y in ((4, 6), (23, 9), (27, 3), (45, 5), (66, 11), (77, 4),
                 (88, 8), (109, 6), (121, 12), (14, 11)):
        dot(x, y)
    for x in range(0, 128, 2):  # horizon
        dot(x, HORIZON)
    return screen


def build_lockscreen():
    screen = city()
    art = sprite()
    x0, y0 = RIGHT - len(art[0]), BOTTOM - len(art)
    figure = {(x0 + x, y0 + y): value
              for y, row in enumerate(art)
              for x, value in enumerate(row) if value is not None}

    def around(x, y):
        return ((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))

    # Black rim where the figure's edge is light, then a white halo.
    rim = {p for (x, y), value in figure.items() if value != BLACK
           for p in around(x, y) if p not in figure}
    figure.update(dict.fromkeys(rim, BLACK))
    halo = {p for x, y in figure for p in around(x, y) if p not in figure}
    figure.update(dict.fromkeys(halo, WHITE))

    for (x, y), value in figure.items():
        if 0 <= x < 128 and 0 <= y < 64:
            screen[y][x] = (x + y) % 2 if value == GREY else int(value == BLACK)
    return screen
