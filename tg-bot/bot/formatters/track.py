"""Форматирование маршрута для Telegram (HTML)."""

from html import escape

from bot.schemas import Material, TrackResponse, TrackStep


def _e(text: str) -> str:
    return escape(text)


def format_profile_summary(data: dict) -> str:
    return (
        "<b>📋 Ваш профиль</b>\n\n"
        f"🎯 <b>Цель:</b> {_e(data['goal'])}\n"
        f"📂 <b>Сфера:</b> {_e(data['sphere'])}\n"
        f"📊 <b>Уровень:</b> {_e(data['current_level'])}\n"
        f"🛠 <b>Навыки:</b> {_e(data['skills'])}\n"
        f"📺 <b>Формат:</b> {_e(data['preferred_format'])}\n"
        f"⏱ <b>Часов в неделю:</b> {data['hours_per_week']}\n"
        f"🔥 <b>Мотивация:</b> {_e(data['motivation'])}\n"
        "<i>(влияет на акцент маршрута: карьера / хобби / учёба)</i>\n\n"
        "Всё верно? Нажмите «Отправить», чтобы получить маршрут."
    )


def format_track_header(track: TrackResponse) -> str:
    steps_count = len(track.steps)
    return (
        f"<b>🗺 {_e(track.track_title)}</b>\n\n"
        f"{_e(track.track_description)}\n\n"
        f"<i>Шагов в маршруте: {steps_count}</i>"
    )


def format_material(m: Material, index: int) -> str:
    return (
        f"  <b>{index}. {_e(m.title)}</b>\n"
        f"  🔗 <a href=\"{m.url}\">{_e(m.source)}</a> · ⏱ {_e(m.duration)}\n"
        f"  <i>{_e(m.description)}</i>"
    )


def format_step(step: TrackStep) -> str:
    materials_block = "\n".join(
        format_material(m, i) for i, m in enumerate(step.materials, start=1)
    )
    if not materials_block:
        materials_block = "  <i>Материалы появятся после генерации маршрута на сервере.</i>"

    return (
        f"<b>Шаг {step.step_number} из {step.total_steps}</b>\n"
        f"<b>📌 {_e(step.title)}</b>\n\n"
        f"🎓 <b>Навык:</b> {_e(step.skill)}\n"
        f"💡 <b>Зачем:</b> {_e(step.why_needed)}\n"
        f"💼 <b>Карьера:</b> {_e(step.career_impact)}\n\n"
        f"<b>📚 Материалы:</b>\n{materials_block}\n\n"
        f"✅ <b>Критерий завершения:</b> {_e(step.completion_criteria)}"
    )


def format_empty_track() -> str:
    return (
        "<b>⏳ Маршрут в процессе генерации</b>\n\n"
        "Сервер принял ваш профиль. Когда ИИ-модуль на бэкенде будет готов, "
        "здесь появятся пошаговые материалы.\n\n"
        "Пока можно нажать «Показать маршрут снова» после обновления бэкенда "
        "или пройти опрос заново."
    )
