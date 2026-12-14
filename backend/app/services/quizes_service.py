
import json
import re
from collections import defaultdict, deque

from fastapi import BackgroundTasks, HTTPException
from pydantic import ValidationError

from app.logger.logger import backend_logger
from app.utils.openai import _ask_text
from app.utils.word_helpers import _normalize_lang
from app.utils.cache import redis
from app.utils.quiz_cache import (
    POOL_LIMIT,
    get_cached_quiz,
    get_quiz_count,
    save_cached_quiz,
    quiz_cache_key,
)
from app.schemas.quizes import SentencesQuizResponse

from app.services.quiz_prompts.english import build_english_quiz_prompt
from app.services.quiz_prompts.german import build_german_quiz_prompt
from app.services.quiz_prompts.french import build_french_quiz_prompt
from app.services.quiz_prompts.spanish import build_spanish_quiz_prompt
from app.services.quiz_prompts.italian import build_italian_quiz_prompt
from app.services.quiz_prompts.polish import build_polish_quiz_prompt
from app.services.quiz_prompts.ukrainian import build_ukrainian_quiz_prompt
from app.services.quiz_prompts.russian import build_russian_quiz_prompt


# ============================================================
# НАСТРОЙКИ
# ============================================================

MAX_AI_ATTEMPTS = 3
MAX_CACHE_ATTEMPTS = 12
RECENT_LIMIT = 5

PROMPT_BUILDERS = {
    "en": build_english_quiz_prompt,
    "de": build_german_quiz_prompt,
    "fr": build_french_quiz_prompt,
    "es": build_spanish_quiz_prompt,
    "it": build_italian_quiz_prompt,
    "pl": build_polish_quiz_prompt,
    "uk": build_ukrainian_quiz_prompt,
    "ru": build_russian_quiz_prompt,
}

# История последних выданных предложений.
# Пока отдельная для каждой комбинации языка и уровня.
# В дальнейшем добавим user_id в ключ.
recent_sentences = defaultdict(
    lambda: deque(maxlen=RECENT_LIMIT)
)


# ============================================================
# ИСТОРИЯ ПРЕДЛОЖЕНИЙ
# ============================================================

def normalize_sentence(template: str) -> str:
    """Нормализация текста для поиска повторений."""
    return " ".join(template.casefold().split())


def is_recent_sentence(quiz: dict, history: deque) -> bool:
    sentence = normalize_sentence(quiz["template"])
    return sentence in history


def remember_sentence(quiz: dict, history: deque) -> None:
    """Добавить предложение в начало конвейера."""
    sentence = normalize_sentence(quiz["template"])
    history.appendleft(sentence)


# ============================================================
# ВАЛИДАЦИЯ ОБЪЕКТА ПРЕДЛОЖЕНИЯ
# ============================================================

def validate_quiz_structure(data: dict) -> None:
    """
    Универсальная проверка для всех языков.

    Проверяет:
    - ровно два разных маркера;
    - соответствие ключей answers и replacements;
    - четыре уникальных варианта для каждого маркера;
    - наличие правильного ответа в вариантах.
    """

    template = data["template"]

    markers = re.findall(
        r"\{\{([a-zA-Z_]\w*)\}\}",
        template
    )

    if len(markers) != 2 or len(set(markers)) != 2:
        raise ValueError(
            "Quiz must contain exactly two different markers"
        )

    # Не допускаем сломанных или неизвестных маркеров.
    remaining = re.sub(
        r"\{\{([a-zA-Z_]\w*)\}\}",
        "",
        template
    )

    if "{{" in remaining or "}}" in remaining:
        raise ValueError("Invalid template markers")

    expected = set(markers)

    if set(data["answers"]) != expected:
        raise ValueError(
            "Answers keys do not match template markers"
        )

    if set(data["replacements"]) != expected:
        raise ValueError(
            "Replacements keys do not match template markers"
        )

    for marker in markers:
        options = data["answers"][marker]
        correct = data["replacements"][marker]

        if not isinstance(options, list) or len(options) != 4:
            raise ValueError(
                f"Invalid answer count: {marker}"
            )

        if not all(
            isinstance(option, str) and option.strip()
            for option in options
        ):
            raise ValueError(
                f"Invalid answer option: {marker}"
            )

        if len(set(options)) != 4:
            raise ValueError(
                f"Duplicate answer options: {marker}"
            )

        if (
            not isinstance(correct, str)
            or options.count(correct) != 1
        ):
            raise ValueError(
                f"Correct answer missing: "
                f"{marker} = {correct}"
            )


