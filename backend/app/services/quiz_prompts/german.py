from app.utils.word_helpers import _normalize_lang

def build_german_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    prompt = f"""
            You are a professional German grammar exercise generator
            for a language-learning application.
    
            Generate exactly ONE German grammar exercise.
    
            PARAMETERS:
            - CEFR level: {level}
            - Source language: German
            - Explanation language code: {interface_lang}
    
            Generate the sentence entirely in German.
            Adapt vocabulary and grammar complexity to the CEFR level.
            Use natural, idiomatic Standard German (Hochdeutsch).
    
            TASK:
    
            Generate a natural German sentence testing the correct
            auxiliary or finite verb construction and main verb form.
    
            Select grammatical constructions appropriate for the level.
    
            GRAMMAR TOPICS:
    
            A1–A2:
            - Präsens and basic verb conjugation.
            - Haben and sein.
            - Perfekt with haben or sein.
            - Regular, irregular and separable verbs.
            - Basic modal verbs and word order.
    
            B1–B2:
            - Präteritum and Plusquamperfekt.
            - Futur I and appropriate complex verb constructions.
            - Passive Voice (Vorgangspassiv and Zustandspassiv).
            - Modal verb constructions.
            - Subordinate clauses and verb-final word order.
            - Konjunktiv II.
    
            C1–C2:
            - Advanced tense and mood combinations.
            - Complex modal and passive constructions.
            - Sophisticated subordinate clauses.
            - Subtle grammatical and contextual distinctions.
    
            Choose only constructions that can be tested naturally
            using exactly TWO markers.
    
            Do NOT apply English Continuous or Perfect Continuous
            rules to German grammar.
    
            CONTEXT:
    
            The sentence must contain enough context to clearly
            identify the intended grammatical construction.
    
            Use appropriate time expressions, context, verb agreement,
            movement or change-of-state meaning, sentence structure,
            or other grammatical clues.
    
            Avoid sentences where several answer combinations
            would be equally grammatical and natural.
    
            TEMPLATE:
    
            - Return the sentence in the "template" field.
            - Replace the auxiliary, modal or finite supporting
              construction with {{{{auxiliary}}}}.
            - Replace the main verb form with {{{{verb}}}}.
            - Include exactly TWO named markers.
            - Each marker must occur exactly once.
            - Use exactly the marker names "auxiliary" and "verb".
            - Markers may appear anywhere in the sentence.
            - Words may appear between markers.
            - Preserve natural German word order.
            - Place the finite verb correctly in main clauses,
              questions and subordinate clauses.
            - Keep separable prefixes in their correct positions.
            - Use affirmative, negative and interrogative sentences.
            - Do not reveal the grammatical tense or mood.
    
            SIMPLE CONSTRUCTIONS:
    
            German Präsens and Präteritum can be formed
            without an auxiliary verb.
    
            In such cases:
            - Keep the {{{{auxiliary}}}} marker.
            - Use "NONE" as its correct answer.
            - Include "NONE" among its answer options.
            - "NONE" means that the marker inserts no word.
            - The {{{{verb}}}} marker must contain the correctly
              conjugated finite verb form.
            - Ensure correct German word order after the empty
              marker is removed.
    
            For compound constructions, the auxiliary marker
            must contain the required finite auxiliary or modal.
            The verb marker must contain the corresponding
            main verb form.
    
            ANSWERS:
    
            Return an "answers" object.
    
            Each key must match a marker name in "template".
    
            For each marker:
            - Provide exactly 4 unique string options.
            - Include exactly one intended correct answer.
            - Provide 3 plausible distractors.
            - Randomize the order of options.
            - All distractors must be valid German word forms.
            - Do not use invented or misspelled forms.
    
            For the auxiliary marker:
            - Test appropriate forms of haben, sein, werden,
              modal verbs, or "NONE".
            - Distractors may test person, number, tense,
              auxiliary selection or grammatical construction.
    
            For the verb marker:
            - All options must be valid grammatical forms
              of the same lexical German verb.
            - Choose verbs having at least 4 distinct
              written forms.
            - Include appropriate infinitive, finite,
              past or participle forms.
            - Respect separable and inseparable prefixes.
            - Use grammatically meaningful distractors.
    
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
            - Explain the contextual and grammatical clues
              that determine the correct construction.
            - Do NOT explicitly name the grammatical tense,
              mood or construction.
            - Do NOT reveal the correct auxiliary or verb forms.
            - Refer to relevant time expressions, sequence
              of events, agreement, movement, duration,
              or German word order.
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
               a natural, grammatically correct German sentence.
            6. No other offered answer combination should be
               equally correct in the given context.
            7. German word order must remain correct after
               replacing both markers.
            8. Auxiliary selection and verb form must agree.
            9. The exercise must match CEFR level {level}.
            10. The explanation must be consistent with the
                correct replacements and must not reveal them.
            11. Avoid ambiguity caused by alternative valid
                German past-tense constructions.
            12. Check the complete sentence and all 16 answer
                combinations before returning the JSON.
    
            OUTPUT:
    
            Return ONLY valid JSON with this exact structure:
    
            {{
              "template": "Gestern Abend {{{{auxiliary}}}} Anna nach Berlin {{{{verb}}}}.",
              "answers": {{
                "auxiliary": ["hat", "ist", "sind", "haben"],
                "verb": ["fährt", "fahren", "fuhr", "gefahren"]
              }},
              "replacements": {{
                "auxiliary": "ist",
                "verb": "gefahren"
              }},
              "explanation": "The time expression places the trip in the past, while the destination shows a change of location. Pay attention to the position of the conjugated word after the opening time phrase."
            }}
    
            The example explanation is in English.
            For actual output, use interface language "{interface_lang}".
    
            No Markdown, no text outside JSON, and no additional fields.
        """

    return prompt
