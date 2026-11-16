import sys, math; sys.path.insert(0, sys.argv[1])
from gen import *
d = sys.argv[2]
cmd("open", path=d + "/sargent.oxide")
cmd("dry")
cmd("add_layer", name="Modelling")
cmd("set_tool", tool="oils")
cmd("set_brush", oiliness=0.22, loading=0.9, length=0.8, roundness=0.35, rotation="follow_stroke", streaks=0.5, roughness=0.3, lift_off=0.5, hardness=0.6)

# --- Floor: diagonal planks over the "fence posts", grain running down-left
for x0, c in [(30, "#8C5024"), (75, "#A2602B"), (120, "#7E4520"), (165, "#9A5A28"), (5, "#A86A30")]:
    stroke((x0 + 70, 430), (x0 + 30, 520), (x0 - 10, 620), (x0 - 30, 665), color=c, size=20)
# Break up the even sun stripes: soft, uneven glow, some interrupted
cmd("set_brush", hardness=0.2)
for (x0, x1, y, w) in [(0, 160, 48, 18), (20, 140, 98, 14), (0, 175, 160, 20), (40, 150, 208, 12), (0, 120, 265, 16)]:
    stroke((x0, y + 4), ((x0 + x1) / 2, y), (x1, y - 4), color="#E8B565", size=w)
stroke((0, 125), (90, 122), (170, 118), color="#9A5A28", size=10)
stroke((60, 185), (120, 182), (175, 180), color="#8F5426", size=9)
cmd("set_brush", hardness=0.6)

# --- Curtain: soft vertical folds, a little warm light near the dog
for x, c in [(565, "#CFCED3"), (590, "#E6E5E9"), (622, "#B3B2B9"), (645, "#9998A1")]:
    stroke((x, 0), (x + 4, 300), (x - 3, 665), color=c, size=12)
stroke((530, 330), (548, 450), (555, 560), color="#D9CFC6", size=12)

# --- Head fur: strokes that follow the round skull (arcs from the top outward)
cx, cy = 350, 210
for i, (r, c) in enumerate([(150, "#F2EADD"), (128, "#EDE3D2"), (108, "#E6DAC6")]):
    for a0 in [-150, -120, -90, -60, -30]:
        a = math.radians(a0 + i * 8)
        x, y = cx + r * math.cos(a), cy + r * 0.95 * math.sin(a)
        x2, y2 = cx + (r - 35) * math.cos(a + 0.25), cy + (r - 35) * 0.95 * math.sin(a + 0.25)
        stroke((x, y), (x2, y2), color=c, size=16)
# Cheeks: fur sweeping down and out
for (p, c) in [(((230, 230), (215, 290), (225, 345)), "#DCCBB0"), (((255, 245), (245, 300), (255, 355)), "#E3D4BC"),
               (((480, 255), (488, 310), (470, 365)), "#D6C3A6"), (((455, 265), (462, 315), (448, 365)), "#E0D0B6")]:
    stroke(*p, color=c, size=17)
# Muzzle: apricot strokes radiating from the nose
for ang in [200, 225, 250, 290, 315, 340]:
    a = math.radians(ang)
    stroke((360 + 30 * math.cos(a), 300 - 25 * math.sin(a)), (360 + 75 * math.cos(a), 300 - 60 * math.sin(a)), color="#CFAE88", size=14)
# Under the muzzle and chin: warmer, darker
stroke((300, 375), (360, 392), (425, 372), color="#BF9F7E", size=16)
stroke((300, 410), (360, 425), (430, 410), color="#A88B6D", size=15)

# --- Ears: wavy downward strands, lights and darks
for dx, c in [(-15, "#D9B58E"), (10, "#A57B58"), (35, "#CDA680"), (-35, "#8E6A4C")]:
    stroke((190 + dx * 0.2, 180), (165 + dx, 260), (150 + dx, 330), (125 + dx, 400), (105 + dx, 455), color=c, size=11)
for dx, c in [(15, "#D9B58E"), (-10, "#A57B58"), (-35, "#CDA680"), (35, "#8E6A4C")]:
    stroke((510 + dx * 0.2, 230), (535 + dx, 300), (555 + dx, 370), (572 + dx, 440), (582 + dx, 500), color=c, size=11)

# --- Eyes and nose: larger, rounder (round brush, warm dark)
cmd("set_brush", roundness=1.0, rotation="none", hardness=0.85, streaks=0.05, roughness=0.1, lift_off=0.2)
cmd("set_color", hex="#2B2622")
stroke((271, 204), (293, 210), size=24)
stroke((433, 232), (456, 238), size=24)
stroke((335, 290), (360, 283), (384, 292), size=25)
cmd("set_color", hex="#1E1A18")
stroke((276, 200), (290, 203), size=14)
stroke((438, 228), (452, 231), size=14)

# --- Collar: a wide band, darker underside; strap and ring
cmd("set_brush", roundness=0.45, rotation="follow_stroke", hardness=0.7, streaks=0.35, roughness=0.25, lift_off=0.3)
stroke((210, 450), (280, 488), (360, 498), (448, 462), color="#C8252E", size=26)
stroke((222, 478), (290, 515), (365, 525), (442, 492), color="#B11E27", size=24)
stroke((240, 500), (300, 532), (370, 538), (430, 512), color="#86161E", size=12)
cmd("set_color", hex="#2B2622")
stroke((240, 540), (300, 558), (385, 552), size=16)
stroke((205, 500), (220, 485), (236, 498), (222, 515), (205, 500), color="#C9C6C0", size=6)

# --- Chest: curving fur, light, with shadow tucked under the collar
for y, c in [(570, "#BBA486"), (595, "#D3C3A9"), (620, "#E2D6C2"), (648, "#ECE2D2")]:
    stroke((110, y + 10), (300, y + 25), (520, y + 5), color=c, size=17)
for x in [160, 230, 300, 370, 440]:
    stroke((x, 590), (x + 10, 625), (x - 5, 660), color="#E9DECD", size=10)

cmd("save", path=d + "/sargent.oxide")
cmd("export", path=d + "/stage3.png")
emit(d + "/stage3.jsonl")