def validate_slavic_quiz(data: dict) -> None:
    """
    Дополнительная проверка для русского и украинского.
    Оба пропуска должны содержать реальные слова.
    """

    if set(data["answers"]) != {"verb", "noun"}:
        raise ValueError(
            "Russian/Ukrainian quiz requires verb and noun"
        )

    for slot in ("verb", "noun"):
        if (
            "NONE" in data["answers"][slot]
            or data["replacements"][slot] == "NONE"
        ):
            raise ValueError(
                f"NONE is not allowed for slot: {slot}"
            )


def validate_quiz(data: dict, src: str) -> dict:
    """
    Проверка схемы и правил приложения.
    Возвращает нормализованный словарь.
    """

    quiz = SentencesQuizResponse.model_validate(
        data
    ).model_dump()

    validate_quiz_structure(quiz)

    if src in ("ru", "uk"):
        validate_slavic_quiz(quiz)

    return quiz


# ============================================================
# ГЕНЕРАЦИЯ ЧЕРЕЗ OPENAI
# ============================================================

async def generate_quiz_sentence(
    req,
    excluded_templates=None
):
    """
    Генерация одного корректного задания.

    При неверном JSON, нарушении структуры или повторе
    выполняет новый запрос, максимум MAX_AI_ATTEMPTS раз.
    """

    src = _normalize_lang(
        req.source_lang,
        default="auto"
    )

    builder = PROMPT_BUILDERS.get(src)

    if builder is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported quiz language: {src}"
        )

    prompt = builder(req)

    excluded = set(excluded_templates or [])

    for attempt in range(1, MAX_AI_ATTEMPTS + 1):
        current_prompt = prompt

        # Подсказываем модели, какие предложения повторять нельзя.
        if excluded:
            current_prompt += (
                "\n\nDo NOT repeat any of these recently "
                "shown sentence templates:\n"
                + "\n".join(sorted(excluded))
            )

        if attempt > 1:
            current_prompt += (
                "\n\nPrevious generation was rejected. "
                "Generate a NEW exercise and carefully "
                "verify the answer options."
            )

        try:
            res = await _ask_text(
                current_prompt,
                max_tokens=2000,
                reasoning_effort="low"
            )

            if not isinstance(res, str) or not res.strip():
                raise ValueError("AI returned an empty response")

            data = json.loads(res)

            quiz = validate_quiz(data, src)

            # Проверяем, не было ли такого предложения недавно.
            sentence = normalize_sentence(quiz["template"])

            if sentence in excluded:
                raise ValueError(
                    "AI generated a recently shown sentence"
                )

            return quiz

        except (
            ValueError,
            TypeError,
            KeyError,
            ValidationError,
        ) as exc:

            backend_logger.warning(
                "[QUIZ AI] Invalid exercise, attempt %s/%s: %s",
                attempt,
                MAX_AI_ATTEMPTS,
                exc
            )

    raise HTTPException(
        status_code=502,
        detail="Failed to generate a valid unique quiz"
    )


# ============================================================
# ПОЛУЧЕНИЕ ЗАДАНИЯ: REDIS ИЛИ OPENAI
# ============================================================

