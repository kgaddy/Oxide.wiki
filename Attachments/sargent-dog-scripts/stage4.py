import sys; sys.path.insert(0, sys.argv[1])
from gen import *
d = sys.argv[2]
cmd("open", path=d + "/sargent.oxide")
cmd("select_layer", name="Modelling")
cmd("set_tool", tool="oils")
cmd("set_brush", oiliness=0.2, loading=0.95, length=0.85, roundness=0.4, rotation="follow_stroke", streaks=0.35, roughness=0.25, lift_off=0.4, hardness=0.55)

# 1. Take back the lower-left ear and chest from the floor strokes (paint the dog over them)
for dx, c in [(0, "#BE936A"), (22, "#CDA77F"), (-18, "#A47A56")]:
    stroke((150 + dx, 330), (125 + dx, 400), (105 + dx, 455), (100 + dx, 475), color=c, size=24)
for y, c in [(480, "#CDB99B"), (510, "#D5C4A8"), (545, "#D9C9AE"), (580, "#DDCFB6"), (615, "#E3D7C3"), (650, "#E9DFCF")]:
    stroke((85, y), (160, y + 6), (240, y + 4), color=c, size=22)
# Left edge of the body against the floor: a clean, slightly soft edge
stroke((92, 470), (82, 560), (78, 665), color="#C9B597", size=10)
# Re-state the floor just outside the body (lower-left), grain running down-left
for x0, c in [(40, "#8E5225"), (15, "#A2602B")]:
    stroke((x0 + 30, 470), (x0 + 10, 560), (x0 - 10, 665), color=c, size=16)

# 2. Chest: replace the "picket" ticks with long curving fur strokes
cmd("set_brush", hardness=0.35, streaks=0.5)
for y, c in [(585, "#D6C6AC"), (605, "#DFD2BC"), (625, "#E6DBC8"), (645, "#ECE3D4"), (662, "#E8DECD")]:
    stroke((100, y + 8), (230, y + 18), (360, y + 20), (480, y + 12), (560, y), color=c, size=14)

# 3. Mouth: soften the cartoon line: muzzle colour over it, then a smaller, broken dark
cmd("set_brush", roundness=1.0, rotation="none", hardness=0.5, streaks=0.1)
stroke((322, 355), (352, 362), (385, 357), color="#C9AA86", size=10)
stroke((338, 357), (352, 361), (368, 359), color="#4A3C34", size=4)

# 4. Knock back the regular sun stripes: thin floor-colour glazes between and across them
cmd("set_brush", roundness=0.4, rotation="follow_stroke", opacity=0.55, hardness=0.3)
for y in [70, 128, 182, 236, 292]:
    stroke((0, y + 3), (90, y), (170, y - 3), color="#94562A", size=16)
stroke((100, 35), (140, 120), (175, 230), color="#A6652E", size=18)
cmd("set_brush", opacity=1.0)

cmd("save", path=d + "/sargent.oxide")
cmd("export", path=d + "/stage4.png")
emit(d + "/stage4.jsonl")
