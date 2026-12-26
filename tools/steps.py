"""Следы сапог на тропе, по которой уходят с поля боя: art/steps.png"""
from PIL import Image
SOLE = ["..###..", ".#####.", ".#####.", ".#####.", "..####.", "..###..", ".......", "..###..", "..###..", "...#..."]
im = Image.new("RGBA", (34, 46), (0, 0, 0, 0))
px = im.load()
def step(x, y, flip):
    cells = {(x + (6 - i if flip else i), y + 9 - j) for j, r in enumerate(SOLE) for i, c in enumerate(r) if c == "#"}
    for a, b in cells:
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (a + d[0], b + d[1])
            if q not in cells and 0 <= q[0] < 34 and 0 <= q[1] < 46:
                px[q] = (16, 12, 20, 170)
    for a, b in cells:
        px[a, b] = (255, 255, 255, 255) if (a + b) % 7 else (205, 205, 205, 255)
for i, (x, y) in enumerate([(5, 1), (20, 9), (6, 18), (21, 27), (7, 35)]):
    step(x, y, i % 2)
im.save("art/steps.png")
