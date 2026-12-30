"""Draw docs/flow.png: owner -> conductor -> worker chats -> checks -> report -> owner.
Needs Pillow only. Run: python3 docs/make_flow.py"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 760
BG = (250, 248, 243)
INK = (33, 37, 41)
MUTED = (90, 96, 104)
OPUS = (68, 84, 150)
HAIKU = (46, 125, 96)
CHECK = (176, 110, 38)
OWNER = (120, 72, 150)
LINE = (60, 64, 70)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size) if os.path.exists(path) else ImageFont.load_default(size=size)


F_TITLE = font(BOLD, 40)
F_HEAD = font(BOLD, 30)
F_BODY = font(FONT, 24)
F_SMALL = font(FONT, 20)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)


def box(x, y, w, h, color, title, lines=()):
    d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=(255, 255, 255), outline=color, width=4)
    d.rounded_rectangle((x, y, x + w, y + 54), radius=18, fill=color)
    d.rectangle((x, y + 30, x + w, y + 54), fill=color)
    d.text((x + w / 2, y + 27), title, font=F_HEAD, fill=(255, 255, 255), anchor="mm")
    for i, line in enumerate(lines):
        d.text((x + w / 2, y + 90 + i * 34), line, font=F_BODY, fill=INK, anchor="mm")


def arrow(x1, y1, x2, y2, label=None):
    d.line((x1, y1, x2, y2), fill=LINE, width=5)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 18
    p1 = (x2 - size * math.cos(ang - 0.45), y2 - size * math.sin(ang - 0.45))
    p2 = (x2 - size * math.cos(ang + 0.45), y2 - size * math.sin(ang + 0.45))
    d.polygon([(x2, y2), p1, p2], fill=LINE)
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d.text((mx + 12, my - 14), label, font=F_SMALL, fill=MUTED, anchor="lm")


d.text((W / 2, 40), "How the helper runs itself", font=F_TITLE, fill=INK, anchor="mm")

# Row 1: owner -> conductor
box(60, 110, 300, 170, OWNER, "Owner", ["sets goals", "says yes to spending"])
box(520, 110, 460, 170, OPUS, "Conductor", ["Opus-class model", "plans, sends tasks, checks"])
arrow(360, 195, 520, 195, "goal")

# Row 2: three worker chats, each with a time budget
wy = 380
worker_x = [60, 430, 800]
for i, x in enumerate(worker_x):
    box(x, wy, 330, 160, HAIKU, f"Worker {i + 1}", ["small model", f"budget: {(i + 1) * 10} min"])
arrow(750, 280, 225, wy)
arrow(750, 280, 595, wy)
arrow(750, 280, 965, wy)

# Checks
box(1190, 380, 360, 160, CHECK, "Checks", ["run test, read back", "look at the output"])
arrow(1130, 460, 1190, 460)

# Report to owner
box(1190, 600, 360, 130, OWNER, "Report", ["short, to the owner"])
arrow(1370, 540, 1370, 600)

# Budget cap note
d.rounded_rectangle((60, 600, 1000, 710), radius=14, fill=(238, 240, 236), outline=(180, 186, 180), width=2)
d.text((80, 625), "Spend cap: one monthly figure, all paid services together.", font=F_BODY, fill=INK, anchor="lm")
d.text((80, 667), "A worker on a bigger model needs the owner's yes first.", font=F_BODY, fill=INK, anchor="lm")

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flow.png")
img.save(out, optimize=True)
print(out, img.size)
