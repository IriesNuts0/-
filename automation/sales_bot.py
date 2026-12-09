# -*- coding: utf-8 -*-
"""
Telegram-бот для продажи «Промпт-студии» с автовыдачей PDF после оплаты.

Как работает:
  1. Покупатель нажимает «Купить» → бот создаёт платёжную ссылку.
  2. Платёжный сервис (Prodamus / Robokassa / ЮKassa) присылает вебхук «оплачено».
  3. Бот проверяет подпись, отправляет PDF и уведомляет владельца.

Запуск:
  pip install aiogram==3.* aiohttp
  export BOT_TOKEN="..."
  export PAYMENT_PROVIDER="robokassa"      # robokassa | prodamus | demo
  export PAYMENT_LINK="https://..."        # готовая платёжная ссылка (для старта)
  export OWNER_ID="123456789"              # ваш Telegram ID
  python automation/sales_bot.py

Для старта без платёжной интеграции используйте PAYMENT_PROVIDER=demo —
бот выдаст ссылку-заглушку, а файл вы отправите вручную командой /give <user_id>.
"""

import asyncio
import hashlib
import hmac
import json
import logging
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from aiohttp import web

# --------------------------------------------------------------------------
# настройки
# --------------------------------------------------------------------------
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))
PAYMENT_PROVIDER = os.getenv("PAYMENT_PROVIDER", "demo")
PAYMENT_LINK = os.getenv("PAYMENT_LINK", "https://t.me/wxdref")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-me")

CHANNEL_URL = os.getenv("CHANNEL_URL", "https://t.me/refenshare")
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://t.me/wxdref")

PRICE_RUB = int(os.getenv("PRICE_RUB", "990"))
PRODUCT_NAME = "Промпт-студия — 120 промптов для контента"
PDF_PATH = Path(os.getenv("PDF_PATH", "Промпт-студия.pdf"))

WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8081"))

# id заказов: order_id -> telegram user_id (в проде — база данных)
ORDERS: dict[str, int] = {}
# кто уже получил файл, чтобы не дублировать выдачу
DELIVERED: set[int] = set()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sales-bot")

bot = Bot(token=BOT_TOKEN) if BOT_TOKEN else None
dp = Dispatcher()


# --------------------------------------------------------------------------
# клавиатуры
# --------------------------------------------------------------------------
def main_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"Купить за {PRICE_RUB} ₽", callback_data="buy")],
            [InlineKeyboardButton(text="Что внутри?", callback_data="about")],
            [InlineKeyboardButton(text="Канал с отзывами", url=CHANNEL_URL)],
        ]
    )


def pay_kb(url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Перейти к оплате", url=url)],
            [InlineKeyboardButton(text="Уже оплатил", callback_data="paid")],
            [InlineKeyboardButton(text="Написать автору", url=SUPPORT_URL)],
        ]
    )


# --------------------------------------------------------------------------
# хэндлеры
# --------------------------------------------------------------------------
@dp.message(CommandStart())
async def cmd_start(message: Message):
    text = (
        "Привет! Это «Промпт-студия» — 120 готовых промптов для контента.\n\n"
        "Внутри: стратегия, контент-план, хуки, посты, видео, сторис, "
        "продажи, личный бренд, редактура и рассылки.\n"
        f"PDF на 59 страниц · {PRICE_RUB} ₽ · доступ навсегда."
    )
    await message.answer(text, reply_markup=main_kb())


@dp.callback_query(F.data == "about")
async def about(cb: CallbackQuery):
    text = (
        "Что внутри:\n\n"
        "· 10 разделов по 12 промптов — от стратегии до email\n"
        "· у каждого промпта: сложность, время, поле «что подставить» и совет\n"
        "· «папка бренда»: 13 строк контекста для точных ответов модели\n"
        "· чек-лист на первую неделю и банк личных промптов\n\n"
        "Работает с ChatGPT, Claude, Gemini, DeepSeek — без настройки.\n"
        f"Формат: PDF, A4, 59 страниц. Цена: {PRICE_RUB} ₽."
    )
    await cb.message.answer(text, reply_markup=main_kb())
    await cb.answer()


@dp.callback_query(F.data == "buy")
async def buy(cb: CallbackQuery):
    user_id = cb.from_user.id
    order_id = f"{user_id}-{len(ORDERS) + 1}"
    ORDERS[order_id] = user_id

    link = build_payment_link(order_id, user_id)
    log.info("заказ %s создан для %s", order_id, user_id)

    await cb.message.answer(
        f"Оплата {PRICE_RUB} ₽ — картой или через СБП.\n\n"
        "После оплаты файл придёт сюда автоматически, обычно в течение минуты.\n"
        f"Номер заказа: {order_id}",
        reply_markup=pay_kb(link),
    )
    await cb.answer()


def build_payment_link(order_id: str, user_id: int) -> str:
    """Собирает ссылку на оплату под конкретного покупателя."""
    if PAYMENT_PROVIDER == "robokassa":
        # Robokassa: платёжная ссылка с параметром InvId / уникальным order_id.
        # Точный шаблон зависит от тарифа — сверьтесь в личном кабинете.
        base = os.getenv("ROBOKASSA_LINK", "https://auth.robokassa.ru/Merchant/Index.aspx")
        return (
            f"{base}?MerchantLogin={os.getenv('ROBOKASSA_LOGIN', '')}"
            f"&OutSum={PRICE_RUB}&InvId=0"
            f"&Description={PRODUCT_NAME}&Culture=ru"
            f"&shp_order={order_id}&shp_tg={user_id}"
        )
    if PAYMENT_PROVIDER == "prodamus":
        base = os.getenv("PRODAMUS_LINK", "https://pay.prodamus.ru/")
        return f"{base}?order_id={order_id}&tg={user_id}"
    # demo: просто ссылка на указанный адрес
    return PAYMENT_LINK


