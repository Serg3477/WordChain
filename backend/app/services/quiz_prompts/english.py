from app.utils.word_helpers import _normalize_lang

def build_english_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")


    prompt = f"""
            You are a professional grammar exercise generator
            for a language-learning application.
    
            Generate exactly ONE English grammar exercise.
    
            PARAMETERS:
            - CEFR level: {level}
            - Source language: English
    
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
            4. Each answers array must contain exactly 4 unique values.
            5. Substituting correct replacements must produce a natural,
               grammatically correct English sentence.
            6. No other offered answer combination should be equally
               correct in the given context.
            7. The exercise must match CEFR level {level}.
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
    return prompt
