from pathlib import Path
import re
frag_path = Path(r"C:\python\dashuju\wechat-mp\out\公众号-无线空口复盘-A版.fragment.html")
preview_path = Path(r"C:\python\dashuju\wechat-mp\out\公众号-无线空口复盘-A版.preview.html")
text = frag_path.read_text(encoding='utf-8')
base = 'file:///C:/Users/18757/.openclaw/workspace/media-out/article-images/'
repls = [
('【配图-封面：空口隐形轨迹】\n（图注：空口可观测行为，可能在连续分析中形成位置线索。）','01_cover.png','空口可观测行为，可能在连续分析中形成位置线索。'),
('【配图1：接入时间锚点】\n（图注：单次接入不起眼，连续活跃时序才是关键风险线索。）','02_time_anchor.png','单次接入不起眼，连续活跃时序才是关键风险线索。'),
('【配图2：驻留圈层热图】\n（图注：驻留与重选可刻画活动圈层，不必精确定位也能逐步收敛。）','03_cell_heatmap.png','驻留与重选可刻画活动圈层，不必精确定位也能逐步收敛。'),
('【配图3：切换路径签名】\n（图注：高重复切换序列会从网络现象变成可识别轨迹模板。）','04_handover_path.png','高重复切换序列会从网络现象变成可识别轨迹模板。'),
('【配图4：TA距离收敛】\n（图注：TA不是门牌号，但可作为距离约束持续缩小候选区域。）','05_ta_rings.png','TA不是门牌号，但可作为距离约束持续缩小候选区域。'),
('【配图5：质量场景映射】\n（图注：质量特征叠加小区与时段后，可增强场景可识别性。）','06_quality_map.png','质量特征叠加小区与时段后，可增强场景可识别性。'),
('【配图6：AI融合分析】\n（图注：AI将多特征弱关联转化为高置信判断，显著提升分析效率。）','07_ai_fusion.png','AI将多特征弱关联转化为高置信判断，显著提升分析效率。'),
('【配图7：防泄露闭环】\n（图注：防泄露不是单点技术，而是分级、脱敏、权限、审计的闭环治理。）','08_security_loop.png','防泄露不是单点技术，而是分级、脱敏、权限、审计的闭环治理。')
]
for marker, img, cap in repls:
    figure = f'''<figure style="margin: 1em 0; text-align:center;"><img src="{base}{img}" style="max-width:100%; border-radius:10px; border:1px solid #dbe7ff;" /><figcaption style="font-size:13px;color:#5b6b88;margin-top:8px;">{cap}</figcaption></figure>'''
    text = text.replace(marker, figure)

frag_path.write_text(text, encoding='utf-8')

# rebuild preview wrapper
preview = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8" /><meta name="viewport" content="width=device-width, initial-scale=1" /><title>公众号-无线空口复盘-A版 - WeChat Preview</title><style>body{{margin:0;background:#f3f4f6;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;}} .wrap{{max-width:900px;margin:24px auto;padding:24px;background:#fff;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,.06);}} .tip{{color:#4b5563;font-size:14px;margin-bottom:16px;}}</style></head><body><div class="wrap"><div class="tip">This is preview only. In WeChat editor, paste directly from clipboard.</div>{text}</div></body></html>'''
preview_path.write_text(preview, encoding='utf-8')
print('ok')
