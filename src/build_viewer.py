# -*- coding: utf-8 -*-
"""Сборка веб-витрины продукта: копии файлов, миниатюры страниц, index.html, zip-пакет."""
import os, shutil, zipfile, html, json
import pypdfium2 as pdfium
from PIL import Image
from config import TELEGRAM_HANDLE, TELEGRAM_URL, TELEGRAM_CHANNEL, TELEGRAM_CHANNEL_URL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
PAGES = os.path.join(PUB, "pages")
PDF_SRC = os.path.join(ROOT, "Промпт-студия.pdf")

CHAPTERS = [
    ("01", "Стратегия и позиционирование", 7),
    ("02", "Контент-план и идеи", 13),
    ("03", "Хуки и заголовки", 18),
    ("04", "Посты и тексты", 23),
    ("05", "Видео и сценарии", 28),
    ("06", "Сторис и вовлечение", 33),
    ("07", "Продажи и офферы", 38),
    ("08", "Личный бренд", 43),
    ("09", "Редактура", 48),
    ("10", "Email и рассылка", 53),
]

PAGE_TITLES = {
    1: "Обложка",
    2: "Введение",
    3: "Содержание",
    4: "Как пользоваться",
    5: "Папка бренда",
    6: "Правила коллекции",
    58: "Финал и чек-лист",
    59: "Спасибо и отзывы",
}


