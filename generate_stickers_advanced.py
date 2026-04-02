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

def try_font(size=40):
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

def draw_flower(draw, center, petal_r=28, petal_count=6, petal_fill=(255, 220, 230, 255), core_fill=(255, 210, 120, 255)):
    cx, cy = center
    for i in range(petal_count):
        angle = 2 * pi * i / petal_count
        px = cx + cos(angle) * petal_r
        py = cy + sin(angle) * petal_r
        draw.ellipse((px - petal_r, py - petal_r, px + petal_r, py + petal_r), fill=petal_fill)
    draw.ellipse((cx - petal_r, cy - petal_r, cx + petal_r, cy + petal_r), fill=core_fill)

def draw_cloud(draw, box, fill=(255, 255, 255, 235)):
    x1, y1, x2, y2 = box
    w = x2 - x1
    h = y2 - y1
    draw.ellipse((x1 + 0.06*w, y1 + 0.32*h, x1 + 0.42*w, y1 + 0.76*h), fill=fill)
    draw.ellipse((x1 + 0.28*w, y1 + 0.12*h, x1 + 0.68*w, y1 + 0.70*h), fill=fill)
    draw.ellipse((x1 + 0.54*w, y1 + 0.28*h, x1 + 0.92*w, y1 + 0.80*h), fill=fill)
    draw.rounded_rectangle((x1 + 0.15*w, y1 + 0.44*h, x1 + 0.82*w, y1 + 0.82*h), radius=int(h*0.15), fill=fill)

def draw_bow(draw, center, scale=1.0, fill=(255, 170, 190, 255), outline=(255, 255, 255, 120)):
    cx, cy = center
    w = 70 * scale
    h = 52 * scale
    draw.ellipse((cx - w - 14*scale, cy - h/2, cx - 14*scale, cy + h/2), fill=fill, outline=outline, width=3)
    draw.ellipse((cx + 14*scale, cy - h/2, cx + w + 14*scale, cy + h/2), fill=fill, outline=outline, width=3)
    draw.polygon([
        (cx - 20*scale, cy - 18*scale),
        (cx + 20*scale, cy - 18*scale),
        (cx + 10*scale, cy + 20*scale),
        (cx - 10*scale, cy + 20*scale),
    ], fill=(255, 135, 170, 255))

# =========================
# fashion 高级服饰贴纸
# =========================
def draw_dress(draw, x, y, scale=1.0, fill=(255, 195, 215, 255), outline=(255,255,255,180)):
    draw.polygon([
        (x + 85*scale, y + 20*scale),
        (x + 115*scale, y + 20*scale),
        (x + 145*scale, y + 65*scale),
        (x + 170*scale, y + 180*scale),
        (x + 30*scale, y + 180*scale),
        (x + 55*scale, y + 65*scale),
    ], fill=fill, outline=outline)
    draw.arc((x + 80*scale, y + 12*scale, x + 120*scale, y + 48*scale), 0, 180, fill=(255,255,255,170), width=4)

def draw_cardigan(draw, x, y, scale=1.0, fill=(245, 220, 190, 255), outline=(255,255,255,180)):
    draw.polygon([
        (x + 45*scale, y + 35*scale),
        (x + 18*scale, y + 72*scale),
        (x + 34*scale, y + 90*scale),
        (x + 54*scale, y + 76*scale),
        (x + 62*scale, y + 180*scale),
        (x + 140*scale, y + 180*scale),
        (x + 148*scale, y + 76*scale),
        (x + 168*scale, y + 90*scale),
        (x + 184*scale, y + 72*scale),
        (x + 157*scale, y + 35*scale),
        (x + 128*scale, y + 45*scale),
        (x + 100*scale, y + 90*scale),
        (x + 72*scale, y + 45*scale),
    ], fill=fill, outline=outline)
    draw.line((x + 100*scale, y + 50*scale, x + 100*scale, y + 175*scale), fill=(255,255,255,160), width=3)

def draw_sock_pair(draw, x, y, scale=1.0, fill=(255,255,255,255), stripe=(255, 190, 210, 255)):
    draw.rounded_rectangle((x + 35*scale, y + 30*scale, x + 75*scale, y + 130*scale), radius=12, fill=fill)
    draw.rounded_rectangle((x + 70*scale, y + 100*scale, x + 115*scale, y + 140*scale), radius=14, fill=fill)
    draw.rounded_rectangle((x + 125*scale, y + 30*scale, x + 165*scale, y + 130*scale), radius=12, fill=fill)
    draw.rounded_rectangle((x + 160*scale, y + 100*scale, x + 205*scale, y + 140*scale), radius=14, fill=fill)
    draw.rectangle((x + 35*scale, y + 45*scale, x + 75*scale, y + 53*scale), fill=stripe)
    draw.rectangle((x + 125*scale, y + 45*scale, x + 165*scale, y + 53*scale), fill=stripe)

def draw_hanger(draw, x, y, scale=1.0, fill=(220, 190, 120, 255)):
    draw.arc((x + 80*scale, y + 10*scale, x + 120*scale, y + 50*scale), 90, 300, fill=fill, width=4)
    draw.line((x + 100*scale, y + 30*scale, x + 100*scale, y + 55*scale), fill=fill, width=4)
    draw.polygon([
        (x + 100*scale, y + 55*scale),
        (x + 40*scale, y + 110*scale),
        (x + 160*scale, y + 110*scale),
    ], outline=fill, fill=None, width=4)

def draw_shirt(draw, x, y, scale=1.0, fill=(255, 200, 210, 255), outline=(255,255,255,180)):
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

