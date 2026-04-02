import streamlit as st
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import io
import base64
from datetime import datetime

st.set_page_config(page_title="小红书封面生成器 Pro", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "STKAITI.TTF")
DEFAULT_MUSIC = os.path.join(BASE_DIR, "bgm.mp3")
STICKER_DIR = os.path.join(BASE_DIR, "stickers")

# 固定画布尺寸
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 1200

TEMPLATES = {
    "甜妹风": {
        "bg_color": "#FDEAF1",
        "title_color": "#D63384",
        "subtitle_color": "#8A4F7D",
        "box_color": (255, 255, 255, 230),
        "accent_color": (255, 182, 193, 255),
    },
    "简约ins风": {
        "bg_color": "#FFF0F6",
        "title_color": "#C2185B",
        "subtitle_color": "#AD5C7A",
        "box_color": (255, 255, 255, 220),
        "accent_color": (255, 192, 203, 255),
    },
    "奶油杂志风": {
        "bg_color": "#FFF6F8",
        "title_color": "#B85C8A",
        "subtitle_color": "#C98AA5",
        "box_color": (255, 250, 240, 230),
        "accent_color": (255, 209, 220, 255),
    },
    "复古胶片风": {
        "bg_color": "#FCEEF3",
        "title_color": "#A64D79",
        "subtitle_color": "#B97A95",
        "box_color": (255, 245, 250, 220),
        "accent_color": (240, 170, 200, 255),
    },
}

MAIN_IMAGE_RATIOS = {
    "原图比例": None,
    "1:1": (1, 1),
    "3:4": (3, 4),
    "4:5": (4, 5),
    "9:16": (9, 16),
    "16:9": (16, 9),
}

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def load_font(size):
    try:
        if os.path.exists(FONT_PATH):
            return ImageFont.truetype(FONT_PATH, size)
    except:
        pass

    fallback = [
        "arial.ttf",
        "Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/msyh.ttc",
    ]
    for path in fallback:
        try:
            return ImageFont.truetype(path, size)
        except:
            continue
    return ImageFont.load_default()

def crop_and_fill(img, target_size):
    tw, th = target_size
    iw, ih = img.size
    scale = max(tw / iw, th / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return resized.crop((left, top, left + tw, top + th))

def crop_to_ratio(img, ratio):
    if ratio is None:
        return img
    rw, rh = ratio
    iw, ih = img.size
    target_ratio = rw / rh
    current_ratio = iw / ih

    if current_ratio > target_ratio:
        new_w = int(ih * target_ratio)
        left = (iw - new_w) // 2
        return img.crop((left, 0, left + new_w, ih))
    else:
        new_h = int(iw / target_ratio)
        top = (ih - new_h) // 2
        return img.crop((0, top, iw, top + new_h))

def make_rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask

def make_circle_mask(size):
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size[0], size[1]), fill=255)
    return mask

def apply_shape_mask(img, shape, radius=40):
    if shape == "圆形":
        side = min(img.size)
        left = (img.size[0] - side) // 2
        top = (img.size[1] - side) // 2
        img = img.crop((left, top, left + side, top + side))
        mask = make_circle_mask(img.size)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        return out
    elif shape == "圆角矩形":
        mask = make_rounded_mask(img.size, radius)
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.paste(img, (0, 0), mask)
        return out
    else:
        return img