def prepare():
    if os.path.isdir(PUB):
        shutil.rmtree(PUB)
    os.makedirs(PAGES)

    shutil.copy(PDF_SRC, os.path.join(PUB, "prompt-studio.pdf"))
    shutil.copy(os.path.join(ROOT, "extras", "cover-store.pdf"), os.path.join(PUB, "cover-store.pdf"))
    shutil.copy(os.path.join(ROOT, "extras", "Описание-товара.md"), os.path.join(PUB, "description.md"))

    # zip-пакет
    zpath = os.path.join(PUB, "prompt-studio-pack.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(PDF_SRC, "Промпт-студия.pdf")
        z.write(os.path.join(ROOT, "extras", "cover-store.pdf"), "Обложка.pdf")
        z.write(os.path.join(ROOT, "extras", "Описание-товара.md"), "Описание-товара.md")
        z.write(os.path.join(ROOT, "extras", "qr.png"), "qr-личка-Telegram.png")
        z.write(os.path.join(ROOT, "assets", "qr-channel.png"), "qr-канал-Telegram.png")


def render_pages():
    pdf = pdfium.PdfDocument(PDF_SRC)
    n = len(pdf)
    thumbs = []
    for i in range(n):
        page = pdf[i]
        img = page.render(scale=0.52).to_pil().convert("RGB")
        max_w = 340
        if img.width > max_w:
            img = img.resize((max_w, round(img.height * max_w / img.width)), Image.LANCZOS)
        name = f"{i+1:02d}.jpg"
        img.save(os.path.join(PAGES, name), quality=84, optimize=True, progressive=True)
        thumbs.append((i + 1, name))
    # крупная обложка для hero
    hero = pdf[0].render(scale=1.1).to_pil().convert("RGB")
    hero.save(os.path.join(PUB, "cover.jpg"), quality=88, optimize=True)

    # HD-версии для просмотра (2200 px по ширине)
    hd_dir = os.path.join(PUB, "hd")
    os.makedirs(hd_dir, exist_ok=True)
    for i in range(n):
        page = pdf[i]
        scale = 2200 / page.get_size()[0]
        img = page.render(scale=scale).to_pil().convert("RGB")
        img.save(os.path.join(hd_dir, f"{i+1:02d}.jpg"), quality=85, optimize=True, progressive=True)

    # сверхчёткие версии для увеличения (3000 px) — по требованию, не все сразу
    ultra_dir = os.path.join(PUB, "ultra")
    os.makedirs(ultra_dir, exist_ok=True)
    for i in range(n):
        page = pdf[i]
        scale = 3000 / page.get_size()[0]
        img = page.render(scale=scale).to_pil().convert("RGB")
        img.save(os.path.join(ultra_dir, f"{i+1:02d}.jpg"), quality=86, optimize=True, progressive=True)
    return thumbs


def page_label(n):
    if n in PAGE_TITLES:
        return PAGE_TITLES[n]
    for num, title, start in CHAPTERS:
        if n == start:
            return f"Раздел {num}"
    for i, (num, title, start) in enumerate(CHAPTERS):
        end = CHAPTERS[i + 1][2] if i + 1 < len(CHAPTERS) else 58
        if start < n < end:
            return f"Раздел {num} · промпты"
    return ""


def build_html(thumbs):
    cards = []
    for n, name in thumbs:
        label = page_label(n)
        chapter = ""
        for num, title, start in CHAPTERS:
            end = 58
            idx = [c[0] for c in CHAPTERS].index(num)
            if idx + 1 < len(CHAPTERS):
                end = CHAPTERS[idx + 1][2]
            if start <= n < end:
                chapter = title
                break
        badge = f'<span class="pg">{n:02d}</span>'
        sub = f'<span class="sub">{html.escape(label)}</span>' if label else ""
        hd_name = f"{n:02d}.jpg"
        cards.append(
            f'<a class="thumb" href="hd/{hd_name}" target="_blank" '
            f'data-page="{n}" title="{html.escape(chapter or label)} — страница {n}">'
            f'<img src="pages/{name}" alt="Страница {n}" loading="lazy">'
            f'<span class="meta">{badge}{sub}</span></a>'
        )

    import json
    titles = {str(n): (PAGE_TITLES.get(n) or page_label(n)) for n in range(1, len(thumbs) + 1)}
    titles_js = json.dumps(titles, ensure_ascii=False)
    chapters_html = "".join(
        f'<a class="chap" href="hd/{start:02d}.jpg" target="_blank">'
        f'<span class="cnum">{num}</span><span class="cname">{html.escape(title)}</span>'
        f'<span class="cpage">стр. {start}</span></a>'
        for num, title, start in CHAPTERS
    )

    html_out = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Промпт-студия — 120 промптов для контента</title>
<style>
  :root {{
    --ink: #14151a; --paper: #f7f4ed; --paper-2: #efeae0; --mute: #8c8a82;
    --line: #d9d2c4; --accent: #ff4d2e; --deep: #1b2340;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0; background: var(--paper); color: var(--ink);
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  a {{ color: inherit; text-decoration: none; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 0 22px; }}

  /* шапка */
  header {{
    position: sticky; top: 0; z-index: 30; backdrop-filter: blur(10px);
    background: rgba(247,244,237,.88); border-bottom: 1px solid var(--line);
  }}
  .nav {{ display: flex; align-items: center; gap: 18px; height: 62px; }}
  .logo {{ font-weight: 800; letter-spacing: .14em; font-size: 12px; }}
  .logo b {{ color: var(--accent); }}
  .nav .links {{ margin-left: auto; display: flex; gap: 18px; font-size: 13px; color: #4a4b52; }}
  .nav .links a:hover {{ color: var(--accent); }}
  .btn {{
    display: inline-flex; align-items: center; gap: 8px; border-radius: 5px;
    padding: 11px 16px; font-size: 13px; font-weight: 700; border: 1px solid var(--line);
    background: transparent; cursor: pointer; transition: .15s;
  }}
  .btn:hover {{ border-color: var(--ink); }}
  .btn-primary {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
  .btn-primary:hover {{ background: #e63f1f; border-color: #e63f1f; }}
  .btn-dark {{ background: var(--deep); border-color: var(--deep); color: #fff; }}

  /* hero */
  .hero {{ display: grid; grid-template-columns: 1.15fr .85fr; gap: 44px; padding: 54px 0 46px; align-items: center; }}
  .kicker {{ font-size: 11px; letter-spacing: .22em; text-transform: uppercase; color: var(--accent); font-weight: 700; }}
  h1 {{ font-size: 52px; line-height: 1.02; margin: 16px 0 18px; letter-spacing: -.02em; }}
  h1 span {{ display: block; }}
  .lead {{ font-size: 16px; line-height: 1.55; color: #4a4b52; max-width: 44ch; }}
  .stats {{ display: flex; gap: 26px; margin: 26px 0 26px; }}
  .stat b {{ font-size: 26px; display: block; }}
  .stat span {{ font-size: 10px; letter-spacing: .16em; text-transform: uppercase; color: var(--mute); }}
  .cta {{ display: flex; flex-wrap: wrap; gap: 10px; }}
  .notice {{ margin-top: 16px; font-size: 12px; color: var(--mute); }}

  .coverbox {{ position: relative; }}
  .coverbox::before {{
    content: ""; position: absolute; inset: 18px -18px -18px 18px;
    background: var(--accent); border-radius: 8px; opacity: .22;
  }}
  .coverbox img {{ position: relative; width: 100%; display: block; border-radius: 6px;
    box-shadow: 0 24px 60px rgba(20,21,26,.22); }}

  /* секции */
  section {{ padding: 56px 0; border-top: 1px solid var(--line); }}
  .sec-head {{ display: flex; align-items: baseline; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }}
  h2 {{ font-size: 26px; margin: 0; letter-spacing: -.01em; }}
  .sec-head p {{ margin: 0; color: var(--mute); font-size: 13px; }}

  /* просмотрщик */
  .reader {{ border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--paper-2); }}
  .rbar {{ display: flex; align-items: center; gap: 8px; padding: 10px 12px; background: #fff;
    border-bottom: 1px solid var(--line); flex-wrap: wrap; }}
  .rbtn {{ border: 1px solid var(--line); background: #fff; border-radius: 5px; padding: 9px 13px;
    font-size: 13px; font-weight: 700; cursor: pointer; font-family: inherit; color: var(--ink); }}
  .rbtn:hover {{ border-color: var(--ink); }}
  .rbtn.wide {{ padding: 9px 14px; }}
  .rbtn.accent {{ background: var(--accent); border-color: var(--accent); color: #fff; }}
  .rbtn.accent:hover {{ background: #e63f1f; border-color: #e63f1f; }}
  .rlabel {{ font-size: 12px; font-weight: 700; letter-spacing: .1em; color: var(--mute);
    min-width: 66px; text-align: center; }}
  .rsel {{ margin-left: auto; border: 1px solid var(--line); border-radius: 5px; padding: 9px 8px;
    font-family: inherit; font-size: 12px; background: #fff; color: var(--ink); max-width: 190px; }}
  .rstage {{ display: flex; justify-content: center; padding: 22px 16px; min-height: 420px;
    cursor: zoom-in; }}
  .rstage img {{ max-height: 74vh; max-width: 100%; width: auto; height: auto; display: block;
    box-shadow: 0 14px 36px rgba(20,21,26,.16); background: #fff; }}
  .rhint {{ font-size: 11.5px; color: var(--mute); padding: 0 14px 14px; text-align: center; }}

  /* главы */
  .chaps {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 0 30px; }}
  .chap {{ display: flex; align-items: center; gap: 14px; padding: 13px 0; border-bottom: 1px solid var(--line); font-size: 14px; }}
  .chap:hover .cname {{ color: var(--accent); }}
  .cnum {{ font-size: 11px; font-weight: 700; color: var(--accent); width: 20px; }}
  .cname {{ flex: 1; }}
  .cpage {{ font-size: 11px; color: var(--mute); }}

  /* галерея */
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(168px, 1fr)); gap: 16px; }}
  .thumb {{ display: block; background: #fff; border: 1px solid var(--line); border-radius: 6px;
    overflow: hidden; transition: .16s; }}
  .thumb:hover {{ transform: translateY(-3px); box-shadow: 0 14px 30px rgba(20,21,26,.14); border-color: #bdb6a8; }}
  .thumb img {{ width: 100%; display: block; aspect-ratio: 210/297; object-fit: cover; }}
  .meta {{ display: flex; align-items: center; gap: 8px; padding: 8px 10px; border-top: 1px solid #eee8dc; }}
  .pg {{ font-size: 10px; font-weight: 700; color: var(--accent); }}
  .sub {{ font-size: 10px; color: var(--mute); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}

  /* комплект */
  .files {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; }}
  .file {{ border: 1px solid var(--line); border-radius: 8px; padding: 18px; background: var(--paper-2);
    display: flex; flex-direction: column; gap: 6px; transition: .15s; }}
  .file:hover {{ border-color: var(--ink); }}
  .file .ft {{ font-weight: 700; font-size: 14px; }}
  .file .fd {{ font-size: 12px; color: #4a4b52; line-height: 1.5; }}
  .file .fs {{ font-size: 10px; letter-spacing: .12em; text-transform: uppercase; color: var(--mute); margin-top: auto; padding-top: 12px; }}
  .dl {{ color: var(--accent); font-weight: 700; }}

  /* футер */
  footer {{ background: var(--deep); color: #fff; padding: 45px 0; margin-top: 20px; }}
  footer .wrap {{ display: flex; flex-wrap: wrap; gap: 20px; align-items: center; justify-content: space-between; }}
  footer h3 {{ margin: 0; font-size: 22px; }}
  footer p {{ margin: 6px 0 0; color: rgba(255,255,255,.66); font-size: 13px; }}

  @media (max-width: 900px) {{
    .hero {{ grid-template-columns: 1fr; gap: 30px; }}
    h1 {{ font-size: 38px; }}
    .chaps {{ grid-template-columns: 1fr; }}
    .nav .links {{ display: none; }}
    .rstage {{ padding: 14px 10px; min-height: 300px; }}
    .rstage img {{ max-height: 60vh; }}
    .rsel {{ display: none; }}
  }}
</style>
</head>
<body>

<header>
  <div class="wrap nav">
    <div class="logo">ПРОМПТ<b>·</b>СТУДИЯ</div>
    <nav class="links">
      <a href="#view">Смотреть PDF</a>
      <a href="#contents">Содержание</a>
      <a href="#pages">Страницы</a>
      <a href="#files">Скачать</a>
    </nav>
    <a class="btn" href="prompt-studio.pdf?download=1" download="Промпт-студия.pdf">Скачать</a>
    <a class="btn btn-primary" href="#view">Смотреть PDF</a>
  </div>
</header>

<main class="wrap">

  <div class="hero">
    <div>
      <div class="kicker">Цифровой продукт · коллекция 01 / 2026</div>
      <h1><span>Промпт-студия:</span><span>120 промптов для контента</span></h1>
      <p class="lead">Готовые брифы для ChatGPT, Claude и Gemini: стратегия, контент-план,
      хуки, посты, видео, сторис, продажи, личный бренд, редактура и рассылки.</p>
      <div class="stats">
        <div class="stat"><b>120</b><span>промптов</span></div>
        <div class="stat"><b>10</b><span>разделов</span></div>
        <div class="stat"><b>59</b><span>страниц</span></div>
        <div class="stat"><b>A4</b><span>формат</span></div>
      </div>
      <div class="cta">
        <a class="btn btn-primary" href="#view">Посмотреть PDF</a>
        <a class="btn btn-dark" href="prompt-studio.pdf?download=1" download="Промпт-студия.pdf">Скачать PDF</a>
        <a class="btn" href="prompt-studio-pack.zip?download=1" download>Весь комплект (.zip)</a>
      </div>
      <div class="notice">Есть вопрос или отзыв — пишите в Telegram: <a class="dl" href="__TG_URL__" target="_blank" rel="noopener">__TG_HANDLE__</a></div>
    </div>
    <div class="coverbox">
      <a href="prompt-studio.pdf" target="_blank"><img src="cover.jpg" alt="Обложка «Промпт-студия»"></a>
    </div>
  </div>

  <section id="view">
    <div class="sec-head">
      <h2>Смотреть PDF</h2>
      <p>листайте прямо здесь · <a class="dl" href="viewer.html">открыть на весь экран</a></p>
    </div>
    <div class="reader">
      <div class="rbar">
        <button class="rbtn" id="prev" aria-label="Назад">←</button>
        <span class="rlabel" id="rlabel">01 / 59</span>
        <button class="rbtn" id="next" aria-label="Вперёд">→</button>
        <select id="jump" class="rsel" aria-label="Перейти к странице"></select>
        <a class="rbtn wide" id="full" href="hd/01.jpg" target="_blank" rel="noopener">Открыть крупно</a>
        <a class="rbtn wide" href="viewer.html">Во весь экран</a>
        <a class="rbtn wide accent" href="prompt-studio.pdf?download=1" download="Промпт-студия.pdf">Скачать PDF</a>
      </div>
      <div class="rstage" id="rstage">
        <img id="rpage" src="pages/01.jpg" alt="Страница 1">
      </div>
      <div class="rhint">Клик по странице — следующая. Работают клавиши ← и →. <a class="dl" href="prompt-studio.pdf" target="_blank">Открыть сам PDF в новой вкладке</a></div>
    </div>
  </section>

  <section id="contents">
    <div class="sec-head">
      <h2>Содержание</h2>
      <p>10 разделов · переход сразу на страницу</p>
    </div>
    <div class="chaps">
      <a class="chap" href="hd/02.jpg" target="_blank"><span class="cnum">00</span><span class="cname">Введение и правила</span><span class="cpage">стр. 2</span></a>
      {chapters_html}
      <a class="chap" href="hd/58.jpg" target="_blank"><span class="cnum">11</span><span class="cname">Финал: чек-лист на неделю</span><span class="cpage">стр. 58</span></a>
      <a class="chap" href="hd/59.jpg" target="_blank"><span class="cnum">12</span><span class="cname">Спасибо и отзывы в Telegram</span><span class="cpage">стр. 59</span></a>
    </div>
  </section>

  <section id="pages">
    <div class="sec-head">
      <h2>Все страницы</h2>
      <p>клик по миниатюре открывает этот разворот в PDF</p>
    </div>
    <div class="grid">
      {''.join(cards)}
    </div>
  </section>

  <section id="files">
    <div class="sec-head">
      <h2>Комплект для продажи</h2>
      <p>всё, что нужно для карточки товара</p>
    </div>
    <div class="files">
      <a class="file" href="prompt-studio.pdf?download=1" download="Промпт-студия.pdf">
        <span class="ft">Основной продукт</span>
        <span class="fd">PDF, 59 страниц A4, шрифты встроены, готов к печати и работе с экрана.</span>
        <span class="fs">PDF · 372 КБ · <span class="dl">Скачать</span></span>
      </a>
      <a class="file" href="__TG_URL__" target="_blank" rel="noopener">
        <span class="ft">Написать автору</span>
        <span class="fd">__TG_HANDLE__ — отзывы, вопросы и разборы. Читаю всё лично.</span>
        <span class="fs">TELEGRAM · <span class="dl">Написать</span></span>
      </a>
      <a class="file" href="__TG_CHANNEL_URL__" target="_blank" rel="noopener">
        <span class="ft">Канал с отзывами</span>
        <span class="fd">__TG_CHANNEL__ — публикую отзывы покупателей, разборы и обновления коллекции.</span>
        <span class="fs">TELEGRAM · <span class="dl">Подписаться</span></span>
      </a>
      <a class="file" href="cover-store.pdf?download=1" download="Обложка.pdf">
        <span class="ft">Обложка для магазина</span>
        <span class="fd">1400 × 2000, тёмный фон, акцентный коралловый элемент.</span>
        <span class="fs">PDF · <span class="dl">Скачать</span></span>
      </a>
      <a class="file" href="description.md?download=1" download="Описание-товара.md">
        <span class="ft">Описание товара</span>
        <span class="fd">Заголовки, полное описание, УТП, FAQ, цена и идеи запуска.</span>
        <span class="fs">MARKDOWN · <span class="dl">Открыть</span></span>
      </a>
      <a class="file" href="prompt-studio-pack.zip?download=1" download>
        <span class="ft">Весь комплект</span>
        <span class="fd">PDF + обложка + описание товара + QR в одном архиве.</span>
        <span class="fs">ZIP · <span class="dl">Скачать</span></span>
      </a>
    </div>
  </section>

</main>

<footer>
  <div class="wrap">
    <div>
      <h3>Спасибо, что взяли</h3>
      <p>Отзыв — в личку __TG_HANDLE__, публикации — в канале __TG_CHANNEL__</p>
    </div>
    <a class="btn btn-primary" href="prompt-studio.pdf?download=1" download="Промпт-студия.pdf">Скачать PDF</a>
  </div>
</footer>

__SCRIPT_PLACEHOLDER__
</body>
</html>
"""
    script = (READER_SCRIPT
              .replace("__TOTAL__", str(len(thumbs)))
              .replace("__TITLES__", titles_js))
    return html_out.replace("__SCRIPT_PLACEHOLDER__", script)




VIEWER_HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Просмотр · Промпт-студия</title>
<style>
  :root { --ink:#14151a; --paper:#f7f4ed; --accent:#ff4d2e; --deep:#1b2340; }
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #101116; color: #fff;
    font-family: 'Manrope', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; }
  .bar { position: fixed; inset: 0 0 auto 0; height: 54px; display: flex; align-items: center;
    gap: 7px; padding: 0 10px; background: rgba(16,17,22,.96); border-bottom: 1px solid rgba(255,255,255,.10); z-index: 10; }
  .bar .brand { font-size: 10px; font-weight: 800; letter-spacing: .16em; margin-right: 6px; white-space: nowrap; }
  .bar .brand b { color: var(--accent); }
  button, select { font-family: inherit; font-size: 12.5px; font-weight: 600; color: #fff;
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.14);
    border-radius: 5px; padding: 8px 11px; cursor: pointer; white-space: nowrap; }
  button:hover, select:hover { background: rgba(255,255,255,.17); }
  button.primary { background: var(--accent); border-color: var(--accent); }
  button.primary:hover { background: #e63f1f; }
  select { max-width: 210px; }
  select option { color: #14151a; background: #fff; }
  .pos { font-size: 12px; letter-spacing: .1em; min-width: 64px; text-align: center; opacity: .72; }
  .spacer { margin-left: auto; }
  .stage { position: absolute; inset: 54px 0 0 0; overflow: auto; display: flex;
    align-items: flex-start; justify-content: center; padding: 18px; }
  .stage img { display: block; background: #fff; box-shadow: 0 20px 60px rgba(0,0,0,.55);
    max-width: 100%; height: auto; cursor: zoom-in; }
  .zone { position: fixed; top: 54px; bottom: 0; width: 14%; z-index: 5; cursor: pointer; opacity: 0;
    transition: opacity .15s; display: flex; align-items: center; justify-content: center;
    font-size: 40px; color: #fff; }
  .zone.left { left: 0; background: linear-gradient(90deg, rgba(0,0,0,.4), transparent); }
  .zone.right { right: 0; background: linear-gradient(270deg, rgba(0,0,0,.4), transparent); }
  .zone:hover { opacity: 1; }
  .hint { position: fixed; bottom: 8px; left: 50%; transform: translateX(-50%); font-size: 11px;
    color: rgba(255,255,255,.40); white-space: nowrap; z-index: 6; }
  body.theater .bar { display: none; }
  body.theater .stage { inset: 0 0 0 0; padding: 0; }
  body.theater .zone { top: 0; }
  body.theater .hint { color: rgba(255,255,255,.30); }
  .exit { position: fixed; top: 12px; right: 14px; z-index: 20; display: none; }
  body.theater .exit { display: block; }
  @media (max-width: 820px) {
    .bar .brand, select, .brand-wrap { display: none; }
  }
</style>
</head>
<body>

<div class="bar">
  <div class="brand">ПРОМПТ<b>·</b>СТУДИЯ</div>
  <button id="prev" title="Предыдущая (←)">←</button>
  <button id="next" title="Следующая (→)">→</button>
  <span class="pos" id="pos">01 / 59</span>
  <select id="jump" title="Выбрать страницу"></select>
  <span class="spacer"></span>
  <button id="zoomout" title="Уменьшить (−)">−</button>
  <button id="zoomin" title="Увеличить (+)">+</button>
  <button id="fit" title="По ширине окна">По ширине</button>
  <button id="real" title="100% (реальный размер)">1:1</button>
  <select id="quality" title="Качество страницы">
    <option value="hd">HD · 2200 px</option>
    <option value="ultra" selected>Максимум · 3000 px</option>
  </select>
  <button id="theater" title="Развернуть во всё окно (F)">⛶ Во весь экран</button>
  <button class="primary" id="download">Скачать PDF</button>
</div>

<div class="exit"><button id="exitbtn">✕ Выйти из полного экрана</button></div>

<div class="stage" id="stage"><img id="page" src="ultra/01.jpg" alt="Страница 1"></div>
<div class="zone left" id="zprev">‹</div>
<div class="zone right" id="znext">›</div>
<div class="hint">← → листать · + / − масштаб · 1:1 реальный размер · F во весь экран · двойной клик — увеличить</div>

<script>
(function () {
  var total = __TOTAL__, cur = 1, zoom = 0, dir = 'ultra';
  var img = document.getElementById('page');
  var stage = document.getElementById('stage');
  var pos = document.getElementById('pos');
  var jump = document.getElementById('jump');
  var qsel = document.getElementById('quality');
  var titles = __TITLES__;
  var srcFor = function (n, d) { return d + '/' + pad(n) + '.jpg'; };

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function applyZoom() {
    if (zoom === 0) { img.style.width = ''; img.style.maxWidth = '100%'; }
    else { img.style.maxWidth = 'none'; img.style.width = Math.round(zoom) + 'px'; }
  }
  function show(n, keepZoom) {
    cur = Math.min(total, Math.max(1, n));
    img.src = srcFor(cur, dir);
    img.alt = 'Страница ' + cur;
    pos.textContent = pad(cur) + ' / ' + total;
    jump.value = String(cur);
    if (!keepZoom) { zoom = 0; applyZoom(); stage.scrollTop = 0; stage.scrollLeft = 0; }
    try { history.replaceState(null, '', '#page' + cur); } catch (e) {}
  }
  function zoomTo(px) { zoom = px; applyZoom(); }

  for (var i = 1; i <= total; i++) {
    var o = document.createElement('option');
    o.value = String(i);
    o.textContent = pad(i) + (titles[i] ? ' · ' + titles[i] : '');
    jump.appendChild(o);
  }
  document.getElementById('prev').onclick = function () { show(cur - 1); };
  document.getElementById('next').onclick = function () { show(cur + 1); };
  document.getElementById('zprev').onclick = function () { show(cur - 1); };
  document.getElementById('znext').onclick = function () { show(cur + 1); };
  jump.onchange = function () { show(parseInt(jump.value, 10) || 1); };
  qsel.onchange = function () { dir = qsel.value; show(cur, true); };

  document.getElementById('zoomin').onclick = function () {
    zoomTo(zoom === 0 ? img.naturalWidth : zoom * 1.35);
  };
  document.getElementById('zoomout').onclick = function () {
    var base = zoom === 0 ? img.naturalWidth : zoom;
    var next = base / 1.35;
    zoomTo(next < 500 ? 0 : next);
  };
  document.getElementById('fit').onclick = function () { zoomTo(0); };
  document.getElementById('real').onclick = function () { zoomTo(img.naturalWidth); };

  img.ondblclick = function () {
    if (zoom === 0) { zoomTo(img.naturalWidth); } else { zoomTo(0); }
  };
  img.onclick = function () { if (zoom === 0) show(cur + 1); };

  // «Во весь экран» без Fullscreen API — разворот на всё окно.
  // Работает в iframe, где requestFullscreen заблокирован.
  function setTheater(on) {
    document.body.classList.toggle('theater', on);
    zoomTo(0);
    window.scrollTo(0, 0);
  }
  document.getElementById('theater').onclick = function () { setTheater(true); };
  document.getElementById('exitbtn').onclick = function () { setTheater(false); };

  document.getElementById('download').onclick = function () {
    location.href = 'prompt-studio.pdf?download=1';
  };

  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') { e.preventDefault(); show(cur + 1); }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); show(cur - 1); }
    if (e.key === '+' || e.key === '=') document.getElementById('zoomin').click();
    if (e.key === '-') document.getElementById('zoomout').click();
    if (e.key === 'f' || e.key === 'F') setTheater(!document.body.classList.contains('theater'));
    if (e.key === 'Escape') setTheater(false);
    if (e.key === 'Home') show(1);
    if (e.key === 'End') show(total);
    if (e.key === '0') zoomTo(0);
    if (e.key === '1') zoomTo(img.naturalWidth);
  });

  var m = /^#page(\\d+)$/.exec(location.hash);
  show(m ? parseInt(m[1], 10) : 1);
})();
</script>
</body>
</html>
"""
READER_SCRIPT = """
<script>
(function () {
  var total = __TOTAL__, cur = 1;
  var img = document.getElementById('rpage');
  var label = document.getElementById('rlabel');
  var jump = document.getElementById('jump');
  var full = document.getElementById('full');
  var titles = __TITLES__;
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function show(n) {
    cur = Math.min(total, Math.max(1, n));
    img.src = 'hd/' + pad(cur) + '.jpg';
    img.alt = 'Страница ' + cur;
    label.textContent = pad(cur) + ' / ' + total;
    full.href = 'hd/' + pad(cur) + '.jpg';
    full.textContent = 'Стр. ' + cur + ' крупно';
    jump.value = String(cur);
    try { history.replaceState(null, '', '#page' + cur); } catch (e) {}
  }
  for (var i = 1; i <= total; i++) {
    var o = document.createElement('option');
    o.value = String(i);
    o.textContent = pad(i) + (titles[i] ? ' · ' + titles[i] : '');
    jump.appendChild(o);
  }
  document.getElementById('prev').onclick = function () { show(cur - 1); };
  document.getElementById('next').onclick = function () { show(cur + 1); };
  jump.onchange = function () { show(parseInt(jump.value, 10) || 1); };
  document.getElementById('rstage').onclick = function () { show(cur + 1); };
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') show(cur + 1);
    if (e.key === 'ArrowLeft') show(cur - 1);
  });
  var m = /^#page(\\d+)$/.exec(location.hash);
  show(m ? parseInt(m[1], 10) : 1);
})();
</script>
"""


def main():
    prepare()
    thumbs = render_pages()
    index = build_html(thumbs)
    titles = {str(n): (PAGE_TITLES.get(n) or page_label(n)) for n in range(1, len(thumbs) + 1)}
    viewer = (VIEWER_HTML
              .replace("__TOTAL__", str(len(thumbs)))
              .replace("__TITLES__", json.dumps(titles, ensure_ascii=False)))
    index = (index.replace("__TG_CHANNEL_URL__", TELEGRAM_CHANNEL_URL)
                  .replace("__TG_CHANNEL__", TELEGRAM_CHANNEL)
                  .replace("__TG_HANDLE__", TELEGRAM_HANDLE)
                  .replace("__TG_URL__", TELEGRAM_URL))
    with open(os.path.join(PUB, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    with open(os.path.join(PUB, "viewer.html"), "w", encoding="utf-8") as f:
        f.write(viewer)
    print("viewer ready:", PUB, "pages:", len(thumbs))


if __name__ == "__main__":
    main()
