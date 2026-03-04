from PIL import Image, ImageDraw

# 创建白色背景
img = Image.new('RGB', (400, 400), 'white')
draw = ImageDraw.Draw(img)

# 颜色
orange = '#FFA500'
white = 'white'
black = 'black'
pink = '#FFB6C1'

# 身体
draw.ellipse([120, 180, 280, 320], fill=orange, outline=orange)

# 头
draw.ellipse([130, 100, 270, 240], fill=orange, outline=orange)

# 耳朵
draw.polygon([(130, 120), (150, 60), (180, 110)], fill=orange, outline=orange)
draw.polygon([(220, 110), (250, 60), (270, 120)], fill=orange, outline=orange)
# 内耳
draw.polygon([(145, 115), (155, 80), (175, 110)], fill=pink, outline=pink)
draw.polygon([(225, 110), (245, 80), (255, 115)], fill=pink, outline=pink)

# 眼睛
draw.ellipse([160, 140, 190, 170], fill=white, outline=white)
draw.ellipse([210, 140, 240, 170], fill=white, outline=white)
draw.ellipse([168, 150, 182, 162], fill=black, outline=black)
draw.ellipse([218, 150, 232, 162], fill=black, outline=black)
# 眼神高光
draw.ellipse([172, 152, 176, 156], fill=white, outline=white)
draw.ellipse([222, 152, 226, 156], fill=white, outline=white)

# 鼻子
draw.polygon([(190, 185), (210, 185), (200, 195)], fill=pink, outline=pink)

# 嘴巴
draw.line([200, 195, 200, 210], fill=black, width=2)
draw.line([200, 210, 185, 220], fill=black, width=2)
draw.line([200, 210, 215, 220], fill=black, width=2)

# 胡须
for y in [180, 190, 200]:
    draw.line([130, y, 180, y], fill=black, width=1)
    draw.line([220, y, 270, y], fill=black, width=1)

# 腿
draw.ellipse([140, 300, 170, 340], fill=orange, outline=orange)
draw.ellipse([230, 300, 260, 340], fill=orange, outline=orange)

# 尾巴
draw.line([280, 250, 330, 200], fill=orange, width=15)

img.save('C:/Users/18757/.openclaw/workspace/cat.png')
print('猫咪图片已保存')
