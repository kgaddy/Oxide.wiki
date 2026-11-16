import sys; sys.path.insert(0, sys.argv[1])
from gen import *
cmd("new_painting", width=1000, height=1024, paper="canvas", paper_depth=0.3, paper_color="#C9B9A0", dpi=200)
cmd("set_tool", tool="oils")
cmd("set_brush", oiliness=0.2, loading=0.9, length=0.8, roundness=0.35, rotation="follow_stroke", streaks=0.5, roughness=0.3, lift_off=0.4)
# --- Mixing palette: the limited palette, named, plus a warm dark mixed there
for name in ["Titanium White", "Yellow Ochre", "Cadmium Red", "Alizarin Crimson", "Burnt Umber", "Ultramarine Blue"]:
    cmd("palette_add_swatch", pigment=name, name=name)
cmd("palette_notes", text="Sargent study (acrylic): limited palette. Warm dark = Ultramarine Blue + Burnt Umber.", append=True)
# Mix the warm dark on the palette: umber dab (spot 5) dragged into ultramarine (spot 6), then blend.
cmd("set_brush", size=18)
cmd("set_color", pigment="Burnt Umber")
cmd("stroke", points=[[250, 34], [330, 120], [300, 200]], target="palette", smooth=True)
cmd("set_color", pigment="Ultramarine Blue")
cmd("stroke", points=[[304, 34], [320, 150], [310, 210]], target="palette", smooth=True)
cmd("set_paint_mode", mode="blend")
for _ in range(4):
    cmd("stroke", points=[[280, 120], [330, 170], [290, 220], [330, 150]], target="palette", smooth=True)
cmd("set_paint_mode", mode="paint_mix")
cmd("palette_pick", x=305, y=170)
cmd("snapshot", target="palette", max_size=640)

cmd("add_layer", name="Block-in")
# --- 1. Background around the subject, big flat strokes
# Floor (left): warm mid wood, diagonal planks
for y in range(0, 700, 55):
    stroke((0, y+40), (120, y+20), (230, y), color="#9A5A28", size=55)
stroke((0, 560), (90, 520), (160, 480), color="#6E3C1C", size=55)
stroke((0, 640), (60, 610), (110, 580), color="#6E3C1C", size=50)
# Top-left dark wood above the head
stroke((230, 10), (290, 25), (330, 15), color="#7A4520", size=40)
# Curtain (right): cool greys, vertical folds
for x, c in [(560, "#B9B8BC"), (600, "#D4D3D6"), (635, "#A7A6AD"), (520, "#C7C3C1")]:
    stroke((x, 0), (x+5, 330), (x-5, 665), color=c, size=50)
stroke((420, 10), (480, 40), (540, 20), color="#BDB4AC", size=45)
# --- Dog: ears (apricot mid), head and chest (cream mid), shadows
stroke((195, 175), (150, 280), (110, 380), (95, 450), color="#B98E66", size=50)
stroke((160, 200), (120, 320), (85, 430), color="#A47B57", size=40)
stroke((505, 230), (545, 330), (575, 430), (585, 500), color="#B98E66", size=50)
stroke((540, 260), (580, 380), (600, 480), color="#A47B57", size=40)
# Head: a few broad curving strokes following the round form
stroke((230, 120), (330, 60), (440, 100), (500, 180), color="#DED2C0", size=55)
stroke((215, 190), (330, 150), (480, 190), (510, 270), color="#D8C9B3", size=55)
stroke((215, 260), (330, 230), (470, 260), (490, 330), color="#CDBBA2", size=55)
stroke((240, 330), (340, 320), (460, 350), color="#C7B396", size=50)
stroke((260, 395), (350, 390), (440, 400), color="#BFA88A", size=45)
# Chest and body
stroke((90, 560), (250, 590), (420, 590), (560, 560), color="#D9CBB5", size=60)
stroke((100, 640), (300, 650), (520, 640), color="#E3D7C4", size=60)
stroke((120, 500), (300, 520), (480, 510), color="#C8B497", size=50)
# Darks: eyes, nose, collar strap (warm dark from the palette)
cmd("set_color", hex="#2A2420")
stroke((268, 205), (298, 210), color="#211B19", size=16)
stroke((432, 233), (460, 238), size=16)
stroke((345, 290), (378, 295), size=20)
stroke((240, 540), (320, 560), (390, 555), color="#241E1E", size=22)
# Collar red mass
stroke((215, 465), (290, 500), (370, 505), (445, 470), color="#B9232A", size=28)
cmd("save", path=sys.argv[2] + "/sargent.oxide")
cmd("export", path=sys.argv[2] + "/stage1.png")
emit(sys.argv[2] + "/stage1.jsonl")
