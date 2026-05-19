"""
Главный модуль backend приложения.
Инициализирует FastAPI сервер и описывает эндпоинты для работы с фронтендом/ботом.
"""

from fastapi import FastAPI, Depends
from schemas import UserProfileRequest, TrackResponse, StepFeedbackRequest, FeedbackResponse
import models
from database import engine, get_db
from sqlalchemy.orm import Session
import crud

# Автоматически создаются таблицы в PostgreSQL при запуске приложения
models.Base.metadata.create_all(bind=engine)

# Инициализация приложения FastAPI с метаданными для swagger документации
app = FastAPI(
    title="Progressors AI API",
    description="API для генерации и управления персональными образовательными маршрутами.",
    version="1.0.0"
)

@app.post(
    "/api/v1/profile", 
    response_model=TrackResponse,
    summary="Создать профиль и получить маршрут",
    tags=["Образовательный маршрут"]
)
async def create_profile_and_generate_track(
    profile: UserProfileRequest, 
    db: Session = Depends(get_db)
):
    """
    Принимает данные опроса пользователя, сохраняет профиль в БД 
    и инициирует генерацию образовательного трека через AI-модуль.
    
    Временно возвращает заглушку (mock-data) для настройки клиента.
    """
    
    # Сохранение профиля в бд
    db_user = db.query(models.UserModel).filter(models.UserModel.telegram_id == profile.user_id).first()
    
    if not db_user:
        db_user = models.UserModel(
            telegram_id=profile.user_id,
            goal=profile.goal,
            sphere=profile.sphere,
            current_level=profile.current_level,
            skills=profile.skills,
            preferred_format=profile.preferred_format,
            hours_per_week=profile.hours_per_week,
            motivation=profile.motivation
        )
        db.add(db_user)
    else:
        db_user.goal = profile.goal
        db_user.sphere = profile.sphere
        db_user.current_level = profile.current_level
        db_user.skills = profile.skills
        db_user.preferred_format = profile.preferred_format
        db_user.hours_per_week = profile.hours_per_week
        db_user.motivation = profile.motivation
    
    db.commit()

    # Получение материалов (RAG)
    relevant_materials = crud.get_relevant_materials(
        db=db, 
        sphere=profile.sphere, 
        current_level=profile.current_level
    )
    
    # отладка
    print(f"Профиль сохранён/обновлен: user_id={profile.user_id}")
    print(f"Найдено материалов для LLM: {len(relevant_materials)}")
    
    # TODO: Вызвать функцию генерации у AI-модуля
    # (HTTP-запрос к микросервису ИИ с передачей profile и relevant_materials)
    
    return {
        "track_title": "Заглушка: Маршрут генерируется",
        "track_description": "Данные успешно получены сервером. В разработке...",
        "steps": []
    }


@app.post(
    "/api/v1/feedback", 
    response_model=FeedbackResponse,
    summary="Отправить обратную связь по шагу",
    tags=["Обратная связь"]
)
async def send_feedback(feedback: StepFeedbackRequest):
    """
    Обрабатывает нажатие кнопок ('Сложно', 'Просто', 'Пройдено') под материалом.
    При необходимости запускает перегенерацию маршрута.
    """
    # TODO: Найти пользователя и текущий маршрут в БД
    # TODO: Если feedback.action == 'too_hard', инициировать перестройку маршрута через AI
    
    return {
        "status": "success",
        "message": f"Получен фидбек '{feedback.action}' на шаг {feedback.step_number}",
        "is_track_updated": False,
        "new_track": None
    }
