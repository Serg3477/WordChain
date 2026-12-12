# --- Утилита первоначального заполнение пула до 100 объектов предложений в Redis Sorted Set (ZSET) ---
# Заполнить пул до 100 заданий   python -m app.fill_quiz_cache fill fr B2 en
# Очистить этот пул   python -m app.fill_quiz_cache clear fr B2 en  - терминал из /backend
# python -m app.fill_quiz_cache --help  - справка



import asyncio
import argparse

from app.schemas.quizes import (
    SentencesQuizRequest,
    SentencesQuizResponse,
)
from app.services.quizes_service import generate_quiz_sentence
from app.utils.cache import redis
from app.utils.quiz_cache import (
    POOL_LIMIT,
    get_quiz_count,
    save_cached_quiz,
    quiz_cache_key,
)


LANGUAGES = ["en", "ru", "uk", "de", "fr", "es", "it", "pl"]
LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Manage Redis quiz exercise pools"
    )

    parser.add_argument(
        "action",
        choices=["fill", "clear"],
        help="Fill or clear the selected quiz pool"
    )

    parser.add_argument(
        "src",
        type=str.lower,
        choices=LANGUAGES,
        help="Exercise language"
    )

    parser.add_argument(
        "level",
        type=str.upper,
        choices=LEVELS,
        help="CEFR level"
    )

    parser.add_argument(
        "interface_lang",
        type=str.lower,
        choices=LANGUAGES,
        help="Language of explanations"
    )

    return parser.parse_args()


async def fill_pool(src: str, level: str, interface_lang: str):

    req = SentencesQuizRequest(
        source_lang=src,
        level=level,
        interface_lang=interface_lang,
    )

    count = await get_quiz_count(src, level, interface_lang)

    print(f"[QUIZ CACHE] Pool: {src}/{level}/{interface_lang}")
    print(f"[QUIZ CACHE] Current: {count}/{POOL_LIMIT}")

    if count >= POOL_LIMIT:
        print("[QUIZ CACHE] Pool already full")
        return

    # Дополнительные попытки на случай дубликатов
    for _ in range(POOL_LIMIT * 2):

        count = await get_quiz_count(src, level, interface_lang)

        if count >= POOL_LIMIT:
            break

        result = await generate_quiz_sentence(req)

        quiz = SentencesQuizResponse.model_validate(
            result
        ).model_dump()

        saved = await save_cached_quiz(
            src,
            level,
            interface_lang,
            quiz
        )

        if saved:
            print(
                f"[QUIZ CACHE] Saved: "
                f"{count + 1}/{POOL_LIMIT}"
            )
        else:
            print("[QUIZ CACHE] Duplicate or pool full")

    count = await get_quiz_count(src, level, interface_lang)

    print(
        f"[QUIZ CACHE] Finished: "
        f"{src}/{level}/{interface_lang} — {count}/{POOL_LIMIT}"
    )


async def clear_pool(src: str, level: str, interface_lang: str):

    key = quiz_cache_key(src, level, interface_lang)

    count = await get_quiz_count(src, level, interface_lang)

    print(f"[QUIZ CACHE] Clearing pool: {key}")
    print(f"[QUIZ CACHE] Exercises before deletion: {count}")

    deleted = await redis.delete(key)

    if deleted:
        print(f"[QUIZ CACHE] Pool cleared: {key}")
    else:
        print("[QUIZ CACHE] Pool already empty or missing")


async def run(action: str, src: str, level: str, interface_lang: str):
    try:
        if action == "fill":
            await fill_pool(src, level, interface_lang)

        elif action == "clear":
            await clear_pool(src, level, interface_lang)

    finally:
        await redis.aclose()


if __name__ == "__main__":
    args = parse_args()

    asyncio.run(
        run(
            args.action,
            args.src,
            args.level,
            args.interface_lang,
        )
    )
