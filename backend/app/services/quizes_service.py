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


# Генерация ИИ quiz предложения
async def generate_quiz_sentence(req):
    src = _normalize_lang(req.source_lang, default="auto")
    interface_lang = _normalize_lang(req.interface_lang, default="auto")


    prompt = f"""
        You are a professional grammar exercise generator
        for a language-learning application.
        
        Generate exactly ONE {src} grammar exercise.
        
        PARAMETERS:
        - CEFR level: {req.level}
        - Source language: {src}
        
        Generate the sentence in the language specified by src.
        Adapt vocabulary and grammar complexity to the CEFR level.
        
        TASK:
        Generate a natural sentence testing the correct
        auxiliary construction and main verb form.
        
        Use different tenses appropriate for the learner's level,
        including Simple, Continuous, Perfect, Perfect Continuous,
        and Passive Voice constructions.
        
        The sentence must contain enough context to clearly identify
        the intended grammatical construction.
        
        TEMPLATE:
        
        - Return the sentence in the "template" field.
        - Replace the auxiliary construction with {{{{auxiliary}}}}.
        - Replace the main verb with {{{{verb}}}}.
        - Include exactly TWO named markers.
        - Each marker must occur exactly once.
        - Markers may appear anywhere in the sentence.
        - Words may appear between markers.
        - Preserve natural English word order.
        - Use affirmative, negative, and interrogative sentences.
        - Do not reveal the tense name.
        
        SIMPLE TENSES:
        
        Affirmative Present Simple and Past Simple may not need
        an auxiliary verb.
        
        In such cases:
        - Keep the {{{{auxiliary}}}} marker.
        - Use "NONE" as its correct answer.
        - Include "NONE" among its answer options.
        - "NONE" means that the marker inserts no word.
        
        ANSWERS:
        
        Return an "answers" object.
        
        Each key must match a marker name in "template".
        
        For each marker:
        - Provide exactly 4 unique string options.
        - Include exactly one intended correct answer.
        - Provide 3 plausible distractors.
        - Randomize the order of options.
        
        For the verb marker, all options must be valid grammatical
        forms of the same lexical verb.
        Choose verbs having at least 4 distinct written forms.
        
        REPLACEMENTS:
        
        Return a "replacements" object.
        
        - Keys must match the marker names.
        - Values must be the correct answers.
        - Each value must appear in the corresponding answers array.
        - "NONE" represents an empty insertion.
        
        
        EXPLANATION:

        Return an additional "explanation" field.

        Requirements:
        - Write 1–2 short sentences (20–40 words).
        - Explain the contextual clues that determine
          the correct grammatical construction.
        - Do NOT explicitly name the grammatical tense
          or construction (e.g., Past Perfect, Passive Voice).
        - Do NOT reveal the correct auxiliary or verb forms.
        - Refer to relevant time expressions, sequence
          of events, duration, or other contextual clues.
        - Use clear language appropriate for CEFR level {req.level}.
        - Write the explanation in {interface_lang}.
        - The explanation must be useful as a learning hint
          after an incorrect answer.

        
        VALIDATION:
        
        1. Exactly two distinct markers are required.
        2. Every marker must have an answers array.
        3. Every marker must have a correct replacement.
        4. Each answers array must contain exactly 4 unique values.
        5. Substituting correct replacements must produce a natural,
           grammatically correct English sentence.
        6. No other offered answer combination should be equally
           correct in the given context.
        7. The exercise must match CEFR level {req.level}.
        8. The explanation must be consistent with the
         correct replacements and must not reveal them directly.
        
            
        OUTPUT:

        Return ONLY valid JSON with this exact structure:

        {{
          "template": "By the time we arrived, the train {{{{auxiliary}}}} already {{{{verb}}}}.",
          "answers": {{
            "auxiliary": ["was", "had", "has", "will have"],
            "verb": ["leave", "left", "leaving", "leaves"]
          }},
          "replacements": {{
            "auxiliary": "had",
            "verb": "left"
          }},
          "explanation": "The train's departure happened before our arrival. The phrase 'by the time' establishes the order of these two events."
        }}

        No Markdown, no text outside JSON, and no additional fields.
    """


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

    # 1. Пробуем взять готовое предложение из Redis
    try:
        cached = await get_cached_quiz(src, level)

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
        saved = await save_cached_quiz(src, level, quiz)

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

    # Один генератор на один пул одновременно
    lock_key = f"{quiz_cache_key(src, level)}:refill_lock"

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
        count = await get_quiz_count(src, level)

        if count >= POOL_LIMIT:
            backend_logger.info(f"[QUIZ CACHE] Pool full: {count}/{POOL_LIMIT}")
            return

        backend_logger.info(f"[QUIZ CACHE] Refilling: {count}/{POOL_LIMIT}")

        # Генерируем одно дополнительное предложение
        result = await generate_quiz_sentence(req)

        # Проверяем структуру ответа AI
        quiz = SentencesQuizResponse.model_validate( result ).model_dump()

        saved = await save_cached_quiz(src, level, quiz)

        if saved:
            new_count = await get_quiz_count(src, level)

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

