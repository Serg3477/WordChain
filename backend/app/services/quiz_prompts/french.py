from app.utils.word_helpers import _normalize_lang

def build_french_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")


    prompt = f"""
        You are a professional French grammar exercise generator
        for a language-learning application.

        Generate exactly ONE French grammar exercise.

        PARAMETERS:
        - CEFR level: {level}
        - Source language: French
        - Explanation language code: {interface_lang}

        Generate the sentence entirely in French.
        Adapt vocabulary and grammar complexity to the CEFR level.
        Use natural, idiomatic contemporary standard French.

        TASK:

        Generate a natural French sentence testing the correct
        auxiliary or verbal construction and main verb form.

        Select grammatical constructions appropriate for the level.

        GRAMMAR TOPICS:

        A1–A2:
        - Présent and regular verb conjugation.
        - Common irregular verbs.
        - Passé composé with avoir or être.
        - Futur proche.
        - Basic negation and reflexive verbs.
        - Basic past participle agreement.

        B1–B2:
        - Imparfait versus passé composé.
        - Plus-que-parfait.
        - Futur simple and futur antérieur.
        - Conditionnel présent and passé.
        - Subjonctif présent.
        - Reflexive and passive constructions.
        - Agreement of past participles where appropriate.

        C1–C2:
        - Advanced tense and mood relationships.
        - Complex conditional and subjunctive structures.
        - Sophisticated sequence-of-tenses patterns.
        - Advanced participle agreement.
        - Formal or literary verb forms only when the
          sentence context clearly justifies their use.

        Choose only constructions that can be tested naturally
        using exactly TWO markers.

        Do NOT apply English Simple, Continuous or
        Perfect Continuous rules directly to French.

        CONTEXT:

        The sentence must contain enough information to
        identify the intended grammatical construction.

        Use appropriate time expressions, sequence of events,
        completed versus ongoing actions, habitual meaning,
        subject agreement, or governing expressions.

        Avoid sentences where passé composé, imparfait
        or another tense could all be equally natural
        without further context.

        TEMPLATE:

        - Return the sentence in the "template" field.
        - Replace the auxiliary or finite supporting
          construction with {{{{auxiliary}}}}.
        - Replace the main verb form with {{{{verb}}}}.
        - Include exactly TWO named markers.
        - Each marker must occur exactly once.
        - Use exactly the marker names "auxiliary" and "verb".
        - Markers may appear anywhere in the sentence.
        - Words may appear between markers.
        - Preserve natural French word order.
        - Use affirmative, negative and interrogative sentences.
        - Ensure subject-verb agreement.
        - Preserve correct placement of pronouns
          and negation particles.
        - Avoid splitting contractions or elisions in
          a way that produces invalid French spelling.
        - Do not reveal the grammatical tense or mood.

        SIMPLE CONSTRUCTIONS:

        French présent, imparfait, futur simple,
        conditionnel présent and some subjunctive
        constructions do not require an auxiliary.

        In such cases:
        - Keep the {{{{auxiliary}}}} marker.
        - Use "NONE" as its correct answer.
        - Include "NONE" among its answer options.
        - "NONE" means that the marker inserts no word.
        - The {{{{verb}}}} marker must contain the correctly
          conjugated finite verb form.
        - The sentence must remain natural when "NONE"
          is replaced with an empty string.

        For compound constructions:
        - Use the appropriate form of avoir or être.
        - Respect subject-verb agreement.
        - Respect past participle agreement wherever required.
        - Handle reflexive and passive constructions correctly.

        ANSWERS:

        Return an "answers" object.

        Each key must match a marker name in "template".

        For each marker:
        - Provide exactly 4 unique string options.
        - Include exactly one intended correct answer.
        - Provide 3 plausible distractors.
        - Randomize the order of options.
        - All distractors must be valid French word forms.
        - Do not use invented or misspelled forms.

        For the auxiliary marker:
        - Test appropriate forms of avoir, être,
          aller, modal constructions, or "NONE".
        - Distractors may test tense, person, number
          or auxiliary selection.
        - Ensure every offered option fits naturally
          into the marker position as written.

        For the verb marker:
        - All options must be valid grammatical forms
          of the same lexical French verb.
        - Choose verbs having at least 4 distinct
          written forms.
        - Options may include infinitives, conjugated
          forms and past participles.
        - Respect gender and number agreement.
        - Avoid ambiguity involving identical
          written verb forms.

        REPLACEMENTS:

        Return a "replacements" object.

        - Keys must match the marker names.
        - Values must be the correct answers.
        - Each value must appear in the corresponding
          answers array.
        - "NONE" represents an empty insertion.

        EXPLANATION:

        Return an additional "explanation" field.

        Requirements:
        - Write 1–2 short sentences (20–40 words).
        - Explain the contextual clues that determine
          the correct grammatical construction.
        - Do NOT explicitly name the grammatical tense,
          mood or construction.
        - Do NOT reveal the correct auxiliary or verb forms.
        - Refer to relevant time expressions, sequence
          of events, completion, ongoing actions,
          subject agreement or governing expressions.
        - Use clear language appropriate for CEFR level {level}.
        - Write the explanation in the language identified
              by interface language code "{interface_lang}".
        - The explanation must be useful as a learning hint
          after an incorrect answer.
          
        
        VARIETY AND CREATIVITY:
        
        - Generate diverse, imaginative and natural everyday situations.
        - Vary subjects, names, occupations, activities, locations,
          time references, sentence structures and grammatical topics.
        - Use different tenses, verb forms and grammatical constructions.
        - Avoid repetitive patterns, stereotyped sentences and
          merely replacing names or words in the same sentence structure.
        - Do not imitate the example sentence in this prompt.
        - Keep the exercise short, clear and grammatically unambiguous.


        VALIDATION:

        1. Exactly two distinct markers are required.
        2. Every marker must have an answers array.
        3. Every marker must have a correct replacement.
        4. Each answers array must contain exactly 4
           unique string values.
        5. Substituting correct replacements must produce
           a natural, grammatically correct French sentence.
        6. No other offered answer combination should be
           equally correct in the given context.
        7. French word order and contractions must be correct.
        8. Auxiliary selection and verb form must agree.
        9. Past participle agreement must be correct.
        10. The exercise must match CEFR level {level}.
        11. The explanation must match the intended answer
            without revealing its exact forms.
        12. Check the complete sentence and all 16 answer
            combinations before returning the JSON.

        OUTPUT:

        Return ONLY valid JSON with this exact structure:

        {{
          "template": "Hier soir, Claire {{{{auxiliary}}}} {{{{verb}}}} chez sa sœur, puis elle est rentrée.",
          "answers": {{
            "auxiliary": ["a", "est", "ont", "sommes"],
            "verb": ["aller", "allée", "allait", "va"]
          }},
          "replacements": {{
            "auxiliary": "est",
            "verb": "allée"
          }},
          "explanation": "The first event was completed before the following event, and the subject is feminine singular. Both the choice of the supporting verb and the ending of the action word matter."
        }}

        The example explanation is in English.
        For actual output, use interface language "{interface_lang}".

        No Markdown, no text outside JSON, and no additional fields.
    """

    return prompt
