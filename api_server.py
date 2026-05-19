# api_server.py
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

from ai.tutor import generate_route, rebuild_route

app = FastAPI(
    title="Прогрессоры AI API",
    description="Микросервис для генерации образовательных маршрутов",
    version="1.0.0"
)

# Разрешаем запросы с любых доменов
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------- МОДЕЛИ ----------

class ProfileRequest(BaseModel):
    goal: str
    field: str
    current_level: str = "beginner"
    existing_skills: List[str] = []
    learning_style: str = "mixed"
    time_per_week: str = "5"
    motivation: str = "Развитие"


class RebuildRequest(BaseModel):
    profile: ProfileRequest
    current_route: dict
    feedback: str


# ---------- ЭНДПОИНТЫ ----------

@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "AI-микросервис Прогрессоры"}


@app.post("/api/generate-route")
async def api_generate(profile: ProfileRequest):
    """Генерация маршрута"""
    logger.info(f"Генерация маршрута для: {profile.goal}")

    try:
        route = await generate_route(profile.model_dump())

        if not route or not route.get("steps"):
            raise HTTPException(status_code=500, detail="Не удалось сгенерировать маршрут")

        return route

    except Exception as e:
        logger.error(f"Ошибка: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/rebuild-route")
async def api_rebuild(request: RebuildRequest):
    """Перестройка маршрута"""
    logger.info(f"Перестройка маршрута: {request.feedback}")

    try:
        route = await rebuild_route(
            request.profile.model_dump(),
            request.current_route,
            request.feedback
        )

        return route

    except Exception as e:
        logger.error(f"Ошибка: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ---------- ЗАПУСК ----------

if __name__ == "__main__":
    import uvicorn
    import os

    port = int(os.getenv("AI_SERVICE_PORT", 5000))
    uvicorn.run(app, host="0.0.0.0", port=port)