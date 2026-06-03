"""
龍鑫紙器有限公司 — 通用圖框模組
用法：
    from title_block import draw_title_block, register_fonts
    # 在 reportlab canvas 畫完圖後呼叫：
    draw_title_block(c, x_right=px(x5), y_bot=5*mm,
                     customer="客戶名稱", spec="700×400×200 mm",
                     drawing_no="LX-2026-001")
"""

import datetime

CJK  = 'STSong-Light'
LAT  = 'Helvetica'
LATB = 'Helvetica-Bold'

COMPANY_NAME = "龍鑫紙器有限公司"


def register_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    pdfmetrics.registerFont(UnicodeCIDFont(CJK))


def draw_title_block(c, x_right, y_bot,
                     customer="", spec="", drawing_no="", date_str=None,
                     tb_w=150, row_h=10):
    """
    在 canvas c 的右下角畫公司圖框。

    參數
    ----
    c           : reportlab canvas
    x_right     : 圖框右緣 X 座標（points），通常對齊展開圖右緣
    y_bot       : 圖框底部 Y 座標（points），通常為 5*mm
    customer    : 客戶名稱（動態）
    spec        : 料號／規格，例如 "700×400×200 mm"（動態，可自動組合）
    drawing_no  : 圖號（動態）
    date_str    : 日期字串；None 則自動帶入今日 YYYY-MM-DD
    tb_w        : 圖框寬度（mm），預設 150
    row_h       : 每列高度（mm），預設 10
    """
    from reportlab.lib.units import mm

    if date_str is None:
        date_str = datetime.date.today().strftime("%Y-%m-%d")

    tw  = tb_w * mm
    rh  = row_h * mm
    tx  = x_right - tw
    ty1 = y_bot
    ty2 = ty1 + rh
    ty3 = ty2 + rh
    ty4 = ty3 + rh

    c.setStrokeColorRGB(0, 0, 0)

    # 外框
    c.setLineWidth(1.0)
    c.rect(tx, ty1, tw, 3 * rh, stroke=1, fill=0)

    # 列間橫線
    c.setLineWidth(0.5)
    c.line(tx, ty2, tx + tw, ty2)
    c.line(tx, ty3, tx + tw, ty3)

    # 列2 垂直分隔（客戶 | 圖號）
    c.setLineWidth(0.4)
    c.line(tx + tw / 2, ty2, tx + tw / 2, ty3)

    # 列3 垂直分隔（規格 | 日期，6:4 比例）
    c.line(tx + tw * 0.6, ty1, tx + tw * 0.6, ty2)

    def _cell(label, value, x_l, x_r, y_b, y_t):
        cx = (x_l + x_r) / 2
        c.setFont(CJK, 6)
        c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawString(x_l + 1.5 * mm, y_t - 7, label)
        fs = 9
        has_cjk = any('一' <= ch <= '鿿' for ch in value)
        c.setFont(CJK if has_cjk else LAT, fs)
        c.setFillColorRGB(0, 0, 0)
        c.drawCentredString(cx, y_b + (y_t - y_b - fs) * 0.35, value)

    # 列1：公司名稱大字
    co_fs = 15
    c.setFont(CJK, co_fs)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(tx + tw / 2, ty3 + (rh - co_fs) * 0.45, COMPANY_NAME)

    # 列2：客戶名稱 | 圖號
    _cell("客戶名稱", customer,   tx,           tx + tw / 2,  ty2, ty3)
    _cell("圖號",     drawing_no, tx + tw / 2,  tx + tw,      ty2, ty3)

    # 列3：料號／規格 | 日期
    _cell("料號／規格", spec,     tx,            tx + tw * 0.6, ty1, ty2)
    _cell("日期",       date_str, tx + tw * 0.6, tx + tw,       ty1, ty2)
