from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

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


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "<b>Как пользоваться ботом</b>\n\n"
        "1) Нажмите <b>/survey</b> и пройдите короткий опрос.\n"
        "2) Подтвердите профиль — бот сформирует маршрут.\n"
        "3) В карточке маршрута листайте шаги стрелками ⬅️➡️.\n"
        "4) Оценивайте шаги кнопками, чтобы маршрут адаптировался под вас.\n\n"
        "<b>Команды</b>\n"
        "/survey — новый опрос\n"
        "/track — открыть последний маршрут\n"
        "/help — подсказка по интерфейсу",
        parse_mode="HTML",
    )