async def quiz_sentence(
    req,
    background_tasks: BackgroundTasks
):
    src = _normalize_lang(
        req.source_lang,
        default="auto"
    )
    level = req.level
    interface_lang = _normalize_lang(
        req.interface_lang,
        default="en"
    )

    # История для текущего языка, уровня и языка интерфейса.
    history_key = (src, level, interface_lang)
    history = recent_sentences[history_key]

    cached_quiz = None

    # --------------------------------------------------------
    # 1. ПРОБУЕМ НАЙТИ НОВОЕ ПРЕДЛОЖЕНИЕ В REDIS
    # --------------------------------------------------------

    try:
        cache_count = await get_quiz_count(
            src,
            level,
            interface_lang
        )

        if cache_count >= RECENT_LIMIT:

            for attempt in range(1, MAX_CACHE_ATTEMPTS + 1):

                candidate = await get_cached_quiz(
                    src,
                    level,
                    interface_lang
                )

                if candidate is None:
                    break

                try:
                    quiz = validate_quiz(candidate, src)

                except (
                    ValueError,
                    TypeError,
                    KeyError,
                    ValidationError,
                ) as exc:

                    backend_logger.warning(
                        "[QUIZ CACHE] Invalid cached quiz: %s",
                        exc
                    )
                    continue

                if is_recent_sentence(quiz, history):
                    backend_logger.info(
                        "[QUIZ CACHE] Repeated sentence skipped"
                    )
                    continue

                cached_quiz = quiz
                break

        else:
            backend_logger.info(
                "[QUIZ CACHE] Small pool: %s/%s. "
                "Using AI generation.",
                cache_count,
                RECENT_LIMIT
            )

    except Exception:
        backend_logger.exception(
            "[QUIZ CACHE] Read failed"
        )

    # --------------------------------------------------------
    # 2. ЕСЛИ ПОДХОДЯЩЕЕ ЗАДАНИЕ НАЙДЕНО
    # --------------------------------------------------------

    if cached_quiz is not None:

        remember_sentence(cached_quiz, history)

        backend_logger.info(
            "[QUIZ CACHE] HIT: %s/%s",
            src,
            level
        )

        background_tasks.add_task(
            refill_quiz_pool,
            req
        )

        return cached_quiz

    # --------------------------------------------------------
    # 3. НЕТ ПОДХОДЯЩЕГО ЗАДАНИЯ — ГЕНЕРАЦИЯ AI
    # --------------------------------------------------------

    backend_logger.info(
        "[QUIZ CACHE] MISS: %s/%s",
        src,
        level
    )

    # Передаём историю в генератор:
    # повторение любого из пяти последних предложений
    # будет считаться неудачной попыткой.
    quiz = await generate_quiz_sentence(
        req,
        excluded_templates=set(history)
    )

    # --------------------------------------------------------
    # 4. СОХРАНЯЕМ В REDIS
    # --------------------------------------------------------

    try:
        saved = await save_cached_quiz(
            src,
            level,
            interface_lang,
            quiz
        )

        backend_logger.info(
            "[QUIZ CACHE] Saved: %s",
            saved
        )

    except Exception:
        backend_logger.exception(
            "[QUIZ CACHE] Save failed"
        )

    # Запоминаем только фактически выданное предложение.
    remember_sentence(quiz, history)

    # --------------------------------------------------------
    # 5. ФОНОВОЕ ПОПОЛНЕНИЕ
    # --------------------------------------------------------

    background_tasks.add_task(
        refill_quiz_pool,
        req
    )

    return quiz


# ============================================================
# ФОНОВОЕ ПОПОЛНЕНИЕ REDIS-ПУЛА
# ============================================================

async def refill_quiz_pool(req):
    """
    Создаёт одно новое упражнение, если пул не заполнен.
    Вызывается после отправки ответа пользователю.
    """

    src = _normalize_lang(
        req.source_lang,
        default="auto"
    )
    level = req.level
    interface_lang = _normalize_lang(
        req.interface_lang,
        default="en"
    )

    lock_key = (
        f"{quiz_cache_key(src, level, interface_lang)}"
        f":refill_lock"
    )

    lock = redis.lock(
        lock_key,
        timeout=180,
        blocking=False
    )

    acquired = False

    try:
        acquired = await lock.acquire()

        if not acquired:
            backend_logger.info(
                "[QUIZ CACHE] Refill already running: %s/%s",
                src,
                level
            )
            return

        count = await get_quiz_count(
            src,
            level,
            interface_lang
        )

        if count >= POOL_LIMIT:
            backend_logger.info(
                "[QUIZ CACHE] Pool full: %s/%s",
                count,
                POOL_LIMIT
            )
            return

        backend_logger.info(
            "[QUIZ CACHE] Refilling: %s/%s",
            count,
            POOL_LIMIT
        )

        # Генерируем корректный объект.
        result = await generate_quiz_sentence(req)

        # Проверяем перед сохранением.
        quiz = validate_quiz(result, src)

        saved = await save_cached_quiz(
            src,
            level,
            interface_lang,
            quiz
        )

        if saved:
            new_count = await get_quiz_count(
                src,
                level,
                interface_lang
            )

            backend_logger.info(
                "[QUIZ CACHE] Refill success: %s -> %s",
                count,
                new_count
            )
        else:
            backend_logger.info(
                "[QUIZ CACHE] Duplicate or pool limit reached"
            )

    except Exception:
        backend_logger.exception(
            "[QUIZ CACHE] Background refill failed"
        )

    finally:
        if acquired:
            try:
                await lock.release()
            except Exception:
                backend_logger.exception(
                    "[QUIZ CACHE] Failed to release refill lock"
                )
