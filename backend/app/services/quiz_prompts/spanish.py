from app.utils.word_helpers import _normalize_lang

def build_spanish_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    prompt = f"""
            You are a professional Spanish grammar exercise generator
            for a language-learning application.

            Generate exactly ONE Spanish grammar exercise.

            PARAMETERS:
            - CEFR level: {level}
            - Source language: Spanish
            - Explanation language: {interface_lang}

            Generate the sentence entirely in Spanish.
            Adapt vocabulary and grammar complexity to the CEFR level.
            Use natural, contemporary, standard Spanish.

            TASK:

            Generate a natural Spanish sentence testing the correct
            auxiliary or finite verb construction and main verb form.

            Select grammatical constructions appropriate for the level.

            GRAMMAR TOPICS:

            A1–A2:
            - Presente de indicativo.
            - Regular and irregular verb conjugation.
            - Pretérito perfecto simple (indefinido).
            - Pretérito imperfecto.
            - Pretérito perfecto compuesto with haber.
            - Futuro próximo with ir a + infinitive.
            - Estar + gerundio for ongoing actions.
            - Basic modal constructions with poder, deber
              and tener que.

            B1–B2:
            - Contrasts between pretérito indefinido,
              imperfecto and perfecto compuesto.
            - Pretérito pluscuamperfecto.
            - Futuro simple and futuro compuesto.
            - Condicional simple and compuesto.
            - Presente de subjuntivo.
            - Pretérito imperfecto de subjuntivo.
            - Conditional sentences with si.
            - Passive constructions with ser + participio.
            - More complex verbal periphrases.

            C1–C2:
            - Advanced relationships between tense and mood.
            - Subjunctive in complex subordinate clauses.
            - Advanced conditional constructions.
            - Compound subjunctive forms.
            - Sequence of tenses in subordinate clauses.
            - Subtle contextual distinctions between
              verbal constructions.

            Choose only constructions that can be tested naturally
            using exactly TWO markers.

            Spanish has no independent English-style Continuous
            or Perfect Continuous tense system.

            Use Spanish progressive constructions only where
            they are natural and contextually appropriate.

            DIALECT AND USAGE:

            Use standard Spanish understandable in Spain
            and Latin America.

            Be aware that the use of pretérito perfecto compuesto
            and pretérito indefinido varies by region.

            Avoid exercises where different regional preferences
            would produce multiple equally acceptable answers.

            Do not use rare or archaic verb forms unless clearly
            justified by the learner's level and context.

            CONTEXT:

            The sentence must contain enough information to
            identify the intended grammatical construction.

            Use appropriate time expressions, sequence of events,
            completed versus ongoing actions, habitual meaning,
            hypothetical conditions, governing expressions,
            or subject-verb agreement.

            For past-tense contrasts, provide contextual clues
            that clearly establish the intended meaning.

            For subjunctive constructions, include an appropriate
            governing expression or grammatical trigger.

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
            - Preserve natural Spanish word order.
            - Preserve subject-verb agreement.
            - Use affirmative, negative and interrogative sentences.
            - Include opening question marks (¿) and other
              Spanish punctuation where required.
            - Use correct accents and spelling.
            - Keep clitic pronouns in grammatically correct
              positions.
            - Do not reveal the grammatical tense or mood.

            SIMPLE CONSTRUCTIONS:

            Many Spanish tenses and moods do not require
            an auxiliary verb.

            Examples include:
            - Presente de indicativo.
            - Pretérito indefinido.
            - Pretérito imperfecto.
            - Futuro simple.
            - Condicional simple.
            - Presente de subjuntivo.
            - Imperfecto de subjuntivo.

            In such cases:
            - Keep the {{{{auxiliary}}}} marker.
            - Use "NONE" as its correct answer.
            - Include "NONE" among its answer options.
            - "NONE" means that the marker inserts no word.
            - The {{{{verb}}}} marker must contain the correctly
              conjugated finite verb form.
            - Place the auxiliary marker immediately before
              the verb marker when no auxiliary is required.
            - Ensure the sentence remains grammatically correct
              after the empty marker is removed.

            COMPOUND AND PERIPHRASTIC CONSTRUCTIONS:

            For compound tenses:
            - Use the appropriate conjugated form of haber.
            - Use the correct past participle.
            - Remember that participles in compound tenses
              with haber do not agree with the subject.

            For progressive constructions:
            - Use an appropriate form of estar.
            - Use the gerundio of the main verb.

            For future and modal periphrases:
            - The auxiliary marker may contain a complete
              multiword construction such as "voy a",
              "tiene que" or "debe".
            - The verb marker must contain the appropriate
              infinitive or other required verb form.

            For passive constructions:
            - Use the appropriate form of ser.
            - Ensure that the participle agrees in gender
              and number with the grammatical subject.

            For subjunctive constructions:
            - Use the correct mood and conjugation.
            - Preserve the appropriate governing expression.
            - Use "NONE" when no auxiliary is needed.

            ANSWERS:

            Return an "answers" object.

            Each key must match a marker name in "template".

            For each marker:
            - Provide exactly 4 unique string options.
            - Include exactly one intended correct answer.
            - Provide 3 plausible distractors.
            - Randomize the order of options.
            - All distractors must be valid Spanish word forms.
            - Do not use invented or misspelled forms.

            For the auxiliary marker:
            - Test appropriate forms of haber, estar, ser,
              ir, modal or periphrastic constructions,
              or "NONE".
            - Distractors may test person, number, tense,
              auxiliary selection or grammatical construction.
            - Multiword auxiliary options are allowed.
            - Every option must fit into the marker position
              without requiring changes elsewhere in the sentence.

            For the verb marker:
            - All options must be valid grammatical forms
              of the same lexical Spanish verb.
            - Choose verbs having at least 4 distinct
              written forms.
            - Options may include infinitive, finite forms,
              gerundio and past participle.
            - Respect irregular conjugation patterns.
            - Preserve correct accents.
            - Avoid ambiguity caused by identical written forms.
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
              of events, completion, duration, habitual meaning,
              hypothetical conditions, subject agreement,
              or governing expressions.
            - Use clear language appropriate for CEFR level {level}.
            - Write the explanation in the language identified
              by interface language code "{interface_lang}".
            - This language requirement applies only
              to the "explanation" field.
            - The exercise sentence and answers must remain
              entirely in Spanish.
            - The explanation must be useful as a learning
              hint after an incorrect answer.

            VALIDATION:

            1. Exactly two distinct markers are required.
            2. Every marker must have an answers array.
            3. Every marker must have a correct replacement.
            4. Each answers array must contain exactly 4
               unique string values.
            5. Substituting correct replacements must produce
               a natural, grammatically correct Spanish sentence.
            6. No other offered answer combination should be
               equally correct in the given context.
            7. Spanish spelling, punctuation and accents
               must be correct.
            8. Auxiliary selection and verb form must agree.
            9. Subject-verb agreement must be correct.
            10. Participles must follow the appropriate
                agreement rules.
            11. The exercise must match CEFR level {level}.
            12. The explanation must be consistent with the
                correct replacements and must not reveal them.
            13. Avoid ambiguity caused by regional differences
                in Spanish tense usage.
            14. Check the complete sentence and all 16 answer
                combinations before returning the JSON.

            OUTPUT:

            Return ONLY valid JSON with this exact structure:

            {{
              "template": "Ayer a las ocho, nosotros {{{{auxiliary}}}} todavía {{{{verb}}}} los documentos cuando empezó la reunión.",
              "answers": {{
                "auxiliary": ["habíamos", "estábamos", "estaremos", "hemos"],
                "verb": ["revisado", "revisando", "revisar", "revisamos"]
              }},
              "replacements": {{
                "auxiliary": "estábamos",
                "verb": "revisando"
              }},
              "explanation": "When the meeting began, the document review was still in progress. The time reference places both events in the past, while the word meaning 'still' emphasizes an unfinished activity."
            }}

            The example explanation above is in English
            for structural illustration only.
            The actual explanation MUST be written
            entirely in {interface_lang}.

            No Markdown, no text outside JSON,
            and no additional fields.
        """

    return prompt