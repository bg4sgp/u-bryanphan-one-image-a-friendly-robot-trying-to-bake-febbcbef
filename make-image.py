#!/usr/bin/env python3
"""Draw entry.png: a tiny flour-dusted kitchen robot proudly holding a
hilariously lopsided sourdough loaf overhead like a trophy.

Original flat illustration drawn with Pillow at 2x supersample, then
downscaled to 1024x1024. Run: python3 make-image.py
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = 1024 * S
random.seed(7)

# ---------- palette ----------
INK      = (91, 58, 41)    # warm brown outline
WALL_TOP = (251, 227, 194)
WALL_BOT = (244, 196, 143)
GLOW     = (255, 244, 214)
SKY      = (178, 224, 232)
SUN      = (255, 205, 92)
WOOD_TOP = (186, 128, 80)
WOOD_FRT = (150, 96, 58)
WOOD_DK  = (122, 76, 44)
CREAM    = (255, 246, 233)
CREAM_SH = (240, 222, 196)
TEAL     = (63, 167, 160)
TEAL_DK  = (43, 128, 122)
SCREEN   = (51, 66, 79)
EYE      = (255, 214, 107)
CHEEK    = (255, 158, 138)
APRON    = (228, 87, 76)
APRON_LT = (242, 139, 125)
HAT      = (255, 255, 255)
HAT_SH   = (232, 226, 214)
CRUST    = (217, 142, 59)
CRUST_DK = (176, 106, 36)
CRUST_LT = (240, 178, 92)
SCORE    = (247, 220, 168)
FLOUR    = (255, 255, 255)
SACK     = (222, 193, 152)
SACK_DK  = (196, 164, 118)

img = Image.new("RGB", (W, W), WALL_TOP)
d = ImageDraw.Draw(img, "RGBA")


def X(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def smooth(points, closed=True, samples=14):
    """Catmull-Rom spline through points -> smooth polygon point list."""
    p = list(points)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
            ))
    if not closed:
        out.append(p[-1])
    return out


def blob(points, fill, outline=INK, width=7, closed=True):
    sp = smooth(points, closed)
    if closed:
        d.polygon(pts(sp), fill=fill)
        if outline:
            d.line(pts(sp + [sp[0]]), fill=outline, width=int(width * S),
                   joint="curve")
    return sp


def ellipse(x0, y0, x1, y1, fill, outline=None, width=6):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=int(width * S) if outline else 1)


def rrect(x0, y0, x1, y1, r, fill, outline=None, width=6):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=r * S, fill=fill,
                        outline=outline, width=int(width * S) if outline else 1)


def line(points, fill, width=6, joint="curve"):
    d.line(pts(points), fill=fill, width=int(width * S), joint=joint)


def circle(cx, cy, r, fill, outline=None, width=6):
    ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def soft_layer(draw_fn, blur=26):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return layer.filter(ImageFilter.GaussianBlur(blur * S // 2))


# ---------- background: warm wall gradient ----------
grad = Image.new("RGB", (1, 256))
for i in range(256):
    t = i / 255
    grad.putpixel((0, i), tuple(int(WALL_TOP[c] + (WALL_BOT[c] - WALL_TOP[c]) * t)
                                for c in range(3)))
img.paste(grad.resize((W, W)), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# faint wall tiles
for gx in range(0, 1025, 128):
    line([(gx, 0), (gx, 828)], (255, 255, 255, 36), 3)
for gy in range(64, 828, 128):
    line([(0, gy), (1024, gy)], (255, 255, 255, 36), 3)

# soft morning glow behind the robot
img.paste(Image.alpha_composite(
    img.convert("RGBA"),
    soft_layer(lambda g: g.ellipse(box(60, -60, 964, 920),
                                   fill=GLOW + (105,)), blur=110)).convert("RGB"),
    (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- arched window (left) ----------
rrect(64, 96, 262, 420, 96, SKY, INK, 7)
circle(128, 176, 34, SUN)
for cx, cy, r in [(196, 168, 26), (228, 182, 20), (168, 186, 18)]:
    circle(cx, cy, r, (255, 255, 255, 235))
line([(163, 100), (163, 416)], INK, 6)
line([(68, 272), (258, 272)], INK, 6)
rrect(48, 408, 278, 434, 10, WOOD_TOP, INK, 6)          # sill
# tiny plant on the sill
blob([(232, 408), (228, 380), (262, 380), (258, 408)], TEAL, INK, 5)
for ang, ln in [(-0.9, 34), (-0.3, 42), (0.35, 40), (0.9, 30)]:
    ex, ey = 245 + math.sin(ang) * ln, 382 - math.cos(ang) * ln
    line([(245, 384), (ex, ey)], TEAL_DK, 6)
    circle(ex, ey, 10, TEAL, INK, 4)

# ---------- shelf with jars (right) ----------
rrect(762, 300, 968, 324, 8, WOOD_TOP, INK, 6)
for jx, jw, jh, col in [(782, 52, 84, (240, 178, 92)),
                         (848, 60, 108, (228, 87, 76)),
                         (922, 44, 70, (63, 167, 160))]:
    rrect(jx, 300 - jh, jx + jw, 300, 12, (255, 252, 244), INK, 5)
    rrect(jx + 6, 300 - jh + 26, jx + jw - 6, 294, 8, col)
    rrect(jx - 3, 300 - jh - 14, jx + jw + 3, 300 - jh + 4, 6, WOOD_DK, INK, 4)

# ---------- counter ----------
d.rectangle(box(0, 828, 1024, 1024), fill=WOOD_FRT)
d.rectangle(box(0, 800, 1024, 834), fill=WOOD_TOP)
line([(0, 834), (1024, 834)], INK, 6)
line([(0, 800), (1024, 800)], (255, 226, 180, 160), 4)
for gx in range(96, 1024, 160):
    line([(gx, 842), (gx, 1024)], (122, 76, 44, 120), 4)
for gy in (900, 968):
    line([(0, gy), (1024, gy)], (122, 76, 44, 70), 3)
# drawer fronts + knobs on the counter face
for dx in (70, 392, 714):
    rrect(dx, 862, dx + 240, 986, 14, (160, 104, 64), (122, 76, 44), 5)
    circle(dx + 120, 924, 11, (232, 196, 150), INK, 4)
# striped towel hanging from the counter edge
blob([(150, 838), (214, 838), (220, 952), (182, 966), (146, 950)],
     (255, 250, 240), INK, 5)
for tx in (166, 188):
    line([(tx, 844), (tx + 2, 954)], APRON, 9)

# soft shadows on the counter
img.paste(Image.alpha_composite(
    img.convert("RGBA"),
    soft_layer(lambda g: (
        g.ellipse(box(330, 806, 694, 852), fill=(90, 50, 25, 110)),
        g.ellipse(box(96, 806, 292, 844), fill=(90, 50, 25, 90)),
        g.ellipse(box(724, 806, 946, 844), fill=(90, 50, 25, 90)),
    ), blur=22)).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---------- flour sack (left) ----------
blob([(128, 828), (116, 724), (140, 664), (186, 640), (232, 664),
      (256, 724), (248, 828)], SACK, INK, 7)
blob([(150, 662), (168, 620), (196, 606), (222, 622), (226, 662),
      (188, 676)], SACK_DK, INK, 6)
line([(146, 668), (230, 668)], INK, 5)
# wheat stalk icon on the sack
line([(188, 806), (188, 716)], (176, 128, 62), 6)
for i in range(4):
    yy = 792 - i * 20
    blob([(188, yy), (162, yy - 14), (160, yy - 34), (186, yy - 22)],
         (224, 168, 84), INK, 4)
    blob([(188, yy), (214, yy - 14), (216, yy - 34), (190, yy - 22)],
         (224, 168, 84), INK, 4)
ellipse(150, 806, 226, 836, FLOUR)                      # spilled flour
for fx, fy, fr in [(140, 824, 16), (238, 826, 13), (188, 832, 18)]:
    circle(fx, fy, fr, (255, 255, 255, 220))

# ---------- mixing bowl with dough (right) ----------
blob([(742, 756), (760, 820), (800, 838), (876, 838), (914, 820),
      (932, 756)], TEAL, INK, 7)
ellipse(736, 728, 938, 778, TEAL_DK, INK, 6)
blob([(776, 748), (790, 706), (838, 692), (884, 706), (900, 748)],
     (247, 224, 184), INK, 6)                           # dough blob
circle(822, 712, 7, (222, 193, 152))
circle(862, 726, 6, (222, 193, 152))
line([(884, 724), (946, 648)], WOOD_DK, 13)             # spoon handle
ellipse(928, 616, 972, 664, WOOD_TOP, INK, 5)

# rolling pin resting on the counter, front-left (rotated layer)
pin = Image.new("RGBA", (W, W), (0, 0, 0, 0))
pd = ImageDraw.Draw(pin)
pd.rounded_rectangle(box(150, 820, 356, 866), radius=23 * S,
                     fill=(232, 196, 150), outline=INK, width=int(6 * S))
pd.ellipse(box(330, 820, 380, 866), fill=(222, 182, 132),
           outline=INK, width=int(5 * S))
pd.line(pts([(104, 843), (152, 843)]), fill=WOOD_DK, width=int(15 * S))
pd.line(pts([(374, 843), (420, 843)]), fill=WOOD_DK, width=int(15 * S))
pd.ellipse(box(88, 831, 112, 855), fill=WOOD_DK, outline=INK,
           width=int(4 * S))
pd.ellipse(box(412, 831, 436, 855), fill=WOOD_DK, outline=INK,
           width=int(4 * S))
for fx in (212, 292):
    pd.ellipse(box(fx - 10, 826, fx + 10, 844),
               fill=(255, 255, 255, 150))               # flour on the pin
pin = pin.rotate(6, resample=Image.BICUBIC, center=(262 * S, 843 * S))
img.paste(Image.alpha_composite(img.convert("RGBA"), pin).convert("RGB"),
          (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# two eggs beside the bowl
for ex, ey in [(700, 800), (752, 812)]:
    blob([(ex, ey - 32), (ex + 24, ey - 5), (ex + 18, ey + 26),
          (ex - 18, ey + 26), (ex - 24, ey - 5)], (255, 250, 240), INK, 5)

# =====================================================================
# THE ROBOT  (feet on counter y=828, loaf overhead)
# =====================================================================
# raised arms (behind head/body): shoulder -> elbow -> hand under loaf
for sx, ex, ey, hx, hy in [(414, 338, 500, 364, 322),
                            (610, 688, 512, 664, 372)]:
    line([(sx, 664), (ex, ey), (hx, hy)], INK, 58)
    line([(sx, 664), (ex, ey), (hx, hy)], CREAM, 44)
    circle(ex, ey, 27, TEAL, INK, 6)                    # elbow joint
    circle(sx, 664, 30, TEAL, INK, 6)                   # shoulder joint
    circle(hx, hy + 26, 25, TEAL, INK, 5)               # wrist cuff

# legs + boots (one tiptoe, proud bounce)
line([(466, 786), (458, 818)], INK, 40)
line([(466, 786), (458, 818)], TEAL_DK, 28)
blob([(420, 828), (424, 802), (462, 796), (498, 806), (500, 828)],
     (228, 87, 76), INK, 6)                             # left boot flat
line([(558, 786), (574, 806)], INK, 40)
line([(558, 786), (574, 806)], TEAL_DK, 28)
blob([(548, 830), (566, 798), (600, 792), (624, 812), (606, 830)],
     (228, 87, 76), INK, 6)                             # right boot tiptoe

# body: plump egg
blob([(512, 632), (612, 656), (640, 730), (606, 796), (512, 814),
      (418, 796), (384, 730), (412, 656)], CREAM, INK, 7)
blob([(512, 632), (612, 656), (640, 730), (630, 766), (560, 700),
      (470, 668), (420, 700), (412, 656)], CREAM_SH)    # soft top shade

# gingham apron
apron = [(452, 668), (572, 668), (600, 724), (592, 800), (512, 812),
         (432, 800), (424, 724)]
blob(apron, APRON, INK, 6)
# checks (clipped roughly by drawing inside the apron bounds)
for gx in range(448, 592, 28):
    line([(gx, 676), (gx - 4, 802)], (255, 255, 255, 90), 9)
for gy in range(692, 800, 28):
    line([(432, gy), (594, gy)], (255, 255, 255, 90), 9)
blob(apron, (0, 0, 0, 0), INK, 6)                       # re-stroke outline
line([(452, 668), (420, 640)], APRON, 12)               # neck straps
line([(572, 668), (604, 640)], APRON, 12)
rrect(476, 742, 548, 796, 12, APRON_LT, INK, 5)         # pocket
# flour handprint on the apron
circle(464, 728, 12, (255, 255, 255, 205))
for ang, ln in [(-1.25, 22), (-0.62, 30), (0.0, 33), (0.62, 30), (1.25, 21)]:
    fx, fy = 464 + math.sin(ang) * ln, 728 - math.cos(ang) * ln
    line([(464, 728), (fx, fy)], (255, 255, 255, 205), 8)
    circle(fx, fy, 5, (255, 255, 255, 205))

# head: big rounded dome
rrect(372, 436, 652, 676, 92, CREAM, INK, 7)
# ear caps
circle(372, 566, 30, TEAL, INK, 6)
circle(652, 566, 30, TEAL, INK, 6)
circle(372, 566, 13, TEAL_DK)
circle(652, 566, 13, TEAL_DK)
# face screen
rrect(404, 472, 620, 642, 64, SCREEN, INK, 6)
ellipse(428, 486, 560, 540, (255, 255, 255, 34))        # screen sheen
# eyes looking up at the loaf, delighted
for ex in (468, 556):
    ellipse(ex - 27, 508, ex + 27, 574, EYE)
    circle(ex, 528, 13, (51, 66, 79))
    circle(ex + 6, 520, 5, (255, 255, 255))
# raised happy brows
line(smooth([(434, 500), (468, 486), (502, 500)], closed=False),
     EYE, 8)
line(smooth([(522, 500), (556, 486), (590, 500)], closed=False),
     EYE, 8)
# big open grin
blob([(474, 578), (550, 578), (542, 618), (512, 630), (482, 618)],
     (255, 246, 233), None)
blob([(490, 606), (534, 606), (526, 622), (512, 626), (498, 622)],
     (255, 138, 128), None)                             # tongue
# rosy cheeks on the screen
ellipse(420, 566, 466, 596, CHEEK + (200,))
ellipse(558, 566, 604, 596, CHEEK + (200,))
# flour smudges on head
for fx, fy, fr in [(410, 470, 20), (626, 492, 15), (600, 652, 17),
                   (424, 648, 13)]:
    circle(fx, fy, fr, (255, 255, 255, 190))
circle(512, 458, 12, (255, 255, 255, 200))              # dab on top

# tilted chef hat, squished to one side
hat = Image.new("RGBA", (W, W), (0, 0, 0, 0))
hd = ImageDraw.Draw(hat)
for cx, cy, r in [(452, 392, 56), (512, 366, 66), (572, 392, 54),
                  (482, 348, 52), (546, 350, 50)]:
    hd.ellipse(box(cx - r, cy - r, cx + r, cy + r), fill=HAT,
               outline=INK, width=int(6 * S))
hd.rounded_rectangle(box(436, 396, 588, 452), radius=22 * S, fill=HAT,
                     outline=INK, width=int(6 * S))
for fx, fy, fr in [(486, 356, 16), (548, 386, 12), (512, 424, 10)]:
    hd.ellipse(box(fx - fr, fy - fr, fx + fr, fy + fr),
               fill=(246, 240, 228, 255))               # flour on hat
hat = hat.rotate(14, resample=Image.BICUBIC, center=(512 * S, 420 * S))
img.paste(Image.alpha_composite(img.convert("RGBA"), hat).convert("RGB"),
          (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# =====================================================================
# THE LOAF: huge, golden, hilariously lopsided (right side droops)
# =====================================================================
loaf = [(296, 252), (272, 178), (336, 110), (452, 78), (572, 88),
        (676, 124), (744, 186), (758, 268), (736, 356), (686, 424),
        (630, 414), (606, 348), (556, 306), (452, 292), (356, 284)]
blob(loaf, CRUST, INK, 8)
# darker crust along the sagging belly and the droopy flap
blob([(296, 252), (356, 284), (452, 292), (556, 306), (606, 348),
      (630, 414), (686, 424), (736, 356), (712, 300), (596, 262),
      (436, 250), (336, 238)], CRUST_DK)
blob(loaf, (0, 0, 0, 0), INK, 8)
# golden light on the high dome
blob([(336, 128), (452, 92), (566, 100), (656, 134), (612, 164),
      (500, 138), (396, 146), (348, 172)], CRUST_LT)
# flour dusting: flat smears hugging the top, not bubbles
for fx, fy, fw in [(418, 116, 74), (524, 106, 88), (620, 130, 62),
                   (352, 148, 46)]:
    ellipse(fx - fw // 2, fy - 13, fx + fw // 2, fy + 13,
            (255, 255, 255, 72))
# deep score slashes, the sourdough "ear" gone wonky
for sx, sy, ln, tilt in [(386, 168, 104, -0.52), (508, 150, 118, -0.36),
                          (622, 176, 92, -0.14)]:
    ex, ey = sx + math.cos(tilt) * ln, sy + math.sin(tilt) * ln
    line(smooth([(sx, sy + 11), ((sx + ex) / 2, (sy + ey) / 2 - 1),
                 (ex, ey + 11)], closed=False), CRUST_DK, 7)
    line(smooth([(sx, sy), ((sx + ex) / 2, (sy + ey) / 2 - 15), (ex, ey)],
                closed=False), SCORE, 11)
# one enormous blister bubble + little ones
circle(706, 252, 31, CRUST_LT, CRUST_DK, 5)
circle(695, 239, 9, (255, 240, 210))
for bx, by, br in [(338, 214, 11), (466, 224, 9), (574, 216, 12),
                   (664, 330, 10), (700, 372, 8)]:
    circle(bx, by, br, CRUST_LT, CRUST_DK, 4)
# crease where the droop folds over
line(smooth([(606, 348), (638, 378), (660, 416)], closed=False),
     CRUST_DK, 7)
line(smooth([(596, 322), (622, 352), (638, 392)], closed=False),
     (150, 88, 30), 5)

# hands gripping under the loaf (drawn over it), floury fingers
for hx, hy in [(364, 310), (664, 392)]:
    circle(hx, hy + 14, 33, CREAM, INK, 6)              # palm under loaf
    for dx in (-26, -9, 9, 26):                         # fingers over edge
        blob([(hx + dx - 10, hy + 16), (hx + dx - 11, hy - 22),
              (hx + dx, hy - 34), (hx + dx + 11, hy - 22),
              (hx + dx + 10, hy + 16)], CREAM, INK, 5)
    circle(hx - 8, hy + 22, 15, (255, 255, 255, 165))   # flour on hands

# steam curls
for sx, ph in [(420, 0.0), (524, 1.4), (624, 2.6)]:
    curl = [(sx + math.sin(ph + t * 2.6) * 14, 76 - t * 46)
            for t in [i / 16 for i in range(17)]]
    line(curl, (255, 255, 255, 150), 8)

# proud sparkles around the loaf
def sparkle(cx, cy, r, col=(255, 190, 64)):
    p = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.34
        p.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts(p), fill=col, outline=INK, width=int(4 * S))

for cx, cy, r in [(238, 150, 30), (806, 176, 34), (776, 330, 24),
                  (252, 330, 22), (512, 52, 24)]:
    sparkle(cx, cy, r)
for cx, cy in [(300, 76), (724, 84), (838, 262), (196, 248)]:
    circle(cx, cy, 8, (255, 190, 64), INK, 3)

# flour dust puffs at the feet + drifting motes
for fx, fy, fr in [(402, 826, 17), (440, 836, 13), (596, 834, 15),
                   (640, 822, 12), (512, 840, 14)]:
    circle(fx, fy, fr, (255, 255, 255, 150))
for _ in range(46):
    fx = random.gauss(512, 230)
    fy = random.gauss(500, 260)
    if 30 < fx < 994 and 30 < fy < 790:
        circle(fx, fy, random.uniform(2.5, 6), (255, 255, 255, 170))

# ---------- finish ----------
out = img.resize((1024, 1024), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("wrote entry.png", out.size)
