"""Telegram-бот (aiogram 3, long polling): python -m bot.main"""
import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from rag.config import HISTORY_MESSAGES, TELEGRAM_BOT_TOKEN
from rag.embeddings import embed_query
from rag.pipeline import answer

from . import db

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("bot")

dp = Dispatcher()
gen_slot = asyncio.Semaphore(1)  # GigaChat Freemium: один поток генерации

WELCOME = (
    "Привет! Я ИИ-ассистент по проектной деятельности.\n"
    "Отвечаю на основе базы знаний: Scrum, Agile, Kanban, DevOps, ГОСТы, ТЗ и т.д.\n\n"
    "Примеры вопросов:\n"
    "• Как правильно составить ТЗ?\n"
    "• Какие этапы у Scrum?\n"
    "• Что такое Definition of Done?\n\n"
    "/reset — очистить контекст диалога"
)


def _feedback_kb(message_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👍", callback_data=f"fb:1:{message_id}"),
                InlineKeyboardButton(text="👎", callback_data=f"fb:0:{message_id}"),
            ]
        ]
    )


@dp.message(CommandStart())
@dp.message(Command("help"))
async def cmd_start(m: Message):
    await m.answer(WELCOME)


@dp.message(Command("reset"))
async def cmd_reset(m: Message):
    db.clear_history(m.chat.id)
    await m.answer("Контекст диалога очищен.")


@dp.message(F.text)
async def on_question(m: Message):
    await m.bot.send_chat_action(m.chat.id, "typing")
    history = db.get_history(m.chat.id, HISTORY_MESSAGES)
    try:
        async with gen_slot:
            res = await asyncio.to_thread(answer, m.text, history)
    except Exception:
        log.exception("Ошибка при ответе")
        await m.answer("Что-то пошло не так. Попробуйте ещё раз чуть позже.")
        return

    db.add_message(m.chat.id, "user", m.text)
    msg_id = db.add_message(m.chat.id, "assistant", res["answer"])

    text = res["answer"]
    if res["sources"]:
        text += "\n\nИсточники:\n" + "\n".join(res["sources"])
    await m.answer(text[:4096], reply_markup=_feedback_kb(msg_id))


@dp.callback_query(F.data.startswith("fb:"))
async def on_feedback(cb: CallbackQuery):
    _, value, msg_id = cb.data.split(":")
    db.save_feedback(int(msg_id), cb.message.chat.id, int(value))
    await cb.answer("Спасибо за оценку!")
    await cb.message.edit_reply_markup(reply_markup=None)


async def main():
    if not TELEGRAM_BOT_TOKEN:
        raise SystemExit("Не задан TELEGRAM_BOT_TOKEN в .env")
    db.init()
    log.info("Загружаю модель эмбеддингов...")
    await asyncio.to_thread(embed_query, "прогрев")
    bot = Bot(TELEGRAM_BOT_TOKEN)
    log.info("Бот запущен")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
