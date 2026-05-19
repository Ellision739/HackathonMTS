from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.formatters.track import (
    format_empty_track,
    format_step,
    format_track_header,
)
from bot.keyboards.inline import step_feedback_keyboard, track_nav_keyboard
from bot.schemas import TrackResponse
from bot.storage import get_track, save_track

router = Router()


async def send_track_to_user(
    message: Message, user_id: int, track: TrackResponse
) -> None:
    save_track(user_id, track)

    await message.answer(
        format_track_header(track),
        parse_mode="HTML",
        disable_web_page_preview=True,
        reply_markup=track_nav_keyboard(bool(track.steps)),
    )

    if not track.steps:
        await message.answer(
            format_empty_track(),
            parse_mode="HTML",
            reply_markup=track_nav_keyboard(False),
        )
        return

    for step in track.steps:
        await message.answer(
            format_step(step),
            parse_mode="HTML",
            disable_web_page_preview=False,
            reply_markup=step_feedback_keyboard(step.step_number),
        )


@router.message(Command("track"))
async def cmd_track(message: Message) -> None:
    track = get_track(message.from_user.id)
    if not track:
        await message.answer(
            "У вас ещё нет сохранённого маршрута. Пройдите опрос: /survey",
            parse_mode="HTML",
        )
        return
    await send_track_to_user(message, message.from_user.id, track)


@router.callback_query(F.data == "track:show")
async def cb_show_track(callback: CallbackQuery) -> None:
    await callback.answer()
    track = get_track(callback.from_user.id)
    if not track:
        if callback.message:
            await callback.message.answer("Маршрут не найден. Пройдите /survey")
        return
    if callback.message:
        await send_track_to_user(callback.message, callback.from_user.id, track)
