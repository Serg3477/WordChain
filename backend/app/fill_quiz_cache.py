# --- Утилита первоначального заполнение пула до 100 объектов предложений в Redis Sorted Set (ZSET) ---
# Запуск для заполнения -  python -m app.fill_quiz_cache fr B2  - терминал из /backend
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
)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fill Redis quiz cache with AI-generated exercises"
    )

    parser.add_argument(
        "src",
        type=str.lower,
        choices=["en", "ru", "uk", "de", "fr", "es", "it", "pl"],
        help="Exercise language (en, ru, uk, de, fr, es, it, pl)"
    )

    parser.add_argument(
        "level",
        type=str.upper,
        choices=["A1", "A2", "B1", "B2", "C1", "C2"],
        help="CEFR language level"
    )

    return parser.parse_args()


async def main(src: str, level: str):

    req = SentencesQuizRequest(
        source_lang=src,
        level=level,
        interface_lang="en",
    )

    count = await get_quiz_count(src, level)

    print(f"[QUIZ CACHE] {src}/{level}: {count}/{POOL_LIMIT}")

    if count >= POOL_LIMIT:
        print("[QUIZ CACHE] Pool already full")
        return

    # Дополнительные попытки на случай дубликатов
    for _ in range(POOL_LIMIT * 2):

        count = await get_quiz_count(src, level)

        if count >= POOL_LIMIT:
            break

        result = await generate_quiz_sentence(req)

        quiz = SentencesQuizResponse.model_validate(
            result
        ).model_dump()

        saved = await save_cached_quiz(
            src, level, quiz
        )

        if saved:
            print(f"[QUIZ CACHE] Saved: {count + 1}/{POOL_LIMIT}")
        else:
            print("[QUIZ CACHE] Duplicate or pool limit reached")

    count = await get_quiz_count(src, level)

    print(f"[QUIZ CACHE] Finished: {src}/{level} — {count}/{POOL_LIMIT}")


async def run(src: str, level: str):
    try:
        await main(src, level)
    finally:
        await redis.aclose()


if __name__ == "__main__":
    args = parse_args()
    asyncio.run(run(args.src, args.level))
