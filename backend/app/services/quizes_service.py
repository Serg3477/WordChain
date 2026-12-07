import json

from fastapi import HTTPException

from app.logger.logger import backend_logger
from app.utils.openai import _ask_text
from app.utils.word_helpers import _normalize_lang


async def quiz_sentence(req):
    src = _normalize_lang(req.source_lang, default="auto")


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
          }}
        }}
        
        No Markdown, explanations, translations, or additional fields.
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
