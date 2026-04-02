import os
import random
from math import sin, cos, pi
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STICKER_DIR = os.path.join(BASE_DIR, "stickers")

CATEGORIES = [
    "cute",
    "ins",
    "film",
    "collage",
    "divider",
    "bubble",
    "frame",
    "floral",
    "label",
    "fashion",
]

def ensure_dirs():
    os.makedirs(STICKER_DIR, exist_ok=True)
    for c in CATEGORIES:
        os.makedirs(os.path.join(STICKER_DIR, c), exist_ok=True)

def new_canvas(size=(512, 512)):
    return Image.new("RGBA", size, (0, 0, 0, 0))

def save(img, category, name):
    path = os.path.join(STICKER_DIR, category, f"{name}.png")
    img.save(path)

def try_font(size=36):
    possible = [
        "arial.ttf",
        "Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/msyh.ttc",
    ]
    for p in possible:
        try:
            return ImageFont.truetype(p, size=size)
        except:
            pass
    return ImageFont.load_default()

def draw_heart(draw, center, size, fill):
    cx, cy = center
    points = []
    for t in range(360):
        tt = t * pi / 180
        x = 16 * sin(tt) ** 3
        y = 13 * cos(tt) - 5 * cos(2 * tt) - 2 * cos(3 * tt) - cos(4 * tt)
        px = cx + x * size / 18
        py = cy - y * size / 18
        points.append((px, py))
    draw.polygon(points, fill=fill)

def draw_star(draw, center, r, fill, inner_ratio=0.45):
    cx, cy = center
    pts = []
    for i in range(10):
        angle = -pi / 2 + i * pi / 5
        rr = r if i % 2 == 0 else r * inner_ratio
        x = cx + cos(angle) * rr
        y = cy + sin(angle) * rr
        pts.append((x, y))
    draw.polygon(pts, fill=fill)

def draw_cloud(draw, box, fill=(255, 255, 255, 235)):
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    draw.ellipse((x1 + 0.06*w, y1 + 0.32*h, x1 + 0.42*w, y1 + 0.76*h), fill=fill)
    draw.ellipse((x1 + 0.28*w, y1 + 0.12*h, x1 + 0.68*w, y1 + 0.70*h), fill=fill)
    draw.ellipse((x1 + 0.54*w, y1 + 0.28*h, x1 + 0.92*w, y1 + 0.80*h), fill=fill)
    draw.rounded_rectangle((x1 + 0.15*w, y1 + 0.44*h, x1 + 0.82*w, y1 + 0.82*h), radius=int(h*0.15), fill=fill)

def draw_flower(draw, center, petal_r=24, petal_count=6, petal_fill=(255, 220, 230, 255), core_fill=(255, 210, 120, 255)):
    cx, cy = center
    for i in range(petal_count):
        angle = 2 * pi * i / petal_count
        px = cx + cos(angle) * petal_r
        py = cy + sin(angle) * petal_r
        draw.ellipse((px - petal_r, py - petal_r, px + petal_r, py + petal_r), fill=petal_fill)
    draw.ellipse((cx - petal_r, cy - petal_r, cx + petal_r, cy + petal_r), fill=core_fill)

# =========================
# fashion 服饰贴纸绘制
# =========================
def draw_shirt(draw, x, y, scale=1.0, fill=(255, 200, 210, 255), outline=(255,255,255,180)):
    w = 150 * scale
    h = 130 * scale
    body = [
        (x + 40*scale, y + 30*scale),
        (x + 20*scale, y + 60*scale),
        (x + 35*scale, y + 80*scale),
        (x + 55*scale, y + 62*scale),
        (x + 55*scale, y + 150*scale),
        (x + 145*scale, y + 150*scale),
        (x + 145*scale, y + 62*scale),
        (x + 165*scale, y + 80*scale),
        (x + 180*scale, y + 60*scale),
        (x + 160*scale, y + 30*scale),
        (x + 128*scale, y + 40*scale),
        (x + 110*scale, y + 18*scale),
        (x + 90*scale, y + 18*scale),
        (x + 72*scale, y + 40*scale),
    ]
    draw.polygon(body, fill=fill, outline=outline)
    draw.arc((x + 74*scale, y + 18*scale, x + 126*scale, y + 58*scale), 0, 180, fill=(255,255,255,180), width=4)

