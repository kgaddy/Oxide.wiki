import sys; sys.path.insert(0, sys.argv[1])
from gen import *
d = sys.argv[2]
cmd("open", path=d + "/sargent.oxide")
cmd("set_tool", tool="oils")
cmd("set_brush", oiliness=0.2, loading=0.9, length=0.8, roundness=0.35, rotation="follow_stroke", streaks=0.5, roughness=0.3, lift_off=0.4)

# --- Redo the warm dark on the palette properly: overlap umber and ultramarine
# with an oily brush, then work them together with Blend.
cmd("set_brush", size=20, oiliness=0.9, roundness=1.0)
cmd("set_color", pigment="Burnt Umber")
cmd("stroke", points=[[420, 260], [520, 270], [600, 260]], target="palette")
cmd("stroke", points=[[420, 290], [520, 300], [600, 290]], target="palette")
cmd("set_color", pigment="Ultramarine Blue")
cmd("set_brush", loading=0.6)
cmd("stroke", points=[[420, 275], [520, 285], [600, 275]], target="palette")
cmd("set_paint_mode", mode="blend")
for i in range(8):
    y = 262 + (i % 4) * 9
    cmd("stroke", points=[[425, y], [595, y + 6]], target="palette")
    cmd("stroke", points=[[595, y + 4], [425, y + 2]], target="palette")
cmd("set_paint_mode", mode="paint_mix")
cmd("palette_pick", x=510, y=280)
cmd("snapshot", target="palette", max_size=640)

# Back to the acrylic brush (low oiliness), flat, follows the stroke.
cmd("set_brush", oiliness=0.2, loading=0.9, roundness=0.35)

# --- Background carved around the head (Sargent paints the background into the subject's edge)
# Sunlit floor stripes, upper left (near-horizontal bands)
for y in [40, 92, 158, 205, 262, 318]:
    stroke((0, y + 6), (90, y + 2), (175, y - 3), color="#DFA55A", size=14)
# dark floor grain, lower left
for x0 in [10, 55, 100]:
    stroke((x0, 470), (x0 + 15, 560), (x0 + 25, 660), color="#5E3418", size=16)
# cut the round top of the head with background
stroke((215, 30), (265, 12), (320, 8), color="#7E4A24", size=30)
stroke((385, 8), (450, 22), (505, 70), color="#B4AAA2", size=30)
stroke((515, 90), (540, 150), (535, 210), color="#C2BFC0", size=26)
# curtain light and shadow folds
stroke((605, 0), (612, 300), (600, 665), color="#E2E1E5", size=18)
stroke((640, 200), (645, 430), (640, 665), color="#8E8D96", size=22)

# --- Ears: broad droopy masses (several strokes each), apricot with shadow
for dx, c in [(0, "#BE936A"), (25, "#C9A07A"), (50, "#B08460"), (-20, "#9E7652")]:
    stroke((200 + dx * 0.3, 165), (165 + dx, 280), (130 + dx, 380), (100 + dx, 460), color=c, size=34)
for dx, c in [(0, "#BE936A"), (-25, "#C9A07A"), (25, "#A87C58"), (-45, "#B08A66")]:
    stroke((505 + dx * 0.3, 215), (540 + dx, 320), (570 + dx, 420), (585 + dx, 505), color=c, size=34)
# shadow where ears meet the face and under them
stroke((205, 260), (200, 360), (205, 430), color="#8E6B4E", size=14)
stroke((500, 300), (505, 400), (520, 470), color="#8E6B4E", size=14)

# --- Head: round form, light on top, warm shadow toward muzzle and chin
cmd("set_brush", roundness=0.5)
stroke((250, 95), (330, 55), (420, 75), (490, 140), color="#EFE6D7", size=40)
stroke((225, 150), (330, 120), (470, 150), (505, 220), color="#E9DECB", size=40)
stroke((215, 215), (240, 300), (265, 360), color="#D6C4A8", size=30)   # left cheek
stroke((490, 250), (480, 320), (455, 380), color="#D2BEA0", size=30)  # right cheek
stroke((300, 260), (360, 250), (420, 265), color="#D8C3A2", size=30)  # muzzle top
stroke((290, 330), (360, 345), (440, 330), color="#C7AA86", size=32)  # muzzle (apricot)
stroke((280, 395), (360, 415), (440, 395), color="#B89878", size=30)  # chin shadow
stroke((300, 440), (360, 450), (430, 440), color="#A98C70", size=26)  # under chin
# brow/eye sockets: slightly darker tan
stroke((255, 190), (285, 180), (315, 195), color="#CDB596", size=18)
stroke((415, 215), (445, 208), (478, 222), color="#CDB596", size=18)

# --- Features with a ROUND brush: eyes, nose, mouth (warm dark from the palette mix)
cmd("set_brush", roundness=1.0, rotation="none", hardness=0.8, streaks=0.1, roughness=0.15)
cmd("palette_pick", x=510, y=280)
stroke((276, 205), (290, 208), size=19)
stroke((438, 233), (452, 236), size=19)
stroke((340, 288), (360, 285), (378, 292), size=21)
stroke((350, 305), (362, 310), size=14)
stroke((326, 352), (352, 360), (380, 356), size=6)

# --- Collar: a proper band, red, dipping under the chin; black strap below
cmd("set_brush", roundness=0.4, rotation="follow_stroke", hardness=0.7, streaks=0.4, roughness=0.3)
stroke((212, 455), (280, 495), (360, 505), (445, 468), color="#C0232B", size=22)
stroke((225, 478), (290, 515), (360, 522), (440, 492), color="#B01F27", size=20)
cmd("palette_pick", x=510, y=280)
stroke((235, 535), (300, 552), (380, 548), size=14)
stroke((200, 500), (215, 520), color="#B9B6B0", size=8)   # metal ring

# --- Chest: cream, lighter below, shadow under the collar
stroke((140, 560), (300, 580), (470, 570), color="#B9A386", size=28)
stroke((100, 610), (300, 625), (540, 610), color="#DCCFBB", size=40)
stroke((90, 660), (300, 665), (560, 655), color="#E7DCCB", size=40)

cmd("save", path=d + "/sargent.oxide")
cmd("export", path=d + "/stage2.png")
emit(d + "/stage2.jsonl")