@dp.callback_query(F.data == "paid")
async def paid_click(cb: CallbackQuery):
    await cb.message.answer(
        "Спасибо! Если оплата прошла — файл придёт автоматически в течение минуты.\n"
        "Если что-то не пришло, напишите автору, разберёмся вручную.",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="Написать автору", url=SUPPORT_URL)]]
        ),
    )
    if OWNER_ID:
        await bot.send_message(
            OWNER_ID,
            f"⚠️ {cb.from_user.full_name} (@{cb.from_user.username or '—'}) "
            f"нажал «Уже оплатил». Проверьте платёж.",
        )
    await cb.answer()


@dp.message(Command("give"))
async def give_manual(message: Message):
    """Ручная выдача: /give 123456789 — для первых продаж без интеграции."""
    if message.from_user.id != OWNER_ID:
        await message.answer("Команда только для владельца бота.")
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer("Использование: /give <telegram_user_id>")
        return
    target = int(parts[1])
    await deliver(target, order_id="manual")
    await message.answer(f"Файл отправлен пользователю {target}.")


async def deliver(user_id: int, order_id: str):
    """Отправляет PDF покупателю и уведомляет владельца."""
    if not PDF_PATH.exists():
        log.error("файл не найден: %s", PDF_PATH)
        if OWNER_ID:
            await bot.send_message(OWNER_ID, f"❌ Файл не найден: {PDF_PATH}")
        return

    if user_id in DELIVERED:
        log.info("повторная выдача %s — пропускаем", user_id)
        return

    await bot.send_document(
        user_id,
        FSInputFile(str(PDF_PATH), filename="Промпт-студия.pdf"),
        caption=(
            "Готово! Ваш гайд «Промпт-студия» 📚\n\n"
            "Начните с раздела «Введение» — там формула промпта и папка бренда.\n"
            "На последней странице — куда прислать отзыв и где смотреть новые разборы."
        ),
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="Канал с отзывами", url=CHANNEL_URL)]]
        ),
    )
    DELIVERED.add(user_id)

    if OWNER_ID:
        await bot.send_message(
            OWNER_ID,
            f"💰 Оплата получена\nЗаказ: {order_id}\nПокупатель: {user_id}\n"
            f"Файл отправлен автоматически.",
        )
    log.info("файл выдан %s (заказ %s)", user_id, order_id)


# --------------------------------------------------------------------------
# вебхук от платёжного сервиса
# --------------------------------------------------------------------------
async def handle_webhook(request: web.Request) -> web.Response:
    """Принимает уведомление об оплате и запускает выдачу файла."""
    data = dict(await request.post())
    log.info("вебхук: %s", data)

    # 1) проверка подписи
    if not verify_signature(data):
        log.warning("неверная подпись вебхука")
        return web.Response(status=403, text="bad signature")

    # 2) достаём покупателя
    user_id = None
    order_id = None
    for key in ("shp_tg", "tg", "user_id", "custom"):
        if key in data and str(data[key]).isdigit():
            user_id = int(data[key])
            break
    for key in ("shp_order", "order_id", "InvId"):
        if key in data:
            order_id = str(data[key])
            break

    if user_id is None and order_id and order_id in ORDERS:
        user_id = ORDERS[order_id]

    if user_id is None:
        log.error("не удалось определить покупателя: %s", data)
        return web.Response(status=200, text="OK")  # не спамим повторными вебхуками

    # 3) выдаём файл
    try:
        await deliver(user_id, order_id or "webhook")
    except Exception as exc:  # noqa: BLE001
        log.exception("ошибка выдачи: %s", exc)
        return web.Response(status=500, text="delivery failed")

    return web.Response(status=200, text="OK")


def verify_signature(data: dict) -> bool:
    """Проверка подписи. Для боевого режима сверяйтесь с документацией сервиса."""
    if PAYMENT_PROVIDER == "demo":
        return True
    signature = data.get("SignatureValue") or data.get("sign") or data.get("signature")
    if not signature:
        log.warning("подпись отсутствует")
        return False
    # Robokassa: MD5 от "OutSum:InvId:Пароль2:shp_*"
    out_sum = data.get("OutSum", "")
    inv_id = data.get("InvId", "")
    password2 = os.getenv("ROBOKASSA_PASSWORD2", "")
    if password2:
        base = f"{out_sum}:{inv_id}:{password2}"
        expected = hashlib.md5(base.encode()).hexdigest().upper()
        if hmac.compare_digest(expected, str(signature).upper()):
            return True
    # Prodamus и другие — добавьте свою схему проверки
    return False


async def start_webhook():
    app = web.Application()
    app.router.add_post("/payment/webhook", handle_webhook)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", WEBHOOK_PORT)
    await site.start()
    log.info("вебхук слушает 0.0.0.0:%s/payment/webhook", WEBHOOK_PORT)


# --------------------------------------------------------------------------
# запуск
# --------------------------------------------------------------------------
async def main():
    if not BOT_TOKEN:
        print("Укажите BOT_TOKEN: export BOT_TOKEN='...'")
        return
    await start_webhook()
    print("Бот запущен. Вебхук: /payment/webhook")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
