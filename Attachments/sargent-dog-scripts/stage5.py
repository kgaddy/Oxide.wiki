import sys; sys.path.insert(0, sys.argv[1])
from gen import *
d = sys.argv[2]
cmd("open", path=d + "/sargent.oxide")
cmd("select_layer", name="Modelling")
cmd("set_tool", tool="oils")

# --- 4b. Solid repaint of the lower-left body and chest (Paint mode covers fully)
cmd("set_paint_mode", mode="paint")
cmd("set_brush", roundness=1.0, rotation="none", size=28, hardness=0.45, streaks=0.15, roughness=0.2, lift_off=0.0, loading=1.0, length=1.0, oiliness=0.2)
rows = [(445, "#C2AA8A"), (465, "#C9B396"), (485, "#CFBB9F"), (505, "#D4C2A7"), (525, "#D8C7AD"), (545, "#DCCCB3"),
        (565, "#DED0B8"), (585, "#E1D4BE"), (605, "#E4D8C4"), (625, "#E7DCC9"), (645, "#EAE0CE"), (665, "#E9DFCD")]
for y, c in rows:
    stroke((92, y), (170, y + 3), (250, y + 2), color=c)
# chest centre and right, over the tick marks
for y, c in rows[6:]:
    stroke((240, y + 2), (380, y + 6), (540, y), color=c)
# ear bottom on the left, over the body edge
cmd("set_paint_mode", mode="paint_mix")
cmd("set_brush", roundness=0.4, rotation="follow_stroke", size=20, streaks=0.45, roughness=0.3, lift_off=0.5, loading=0.9, length=0.85)
for dx, c in [(0, "#BE936A"), (20, "#CDA77F"), (-15, "#A47A56")]:
    stroke((145 + dx, 360), (122 + dx, 420), (110 + dx, 470), color=c)
# soft shadow under the collar, and a few curving fur strokes on top (fewer is better)
stroke((180, 560), (300, 578), (440, 560), color="#BFA88A", size=12)
for p in [((150, 600), (220, 615), (290, 612)), ((330, 630), (410, 640), (480, 625)), ((120, 645), (200, 655), (260, 652))]:
    stroke(*p, color="#EEE6D8", size=10)

# --- 5. Final layer: a handful of precise accents, brightest lights, darkest darks
cmd("add_layer", name="Accents")
cmd("set_paint_mode", mode="paint")
cmd("set_brush", roundness=1.0, rotation="none", hardness=0.9, streaks=0.0, roughness=0.05, lift_off=0.0, loading=1.0, length=1.0)
# darkest darks: pupils and nostrils
stroke((280, 203), (286, 205), color="#120E0D", size=8)
stroke((442, 231), (448, 233), color="#120E0D", size=8)
stroke((346, 296), (352, 298), color="#120E0D", size=5)
stroke((372, 297), (378, 299), color="#120E0D", size=5)
# eye catchlights: one loaded dab each
stroke((290, 197), (291, 198), color="#F4F2EE", size=4)
stroke((452, 225), (453, 226), color="#F4F2EE", size=4)
# nose highlight
stroke((352, 279), (362, 278), color="#6B625C", size=4)
# brightest lights on the head: two confident strokes following the skull
cmd("set_brush", roundness=0.4, rotation="follow_stroke", hardness=0.6, streaks=0.4, roughness=0.25, lift_off=0.6)
stroke((268, 95), (330, 62), (400, 66), color="#F8F4EC", size=14)
stroke((300, 130), (360, 112), (420, 122), color="#F6F0E6", size=10)
# chest light
stroke((210, 620), (300, 632), (390, 628), color="#F7F2EA", size=11)
# collar: a few white polka dots, the ring's glint
cmd("set_brush", roundness=1.0, rotation="none", hardness=0.85, streaks=0.0, lift_off=0.0)
for x, y in [(250, 478), (300, 498), (350, 505), (400, 492), (275, 512), (330, 522), (380, 515), (425, 478)]:
    stroke((x, y), (x + 1, y), color="#F2EEE8", size=3.5)
stroke((212, 492), (215, 489), color="#EDEBE6", size=3)
# one warm sunlit accent on the floor, upper left
cmd("set_brush", roundness=0.4, rotation="follow_stroke", hardness=0.4, streaks=0.5, lift_off=0.6)
stroke((10, 165), (80, 161), (150, 156), color="#F2C47A", size=8)

cmd("save", path="/Users/kevingaddy/Desktop/sargent-study.oxide")
cmd("export", path="/Users/kevingaddy/Desktop/sargent-study.png")
cmd("export", path=d + "/stage5.png")
emit(d + "/stage5.jsonl")
