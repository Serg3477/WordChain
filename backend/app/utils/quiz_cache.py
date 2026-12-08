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


def quiz_cache_key(src: str, level: str) -> str:
    return k("quiz", "v1", src, level.upper())


async def get_quiz_count(src: str, level: str) -> int:
    key = quiz_cache_key(src, level)

    # Удаляем задания старше 30 дней
    await redis.zremrangebyscore(
        key, "-inf", time.time()
    )

    return await redis.zcard(key)


async def get_cached_quiz(src: str, level: str):
    key = quiz_cache_key(src, level)

    count = await get_quiz_count(src, level)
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


async def save_cached_quiz(src: str, level: str, quiz: dict) -> bool:
    key = quiz_cache_key(src, level)

    count = await get_quiz_count(src, level)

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
