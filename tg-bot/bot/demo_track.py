"""Локальная демо-заглушка маршрута (без бэкенда / для жюри)."""

from bot.schemas import Material, TrackResponse, TrackStep, UserProfileRequest


def build_demo_track(profile: UserProfileRequest) -> TrackResponse:
    goal = profile.goal
    sphere = profile.sphere
    motivation = profile.motivation

    return TrackResponse(
        track_title="Демо-маршрут обучения",
        track_description=(
            f"Собрали пример персонального плана под цель «{goal}».\n"
            f"Направление: {sphere}. Мотивация: {motivation}.\n\n"
            "Это демонстрационный маршрут: он показывает логику шагов, "
            "формат материалов и навигацию по этапам."
        ),
        steps=[
            TrackStep(
                step_number=1,
                total_steps=3,
                title="Старт и терминология",
                skill=f"Базовые понятия в области «{sphere}»",
                why_needed="Без общего словаря сложно понимать курсы и задачи на следующих этапах.",
                career_impact="Фундамент упоминается в большинстве вакансий начального уровня.",
                materials=[
                    Material(
                        title="Вводный курс Python (Stepik)",
                        url="https://stepik.org/course/67",
                        source="Stepik",
                        duration="~4 ч",
                        description="Бесплатный курс для закрепления основ (подставьте свою сферу в проде).",
                    ),
                ],
                completion_criteria="Пройти первые 2 модуля и записать 5 новых терминов.",
            ),
            TrackStep(
                step_number=2,
                total_steps=3,
                title="Практика под ваш формат",
                skill="Применение знаний в учебных задачах",
                why_needed=f"Формат «{profile.preferred_format}» учтён — на этом этапе закрепляем теорию.",
                career_impact="Практические задания в портфолио повышают шансы на стажировку.",
                materials=[
                    Material(
                        title="Подборка видео (YouTube)",
                        url="https://www.youtube.com/results?search_query=обучение+практика",
                        source="YouTube",
                        duration="~2 ч",
                        description="Пример видео-материала; в продакшене подберёт RAG.",
                    ),
                ],
                completion_criteria="Выполнить одно мини-задание и отметить шаг «Пройдено».",
            ),
            TrackStep(
                step_number=3,
                total_steps=3,
                title="Мини-проект и итог",
                skill="Сборка результата под вашу цель",
                why_needed=f"Цель «{goal}» ближе, когда есть законченный маленький проект.",
                career_impact=(
                    "При мотивации «{mot}» акцент на карьерных шагах; "
                    "ИИ подстроит финальный этап под ваш ответ в опросе."
                ).format(mot=motivation),
                materials=[
                    Material(
                        title="Статья: как составить план обучения",
                        url="https://habr.com/ru/search/?q=план+обучения&target_type=posts",
                        source="Habr",
                        duration="~30 мин",
                        description="Пример текстового материала для тех, кто выбрал статьи.",
                    ),
                ],
                completion_criteria="Оформить результат в 1 страницу / репозиторий и получить фидбек.",
            ),
        ],
    )
