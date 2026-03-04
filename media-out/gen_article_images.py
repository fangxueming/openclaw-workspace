from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

out = Path(r"C:\Users\18757\.openclaw\workspace\media-out\article-images")
out.mkdir(parents=True, exist_ok=True)

W, H = 1600, 900
BG = (12, 28, 52)
ACC = (55, 150, 255)
TXT = (230, 240, 255)
SUB = (150, 190, 230)

items = [
    ("01_cover.png", "空口隐形轨迹", "手机↔基站：可观测行为会形成位置线索"),
    ("02_time_anchor.png", "接入时间锚点", "连续接入时序会形成稳定活跃节律"),
    ("03_cell_heatmap.png", "驻留圈层热图", "驻留+重选描出活动圈层"),
    ("04_handover_path.png", "切换路径签名", "高重复切换序列可形成轨迹模板"),
    ("05_ta_rings.png", "TA距离收敛", "TA叠加时间窗可逐步缩小范围"),
    ("06_quality_map.png", "质量场景映射", "RSRP/RSRQ/SINR联合识别场景"),
    ("07_ai_fusion.png", "AI融合分析", "多特征弱关联可被快速收敛"),
    ("08_security_loop.png", "防泄露闭环", "分级→脱敏→权限→审计"),
]

try:
    font_title = ImageFont.truetype("msyh.ttc", 68)
    font_sub = ImageFont.truetype("msyh.ttc", 38)
except Exception:
    font_title = ImageFont.load_default()
    font_sub = ImageFont.load_default()

for i, (name, title, sub) in enumerate(items, 1):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)

    # gradient-like bars
    for k in range(0, W, 80):
        c = (12, 28 + (k//80)%20, 52 + (k//40)%25)
        d.rectangle([k, 0, k+80, H], fill=c)

    # frame
    d.rounded_rectangle([70, 70, W-70, H-70], radius=30, outline=ACC, width=5)

    # icon-ish circles/lines
    cx, cy = 270, 430
    d.ellipse([cx-70, cy-70, cx+70, cy+70], outline=ACC, width=6)
    d.rectangle([cx+130, cy-40, cx+260, cy+40], outline=ACC, width=6)
    d.line([cx+70, cy, cx+130, cy], fill=ACC, width=6)
    for r in [120, 180, 240]:
        d.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(55,150,255,120), width=2)

    d.text((380, 220), title, fill=TXT, font=font_title)
    d.text((380, 330), sub, fill=SUB, font=font_sub)

    d.text((90, 95), f"配图 {i}", fill=SUB, font=font_sub)

    im.save(out / name, "PNG")

print(str(out))
