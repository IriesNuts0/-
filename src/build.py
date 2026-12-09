# -*- coding: utf-8 -*-
"""Сборка PDF «Промпт-студия»."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, HexColor

from theme import (
    PAGE_W, PAGE_H, M_L, M_R, M_T, M_B, CONTENT_W, PAPER, PAPER_DARK, INK,
    INK_SOFT, MUTE, LINE, ACCENT, ACCENT_DARK, DEEP, WHITE, register_fonts, tint,
)
from components import rounded_rect, text_width, circle, accent_asterisk, draw_tag, draw_background, draw_cover, draw_tracked
from layout import Page, wrap, bullets, numbered, callout, card
from prompt_card import draw_card, card_height
from intro import INTRO

import importlib
SECTIONS = [importlib.import_module(f"content_{i:02d}").SECTION for i in range(1, 11)]

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Промпт-студия.pdf")

# --- служебные страницы ----------------------------------------------------
page_counter = [0]
PAGES = {}


def new_page(c, chapter, title="", dark=False):
    page_counter[0] += 1
    return Page(c, chapter, page_counter[0], title, dark=dark).begin()


def finish_page(c, p, note=""):
    p.footer(note)
    c.showPage()


def contents_page(c):
    p = new_page(c, "Содержание")
    p.eyebrow("Содержание / 10 разделов", PAGE_H - M_T - 26)
    y = p.display(["Что внутри"], PAGE_H - M_T - 68, size=28, leading=2)
    c.setFont("Golos", 9.6)
    c.setFillColor(INK_SOFT)
    for line in wrap(INTRO["contents_note"], "Golos", 9.6, CONTENT_W):
        c.drawString(M_L, y - 24, line)
        y -= 13
    y -= 38

    for i, s in enumerate(SECTIONS):
        row_h = 34
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(M_L, y, PAGE_W - M_R, y)
        c.setFont("MonoMed", 8)
        c.setFillColor(ACCENT)
        c.drawString(M_L, y - 15, s["num"])
        c.setFont("ManropeBold", 10)
        c.setFillColor(INK)
        c.drawString(M_L + 30, y - 15, s["title"])
        c.setFont("Mono", 7.6)
        c.setFillColor(MUTE)
        first = s["prompts"][0]["n"]
        last = s["prompts"][-1]["n"]
        c.drawRightString(PAGE_W - M_R, y - 15, f"промпты {first}–{last}")
        y -= row_h

    # дополнительные разделы
    extra = [("Введение: как пользоваться", PAGES.get("welcome", "")),
             ("Конструктор: папка бренда", PAGES.get("context", "")),
             ("Правила коллекции", PAGES.get("rules", ""))]
    y -= 6
    for name, note in extra:
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(M_L, y, PAGE_W - M_R, y)
        c.setFont("ManropeMed", 9.4)
        c.setFillColor(INK_SOFT)
        c.drawString(M_L + 30, y - 15, name)
        c.setFont("Mono", 7.4)
        c.setFillColor(MUTE)
        c.drawRightString(PAGE_W - M_R, y - 15, f"стр. {note}" if note else "")
        y -= 30
    finish_page(c, p)


def welcome_page(c):
    PAGES["welcome"] = page_counter[0] + 1
    p = new_page(c, "Введение", dark=True)
    # декоративные дуги
    c.setFillColor(ACCENT)
    arc = c.beginPath()
    arc.moveTo(PAGE_W - 60, 120)
    arc.arcTo(PAGE_W - 240, -60, PAGE_W + 120, 300, 0, 180)
    arc.close()
    c.drawPath(arc, fill=1, stroke=0)
    c.setFillColor(DEEP)
    arc2 = c.beginPath()
    arc2.moveTo(PAGE_W - 60, 120)
    arc2.arcTo(PAGE_W - 210, -30, PAGE_W + 90, 270, 0, 180)
    arc2.close()
    c.drawPath(arc2, fill=1, stroke=0)

    p.eyebrow("Введение / 2 минуты", PAGE_H - M_T - 30)
    y = p.display(INTRO["welcome_title"], PAGE_H - M_T - 70, size=29, leading=4, color=PAPER)
    c.setFont("ManropeMed", 11.5)
    c.setFillColor(Color(1, 1, 1, 0.82))
    for line in wrap(INTRO["welcome_lead"], "ManropeMed", 11.5, CONTENT_W - 40):
        c.drawString(M_L, y - 6, line)
        y -= 17
    y -= 18
    for para in INTRO["welcome_body"]:
        for line in wrap(para, "Golos", 9.4, CONTENT_W - 40):
            c.setFont("Golos", 9.4)
            c.setFillColor(Color(1, 1, 1, 0.70))
            c.drawString(M_L, y, line)
            y -= 14
        y -= 10

    # нижний блок «10 разделов»
    bx, by, bw, bh = M_L, 150, CONTENT_W, 74
    rounded_rect(c, bx, by, bw, bh, 8, fill=None, stroke=Color(1, 1, 1, 0.24))
    c.setFont("Display", 30)
    c.setFillColor(ACCENT)
    c.drawString(bx + 16, by + 30, "10")
    draw_tracked(c, bx + 62, by + 35, "РАЗДЕЛОВ", "MonoMed", 8, Color(1, 1, 1, 0.6), tracking=1.6)
    c.setFont("Display", 30)
    c.drawRightString(bx + bw - 16, by + 30, "120")
    draw_tracked(c, bx + bw - 16, by + 35, "ПРОМПТОВ", "MonoMed", 8,
                 Color(1, 1, 1, 0.6), tracking=1.6, anchor="right")
    c.setFont("Mono", 7)
    c.setFillColor(Color(1, 1, 1, 0.42))
    c.drawString(bx + 16, by + 14, "Prompt Studio · коллекция 01 · 2026")
    finish_page(c, p)


def how_page(c):
    p = new_page(c, "Введение")
    p.eyebrow("Инструкция / 5 минут", PAGE_H - M_T - 26)
    y = p.display(INTRO["how_title"], PAGE_H - M_T - 68, size=31, leading=3)
    c.setFont("ManropeMed", 10.6)
    c.setFillColor(INK_SOFT)
    for line in wrap(INTRO["how_lead"], "ManropeMed", 10.6, CONTENT_W):
        c.drawString(M_L, y - 8, line)
        y -= 15
    y = callout(c, M_L, y - 18, CONTENT_W, INTRO["formula"]["title"],
                INTRO["formula"]["text"], ACCENT)

    y -= 34
    c.setFont("ManropeBold", 13)
    c.setFillColor(INK)
    c.drawString(M_L, y, "Три способа работать с коллекцией")
    y = numbered(c, M_L, y - 28, INTRO["how_steps"], CONTENT_W, size=9.8, leading=14.5)

    # чек-лист / легенда
    y -= 10
    c.setFont("ManropeBold", 13)
    c.setFillColor(INK)
    c.drawString(M_L, y, "Как читать карточки")
    y -= 22
    for dots, label, desc in INTRO["legend"]:
        c.setFont("Mono", 9)
        c.setFillColor(ACCENT)
        c.drawString(M_L, y, dots)
        c.setFont("GolosSemi", 9.2)
        c.setFillColor(INK)
        c.drawString(M_L + 36, y, label)
        c.setFont("Golos", 9.2)
        c.setFillColor(INK_SOFT)
        c.drawString(M_L + 132, y, desc)
        y -= 17
    finish_page(c, p)


def context_page(c):
    PAGES["context"] = page_counter[0] + 1
    p = new_page(c, "Введение", dark=True)
    p.eyebrow("Конструктор / папка бренда", PAGE_H - M_T - 26, ACCENT)
    y = p.display(["Пять блоков", "контекста"], PAGE_H - M_T - 64, size=28,
                  leading=3, color=PAPER)
    c.setFont("Golos", 9.6)
    c.setFillColor(Color(1, 1, 1, 0.68))
    for line in wrap("Вставьте этот блок в начало любого промпта — и ответы станут точнее "
                     "без дополнительных настроек.", "Golos", 9.6, CONTENT_W):
        c.drawString(M_L, y - 4, line)
        y -= 14
    y -= 26

    for i, (label, desc) in enumerate(INTRO["context_items"]):
        col = i % 2
        row = i // 2
        bx = M_L + col * (CONTENT_W / 2 + 4)
        by = y - row * 96
        bw = CONTENT_W / 2 - 8
        rounded_rect(c, bx, by - 70, bw, 78, 7, fill=Color(1, 1, 1, 0.05),
                     stroke=Color(1, 1, 1, 0.14))
        c.setFont("MonoSemi", 7.4)
        c.setFillColor(ACCENT)
        c.drawString(bx + 12, by - 16, label)
        ty = by - 32
        for line in wrap(desc, "Golos", 8.4, bw - 24):
            c.setFont("Golos", 8.4)
            c.setFillColor(Color(1, 1, 1, 0.72))
            c.drawString(bx + 12, ty, line)
            ty -= 11.5

    # плашка с готовым текстом
    ty = y - 3 * 96 + 6
    rounded_rect(c, M_L, ty - 96, CONTENT_W, 92, 7, fill=Color(1, 1, 1, 0.04),
                 stroke=Color(1, 1, 1, 0.12))
    draw_tracked(c, M_L + 14, ty - 20, "СКОПИРУЙТЕ ЦЕЛИКОМ", "MonoSemi", 6.8, ACCENT, tracking=1.6)
    sample = ("Контекст: я [кто я], помогаю [кому] с [задача]. "
              "Аудитория: [описание]. Голос: [3 характеристики]. "
              "Продукт: [название, цена, для кого]. Цель текста: [действие].")
    yy = ty - 36
    for line in wrap(sample, "Mono", 7.4, CONTENT_W - 28):
        c.setFont("Mono", 7.4)
        c.setFillColor(Color(1, 1, 1, 0.74))
        c.drawString(M_L + 14, yy, line)
        yy -= 12
    finish_page(c, p)


def rules_page(c):
    PAGES["rules"] = page_counter[0] + 1
    p = new_page(c, "Введение")
    p.eyebrow("Правила / наизусть", PAGE_H - M_T - 26)
    y = p.display(["Пять правил", "работы с коллекцией"], PAGE_H - M_T - 68, size=28, leading=3)
    y -= 26
    for i, rule in enumerate(INTRO["rules"], 1):
        c.setFont("Display", 26)
        c.setFillColor(tint(ACCENT, 0.30))
        c.drawString(M_L, y - 2, f"{i:02d}")
        ty = y
        for line in wrap(rule, "Golos", 9.8, CONTENT_W - 48):
            c.setFont("Golos", 9.8)
            c.setFillColor(INK_SOFT)
            c.drawString(M_L + 48, ty, line)
            ty -= 14.5
        y = ty - 22

    y -= 6
    c.setFont("ManropeBold", 13)
    c.setFillColor(INK)
    c.drawString(M_L, y, INTRO["sections_note"])
    c.setFont("Golos", 9.4)
    c.setFillColor(INK_SOFT)
    yy = y - 20
    for line in wrap(INTRO["sections_desc"], "Golos", 9.4, CONTENT_W):
        c.drawString(M_L, yy, line)
        yy -= 13.5

    # схема карточки
    demo = {
        "n": "012", "title": "10 хуков под короткое видео",
        "difficulty": 2, "time": "2–4 мин",
        "body": ["Ты — сценарист. Собери 10 хуков для [тема].",
                 "Формат: список, без вступлений."],
        "fill": "[ниша] · [цель]",
        "tip": "Проверяйте хук отключённым звуком.",
    }
    yy -= 14
    draw_card(c, M_L, yy, demo)
    finish_page(c, p)


def section_opener(c, s, page_no):
    PAGES[s["num"]] = page_no
    page_counter[0] = page_no
    p = Page(c, f"Раздел {s['num']}", page_no, s["title"], dark=True).begin()
    c.setFillColor(ACCENT)
    c.rect(0, PAGE_H - 5, PAGE_W, 5, fill=1, stroke=0)

    # крупный номер на фоне
    c.setFont("Display", 190)
    c.setFillColor(Color(1, 1, 1, 0.055))
    c.drawRightString(PAGE_W - 10, 190, s["num"])

    p.eyebrow(f"Раздел {s['num']} / {s['short']}", 610, ACCENT)
    # заголовок с переносом
    words = s["title"].split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, "Display", 29) <= CONTENT_W and cur:
            cur = trial
        elif not cur:
            cur = w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = 574
    for line in lines:
        c.setFont("Display", 29)
        c.setFillColor(PAPER)
        c.drawString(M_L, y, line)
        y -= 36

    c.setFont("Golos", 10)
    c.setFillColor(Color(1, 1, 1, 0.74))
    for line in wrap(s["lead"], "Golos", 10, CONTENT_W - 24):
        c.drawString(M_L, y - 2, line)
        y -= 14.5

    # список промптов раздела в две колонки
    y -= 30
    c.setStrokeColor(Color(1, 1, 1, 0.14))
    c.setLineWidth(0.6)
    c.line(M_L, y + 12, PAGE_W - M_R, y + 12)
    draw_tracked(c, M_L, y - 2, "В ЭТОМ РАЗДЕЛЕ", "MonoSemi", 7, Color(1, 1, 1, 0.46), tracking=1.6)
    y -= 28

    col_w = CONTENT_W / 2
    for i, pr in enumerate(s["prompts"]):
        col = i // 6
        row = i % 6
        px = M_L + col * (col_w + 4)
        py = y - row * 21
        c.setFont("MonoSemi", 7.4)
        c.setFillColor(ACCENT)
        c.drawString(px, py, pr["n"])
        c.setFont("GolosMed", 8.7)
        c.setFillColor(Color(1, 1, 1, 0.84))
        c.drawString(px + 26, py, pr["title"])

    # теги
    x = M_L
    for t in s["tags"]:
        x += draw_tag(c, x, 150, t, border=None, fill=Color(1, 1, 1, 0.09), color=PAPER) + 6
    p.footer()
    c.showPage()
    return page_no


def prompts_pages(c, s, start_page, total_pages_estimate=None):
    """Раскладка карточек по страницам: сначала 3, затем 4 (по фактической высоте)."""
    prompts = s["prompts"]
    idx = 0
    page_no = start_page
    while idx < len(prompts):
        page_no += 1
        page_counter[0] = page_no
        p = Page(c, f"Раздел {s['num']} / {s['short']}", page_no, s["title"]).begin()

        y_top = PAGE_H - M_T - 26
        # верхняя строка страницы
        draw_tracked(c, M_L, y_top, "КАРТОЧКИ ПРОМПТОВ", "MonoMed", 7.2, MUTE, tracking=2.0)
        c.setFont("Mono", 7.4)
        c.setFillColor(MUTE)
        remaining = prompts[idx:]
        c.drawRightString(PAGE_W - M_R, y_top, f"{remaining[0]['n']}–{remaining[min(3, len(remaining)-1)]['n']}")
        y = PAGE_H - M_T - 44

        # сколько карточек влезает на страницу
        bottom_limit = M_B + 34
        placed = 0
        used = 0.0
        while idx + placed < len(prompts) and placed < 4:
            h = card_height(prompts[idx + placed])
            if placed > 0 and y - used - h < bottom_limit:
                break
            used += h + 11
            placed += 1
        # равномерные промежутки, чтобы страница не «обрывалась»
        free = (y - used + 11) - bottom_limit
        gap = 11 + max(0.0, min(free / max(placed, 1), 26))
        yy = y
        for k in range(placed):
            yy = draw_card(c, M_L, yy, prompts[idx + k], shadow=True) - gap
        idx += placed

        # навигационная плашка внизу страницы
        nav_y = M_B + 16
        nxt = f"Далее: раздел {SECTIONS[int(s['num'])]['num']} — {SECTIONS[int(s['num'])]['title']}" \
            if int(s["num"]) < len(SECTIONS) else "Далее: финал и чек-лист"
        if idx < len(prompts):
            nxt = f"Продолжение раздела {s['num']} — промпты {prompts[idx]['n']}+"
        rounded_rect(c, M_L, nav_y, CONTENT_W, 22, 4, fill=None, stroke=LINE, line_width=0.6)
        draw_tracked(c, M_L + 10, nav_y + 8, nxt.upper(), "MonoMed", 6.6, MUTE, tracking=1.3)
        draw_tracked(c, PAGE_W - M_R - 10, nav_y + 8, f"{page_no}", "MonoMed", 6.6,
                     ACCENT, tracking=1.3, anchor="right")
        p.footer()
        c.showPage()
    return page_no


def final_page(c):
    p = new_page(c, "Финал")
    p.eyebrow("Финал / что дальше", PAGE_H - M_T - 26)
    y = p.display(INTRO["final_title"], PAGE_H - M_T - 66, size=27, leading=4)

    # два абзаца в две колонки — компактнее
    col_w = (CONTENT_W - 22) / 2
    col_y = y - 6
    for i, para in enumerate(INTRO["final_body"]):
        cxx = M_L + i * (col_w + 22)
        yy = col_y
        for line in wrap(para, "Golos", 9.2, col_w):
            c.setFont("Golos", 9.2)
            c.setFillColor(INK_SOFT)
            c.drawString(cxx, yy, line)
            yy -= 13.4

    # чек-лист слева, «если застряли» справа
    block_y = col_y - 84
    c.setFont("ManropeBold", 12.5)
    c.setFillColor(INK)
    c.drawString(M_L, block_y, INTRO["final_checklist_title"])
    yy = block_y - 21
    for item in INTRO["final_checklist"]:
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        c.roundRect(M_L, yy - 3, 9.5, 9.5, 2, fill=0, stroke=1)
        for k, line in enumerate(wrap(item, "Golos", 8.9, col_w - 18)):
            c.setFont("Golos", 8.9)
            c.setFillColor(INK_SOFT)
            c.drawString(M_L + 20, yy - k * 11.6, line)
        nlines = len(wrap(item, "Golos", 8.9, col_w - 18))
        yy -= 17 + (nlines - 1) * 11.6

    # правая колонка — «если застряли»
    rx = M_L + col_w + 22
    c.setFont("ManropeBold", 12.5)
    c.setFillColor(INK)
    c.drawString(rx, block_y, "Если ответ слабый")
    tips = [
        ("Слишком общо", "добавьте цифры, сроки и пример из практики."),
        ("Слишком длинно", "скажите: «сократи на треть, сохрани смысл»."),
        ("Не мой голос", "вставьте 2–3 своих фразы как образец стиля."),
        ("Не то на выходе", "уточните формат: список, таблица, сценарий."),
    ]
    ty = block_y - 24
    for head, tail in tips:
        c.setFont("GolosSemi", 8.9)
        c.setFillColor(ACCENT_DARK)
        c.drawString(rx, ty, head + " —")
        lines = wrap(tail, "Golos", 8.9, col_w - 8)
        c.setFont("Golos", 8.9)
        c.setFillColor(INK_SOFT)
        c.drawString(rx, ty - 11.6, lines[0])
        ty -= 11.6 * len(lines) + 14

    yy = min(yy, ty) - 10
    c.setFont("ManropeBold", 13)
    c.setFillColor(INK)
    c.drawString(M_L, yy, "Личный банк промптов")
    c.setFont("Golos", 8.6)
    c.setFillColor(MUTE)
    c.drawString(M_L + 158, yy + 1, "впишите свои удачные формулировки")
    yy -= 12

    # личный банк промптов — рабочая таблица

    headers = [("№", 22), ("МОЯ ЗАДАЧА", 128), ("МОЙ ПРОМПТ", 0)]
    c.setFillColor(PAPER_DARK)
    c.rect(M_L, yy - 15, CONTENT_W, 17, fill=1, stroke=0)
    x = M_L + 7
    for label, w in headers:
        draw_tracked(c, x, yy - 9, label, "MonoSemi", 6.4, INK_SOFT, tracking=1.3)
        x += w if w else 0
    yy -= 15
    for i in range(6):
        row_h = 26
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        c.line(M_L, yy - row_h, M_L + CONTENT_W, yy - row_h)
        c.setFont("Mono", 7)
        c.setFillColor(MUTE)
        c.drawString(M_L + 7, yy - 16, f"{i+1:02d}")
        c.setStrokeColor(Color(LINE.red, LINE.green, LINE.blue, 0.8))
        c.setLineWidth(0.5)
        c.line(M_L + 22, yy - 2, M_L + 22, yy - row_h + 2)
        c.line(M_L + 150, yy - 2, M_L + 150, yy - row_h + 2)
        yy -= row_h

    # финальная плашка с клиппингом круга
    by = M_B + 26
    bh = 92
    c.saveState()
    clip = c.beginPath()
    clip.roundRect(M_L, by, CONTENT_W, bh, 8)
    c.clipPath(clip, stroke=0, fill=0)
    c.setFillColor(DEEP)
    c.rect(M_L, by, CONTENT_W, bh, fill=1, stroke=0)
    circle(c, M_L + CONTENT_W - 40, by + bh / 2, 108, stroke=Color(1, 1, 1, 0.10), line_width=0.8)
    circle(c, M_L + CONTENT_W - 40, by + bh / 2, 70, fill=ACCENT)
    # тонкие полумесяцы внутри акцента
    c.setFillColor(DEEP)
    circle(c, M_L + CONTENT_W - 74, by + bh / 2 + 26, 22, fill=DEEP)
    c.restoreState()

    c.setFont("Display", 16)
    c.setFillColor(PAPER)
    c.drawString(M_L + 20, by + 54, "Сделайте первый шаг")
    c.setFont("Golos", 9.2)
    c.setFillColor(Color(1, 1, 1, 0.72))
    c.drawString(M_L + 20, by + 34, "Один промпт. Один пост. Начните сегодня.")
    c.setFont("Mono", 6.8)
    c.setFillColor(Color(1, 1, 1, 0.42))
    c.drawString(M_L + 20, by + 17, "ПРОМПТ-СТУДИЯ · КОЛЛЕКЦИЯ 01 · 2026")
    finish_page(c, p)


def license_page(c):
    p = new_page(c, "Приложение / лицензия")
    p.eyebrow("Приложение / условия использования", PAGE_H - M_T - 26)
    y = p.display(["Лицензия", "на использование"], PAGE_H - M_T - 66, size=28, leading=3)
    c.setFont("Golos", 9.8)
    c.setFillColor(INK_SOFT)
    yy = y - 4
    for line in wrap("Этот документ подтверждает, что вы приобрели право использовать коллекцию "
                     "«Промпт-студия» в личной и коммерческой работе. Ниже — что можно и чего нельзя.",
                     "Golos", 9.8, CONTENT_W):
        c.drawString(M_L, yy, line)
        yy -= 14.5
    yy -= 26

    col = (CONTENT_W - 16) / 2
    blocks = [
        ("МОЖНО", DEEP, [
            "Использовать промпты в личной работе и в работе с клиентами.",
            "Адаптировать и переписывать тексты под свои задачи.",
            "Цитировать отдельные промпты в обучении и контенте со ссылкой на коллекцию.",
            "Использовать как основу для собственных тренингов и консультаций.",
            "Применять в коммерческих проектах без ограничения по количеству публикаций.",
        ]),
        ("НЕЛЬЗЯ", ACCENT, [
            "Перепродавать PDF целиком или частями как собственный продукт.",
            "Публиковать файл в открытом доступе, облачных папках или файлообменниках.",
            "Выдавать коллекцию за свою разработку.",
            "Раздавать копии коллегам вместо покупки лицензии.",
            "Продавать доступ к файлу от своего имени.",
        ]),
    ]
    for i, (title, color, items) in enumerate(blocks):
        bx = M_L + i * (col + 16)
        bh = 238
        rounded_rect(c, bx, yy - bh, col, bh, 7, fill=PAPER_DARK, stroke=None)
        c.setFillColor(color)
        c.rect(bx, yy - bh, 3.5, bh, fill=1, stroke=0)
        draw_tracked(c, bx + 16, yy - 20, title, "MonoSemi", 8, color, tracking=2)
        ly = yy - 42
        for item in items:
            for line in wrap(item, "Golos", 8.9, col - 34):
                c.setFont("Golos", 8.9)
                c.setFillColor(INK_SOFT)
                c.drawString(bx + 16, ly, line)
                ly -= 12.8
            ly -= 8

    # нижняя часть: реквизиты и версия
    yy = yy - 238 - 40
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M_L, yy, PAGE_W - M_R, yy)
    yy -= 22
    rows = [
        ("ПРОДУКТ", "Промпт-студия. 120 промптов для контента"),
        ("ВЕРСИЯ", "Коллекция 01 · 2026 · 1-е издание"),
        ("ПОДДЕРЖКА", "promptstudio.ru · команда поддержки отвечает в рабочие дни"),
        ("ОБНОВЛЕНИЯ", "Обновления коллекции доступны бесплатно по номеру лицензии"),
    ]
    for label, value in rows:
        draw_tracked(c, M_L, yy, label, "MonoSemi", 6.6, MUTE, tracking=1.5)
        c.setFont("GolosMed", 9)
        c.setFillColor(INK)
        c.drawString(M_L + 108, yy, value)
        yy -= 19

    # QR-блок
    yy -= 14
    qr = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "extras", "qr.png")
    by = yy
    rounded_rect(c, M_L, by - 104, CONTENT_W, 110, 8, fill=PAPER_DARK, stroke=None)
    if os.path.exists(qr):
        qs = 86
        c.setFillColor(PAPER)
        c.rect(M_L + 18, by - 93, qs + 12, qs + 12, fill=1, stroke=0)
        c.drawImage(qr, M_L + 24, by - 87, qs, qs, mask=None)
    c.setFont("ManropeBold", 12.5)
    c.setFillColor(INK)
    c.drawString(M_L + 128, by - 29, "Проверка лицензии")
    c.setFont("Golos", 9)
    c.setFillColor(INK_SOFT)
    ty = by - 47
    for line in wrap("Отсканируйте QR-код, чтобы проверить условия использования, "
                     "получить обновления и задать вопрос поддержке.", "Golos", 9, CONTENT_W - 160):
        c.drawString(M_L + 128, ty, line)
        ty -= 13
    draw_tracked(c, M_L + 128, by - 96, "PS-2026-____", "MonoMed", 7.4, ACCENT, tracking=1.4)
    c.setFont("Mono", 6.8)
    c.setFillColor(MUTE)
    c.drawString(M_L + 232, by - 96, "номер лицензии")

    # подпись внизу
    c.setStrokeColor(LINE)
    c.setLineWidth(0.6)
    c.line(M_L, M_B + 26, M_L + 190, M_B + 26)
    draw_tracked(c, M_L, M_B + 15, "ДАТА ПРИОБРЕТЕНИЯ", "MonoSemi", 6.2, MUTE, tracking=1.4)
    c.line(M_L + 220, M_B + 26, M_L + 410, M_B + 26)
    draw_tracked(c, M_L + 220, M_B + 15, "ПОДПИСЬ / ИМЯ", "MonoSemi", 6.2, MUTE, tracking=1.4)

    p.footer()
    c.showPage()


def build(path=OUT):
    register_fonts()
    page_counter[0] = 0
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("Промпт-студия — 120 промптов для контента")
    c.setAuthor("Prompt Studio")
    c.setSubject("Практическое издание: 120 промптов для контента, личного бренда и продаж")
    c.setKeywords("промпты, контент, ChatGPT, личный бренд, маркетинг")

    page_counter[0] = 1
    draw_cover(c, INTRO["cover"]["title_lines"], INTRO["cover"]["subtitle"],
               INTRO["cover"]["kicker"], INTRO["cover"]["count"],
               INTRO["cover"]["count_label"], INTRO["cover"]["footer_left"],
               INTRO["cover"]["footer_right"], INTRO["cover"]["badge"],
               sample={
                   "tag": "03 / хуки",
                   "tag2": "07 / продажи",
                   "lines": [("label", "ПРОМПТ 025"), ("manrope", "Ты — сценарист коротких видео."),
                             ("code", "ниша + аудитория + цель"), ("manrope", "Собери 10 хуков до 12 слов."),
                             ("code", "боль → оффер → правда")],
                   "lines2": [("label", "ПРОМПТ 073"), ("manrope", "Собери 5 версий оффера."),
                              ("code", "1 / страница · 2 / сторис"),
                              ("manrope", "3 / переписка · 4 / питч"), ("code", "5 / презентация")],
               })
    c.showPage()

    welcome_page(c)
    contents_page(c)
    how_page(c)
    context_page(c)
    rules_page(c)

    page_no = page_counter[0]
    for s in SECTIONS:
        page_no = section_opener(c, s, page_no + 1)
        page_no = prompts_pages(c, s, page_no)

    final_page(c)
    PAGES["final"] = page_counter[0]
    license_page(c)
    c.save()
    return path, page_counter[0]


def build_two_pass(path=OUT):
    """Первый проход — чтобы узнать номера страниц, второй — с верным содержанием."""
    register_fonts()
    _, pages = build(path + ".tmp")
    snap = dict(PAGES)
    _, pages2 = build(path)
    if snap != PAGES:
        _, pages2 = build(path)
    try:
        os.remove(path + ".tmp")
    except OSError:
        pass
    return path, pages2


if __name__ == "__main__":
    path, pages = build_two_pass()
    print("PDF:", path, "страниц:", pages)
    print("PAGES:", PAGES)