# =========================
# 各类高级贴纸
# =========================
def gen_cute():
    img = new_canvas((700, 220))
    draw = ImageDraw.Draw(img)
    centers = [(120,110),(240,110),(360,110),(480,110),(600,110)]
    colors = [(255,125,170,230),(255,170,200,220),(255,110,160,230),(255,180,210,220),(255,135,180,220)]
    for c, col in zip(centers, colors):
        draw_heart(draw, c, 62, col)
    save(img, "cute", "heart_chain")

    img = new_canvas((512, 360))
    draw = ImageDraw.Draw(img)
    draw_bow(draw, (256, 150), scale=2.2)
    save(img, "cute", "bow_deluxe")

    img = new_canvas((520, 320))
    draw = ImageDraw.Draw(img)
    draw_cloud(draw, (60, 80, 430, 240), fill=(255,255,255,240))
    draw_star(draw, (420, 95), 30, (255, 230, 160, 230))
    save(img, "cute", "cloud_sparkle")

def gen_ins():
    img = new_canvas((420, 420))
    draw = ImageDraw.Draw(img)
    draw.ellipse((50,50,370,370), outline=(255,255,255,220), width=10)
    draw.ellipse((90,90,330,330), outline=(255,255,255,120), width=4)
    save(img, "ins", "aesthetic_ring")

    img = new_canvas((560, 220))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((35, 40, 520, 180), radius=36, fill=(255,255,255,150), outline=(255,255,255,220), width=4)
    font = try_font(54)
    draw.text((140, 78), "soft mood", font=font, fill=(125, 115, 125, 255))
    save(img, "ins", "soft_mood_label")

def gen_film():
    img = new_canvas((600, 860))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((44, 40, 556, 820), radius=24, fill=(35,35,35,248))
    draw.rounded_rectangle((100, 110, 500, 680), radius=14, outline=(235,235,235,200), width=4)
    for y in range(80, 790, 46):
        draw.rounded_rectangle((12, y, 38, y+28), radius=4, fill=(235,235,235,255))
        draw.rounded_rectangle((562, y, 588, y+28), radius=4, fill=(235,235,235,255))
    save(img, "film", "film_frame_vertical")

def gen_collage():
    img = new_canvas((460, 220))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((70, 60, 390, 150), radius=18, fill=(244, 223, 173, 190))
    save(img, "collage", "tape_beige_note")

    img = new_canvas((620, 280))
    draw = ImageDraw.Draw(img)
    poly = [(20,70),(590,46),(600,180),(540,198),(480,190),(410,206),(360,192),(290,220),(220,204),(150,214),(80,196),(20,206)]
    draw.polygon(poly, fill=(255,255,248,235))
    save(img, "collage", "torn_paper_white")

def gen_divider():
    img = new_canvas((720, 140))
    draw = ImageDraw.Draw(img)
    draw.line((40, 70, 680, 70), fill=(255,255,255,130), width=4)
    for x in [160, 280, 400, 520]:
        draw_star(draw, (x, 70), 22, (255, 230, 160, 240))
    save(img, "divider", "star_divider")

def gen_bubble():
    img = new_canvas((560, 330))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((40, 40, 500, 240), radius=44, fill=(255,255,255,225))
    draw.polygon([(145,240),(215,240),(175,305)], fill=(255,255,255,225))
    font = try_font(48)
    draw.text((175, 108), "Hello!", font=font, fill=(130, 95, 115, 255))
    save(img, "bubble", "speech_hello")

def gen_frame():
    img = new_canvas((700, 860))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((70, 40, 630, 820), radius=18, fill=(255,255,255,255))
    draw.rectangle((120, 95, 580, 600), fill=(255,255,255,0), outline=(230,230,230,255), width=4)
    save(img, "frame", "polaroid_frame")

def gen_floral():
    img = new_canvas((520, 420))
    draw = ImageDraw.Draw(img)
    draw_flower(draw, (160, 220), petal_r=34, petal_fill=(255, 215, 225, 235))
    draw_flower(draw, (250, 160), petal_r=28, petal_fill=(255, 230, 235, 225))
    draw_flower(draw, (320, 245), petal_r=30, petal_fill=(255, 220, 230, 230))
    save(img, "floral", "flower_cluster")

def gen_label():
    img = new_canvas((520, 180))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((34, 36, 486, 144), radius=28, fill=(255, 235, 242, 220))
    font = try_font(48)
    draw.text((130, 62), "今日份记录", font=font, fill=(210, 75, 120, 255))
    save(img, "label", "xhs_title_tag")

def gen_fashion():
    # 连衣裙
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_dress(draw, 20, 25, scale=1.1, fill=(255, 195, 215, 255))
    save(img, "fashion", "dress_pink")

    # 开衫
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_cardigan(draw, 20, 25, scale=1.1, fill=(245, 220, 190, 255))
    save(img, "fashion", "cardigan_beige")

    # 袜子
    img = new_canvas((260, 220))
    draw = ImageDraw.Draw(img)
    draw_sock_pair(draw, 10, 20, scale=1.1)
    save(img, "fashion", "sock_pair")

    # 衣架
    img = new_canvas((240, 180))
    draw = ImageDraw.Draw(img)
    draw_hanger(draw, 10, 10, scale=1.1)
    save(img, "fashion", "hanger")

    # 再补一个短袖
    img = new_canvas((260, 260))
    draw = ImageDraw.Draw(img)
    draw_shirt(draw, 25, 30, scale=1.1, fill=(255, 225, 140, 255))
    save(img, "fashion", "shirt_yellow")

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
    print("高级贴纸生成完成！目录：", STICKER_DIR)

if __name__ == "__main__":
    main()