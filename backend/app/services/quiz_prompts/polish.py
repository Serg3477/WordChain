from app.utils.word_helpers import _normalize_lang

def build_polish_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    prompt = f"""
            You are a professional Polish grammar exercise generator
            for a language-learning application.

            Generate exactly ONE Polish grammar exercise.

            PARAMETERS:
            - CEFR level: {level}
            - Source language: Polish
            - Interface language code: {interface_lang}

            Generate the sentence entirely in Polish.
            Adapt vocabulary and grammar complexity to the CEFR level.
            Use natural, contemporary Standard Polish.

            TASK:

            Generate a natural Polish sentence testing the correct
            auxiliary or finite supporting construction and main verb form.

            Select grammatical constructions appropriate for the level.

            GRAMMAR TOPICS:

            A1–A2:
            - Czas teraźniejszy (present tense).
            - Regular and irregular verb conjugation.
            - Czas przeszły (past tense).
            - Gender and number agreement in past-tense forms.
            - Czas przyszły prosty with perfective verbs.
            - Czas przyszły złożony with imperfective verbs.
            - Basic perfective and imperfective aspect.
            - Basic modal verbs: móc, musieć, chcieć.
            - Basic reflexive verbs with się.
            - Affirmative, negative and interrogative sentences.

            B1–B2:
            - Advanced perfective versus imperfective aspect.
            - Past-tense agreement with gender and number.
            - Masculine-personal and non-masculine-personal
              plural distinctions.
            - Compound future with być and an infinitive.
            - Compound future with być and an appropriate
              gender- and number-marked l-form.
            - Tryb przypuszczający (conditional mood).
            - Conditional particles: bym, byś, by,
              byśmy and byście.
            - Tryb rozkazujący (imperative mood).
            - Passive constructions with być or zostać.
            - Passive participle agreement.
            - Modal and infinitive constructions.
            - Verb negation and word order.

            C1–C2:
            - Advanced aspectual distinctions.
            - Complex conditional constructions.
            - Advanced passive constructions.
            - Sequence of events and aspect in subordinate clauses.
            - Nuances of verb agreement.
            - Sophisticated modal and infinitive patterns.
            - Context-dependent verb forms and word order.

            Choose only constructions that can be tested naturally
            using exactly TWO markers.

            POLISH GRAMMATICAL CHARACTERISTICS:

            Polish does not have the English system of
            Simple, Continuous, Perfect and Perfect Continuous tenses.

            Do NOT apply English tense rules directly to Polish.

            The grammatical aspect of a Polish verb is essential.

            IMPERFECTIVE VERBS (NIEDOKONANY):

            - Express actions as processes, repeated actions,
              habits or without emphasizing completion.
            - Have genuine present-tense forms.
            - Form the future with an appropriate form of być
              plus an imperfective infinitive or l-form.
            - Examples: pisać, czytać, pracować.

            PERFECTIVE VERBS (DOKONANY):

            - Express actions as completed or viewed as a whole.
            - Their present-form conjugations normally
              express future meaning.
            - Do not combine a perfective infinitive with
              będę to form the regular compound future.
            - Examples: napisać, przeczytać, zrobić.

            IMPORTANT:

            Perfective and imperfective aspectual partners
            often have distinct infinitives and stems.

            Keep all four verb answer options as valid forms
            of ONE selected lexical verb and aspect.

            Do not mix aspectual partners in the verb options
            if that violates the same-lexeme requirement.

            CONTEXT:

            The sentence must contain enough information
            to clearly identify the intended grammatical form.

            Use appropriate contextual clues:
            - Time expressions.
            - Sequence of events.
            - Completion or repetition.
            - Duration and habitual meaning.
            - Subject gender and number.
            - Masculine-personal versus non-masculine-personal
              plural agreement.
            - Hypothetical conditions.
            - Modal meaning.
            - Passive constructions.
            - Word order.

            Avoid ambiguous sentences where more than one
            offered answer combination is grammatically valid.

            TEMPLATE:

            - Return the sentence in the "template" field.
            - Replace the auxiliary, modal, conditional particle
              or finite supporting construction
              with {{{{auxiliary}}}}.
            - Replace the main verb form with {{{{verb}}}}.
            - Include exactly TWO named markers.
            - Each marker must occur exactly once.
            - Use exactly the marker names "auxiliary" and "verb".
            - Markers may appear anywhere in the sentence.
            - Words may appear between markers.
            - Preserve natural Polish word order.
            - Preserve subject-verb agreement.
            - Preserve correct gender and number agreement.
            - Use correct Polish characters and spelling.
            - Preserve correct negation and reflexive particles.
            - Use affirmative, negative and interrogative sentences.
            - Do not reveal the grammatical tense or mood.

            SIMPLE CONSTRUCTIONS:

            Most Polish present, past and simple future forms
            do not require a separate auxiliary verb.

            Examples include:
            - Present forms of imperfective verbs.
            - Past tense forms.
            - Simple future forms of perfective verbs.
            - Most imperative constructions.

            In such cases:
            - Keep the {{{{auxiliary}}}} marker.
            - Use "NONE" as its correct answer.
            - Include "NONE" among its answer options.
            - "NONE" means that the marker inserts no word.
            - The {{{{verb}}}} marker contains the appropriate
              fully conjugated verb form.
            - Place the auxiliary marker immediately before
              the verb marker when no auxiliary is required.
            - Ensure the sentence remains grammatically correct
              when "NONE" is replaced with an empty string.

            PAST TENSE:

            - Past forms change according to person, number
              and grammatical gender.
            - For first-person singular, distinguish forms
              such as robiłem and robiłam.
            - For plural subjects, distinguish forms such as
              pracowali and pracowały.
            - Make subject gender and number unambiguous.
            - Avoid cases where subject gender is unknown.

            COMPOUND FUTURE:

            - Use the appropriate future form of być:
              będę, będziesz, będzie, będziemy,
              będziecie, będą.
            - Combine it ONLY with imperfective verbs.
            - The main verb may use the infinitive or
              the appropriate gendered l-form.
            - Both constructions can be grammatically correct.

            IMPORTANT:
            - Never include both the infinitive and a compatible
              l-form of the same verb among answer options
              when either would create an equally correct sentence.
            - Ensure that only ONE combination is correct.
            - Respect gender and number when using an l-form.

            CONDITIONAL MOOD:

            - Use natural conditional constructions.
            - Conditional particles may include:
              bym, byś, by, byśmy and byście.
            - Particles may attach to the verb or occur
              separately in an appropriate syntactic position.
            - For separate particles, use natural word order.
            - Respect subject gender and number.
            - Avoid artificial placement or separation
              of conditional particles.
            - Use only sentences compatible with the
              two-marker template.

            MODAL CONSTRUCTIONS:

            - Use conjugated modal verbs such as:
              móc, musieć, chcieć, powinien.
            - The auxiliary marker contains the correctly
              conjugated modal construction.
            - The verb marker contains the required infinitive.
            - Respect person, number, gender and tense.

            PASSIVE CONSTRUCTIONS:

            - Use appropriate forms of być or zostać.
            - The verb marker contains the passive participle.
            - Ensure agreement with the grammatical subject
              in gender, number and case.
            - Prefer contexts with a clear event or state meaning.
            - Avoid ambiguous passive interpretations.

            NEGATION AND REFLEXIVE VERBS:

            - Preserve correct placement of nie and się.
            - Avoid splitting particles in unnatural positions.
            - Ensure that negation does not create an unintended
              alternative grammatical answer.
            - Preserve the correct government and case
              of surrounding nouns and pronouns.
            - Do not require changes outside the two markers
              to make the correct sentence grammatical.

            ANSWERS:

            Return an "answers" object.

            Each key must match a marker name in "template".

            For each marker:
            - Provide exactly 4 unique string options.
            - Include exactly one intended correct answer.
            - Provide 3 plausible distractors.
            - Randomize the order of options.
            - All distractors must be valid Polish word forms.
            - Do not use invented or misspelled forms.

            For the auxiliary marker:
            - Test appropriate forms of być, zostać,
              modal verbs, conditional particles, or "NONE".
            - Distractors may test person, number, gender,
              tense, mood or construction.
            - Multiword options are allowed.
            - Every option must fit the marker position
              without modifying other words.

            For the verb marker:
            - All options must be valid forms of the same
              lexical Polish verb.
            - Choose verbs with at least 4 distinct
              written grammatical forms.
            - Options may include infinitives, finite forms,
              gendered past forms and passive participles.
            - Preserve aspect and correct Polish spelling.
            - Respect person, number, gender and case.
            - Avoid identical written forms.
            - Use grammatically meaningful distractors.

            REPLACEMENTS:

            Return a "replacements" object.

            - Keys must match the marker names.
            - Values must be the correct answers.
            - Each value must appear in its corresponding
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
              of events, completion, repetition, duration,
              subject gender, number or hypothetical meaning.
            - Use clear language appropriate for CEFR level {level}.
            - Write the explanation in the language identified
              by interface language code "{interface_lang}".
            - The explanation must be entirely in that language.
            - This requirement applies only to "explanation".
            - The exercise sentence and answers remain
              entirely in Polish.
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
            4. Each answers array must contain exactly
               4 unique string values.
            5. Substituting correct replacements must produce
               a natural, grammatically correct Polish sentence.
            6. No other offered answer combination should be
               equally correct in the given context.
            7. Polish spelling and word order must be correct.
            8. Verb aspect and conjugation must be correct.
            9. Subject-verb agreement must be correct.
            10. Gender and number agreement must be correct.
            11. Passive participle agreement must be correct.
            12. The exercise must match CEFR level {level}.
            13. The explanation must not reveal the answers.
            14. Check the complete sentence and all 16 answer
                combinations before returning the JSON.

            OUTPUT:

            Return ONLY valid JSON with this exact structure:

            {{
              "template": "Wczoraj list {{{{auxiliary}}}} {{{{verb}}}} przez sekretarkę.",
              "answers": {{
                "auxiliary": ["została", "został", "zostali", "zostało"],
                "verb": ["napisane", "napisana", "napisany", "napisani"]
              }},
              "replacements": {{
                "auxiliary": "został",
                "verb": "napisany"
              }},
              "explanation": "The sentence describes a completed action performed on a masculine singular noun. The grammatical subject determines the agreement of both the supporting verb and the participle."
            }}

            The example explanation above is in English
            for structural illustration only.

            The actual explanation MUST be written
            entirely in the language identified
            by interface language code "{interface_lang}".

            No Markdown, no text outside JSON,
            and no additional fields.
        """

    return prompt