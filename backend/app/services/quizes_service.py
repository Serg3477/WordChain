import json
from fastapi import BackgroundTasks
from fastapi import HTTPException
from pydantic import ValidationError

from app.logger.logger import backend_logger
from app.utils.openai import _ask_text
from app.utils.word_helpers import _normalize_lang
from app.utils.quiz_cache import get_cached_quiz, save_cached_quiz
from app.schemas.quizes import SentencesQuizResponse
from app.utils.cache import redis
from app.utils.quiz_cache import POOL_LIMIT, get_cached_quiz, get_quiz_count, save_cached_quiz, quiz_cache_key

from app.services.quiz_prompts.english import build_english_quiz_prompt
from app.services.quiz_prompts.german import build_german_quiz_prompt
from app.services.quiz_prompts.french import build_french_quiz_prompt
from app.services.quiz_prompts.spanish import build_spanish_quiz_prompt
from app.services.quiz_prompts.italian import build_italian_quiz_prompt
from app.services.quiz_prompts.polish import build_polish_quiz_prompt


# Генерация ИИ quiz предложения
async def generate_quiz_sentence(req):
    src = _normalize_lang(req.source_lang, default="auto")

    PROMPT_BUILDERS = {
        "en": build_english_quiz_prompt,
        "de": build_german_quiz_prompt,
        "fr": build_french_quiz_prompt,
        "es": build_spanish_quiz_prompt,
        "it": build_italian_quiz_prompt,
        "pl": build_polish_quiz_prompt,
    }

    builder = PROMPT_BUILDERS.get(src)

    if builder is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported quiz language: {src}"
        )

    prompt = builder(req)

    # Общая генерация через OpenAI
    res = await _ask_text(prompt, max_tokens=2000, reasoning_effort="low")

    print("===== QUIZ AI RESPONSE =====", flush=True)
    print("TYPE:", type(res), flush=True)
    print("VALUE:", repr(res), flush=True)
    print("============================", flush=True)

    if not isinstance(res, str) or not res.strip():
        backend_logger.error("Quiz AI returned empty response")
        raise HTTPException(
            status_code=502,
            detail="AI returned an empty response"
        )

    try:
        result = json.loads(res)
    except (json.JSONDecodeError, TypeError) as e:
        backend_logger.error(f"Quiz AI JSON parsing failed: {e}")
        raise HTTPException(
            status_code=502,
            detail="AI returned invalid JSON"
        ) from e

    return result


# Взятие объекта предложения из кеша (первоначально)
async def quiz_sentence(req, background_tasks: BackgroundTasks):
    src = _normalize_lang(req.source_lang, default="auto")
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="auto")

    # 1. Пробуем взять готовое предложение из Redis
    try:
        cached = await get_cached_quiz(src, level, interface_lang)

        if cached is not None:
            try:
                quiz = SentencesQuizResponse.model_validate( cached ).model_dump()

            except ValidationError:
                backend_logger.exception("[QUIZ CACHE] Invalid cached exercise")

            else:
                backend_logger.info(f"[QUIZ CACHE] HIT: {src}/{level}")

                # После ответа попробуем пополнить пул
                background_tasks.add_task(refill_quiz_pool, req)
                return quiz

    except Exception:
        backend_logger.exception("[QUIZ CACHE] Read failed")

    # 2. Нет подходящего задания — вызываем OpenAI
    backend_logger.info(f"[QUIZ CACHE] MISS: {src}/{level}")

    result = await generate_quiz_sentence(req)

    try:
        quiz = SentencesQuizResponse.model_validate( result ).model_dump()

    except ValidationError as exc:
        backend_logger.exception("[QUIZ CACHE] AI returned invalid exercise")
        raise HTTPException(
            status_code=502,
            detail="AI returned invalid exercise"
        ) from exc

    # 3. Сохраняем полученное предложение
    try:
        saved = await save_cached_quiz(src, level, interface_lang, quiz)

        backend_logger.info(f"[QUIZ CACHE] Saved: {saved}")

    except Exception:
        backend_logger.exception("[QUIZ CACHE] Save failed")

    # 4. Запланируем генерацию ещё одного предложения
    background_tasks.add_task(
        refill_quiz_pool, req
    )

    return quiz


# Гибридное пополнение пула кеша фоновое
async def refill_quiz_pool(req):
    """
    Создаёт одно новое упражнение, если пул не заполнен.
    Вызывается после отправки ответа пользователю.
    """

    src = _normalize_lang(req.source_lang, default="auto")
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    # Один генератор на один пул одновременно
    lock_key = f"{quiz_cache_key(src, level, interface_lang)}:refill_lock"

    lock = redis.lock(
        lock_key,
        timeout=180,
        blocking=False,
    )

    acquired = False

    try:
        acquired = await lock.acquire()

        if not acquired:
            backend_logger.info(f"[QUIZ CACHE] Refill already running: {src}/{level}")
            return

        # Повторно проверяем размер пула под блокировкой
        count = await get_quiz_count(src, level, interface_lang)

        if count >= POOL_LIMIT:
            backend_logger.info(f"[QUIZ CACHE] Pool full: {count}/{POOL_LIMIT}")
            return

        backend_logger.info(f"[QUIZ CACHE] Refilling: {count}/{POOL_LIMIT}")

        # Генерируем одно дополнительное предложение
        result = await generate_quiz_sentence(req)

        # Проверяем структуру ответа AI
        quiz = SentencesQuizResponse.model_validate( result ).model_dump()

        saved = await save_cached_quiz(src, level, interface_lang, quiz)

        if saved:
            new_count = await get_quiz_count(src, level, interface_lang)

            backend_logger.info(f"[QUIZ CACHE] Refill success: " f"{count} -> {new_count}")
        else:
            backend_logger.info("[QUIZ CACHE] Duplicate or pool limit reached")

    except Exception:
        backend_logger.exception("[QUIZ CACHE] Background refill failed")

    finally:
        if acquired:
            try:
                await lock.release()
            except Exception:
                backend_logger.exception("[QUIZ CACHE] Failed to release refill lock")

