import asyncio
import json
import random
from fastapi import HTTPException
from sqlalchemy import select, func, update
from datetime import datetime

from app.db.models import User
from app.db.models import Set
from app.db.repositories.set_repository import SetRepository
from app.db.repositories.set_word_repository import SetWordRepository
from app.db.session import async_session
from app.db.models.word import Word
from app.db.models.set_word import SetWord
from app.logger.logger import backend_logger
from app.schemas.set import SetDeleteRequest, SetTextRequest
from app.utils.openai import _ask_text
from app.utils.cache import cache, k, TTL_FULL, get_text_cache_keys,save_text_cache_variant
from app.utils.cache_hash import make_cache_hash


SET_SIZE = 6


async def check_and_create_set(user_id: int, source_lang: str, target_lang: str):
    """
        Сравнивает все слова пользователя со словами, уже входящими в сеты.
        Разница попадает в unassigned_words.
        Если len(unassigned_words) == SET_SIZE, создается новый сет.
        В любом случае возвращает unassigned_words.
        """
    backend_logger.info(f"[SET] check_and_create_set started for user {user_id}")

    async with async_session() as session:
        all_words_result = await session.execute(
            select(Word.id, Word.word)
            .where(
                  Word.user_id == user_id,
                   Word.source_lang == source_lang,
                   Word.target_lang == target_lang
            )
            .order_by(Word.id.asc())
        )
        all_words = all_words_result.all()

        assigned_result = await session.execute(
            select(SetWord.word_id)
            .join(Set, Set.id == SetWord.set_id)
            .where(Set.user_id == user_id)
        )
        assigned_word_ids = {row[0] for row in assigned_result.all()}

        unassigned_words = [
            {"id": word_id, "word": word_text}
            for word_id, word_text in all_words
            if word_id not in assigned_word_ids
        ]

        backend_logger.info(
            f"[SET] User {user_id} unassigned words: {[w['id'] for w in unassigned_words]}"
        )

        if len(unassigned_words) >= SET_SIZE:
            await create_set_from_last_words(
                session = session,
                user_id = user_id,
                words = unassigned_words[:SET_SIZE],
                source_lang = source_lang,
                target_lang = target_lang
            )
            unassigned_words = unassigned_words[SET_SIZE:]

        backend_logger.info(
            f"[SET] check_and_create_set finished for user {user_id}, "
            f"unassigned: {[w['id'] for w in unassigned_words]}"
        )

        return unassigned_words

async def create_set_from_last_words(session, user_id: int, words: list[dict], source_lang: str, target_lang: str):
    """
        Создаёт новый сет из переданного списка words.
        Список должен быть длиной SET_SIZE.
        """
    backend_logger.info(
        f"[SET] create_set_from_last_words for user {user_id}, words: {[w['id'] for w in words]}"
    )

    if len(words) != SET_SIZE:
        backend_logger.info(
            f"[SET] Not enough words for new set: {len(words)}/{SET_SIZE}"
        )
        return None

    last_number = await SetRepository.get_last_set_number(session, user_id)
    next_number = last_number + 1

    name = f"Set-{next_number}"

    new_set = await SetRepository.create(
        session = session,
        user_id = user_id,
        name = name,
        source_lang = source_lang,
        target_lang = target_lang
    )

    backend_logger.info(f"[SET] Created set {new_set.id} for user {user_id}")

    for word in words:
        await SetWordRepository.add_word_to_set(
            session=session,
            set_id=new_set.id,
            word_id=word["id"]
        )

    backend_logger.info(
        f"[SET] Set {new_set.id} filled with words: {[w['id'] for w in words]}"
    )

    return new_set


async def get_user_sets(session, name: str, source_lang: str, target_lang: str):
    """
        Возвращает:
        - sets
        - unassigned_words
        Перед возвратом пересчитывает актуальное состояние через check_and_create_set.
        """
    user = await session.scalar(select(User).where(User.nickname == name))
    if not user:
        return {
            "sets": [],
            "unassigned_words": []
        }

    unassigned_words = await check_and_create_set(user.id, source_lang, target_lang)

    sets_result = await session.scalars(
        select(Set).where(
            Set.user_id == user.id,
            Set.source_lang == source_lang,
            Set.target_lang == target_lang
        )
    )
    sets = list(sets_result)

    # Для каждого сета — получаем word_ids
    result = []
    for s in sets:
        word_ids = list(await session.scalars(
            select(SetWord.word_id).where(SetWord.set_id == s.id)
        ))
        if not word_ids:
            continue
        result.append({
            "id": s.id,
            "name": s.name,
            "word_ids": word_ids,
        })

    return {
        "sets": result,
        "unassigned_words": unassigned_words
    }

