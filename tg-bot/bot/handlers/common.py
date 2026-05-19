from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.handlers.survey import start_survey

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "<b>👋 Привет! Я Progressors — твой ИИ-навигатор в обучении.</b>\n\n"
        "Помогу собрать персональный маршрут из бесплатных русскоязычных материалов: "
        "курсов, видео, статей и лекций.\n\n"
        "Сначала задам несколько вопросов о целях и уровне, "
        "затем отправлю данные на сервер и покажу пошаговый трек.\n\n"
        "Команды:\n"
        "/survey — начать опрос\n"
        "/track — показать сохранённый маршрут\n"
        "/demo — демо-маршрут без сервера\n"
        "/help — справка",
        parse_mode="HTML",
    )
    await start_survey(message, state)


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "<b>Справка</b>\n\n"
        "• <b>/survey</b> — пройти опрос и получить маршрут\n"
        "• <b>/track</b> — снова показать последний маршрут\n"
        "• <b>/demo</b> — демо-маршрут (если бэкенд недоступен)\n"
        "• Шаг 7 — <b>мотивация</b>: уходит на сервер, влияет на акцент ИИ (карьера / хобби / учёба)\n"
        "• Под каждым шагом есть кнопки обратной связи: "
        "пройдено, сложно, просто, новый маршрут\n\n"
        "Бот передаёт ответы на FastAPI-бэкенд и отображает результат.",
        parse_mode="HTML",
    )