def draw_skirt(draw, x, y, scale=1.0, fill=(255, 185, 210, 255), outline=(255,255,255,180)):
    draw.rectangle((x + 70*scale, y + 20*scale, x + 150*scale, y + 55*scale), fill=(255, 160, 190, 255))
    skirt = [
        (x + 60*scale, y + 55*scale),
        (x + 160*scale, y + 55*scale),
        (x + 190*scale, y + 180*scale),
        (x + 30*scale, y + 180*scale),
    ]
    draw.polygon(skirt, fill=fill, outline=outline)
    for i in range(4):
        px = x + (60 + i*25) * scale
        draw.line((px, y + 55*scale, px - 10*scale, y + 180*scale), fill=(255,255,255,100), width=3)

def draw_hoodie(draw, x, y, scale=1.0, fill=(220, 210, 255, 255), outline=(255,255,255,180)):
    draw.ellipse((x + 60*scale, y + 10*scale, x + 140*scale, y + 70*scale), fill=fill, outline=outline)
    body = [
        (x + 40*scale, y + 60*scale),
        (x + 20*scale, y + 90*scale),
        (x + 35*scale, y + 110*scale),
        (x + 55*scale, y + 95*scale),
        (x + 60*scale, y + 180*scale),
        (x + 140*scale, y + 180*scale),
        (x + 145*scale, y + 95*scale),
        (x + 165*scale, y + 110*scale),
        (x + 180*scale, y + 90*scale),
        (x + 160*scale, y + 60*scale),
    ]
    draw.polygon(body, fill=fill, outline=outline)
    draw.line((x + 92*scale, y + 72*scale, x + 88*scale, y + 104*scale), fill=(255,255,255,180), width=3)
    draw.line((x + 108*scale, y + 72*scale, x + 112*scale, y + 104*scale), fill=(255,255,255,180), width=3)

