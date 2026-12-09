"""Дизайн-система продукта: цвета, типографика, метрики страницы."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")

# --- палитра ---------------------------------------------------------------
PAPER = HexColor("#F7F4ED")      # тёплая бумага
PAPER_DARK = HexColor("#EFEAE0")  # подложка карточек
INK = HexColor("#14151A")         # основной текст
INK_SOFT = HexColor("#4A4B52")    # вторичный текст
MUTE = HexColor("#8C8A82")        # подписи
LINE = HexColor("#D9D2C4")        # линии
ACCENT = HexColor("#FF4D2E")      # коралловый акцент
ACCENT_DARK = HexColor("#D83819")
DEEP = HexColor("#1B2340")        # тёмно-синий
WHITE = HexColor("#FFFFFF")

# --- страница --------------------------------------------------------------
PAGE_W, PAGE_H = A4
M_L = 20 * 2.8346456693   # 20 мм
M_R = 20 * 2.8346456693
M_T = 22 * 2.8346456693
M_B = 20 * 2.8346456693
CONTENT_W = PAGE_W - M_L - M_R

# --- шрифты ----------------------------------------------------------------
FONT_FILES = {
    "Display": "Unbounded-700.ttf",
    "DisplayHeavy": "Unbounded-800.ttf",
    "Manrope": "Manrope-400.ttf",
    "ManropeMed": "Manrope-500.ttf",
    "ManropeSemi": "Manrope-600.ttf",
    "ManropeBold": "Manrope-700.ttf",
    "ManropeX": "Manrope-800.ttf",
    "Golos": "GolosText-400.ttf",
    "GolosMed": "GolosText-500.ttf",
    "GolosSemi": "GolosText-600.ttf",
    "Mono": "JetBrainsMono-400.ttf",
    "MonoMed": "JetBrainsMono-500.ttf",
    "MonoSemi": "JetBrainsMono-600.ttf",
}


def register_fonts():
    for name, fname in FONT_FILES.items():
        pdfmetrics.registerFont(TTFont(name, os.path.join(FONTS, fname)))


def tint(color, alpha):
    """Смешать цвет с бумагой (alpha=0 — бумага, 1 — цвет)."""
    return Color(
        PAPER.red + (color.red - PAPER.red) * alpha,
        PAPER.green + (color.green - PAPER.green) * alpha,
        PAPER.blue + (color.blue - PAPER.blue) * alpha,
    )
