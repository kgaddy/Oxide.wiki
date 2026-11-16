import sys; sys.path.insert(0, sys.argv[1])
from gen import *
d = sys.argv[2]
cmd("open", path="/Users/kevingaddy/Desktop/sargent-study.oxide")
cmd("select_layer", name="Accents")
cmd("set_tool", tool="oils")
cmd("set_paint_mode", mode="paint")
# Restore the collar's left end (band, dark underside, strap, ring), continuing the existing curve
cmd("set_brush", roundness=0.45, rotation="follow_stroke", hardness=0.7, streaks=0.35, roughness=0.25, lift_off=0.0, loading=1.0, length=1.0, oiliness=0.2)
stroke((205, 452), (240, 470), (275, 486), (310, 496), color="#C8252E", size=24)
stroke((215, 476), (250, 495), (285, 510), (315, 518), color="#B11E27", size=20)
stroke((230, 500), (265, 520), (300, 532), color="#86161E", size=10)
cmd("set_color", hex="#2B2622")
stroke((236, 538), (270, 550), (300, 556), size=14)
cmd("set_brush", roundness=1.0, rotation="none", size=6, hardness=0.85, streaks=0.0)
stroke((200, 500), (212, 484), (228, 494), (216, 512), (200, 500), color="#C9C6C0")
for x, y in [(235, 470), (262, 490), (290, 505)]:
    stroke((x, y), (x + 1, y), color="#F2EEE8", size=3.5)
# A few broken fur strokes to break up the flat cream block lower-left (fewer is better)
cmd("set_brush", roundness=0.4, rotation="follow_stroke", hardness=0.5, streaks=0.55, roughness=0.35, lift_off=0.6)
for p, c in [(((105, 560), (150, 575), (200, 572)), "#D2BFA2"), (((95, 610), (140, 622), (190, 620)), "#EDE4D5"),
             (((110, 520), (140, 540), (165, 545)), "#C5AE8F")]:
    stroke(*p, color=c, size=12)
cmd("save", path="/Users/kevingaddy/Desktop/sargent-study.oxide")
cmd("export", path="/Users/kevingaddy/Desktop/sargent-study.png")
cmd("export", path=d + "/final.png")
emit(d + "/stage6.jsonl")
