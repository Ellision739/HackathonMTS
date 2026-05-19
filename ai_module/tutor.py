# ai/tutor.py
import json
import httpx
from typing import Dict, Optional
from loguru import logger
import uuid
from config import GIGACHAT_API_KEY

AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

_cached_token = None

from config import GIGACHAT_API_KEY, PROXY_URL

GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

# Системный промпт для генерации маршрута
ROUTE_SYSTEM_PROMPT = """Ты — AI-наставник, который строит персональные образовательные маршруты.
Твоя задача — на основе профиля пользователя создать последовательный пошаговый трек обучения.
Верни только JSON, строго по схеме, без лишнего текста.

**Обязательные требования:**
- Материалы должны быть БЕСПЛАТНЫМИ, на РУССКОМ языке, с реальных платформ (Stepik, YouTube, Habr, Rutube, VK Video, открытые курсы вузов).
- Для каждого шага дай объяснение, зачем он нужен (why_important) и какую карьерную пользу принесёт (career_impact).
- Учитывай уровень пользователя (beginner/junior/middle).
- Если уровень beginner, материалы должны быть максимально простыми и вводными.
- Всего шагов от 3 до 5.

**Схема JSON:**
{
  "title": "Название маршрута",
  "description": "Общее описание",
  "steps": [
    {
      "number": 1,
      "title": "Название шага",
      "skill": "Навык, который развивается",
      "why_important": "Объяснение, почему этот шаг важен для достижения цели",
      "career_impact": "Как этот навык влияет на карьеру (конкретно, например: требуется в 70% вакансий Junior Python-разработчика)",
      "materials": [
        {
          "title": "Название курса/видео/статьи",
          "url": "https://...",
          "type": "course/video/article",
          "platform": "Название платформы",
          "duration": "Примерная длительность",
          "description": "Краткое описание материала"
        }
      ],
      "completion_criteria": "Что значит пройдено (например: пройти курс и выполнить тест)"
    }
  ]
}
"""

REBUILD_PROMPT_TEMPLATE = """Пользователь попросил скорректировать образовательный маршрут.
Причина: {feedback}.
Текущий маршрут: {current_route}
Профиль: {profile}

Перестрой маршрут с учётом обратной связи.
Если "слишком сложно" – сделай уровень проще (beginner), подбери более лёгкие материалы.
Если "слишком просто" – увеличь сложность, добавь продвинутые темы.
Верни только JSON, без лишнего текста."""

async def _get_access_token() -> str:
    """Получает Access Token через Authorization Key"""
    global _cached_token

    if _cached_token:
        return _cached_token

    headers = {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
        'RqUID': str(uuid.uuid4()),
        'Authorization': f'Basic {GIGACHAT_API_KEY}'
    }

    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            AUTH_URL,
            headers=headers,
            data={'scope': 'GIGACHAT_API_PERS'}
        )

        if response.status_code == 200:
            token_data = response.json()
            _cached_token = token_data['access_token']
            logger.info("Access Token получен")
            return _cached_token
        else:
            logger.error(f"Ошибка получения токена: {response.status_code} - {response.text}")
            raise Exception(f"Auth failed: {response.text}")

async def _gigachat_request(messages: list, temperature: float = 0.7) -> str:
    """Отправка запроса к GigaChat API"""
    access_token = await _get_access_token()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "GigaChat",
        "messages": messages,
        "temperature": temperature,
        "max_tokens": 3000
    }

    async with httpx.AsyncClient(verify=False) as client:
        response = await client.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=60.0
        )

        if response.status_code == 401:
            # Токен истёк
            global _cached_token
            _cached_token = None
            access_token = await _get_access_token()
            headers["Authorization"] = f"Bearer {access_token}"

            response = await client.post(
                API_URL,
                headers=headers,
                json=payload,
                timeout=60.0
            )

        response.raise_for_status()
        result = response.json()
        logger.info("Ответ от GigaChat получен, длина: {} символов", len(str(result)))
        logger.debug("Первые 200 символов ответа: {}", str(result)[:200])
        return result["choices"][0]["message"]["content"]

def _extract_json(text: str) -> Optional[dict]:
    """Извлекает JSON из ответа модели, исправляя распространённые ошибки"""
    import re

    # Пробуем распарсить как есть
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Ищем JSON в markdown-блоке
    if "```json" in text:
        json_start = text.find("```json") + 7
        json_end = text.find("```", json_start)
        if json_end != -1:
            json_text = text[json_start:json_end].strip()
            try:
                return json.loads(json_text)
            except json.JSONDecodeError:
                pass

    # Ищем фигурные скобки
    if "{" in text:
        json_start = text.find("{")
        json_end = text.rfind("}") + 1
        if json_start != -1 and json_end != -1:
            json_text = text[json_start:json_end]

            # Исправляем частые ошибки
            json_text = re.sub(r',\s*}', '}', json_text)
            json_text = re.sub(r',\s*]', ']', json_text)
            json_text = re.sub(r'}\s*{', '},{', json_text)

            # Удаляем комментарии
            json_text = re.sub(r'//.*?\n', '\n', json_text)

            # Удаляем trailing commas перед закрывающими скобками
            json_text = re.sub(r',(\s*[}\]])', r'\1', json_text)

            try:
                return json.loads(json_text)
            except json.JSONDecodeError as e:
                # Пробуем исправить конкретную ошибку с кавычками
                error_msg = str(e)

                if "Expecting property name" in error_msg or "Expecting ',' delimiter" in error_msg:
                    # Извлекаем позицию ошибки
                    import re as re2
                    match = re2.search(r'line (\d+) column (\d+)', error_msg)
                    if match:
                        line_num = int(match.group(1))
                        col_num = int(match.group(2))

                        # Логируем проблемное место
                        lines = json_text.split('\n')
                        if line_num <= len(lines):
                            problem_line = lines[line_num - 1]
                            logger.warning(f"Проблемная строка {line_num}: {problem_line}")

                            # Пробуем экранировать кавычки внутри строк
                            # Заменяем одинарные кавычки в значениях
                            fixed_text = re.sub(r'(?<=: )"([^"]*)"',
                                                lambda m: '"' + m.group(1).replace('"', '\\"') + '"',
                                                json_text)
                            try:
                                return json.loads(fixed_text)
                            except:
                                pass

                logger.warning(f"Не удалось исправить JSON: {e}")
                logger.debug(f"JSON (первые 500 символов): {json_text[:500]}")
                logger.debug(f"JSON (последние 500 символов): {json_text[-500:]}")
                return None

    return None

