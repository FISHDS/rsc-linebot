"""
RSC PDF 產生核心（無 GUI）
供 LINE Bot 呼叫
"""

SLOT_W = 8
CJK  = 'STSong-Light'
LAT  = 'Helvetica'
LATB = 'Helvetica-Bold'


def _register_fonts():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.cidfonts import UnicodeCIDFont
    pdfmetrics.registerFont(UnicodeCIDFont(CJK))


def _fmt(v):
    return str(int(v)) if v == int(v) else f"{v:.1f}"


def _arrow_h(c, x1, x2, y, label, fs=21, font=None):
    from reportlab.lib.units import mm
    font = font or LAT
    aw = 1.8 * mm
    c.setStrokeColorRGB(0.25, 0.25, 0.25)
    c.setLineWidth(0.3)
    c.line(x1, y, x2, y)
    for ax, d in [(x1, 1), (x2, -1)]:
        c.line(ax, y, ax + d * aw, y + aw * 0.38)
        c.line(ax, y, ax + d * aw, y - aw * 0.38)
    c.setFillColorRGB(0, 0, 0)
    c.setFont(font, fs)
    c.drawCentredString((x1 + x2) / 2, y + 1.3 * mm, label)


def _arrow_v(c, x, y1, y2, label, fs=21, font=None):
    from reportlab.lib.units import mm
    font = font or LAT
    aw = 1.8 * mm
    c.setStrokeColorRGB(0.25, 0.25, 0.25)
    c.setLineWidth(0.3)
    c.line(x, y1, x, y2)
    for ay, d in [(y1, 1), (y2, -1)]:
        c.line(x, ay, x + aw * 0.38, ay + d * aw)
        c.line(x, ay, x - aw * 0.38, ay + d * aw)
    c.setFillColorRGB(0, 0, 0)
    c.setFont(font, fs)
    c.saveState()
    c.translate(x - 3.5 * mm, (y1 + y2) / 2)
    c.rotate(90)
    c.drawCentredString(0, 0, label)
    c.restoreState()


def _ext_v(c, x, y_from, y_to):
    from reportlab.lib.units import mm
    c.setStrokeColorRGB(0.5, 0.5, 0.5)
    c.setLineWidth(0.2)
    c.setDash([1.5 * mm, 1.5 * mm])
    c.line(x, y_from, x, y_to)
    c.setDash([])


def _ext_h(c, x_from, x_to, y):
    from reportlab.lib.units import mm
    c.setStrokeColorRGB(0.5, 0.5, 0.5)
    c.setLineWidth(0.2)
    c.setDash([1.5 * mm, 1.5 * mm])
    c.line(x_from, y, x_to, y)
    c.setDash([])


