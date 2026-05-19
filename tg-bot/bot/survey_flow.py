"""Один активный вопрос опроса: старые сообщения удаляются."""

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.types import Message


async def _delete_message(bot: Bot, chat_id: int, message_id: int | None) -> None:
    if not message_id:
        return
    try:
        await bot.delete_message(chat_id, message_id)
    except TelegramBadRequest:
        pass


async def show_survey_step(
    bot: Bot,
    chat_id: int,
    state: FSMContext,
    text: str,
    *,
    reply_markup=None,
    user_answer: Message | None = None,
    bot_question: Message | None = None,
) -> Message:
    """
    Удаляет предыдущий вопрос бота, ответ пользователя (если текст)
    и показывает следующий шаг одним новым сообщением.
    """
    data = await state.get_data()
    prev_id = data.get("survey_msg_id")
    question_id = bot_question.message_id if bot_question else None
    await _delete_message(bot, chat_id, prev_id)
    if question_id and question_id != prev_id:
        await _delete_message(bot, chat_id, question_id)
    if user_answer:
        await _delete_message(bot, chat_id, user_answer.message_id)

    sent = await bot.send_message(
        chat_id,
        text,
        parse_mode="HTML",
        reply_markup=reply_markup,
    )
    await state.update_data(survey_msg_id=sent.message_id)
    return sent


async def clear_survey_message(bot: Bot, chat_id: int, state: FSMContext) -> None:
    data = await state.get_data()
    await _delete_message(bot, chat_id, data.get("survey_msg_id"))
    await state.update_data(survey_msg_id=None)
