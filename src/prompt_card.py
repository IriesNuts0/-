"""Рендер карточек промптов: единый расчёт метрик для высоты и отрисовки."""
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.colors import Color, HexColor
from theme import (
    PAGE_W, PAGE_H, M_L, M_R, M_T, M_B, CONTENT_W, PAPER, PAPER_DARK, INK,
    INK_SOFT, MUTE, LINE, ACCENT, ACCENT_DARK, DEEP, WHITE, tint,
)
from components import rounded_rect, draw_tracked
from layout import wrap

PAD_X = 17
PAD_TOP = 14
PAD_BOTTOM = 14
BAR = 5                 # акцентная полоса слева
BODY_FONT = "Golos"
BODY_SIZE = 8.2
BODY_LEAD = 11.5
TITLE_SIZE = 11.2
TIP_SIZE = 7.9
TIP_LEAD = 10.6


def _layout(prompt, width):
    inner_w = width - PAD_X * 2 - BAR
    body = []
    for raw in prompt["body"]:
        body.extend(wrap(raw, BODY_FONT, BODY_SIZE, inner_w))
    tip = []
    if prompt.get("tip"):
        tip = wrap(prompt["tip"], "Golos", TIP_SIZE, inner_w - 60)

    h = PAD_TOP
    h += 12                                   # служебная строка
    h += TITLE_SIZE + 8                       # заголовок
    h += 3 + len(body) * BODY_LEAD
    h += 13 + 13                              # разделитель + строка «подставьте»
    if tip:
        h += 10 + len(tip) * TIP_LEAD + 14    # блок совета
    h += PAD_BOTTOM
    return {
        "h": h, "body": body, "tip": tip, "inner_w": inner_w,
        "tip_box_h": len(tip) * TIP_LEAD + 16 if tip else 0,
    }


def card_height(prompt, width=CONTENT_W):
    return _layout(prompt, width)["h"]


def _difficulty_dots(c, x_right, y, level, color=INK_SOFT):
    """Три точки сложности: заполненные — уровень, контурные — остаток."""
    r = 1.9
    gap = 7
    total = 3 * gap
    x = x_right - total
    for i in range(3):
        cx = x + i * gap + r
        if i < level:
            c.setFillColor(color)
            c.circle(cx, y + 2.2, r, fill=1, stroke=0)
        else:
            c.setStrokeColor(Color(INK_SOFT.red, INK_SOFT.green, INK_SOFT.blue, 0.45))
            c.setLineWidth(0.6)
            c.circle(cx, y + 2.2, r, fill=0, stroke=1)
    return total


def draw_card(c, x, y_top, prompt, width=CONTENT_W, shadow=False):
    L = _layout(prompt, width)
    h = L["h"]
    y_bottom = y_top - h

    if shadow:
        c.setFillColor(Color(0.08, 0.08, 0.10, 0.06))
        c.roundRect(x + 1.5, y_bottom - 2, width, h, 8, fill=1, stroke=0)
    rounded_rect(c, x, y_bottom, width, h, 8, fill=PAPER_DARK, stroke=None)
    c.setFillColor(ACCENT)
    c.roundRect(x, y_bottom, BAR + 4, h, 3, fill=1, stroke=0)
    c.rect(x + BAR, y_bottom, 4, h, fill=1, stroke=0)

    ix = x + PAD_X + BAR
    iw = L["inner_w"]
    y = y_top - PAD_TOP - 8

    # служебная строка
    draw_tracked(c, ix, y, f"ПРОМПТ {prompt['n']}", "MonoSemi", 7.2, ACCENT, tracking=1.7)
    c.setFont("Mono", 7.0)
    c.setFillColor(MUTE)
    c.drawRightString(ix + iw, y, prompt["time"])
    time_w = stringWidth(prompt["time"], "Mono", 7.0)
    _difficulty_dots(c, ix + iw - time_w - 10, y, prompt["difficulty"])
    y -= 13 + TITLE_SIZE

    # заголовок
    size = TITLE_SIZE
    while stringWidth(prompt["title"], "ManropeBold", size) > iw and size > 8.5:
        size -= 0.3
    c.setFont("ManropeBold", size)
    c.setFillColor(INK)
    c.drawString(ix, y, prompt["title"])
    y -= 11

    # тело
    for line in L["body"]:
        c.setFont(BODY_FONT, BODY_SIZE)
        c.setFillColor(INK_SOFT)
        c.drawString(ix, y, line)
        y -= BODY_LEAD

    # подставьте
    y -= 6
    c.setStrokeColor(LINE)
    c.setLineWidth(0.55)
    c.line(ix, y + 9, ix + iw, y + 9)
    draw_tracked(c, ix, y - 3, "ПОДСТАВЬТЕ", "MonoSemi", 6.5, MUTE, tracking=1.5)
    c.setFont("GolosMed", 7.7)
    c.setFillColor(INK)
    fill_x = ix + 70
    fill = prompt["fill"]
    max_w = iw - 70
    if stringWidth(fill, "GolosMed", 7.7) > max_w:
        while stringWidth(fill + "…", "GolosMed", 7.7) > max_w and len(fill) > 4:
            fill = fill[:-1]
        fill += "…"
    c.drawString(fill_x, y - 3, fill)
    y -= 13 + 10

    # совет
    if L["tip"]:
        box_h = L["tip_box_h"]
        box_y = y - box_h + 4
        c.setFillColor(tint(ACCENT, 0.075))
        rounded_rect(c, ix, box_y, iw, box_h, 4, fill=tint(ACCENT, 0.075))
        c.setFillColor(ACCENT)
        c.rect(ix, box_y + 3, 2.4, box_h - 6, fill=1, stroke=0)
        c.setFont("MonoSemi", 6.5)
        c.setFillColor(ACCENT_DARK)
        c.drawString(ix + 10, y - 4, "СОВЕТ")
        ty = y - 4
        for line in L["tip"]:
            c.setFont("Golos", TIP_SIZE)
            c.setFillColor(Color(INK.red, INK.green, INK.blue, 0.82))
            c.drawString(ix + 52, ty, line)
            ty -= TIP_LEAD
    return y_bottom