def generate_pdf(L, W, H, glue, top_flap, bot_flap, output_path):
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm

    _register_fonts()

    slot    = SLOT_W
    total_w = glue + L + W + L + W
    total_h = bot_flap + H + top_flap

    ml, mr, mt, mb = 28, 75, 60, 22
    page_w = total_w + ml + mr
    page_h = total_h + mt + mb

    c = canvas.Canvas(output_path, pagesize=(page_w * mm, page_h * mm))
    ox, oy = ml, mb

    def px(x): return (ox + x) * mm
    def py(y): return (oy + y) * mm

    x0, x1 = 0, glue
    x2 = glue + L
    x3 = glue + L + W
    x4 = glue + L + W + L
    x5 = total_w

    y0 = 0
    y1 = bot_flap
    y2 = bot_flap + H
    y3 = total_h
    body_mid = (y1 + y2) / 2

    # 裁切線
    c.setStrokeColorRGB(0.85, 0, 0)
    c.setLineWidth(0.6)
    path = c.beginPath()
    path.moveTo(px(x1), py(y3))
    path.lineTo(px(x5), py(y3))
    path.lineTo(px(x5), py(y0))
    path.lineTo(px(x1), py(y0))
    path.lineTo(px(x1), py(y1))
    path.lineTo(px(x0), py(y1))
    path.lineTo(px(x0), py(y2))
    path.lineTo(px(x1), py(y2))
    path.close()
    c.drawPath(path, stroke=1, fill=0)

    for x in [x2, x3, x4]:
        c.line(px(x - slot/2), py(y2), px(x - slot/2), py(y3))
        c.line(px(x + slot/2), py(y2), px(x + slot/2), py(y3))
        c.line(px(x - slot/2), py(y0), px(x - slot/2), py(y1))
        c.line(px(x + slot/2), py(y0), px(x + slot/2), py(y1))

    # 折線
    c.setStrokeColorRGB(0.15, 0.45, 0.95)
    c.setLineWidth(0.5)
    c.setDash([4, 3])
    c.line(px(x0), py(y1), px(x5), py(y1))
    c.line(px(x0), py(y2), px(x5), py(y2))
    for x in [x1, x2, x3, x4]:
        c.line(px(x), py(y1), px(x), py(y2))
    c.setDash([])

    # 上方寬度標注
    DIM_Y = py(y3) + 14 * mm
    _ext_v(c, px(x0), py(y2), DIM_Y + 2*mm)
    for x in [x1, x2, x3, x4, x5]:
        _ext_v(c, px(x), py(y3) + 1*mm, DIM_Y + 2*mm)

    _arrow_h(c, px(x0), px(x1), DIM_Y, f"接邊{_fmt(glue)}", fs=21, font=CJK)
    for xa, xb, lbl in [
        (x1, x2, f"L={_fmt(L)} mm"),
        (x2, x3, f"W={_fmt(W)} mm"),
        (x3, x4, f"L={_fmt(L)} mm"),
        (x4, x5, f"W={_fmt(W)} mm"),
    ]:
        fs = 36 if (xb-xa)*mm > 100 else 30
        _arrow_h(c, px(xa), px(xb), DIM_Y, lbl, fs=fs, font=LATB)

    # 大標題
    c.setFillColorRGB(0, 0, 0)
    c.setFont(LATB, 36)
    c.drawCentredString(px(total_w/2), DIM_Y + 20*mm, f"{_fmt(total_w)} MM")

    # 右側高度標注
    R1_X = px(x5) + 14*mm
    for y in [y0, y1, y2, y3]:
        _ext_h(c, px(x5) + 1*mm, R1_X + 2*mm, py(y))
    _arrow_v(c, R1_X, py(y0), py(y1), _fmt(bot_flap), fs=21)
    _arrow_v(c, R1_X, py(y2), py(y3), _fmt(top_flap), fs=21)

    # H 大字
    h_font = min(60, max(30, H * mm * 0.45))
    c.setFont(LATB, h_font)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(R1_X + 4*mm, py(body_mid) - h_font*0.35, _fmt(H))

    # 圖例
    leg_y = py(y0) - 9*mm
    c.setStrokeColorRGB(0.85, 0, 0)
    c.setLineWidth(2)
    c.line(px(x1), leg_y, px(x1) + 25*mm, leg_y)
    c.setFillColorRGB(0, 0, 0)
    c.setFont(CJK, 21)
    c.drawString(px(x1) + 28*mm, leg_y - 4, "裁切線")

    c.setStrokeColorRGB(0.15, 0.45, 0.95)
    c.setLineWidth(1.2)
    c.setDash([4, 3])
    c.line(px(x1) + 80*mm, leg_y, px(x1) + 105*mm, leg_y)
    c.setDash([])
    c.setFont(CJK, 21)
    c.drawString(px(x1) + 108*mm, leg_y - 4, "折線")

    c.setFont(CJK, 18)
    c.drawRightString(px(x5), leg_y - 4,
        f"展開尺寸: {_fmt(total_w)} x {_fmt(total_h)} mm  |  比例 1:1")

    c.save()