async def get_words_from_set(session, word_ids: list[int]):
    backend_logger.info(f"[GET WORDS] Start fetching words for IDs: {word_ids}")
    result_list = []
    for i in word_ids:
        backend_logger.info(f"[GET WORDS] Fetching words for ID: {i}")
        item = (await session.scalars(select(Word).where(Word.id == i))).first()

        if item is not None:
            result_list.append({
                "id": item.id,
                "word": item.word
            })
            backend_logger.info(f"[GET WORDS] Found word: id={item.id}, word='{item.word}'")

    backend_logger.info(f"[GET WORDS] Final result list: {result_list}")
    return result_list


async def set_delete(session, req: SetDeleteRequest):
    # 1. Найти сет и проверить владельца
    set_obj = await session.scalar(
        select(Set).where(Set.id == req.set_id, Set.user_id == req.user_id)
    )
    if not set_obj:
        return None

    # 2. Слова сета — из БД, не с фронта
    word_ids = list(await session.scalars(
        select(SetWord.word_id).where(SetWord.set_id == req.set_id)
    ))

    # 3. Опциональная сверка с фронтом
    if req.word_ids is not None and set(req.word_ids) != set(word_ids):
        backend_logger.warning("word_ids mismatch for set %s", req.set_id)

    # 4. Удаление в одной транзакции
    await session.execute(
        SetWord.__table__.delete().where(SetWord.set_id == req.set_id)
    )
    if word_ids:
        await session.execute(
            Word.__table__.delete().where(
                Word.id.in_(word_ids),
                Word.user_id == req.user_id,
            )
        )
    await session.delete(set_obj)
    await session.commit()

    return {
        "set_id": req.set_id,
        "name": set_obj.name,
        "deleted_word_ids": word_ids,
        "deleted_words_count": len(word_ids),
    }


async def set_rename(session, req: SetDeleteRequest):
    # 1. Найти сет и проверить владельца
    set_obj = await session.scalar(
        select(Set).where(Set.id == req.set_id, Set.user_id == req.user_id)
    )
    if not set_obj:
        return None

    # 2. Обновить имя
    set_obj.name = req.name

    # 3. Сохранить изменения
    await session.commit()
    await session.refresh(set_obj)

    return {
        "set_id": req.set_id,
        "name": set_obj.name,
        "user_id": req.user_id,
    }

async def get_text_for_set(req: SetTextRequest):
    topics = [
        "an ordinary day with an unexpected but realistic problem",
        "a workplace situation",
        "a journey or travel experience",
        "a scientific or technological discovery",
        "a family or friendship situation",
        "solving a practical problem",
        "an interesting historical event",
        "an educational explanation of a real-world phenomenon",
    ]

    topic = random.choice(topics)

    prompt = f"""
        You are a professional writer of graded reading materials
        for foreign language learners.
    
        Write a natural, engaging and logically consistent text
        in {req.source_lang} at CEFR level {req.level}.
    
        TARGET WORDS:
        {req.words}
    
        CONTENT AND LOGIC:
        - Write one coherent story or explanation, not separate examples.
        - Choose a realistic, interesting situation with a clear purpose.
        - Develop events logically, with understandable causes and consequences.
        - Characters must behave naturally and make believable decisions.
        - All events, objects and interactions must make sense in context.
        - Prefer realistic situations involving everyday life, work,
          travel, relationships, technology, discoveries or practical problems.
        - Avoid surrealism, absurd events, random plot twists and
          artificial connections between unrelated objects.
        - Make the text interesting through its events, observations
          or characters, not through impossible or bizarre situations.
        - Use this general topic: {topic}  
    
        VOCABULARY:
        - Include ALL target words naturally, in mixed order.
        - Use each target word at least once, with appropriate grammar.
        - Repeat target words when repetition fits naturally.
        - If the words seem unrelated, find a plausible common context.
        - Never sacrifice logical consistency just to include a word.
        - Do not define, explain or separately list the target words.
    
        VARIETY:
        - Choose a fresh and distinct topic, setting and storyline.
        - Vary characters, occupations, locations and narrative perspectives.
        - Do not always use a named protagonist.
        - Avoid formulaic plots and stereotypical storytelling patterns.
    
        STRUCTURE:
        - Write exactly {req.text_size} sentences.
        - Use language and grammar appropriate to CEFR level {req.level}.
        - Keep sentences concise, preferably 8–16 words, maximum 18.
        - Give the text a meaningful beginning, development and ending.
    
        FINAL CHECK:
        Before responding, verify that the entire text is realistic,
        coherent, meaningful and grammatically correct.
        Rewrite any sentence that sounds artificial or illogical.
    
        Return only the finished text.
    """

    text = await _ask_text(prompt, max_tokens=2000, reasoning_effort="medium")
    backend_logger.info(f"[GET TEXT] Final result text: {text}")
    return text