def validate_route(route: dict) -> tuple[bool, list[str]]:
    """Проверяет валидность маршрута. Возвращает (True/False, список ошибок)"""
    errors = []
    if not isinstance(route, dict):
        return False, ["Маршрут должен быть JSON-объектом"]

    if "steps" not in route or not isinstance(route["steps"], list):
        errors.append("Отсутствует массив steps")
        return False, errors

    if len(route["steps"]) == 0:
        errors.append("Массив steps пуст")
        return False, errors

    for i, step in enumerate(route["steps"]):
        step_num = step.get("number", i + 1)

        # Обязательные поля
        if not step.get("title"):
            errors.append(f"Шаг {step_num}: не указан title")
        if not step.get("skill"):
            errors.append(f"Шаг {step_num}: не указан skill")

        # Необязательные поля — просто добавляем заглушку
        if not step.get("why_important"):
            step["why_important"] = "Этот шаг важен для достижения вашей цели"
            logger.info(f"Шаг {step_num}: добавлен why_important по умолчанию")

        if not step.get("career_impact"):
            step["career_impact"] = "Этот навык расширит ваши профессиональные возможности"

        if not step.get("completion_criteria"):
            step["completion_criteria"] = "Пройти все материалы шага"

        # Проверяем материалы
        if not step.get("materials") or not isinstance(step["materials"], list):
            step["materials"] = []

        for j, mat in enumerate(step["materials"]):
            url = mat.get("url", "")
            if url:
                allowed_domains = ["stepik.org", "youtube.com", "youtu.be", "habr.com", "rutube.ru", "vk.com"]
                if not any(domain in url for domain in allowed_domains):
                    logger.warning(f"Шаг {step_num}, материал {j + 1}: URL с неподдерживаемого домена: {url}")

    # Всегда возвращаем True, но с замечаниями
    return True, errors

async def generate_route(profile: dict) -> dict:
    """Генерирует образовательный маршрут по профилю пользователя"""
    logger.info("Генерация маршрута для профиля: {}", profile)

    profile_str = json.dumps(profile, ensure_ascii=False)
    messages = [
        {"role": "system", "content": ROUTE_SYSTEM_PROMPT},
        {"role": "user", "content": f"Профиль пользователя: {profile_str}\nСоздай образовательный маршрут."}
    ]

    for attempt in range(3):  # до 3 попыток
        try:
            response_text = await _gigachat_request(messages, temperature=0.5)
            route = _extract_json(response_text)
            if route is None:
                logger.warning("Не удалось извлечь JSON из ответа, попытка {}", attempt + 1)
                continue

            valid, errors = validate_route(route)
            if valid:
                logger.info("Маршрут успешно сгенерирован")
                return route
            else:
                logger.warning("Маршрут не прошёл валидацию: {} ", errors)
                # Можно попросить исправить
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "user", "content": f"Исправь ошибки в маршруте: {', '.join(errors)}"})
        except Exception as e:
            logger.error("Ошибка при генерации маршрута: {}", str(e))
            import traceback
            logger.error("Трейсбек: {}", traceback.format_exc())
            break

    # Если все попытки провалились — вернуть заглушку
    return {
        "title": "Не удалось сгенерировать маршрут",
        "description": "Пожалуйста, попробуйте позже",
        "steps": []
    }

async def rebuild_route(profile: dict, current_route: dict, feedback: str) -> dict:
    """Перестраивает маршрут по обратной связи"""
    logger.info("Перестройка маршрута по фидбеку: {}", feedback)

    prompt = REBUILD_PROMPT_TEMPLATE.format(
        feedback=feedback,
        current_route=json.dumps(current_route, ensure_ascii=False),
        profile=json.dumps(profile, ensure_ascii=False)
    )
    messages = [
        {"role": "system", "content": ROUTE_SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]

    for attempt in range(3):
        try:
            response_text = await _gigachat_request(messages, temperature=0.5)
            route = _extract_json(response_text)
            if route and validate_route(route)[0]:
                return route
        except Exception as e:
            logger.error("Ошибка при перестройке маршрута: {}", e)
            break
    # Fallback
    return current_route