def add_shadow(base, layer, position, blur=18, offset=(10, 12), shadow_alpha=80):
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    temp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    temp.paste(layer, (position[0] + offset[0], position[1] + offset[1]), layer)
    alpha = temp.split()[-1].point(lambda p: shadow_alpha if p > 0 else 0)
    shadow.putalpha(alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(shadow)
    base.alpha_composite(layer, position)

def wrap_text(draw, text, font, max_width):
    if not text.strip():
        return []
    lines = []
    current = ""
    for ch in text:
        test = current + ch
        bbox = draw.textbbox((0, 0), test, font=font)
        width = bbox[2] - bbox[0]
        if width <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines

def draw_multiline_center(draw, lines, font, center_x, top_y, fill, line_spacing=12, stroke_width=0, stroke_fill=None):
    y = top_y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_width)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        x = center_x - w // 2
        draw.text((x, y), line, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
        y += h + line_spacing
    return y

def load_sticker_catalog():
    catalog = {}
    if not os.path.exists(STICKER_DIR):
        return catalog
    for category in sorted(os.listdir(STICKER_DIR)):
        category_path = os.path.join(STICKER_DIR, category)
        if os.path.isdir(category_path):
            files = []
            for f in sorted(os.listdir(category_path)):
                if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    files.append(f)
            if files:
                catalog[category] = files
    return catalog

def image_to_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def get_audio_base64(file_bytes):
    return base64.b64encode(file_bytes).decode()

# 粉色页面样式
st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #fff7fb 0%, #ffeef5 100%);
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffd9e8 0%, #fff0f6 100%);
}
.block-container {
    padding-top: 2rem;
}
h1, h2, h3 {
    color: #c2185b !important;
}
div[data-testid="stDownloadButton"] button {
    background: linear-gradient(90deg, #ff7eb3, #ff4d94) !important;
    color: white !important;
    border: none !important;
    border-radius: 999px !important;
}
div[data-testid="stFileUploader"] section {
    background: rgba(255,255,255,0.65);
    border-radius: 14px;
}
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
textarea {
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🎀 小红书封面生成器 Pro")

template_name = st.sidebar.selectbox("选择模板风格", list(TEMPLATES.keys()))
template = TEMPLATES[template_name]

st.sidebar.markdown("---")
st.sidebar.subheader("背景设置")
bg_color = st.sidebar.color_picker("背景颜色", template["bg_color"])
bg_upload = st.sidebar.file_uploader("上传背景图（可选）", type=["png", "jpg", "jpeg", "webp"])

st.sidebar.markdown("---")
st.sidebar.subheader("主图设置")
main_img_file = st.sidebar.file_uploader("上传主图", type=["png", "jpg", "jpeg", "webp"])
main_ratio_name = st.sidebar.selectbox("主图比例", list(MAIN_IMAGE_RATIOS.keys()), index=0)
main_scale = st.sidebar.slider("主图缩放", 0.2, 1.6, 0.72, 0.01)
main_rotation = st.sidebar.slider("主图旋转角度", -45, 45, 0, 1)
main_offset_x = st.sidebar.slider("主图横向偏移", -400, 400, 0, 1)
main_offset_y = st.sidebar.slider("主图纵向偏移", -600, 600, 0, 1)
main_shape = st.sidebar.selectbox("主图形状", ["圆角矩形", "矩形", "圆形"])
main_radius = st.sidebar.slider("圆角半径", 0, 120, 45, 1)

st.sidebar.markdown("---")
st.sidebar.subheader("文字设置")
top_text = st.sidebar.text_input("顶部小字", "今日份分享")
title_text = st.sidebar.text_area("主标题", "这是你的封面标题")
bottom_text = st.sidebar.text_input("底部说明", "点击收藏，不错过更新")
title_size = st.sidebar.slider("主标题字号", 30, 120, 68, 1)
top_size = st.sidebar.slider("顶部小字字号", 18, 60, 28, 1)
bottom_size = st.sidebar.slider("底部说明字号", 18, 52, 26, 1)

st.sidebar.markdown("---")
st.sidebar.subheader("头像设置")
avatar_file = st.sidebar.file_uploader("上传头像（可选）", type=["png", "jpg", "jpeg", "webp"])
avatar_size = st.sidebar.slider("头像大小", 40, 180, 90, 1)
avatar_x = st.sidebar.slider("头像横向位置", 0, CANVAS_WIDTH, 120, 1)
avatar_y = st.sidebar.slider("头像纵向位置", 0, CANVAS_HEIGHT, CANVAS_HEIGHT - 120, 1)

st.sidebar.markdown("---")
st.sidebar.subheader("贴纸设置")
sticker_catalog = load_sticker_catalog()
use_builtin_sticker = st.sidebar.checkbox("使用内置贴纸库", value=True if sticker_catalog else False)

selected_builtin_sticker = None
if use_builtin_sticker and sticker_catalog:
    sticker_category = st.sidebar.selectbox("贴纸分类", list(sticker_catalog.keys()))
    sticker_filename = st.sidebar.selectbox("选择贴纸", sticker_catalog[sticker_category])
    selected_builtin_sticker = os.path.join(STICKER_DIR, sticker_category, sticker_filename)

custom_sticker_file = st.sidebar.file_uploader("或上传自定义贴纸", type=["png", "jpg", "jpeg", "webp"])
sticker_scale = st.sidebar.slider("贴纸大小", 0.1, 1.2, 0.28, 0.01)
sticker_rotation = st.sidebar.slider("贴纸旋转角度", -180, 180, 0, 1)
sticker_x = st.sidebar.slider("贴纸横向位置", -200, CANVAS_WIDTH, CANVAS_WIDTH - 220, 1)
sticker_y = st.sidebar.slider("贴纸纵向位置", -200, CANVAS_HEIGHT, 120, 1)

st.sidebar.markdown("---")
st.sidebar.subheader("音乐设置")
music_file = st.sidebar.file_uploader("上传背景音乐（mp3）", type=["mp3"])
auto_play_music = st.sidebar.checkbox("显示悬浮音乐按钮", value=True)

canvas = Image.new("RGBA", (CANVAS_WIDTH, CANVAS_HEIGHT), hex_to_rgb(bg_color) + (255,))
draw = ImageDraw.Draw(canvas)

if bg_upload:
    bg_img = Image.open(bg_upload).convert("RGBA")
    bg_img = crop_and_fill(bg_img, (CANVAS_WIDTH, CANVAS_HEIGHT))
    canvas.alpha_composite(bg_img)

overlay = Image.new("RGBA", (CANVAS_WIDTH, CANVAS_HEIGHT), (255, 255, 255, 22))
canvas.alpha_composite(overlay)

accent = Image.new("RGBA", (CANVAS_WIDTH, 18), template["accent_color"])
canvas.alpha_composite(accent, (0, 0))

font_title = load_font(title_size)
font_top = load_font(top_size)
font_bottom = load_font(bottom_size)

if main_img_file:
    main_ratio = MAIN_IMAGE_RATIOS[main_ratio_name]
    raw_main = Image.open(main_img_file).convert("RGBA")
    raw_main = crop_to_ratio(raw_main, main_ratio)

    base_w = int(CANVAS_WIDTH * 0.72)
    if main_ratio is None:
        iw, ih = raw_main.size
        temp_h = int(base_w * ih / iw)
        temp_h = min(temp_h, int(CANVAS_HEIGHT * 0.5))
        main_target_w = int(base_w * main_scale)
        main_target_h = int(temp_h * main_scale)
    else:
        rw, rh = main_ratio
        base_h = int(base_w * rh / rw)
        if base_h > int(CANVAS_HEIGHT * 0.55):
            base_h = int(CANVAS_HEIGHT * 0.55)
            base_w = int(base_h * rw / rh)
        main_target_w = int(base_w * main_scale)
        main_target_h = int(base_h * main_scale)

    main_target_w = max(80, main_target_w)
    main_target_h = max(80, main_target_h)

    main_img = crop_and_fill(raw_main, (main_target_w, main_target_h))
    main_img = apply_shape_mask(main_img, main_shape, main_radius)

    if main_rotation != 0:
        main_img = main_img.rotate(main_rotation, expand=True, resample=Image.Resampling.BICUBIC)

    main_x = (CANVAS_WIDTH - main_img.size[0]) // 2 + main_offset_x
    main_y = int(CANVAS_HEIGHT * 0.22) + main_offset_y
    add_shadow(canvas, main_img, (main_x, main_y), blur=22, offset=(10, 14), shadow_alpha=90)

title_max_width = int(CANVAS_WIDTH * 0.82)
top_y = int(CANVAS_HEIGHT * 0.07)

if top_text.strip():
    top_lines = wrap_text(draw, top_text, font_top, title_max_width)
    top_end_y = draw_multiline_center(
        draw, top_lines, font_top, CANVAS_WIDTH // 2, top_y, fill=template["subtitle_color"]
    )
else:
    top_end_y = top_y

title_lines = wrap_text(draw, title_text, font_title, title_max_width)
title_start_y = top_end_y + 20
draw_multiline_center(
    draw,
    title_lines,
    font_title,
    CANVAS_WIDTH // 2,
    title_start_y,
    fill=template["title_color"],
    line_spacing=16,
    stroke_width=1,
    stroke_fill=(255, 255, 255)
)

if bottom_text.strip():
    bottom_bbox = draw.textbbox((0, 0), bottom_text, font=font_bottom)
    bw = bottom_bbox[2] - bottom_bbox[0]
    bh = bottom_bbox[3] - bottom_bbox[1]
    pad_x, pad_y = 28, 16
    box_w = bw + pad_x * 2
    box_h = bh + pad_y * 2
    box_x = (CANVAS_WIDTH - box_w) // 2
    box_y = CANVAS_HEIGHT - box_h - 55

    box_layer = Image.new("RGBA", (CANVAS_WIDTH, CANVAS_HEIGHT), (0, 0, 0, 0))
    box_draw = ImageDraw.Draw(box_layer)
    box_draw.rounded_rectangle(
        (box_x, box_y, box_x + box_w, box_y + box_h),
        radius=26,
        fill=template["box_color"]
    )
    canvas.alpha_composite(box_layer)
    draw.text(
        (box_x + pad_x, box_y + pad_y - 2),
        bottom_text,
        font=font_bottom,
        fill=template["subtitle_color"]
    )

if avatar_file:
    avatar = Image.open(avatar_file).convert("RGBA")
    avatar = crop_and_fill(avatar, (avatar_size, avatar_size))
    avatar = apply_shape_mask(avatar, "圆形", 0)
    add_shadow(
        canvas,
        avatar,
        (avatar_x - avatar_size // 2, avatar_y - avatar_size // 2),
        blur=10,
        offset=(4, 6),
        shadow_alpha=70
    )

sticker_img = None
if custom_sticker_file:
    sticker_img = Image.open(custom_sticker_file).convert("RGBA")
elif selected_builtin_sticker and os.path.exists(selected_builtin_sticker):
    sticker_img = Image.open(selected_builtin_sticker).convert("RGBA")

if sticker_img:
    max_side = max(sticker_img.size)
    target_side = int(min(CANVAS_WIDTH, CANVAS_HEIGHT) * sticker_scale)
    scale_ratio = target_side / max_side
    sw = max(1, int(sticker_img.size[0] * scale_ratio))
    sh = max(1, int(sticker_img.size[1] * scale_ratio))
    sticker_img = sticker_img.resize((sw, sh), Image.Resampling.LANCZOS)

    if sticker_rotation != 0:
        sticker_img = sticker_img.rotate(sticker_rotation, expand=True, resample=Image.Resampling.BICUBIC)

    add_shadow(canvas, sticker_img, (sticker_x, sticker_y), blur=8, offset=(4, 5), shadow_alpha=60)

st.title("🎀 小红书封面生成器 Pro")
st.caption("固定画布，支持主图多比例裁切，整体粉色页面风格")

preview_width = 420
preview_height = int(CANVAS_HEIGHT * (preview_width / CANVAS_WIDTH))
preview_img = canvas.resize((preview_width, preview_height), Image.Resampling.LANCZOS)

col1, col2 = st.columns([1.2, 1])

with col1:
    st.image(preview_img, caption="封面预览", use_container_width=False)

with col2:
    st.subheader("当前配置")
    st.write(f"**模板风格：** {template_name}")
    st.write(f"**固定画布：** {CANVAS_WIDTH} x {CANVAS_HEIGHT}")
    st.write(f"**主图比例：** {main_ratio_name}")
    st.write(f"**主图形状：** {main_shape}")
    st.write(f"**主图旋转：** {main_rotation}°")

png_bytes = image_to_bytes(canvas)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
filename = f"xhs_cover_{timestamp}.png"

st.download_button(
    label="📥 下载封面 PNG",
    data=png_bytes,
    file_name=filename,
    mime="image/png"
)

audio_bytes = None
if music_file:
    audio_bytes = music_file.read()
elif os.path.exists(DEFAULT_MUSIC):
    with open(DEFAULT_MUSIC, "rb") as f:
        audio_bytes = f.read()

if auto_play_music and audio_bytes:
    audio_base64 = get_audio_base64(audio_bytes)
    music_html = f"""
    <style>
    .music-floating {{
        position: fixed;
        right: 24px;
        bottom: 24px;
        z-index: 9999;
        background: rgba(255,240,246,0.92);
        border-radius: 999px;
        padding: 10px 14px;
        box-shadow: 0 6px 20px rgba(255, 105, 180, 0.20);
        font-size: 14px;
        display: flex;
        align-items: center;
        gap: 8px;
    }}
    .music-floating button {{
        border: none;
        background: #ff4d94;
        color: white;
        padding: 8px 12px;
        border-radius: 999px;
        cursor: pointer;
    }}
    .music-floating span {{
        color: #a64d79;
    }}
    </style>

    <div class="music-floating">
        <button onclick="toggleMusic()">🎵 音乐</button>
        <span>点击播放/暂停</span>
    </div>

    <audio id="bgm" loop>
        <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
    </audio>

    <script>
    const audio = document.getElementById("bgm");
    function toggleMusic() {{
        if (audio.paused) {{
            audio.play();
        }} else {{
            audio.pause();
        }}
    }}
    </script>
    """
    st.components.v1.html(music_html, height=0)