def draw_pants(draw, x, y, scale=1.0, fill=(140, 180, 255, 255), outline=(255,255,255,180)):
    pts = [
        (x + 45*scale, y + 20*scale),
        (x + 155*scale, y + 20*scale),
        (x + 145*scale, y + 180*scale),
        (x + 105*scale, y + 180*scale),
        (x + 100*scale, y + 105*scale),
        (x + 95*scale, y + 105*scale),
        (x + 90*scale, y + 180*scale),
        (x + 55*scale, y + 180*scale),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    draw.line((x + 100*scale, y + 22*scale, x + 98*scale, y + 110*scale), fill=(255,255,255,120), width=3)

def draw_cap(draw, x, y, scale=1.0, fill=(255, 205, 130, 255), outline=(255,255,255,180)):
    draw.ellipse((x + 40*scale, y + 40*scale, x + 160*scale, y + 110*scale), fill=fill, outline=outline)
    draw.pieslice((x + 20*scale, y + 70*scale, x + 120*scale, y + 140*scale), start=200, end=350, fill=(230, 180, 100, 255))

def draw_bag(draw, x, y, scale=1.0, fill=(210, 160, 120, 255), outline=(255,255,255,180)):
    draw.rounded_rectangle((x + 40*scale, y + 60*scale, x + 160*scale, y + 160*scale), radius=18, fill=fill, outline=outline, width=3)
    draw.arc((x + 65*scale, y + 18*scale, x + 135*scale, y + 90*scale), 180, 360, fill=(255,255,255,180), width=5)

def draw_shoe(draw, x, y, scale=1.0, fill=(255,255,255,255), outline=(220,220,220,255)):
    pts = [
        (x + 30*scale, y + 120*scale),
        (x + 90*scale, y + 120*scale),
        (x + 125*scale, y + 95*scale),
        (x + 160*scale, y + 100*scale),
        (x + 178*scale, y + 125*scale),
        (x + 175*scale, y + 145*scale),
        (x + 28*scale, y + 145*scale),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    for i in range(4):
        yy = y + (106 + i*8) * scale
        draw.line((x + 95*scale, yy, x + 132*scale, yy), fill=(180,180,180,255), width=2)

# =========================
# 基础分类贴纸
# =========================
def gen_cute():
    img = new_canvas((360, 360))
    draw = ImageDraw.Draw(img)
    draw_heart(draw, (180, 180), 120, (255, 150, 190, 230))
    save(img, "cute", "heart_pink")

    img = new_canvas((360, 240))
    draw = ImageDraw.Draw(img)
    draw_cloud(draw, (40, 40, 320, 190), fill=(255,255,255,240))
    save(img, "cute", "cloud_white")

    img = new_canvas((320, 320))
    draw = ImageDraw.Draw(img)
    for c in [(110, 150), (190, 110), (210, 200)]:
        draw_flower(draw, c)
    save(img, "cute", "flower_soft")

def gen_ins():
    img = new_canvas((520, 140))
    draw = ImageDraw.Draw(img)
    draw.line((40, 70, 470, 70), fill=(255,255,255,220), width=8)
    draw.line((420, 40, 480, 70), fill=(255,255,255,220), width=8)
    draw.line((420, 100, 480, 70), fill=(255,255,255,220), width=8)
    save(img, "ins", "arrow_white")

    img = new_canvas((360, 360))
    draw = ImageDraw.Draw(img)
    draw.ellipse((40,40,320,320), outline=(255,255,255,220), width=10)
    save(img, "ins", "ring_white")

def gen_film():
    img = new_canvas((460, 640))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((30, 25, 430, 610), radius=22, fill=(40,40,40,245))
    draw.rounded_rectangle((90, 90, 370, 460), radius=10, outline=(235,235,235,200), width=4)
    for y in range(65, 590, 44):
        draw.rounded_rectangle((6, y, 24, y+24), radius=3, fill=(235,235,235,255))
        draw.rounded_rectangle((436, y, 454, y+24), radius=3, fill=(235,235,235,255))
    save(img, "film", "film_frame_basic")

def gen_collage():
    img = new_canvas((420, 200))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((60, 60, 360, 140), radius=14, fill=(245, 220, 180, 190))
    save(img, "collage", "tape_beige")

    img = new_canvas((420, 420))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((40, 40, 360, 360), radius=18, fill=(255, 245, 160, 240))
    save(img, "collage", "sticky_note")

def gen_divider():
    img = new_canvas((600, 120))
    draw = ImageDraw.Draw(img)
    draw.line((50, 60, 550, 60), fill=(255,255,255,160), width=4)
    for x in [180, 300, 420]:
        draw_star(draw, (x, 60), 18, (255, 230, 160, 240))
    save(img, "divider", "star_line")

def gen_bubble():
    img = new_canvas((480, 260))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((40, 40, 420, 180), radius=34, fill=(255,255,255,225))
    draw.polygon([(130,180),(190,180),(160,230)], fill=(255,255,255,225))
    font = try_font(40)
    draw.text((160, 90), "Hello", font=font, fill=(125, 110, 130, 255))
    save(img, "bubble", "hello_bubble")

def gen_frame():
    img = new_canvas((520, 700))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((45, 35, 475, 660), radius=18, fill=(255,255,255,255))
    draw.rectangle((90, 90, 430, 500), outline=(225,225,225,255), width=4)
    save(img, "frame", "polaroid_basic")

def gen_floral():
    img = new_canvas((420, 320))
    draw = ImageDraw.Draw(img)
    draw_flower(draw, (120, 180), petal_r=28)
    draw_flower(draw, (220, 120), petal_r=24)
    draw_flower(draw, (290, 200), petal_r=26)
    save(img, "floral", "flower_cluster")

def gen_label():
    img = new_canvas((460, 150))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((30, 30, 430, 120), radius=22, fill=(255, 235, 242, 220))
    font = try_font(42)
    draw.text((120, 55), "今日份记录", font=font, fill=(210, 75, 120, 255))
    save(img, "label", "daily_tag")

def gen_fashion():
    # T恤
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_shirt(draw, 25, 30, scale=1.1, fill=(255, 205, 220, 255))
    save(img, "fashion", "shirt_pink")

    # 裙子
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_skirt(draw, 18, 30, scale=1.1, fill=(255, 190, 215, 255))
    save(img, "fashion", "skirt_pink")

    # 卫衣
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_hoodie(draw, 20, 25, scale=1.1, fill=(220, 210, 255, 255))
    save(img, "fashion", "hoodie_lilac")

    # 裤子
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_pants(draw, 20, 30, scale=1.1, fill=(140, 180, 255, 255))
    save(img, "fashion", "pants_blue")

    # 帽子
    img = new_canvas((260, 220))
    draw = ImageDraw.Draw(img)
    draw_cap(draw, 25, 30, scale=1.1, fill=(255, 210, 135, 255))
    save(img, "fashion", "cap_yellow")

    # 包包
    img = new_canvas((260, 240))
    draw = ImageDraw.Draw(img)
    draw_bag(draw, 25, 20, scale=1.1, fill=(210, 165, 125, 255))
    save(img, "fashion", "bag_brown")

    # 鞋子
    img = new_canvas((260, 220))
    draw = ImageDraw.Draw(img)
    draw_shoe(draw, 20, 20, scale=1.1, fill=(255,255,255,255))
    save(img, "fashion", "shoe_white")

def main():
    random.seed(2025)
    ensure_dirs()
    gen_cute()
    gen_ins()
    gen_film()
    gen_collage()
    gen_divider()
    gen_bubble()
    gen_frame()
    gen_floral()
    gen_label()
    gen_fashion()
    print("基础贴纸生成完成！目录：", STICKER_DIR)

if __name__ == "__main__":
    main()