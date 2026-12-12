# --- Утилита кеширования JSON-значений в Redis Sorted Set (ZSET)---
"""
    quiz:v1:en:B1
    ├── предложение №1 + explanation
    ├── предложение №2 + explanation
    ├── предложение №3 + explanation
    ...
    └── предложение №100 + explanation
"""
import json
import random
import time

from app.utils.cache import redis, k, TTL_FULL


POOL_LIMIT = 100
REFILL_THRESHOLD = 20


def quiz_cache_key(src: str, level: str, interface_lang: str) -> str:
    return k("quiz", "v2", src, level.upper(), interface_lang.lower())


async def get_quiz_count(src: str, level: str, interface_lang: str) -> int:
    key = quiz_cache_key(src, level, interface_lang)

    # Удаляем задания старше 30 дней
    await redis.zremrangebyscore(
        key, "-inf", time.time()
    )

    return await redis.zcard(key)


async def get_cached_quiz(src: str, level: str, interface_lang: str):
    key = quiz_cache_key(src, level, interface_lang)

    count = await get_quiz_count(src, level, interface_lang)
    if count == 0:
        return None

    # Выбираем случайную позицию
    position = random.randrange(count)

    items = await redis.zrange(
        key, position, position
    )

    if not items:
        return None

    return json.loads(items[0])


async def save_cached_quiz(src: str, level: str, interface_lang: str, quiz: dict) -> bool:
    key = quiz_cache_key(src, level, interface_lang)

    count = await get_quiz_count(src, level, interface_lang)

    if count >= POOL_LIMIT:
        return False

    # Полный JSON, включая explanation
    value = json.dumps(
        quiz,
        ensure_ascii=False,
        sort_keys=True
    )

    # Время истечения конкретного задания
    expires_at = time.time() + TTL_FULL

    # NX не добавляет идентичный JSON повторно
    added = await redis.zadd(
        key,
        {value: expires_at},
        nx=True
    )

    if added:
        # TTL самого ключа с пулом
        await redis.expire(key, TTL_FULL)

    return bool(added)