async def get_translation_for_text(req: SetTextRequest, text):
    prompt = (
        f"Translate the {text} into {req.target_lang}. "
        f"Translate it EXACTLY, preserving meaning, tone, and sentence structure. "
        f"Do NOT summarize. "
        f"Do NOT simplify. "
        f"Do NOT add anything. "
        f"Return only the translated text."
    )
    text_translation = await _ask_text(prompt, max_tokens=2000, reasoning_effort="low")
    backend_logger.info(f"[GET TEXT] Final result translation: {text_translation}")
    return text_translation


async def get_text_from_cache(req: SetTextRequest):
    sorted_words = sorted(req.words)
    cache_hash = make_cache_hash({
        "source_lang": req.source_lang,
        "target_lang": req.target_lang,
        "text_size": req.text_size,
        "level": req.level,
        "words": sorted_words,
    })

    base_key = k("text", "v1", cache_hash)
    text_key = k(base_key, "text")
    translation_key = k(base_key, "translation")

    async def produce_text():
        text_result = await get_text_for_set(req)
        return text_result

    text = await cache.get_or_set(
        text_key,
        produce_text,
        ttl=TTL_FULL,
    )

    async def produce_translation():
        translation_result = await get_translation_for_text(req, text)
        return translation_result

    text_translation = await cache.get_or_set(
        translation_key,
        produce_translation,
        ttl=TTL_FULL,
    )

    return {
        "text": text or "",
        "text_translation": text_translation or "",
    }

async def renew_text(req: SetTextRequest):
    sorted_words = sorted(req.words)
    cache_hash = make_cache_hash({
        "source_lang": req.source_lang,
        "target_lang": req.target_lang,
        "text_size": req.text_size,
        "level": req.level,
        "words": sorted_words,
    })

    base_key = k("text", "v1", cache_hash)
    res = await get_text_cache_keys(base_key)

    # В кеше меньше MIN_VARIANTS, Создаём новый текст
    if res == None:
        text_result = await get_text_for_set(req)
        translation_result = await get_translation_for_text(req, text_result)
        # Сохраняем новый вариант в общий Redis-кеш
        await save_text_cache_variant(
            base_key=base_key,
            text=text_result,
            text_translation=translation_result,
        )
        return {
            "text": text_result or "",
            "text_translation": translation_result or "",
        }

    # Есть готовые варианты
    base_key, text_key, translation_key = res
    text_raw, translation_raw = await asyncio.gather(
        cache.get(text_key),
        cache.get(translation_key),
    )

    text = json.loads(text_raw) if text_raw else None
    text_translation = json.loads(translation_raw) if translation_raw else None

    # Если какой-то вариант повреждён/неполный —
    # создаём новый
    if not text or not text_translation:
        backend_logger.warning(f"[TEXT CACHE] Broken cache variant: "f"{text_key}, {translation_key}")

        text = await get_text_for_set(req)

        text_translation = await get_translation_for_text(req, text)

        await save_text_cache_variant(
            base_key=base_key,
            text=text,
            text_translation=text_translation,
        )

    return {
        "text": text or "",
        "text_translation": text_translation or "",
    }

async def text_save(session, req: SetTextRequest):
    await session.execute(
        update(Set)
        .where(
            Set.id == req.set_id,
            Set.user_id == req.user_id
        )
        .values(
            generated_text=req.text,
            text_translation=req.text_translation,
            description=sorted(req.words)
        )
    )
    await session.commit()
