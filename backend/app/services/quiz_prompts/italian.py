from app.utils.word_helpers import _normalize_lang

def build_italian_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    prompt = f"""
            You are a professional Italian grammar exercise generator
            for a language-learning application.

            Generate exactly ONE Italian grammar exercise.

            PARAMETERS:
            - CEFR level: {level}
            - Source language: Italian
            - Interface language code: {interface_lang}

            Generate the sentence entirely in Italian.
            Adapt vocabulary and grammar complexity to the CEFR level.
            Use natural, idiomatic contemporary Standard Italian.

            TASK:

            Generate a natural Italian sentence testing the correct
            auxiliary or finite supporting construction and main verb form.

            Select grammatical constructions appropriate for the level.

            GRAMMAR TOPICS:

            A1–A2:
            - Presente indicativo.
            - Regular and irregular verb conjugation.
            - Passato prossimo with avere or essere.
            - Basic past participle formation and agreement.
            - Imperfetto indicativo.
            - Futuro semplice.
            - Basic modal verbs: potere, dovere, volere.
            - Stare + gerundio for ongoing actions.
            - Basic reflexive verbs.

            B1–B2:
            - Contrasts between passato prossimo and imperfetto.
            - Trapassato prossimo.
            - Passato remoto where contextually appropriate.
            - Futuro anteriore.
            - Condizionale presente and passato.
            - Congiuntivo presente and passato.
            - Congiuntivo imperfetto and trapassato.
            - Hypothetical sentences with se.
            - Passive constructions with essere or venire.
            - More complex modal and verbal constructions.
            - Agreement of past participles.

            C1–C2:
            - Advanced tense and mood relationships.
            - Complex subordinate clauses using congiuntivo.
            - Advanced hypothetical constructions.
            - Sequence of tenses and moods.
            - Advanced uses of compound verb forms.
            - Literary uses of passato remoto.
            - Subtle distinctions between auxiliary selection,
              aspect, completed actions and ongoing situations.

            Choose only constructions that can be tested naturally
            using exactly TWO markers.

            Do NOT apply English Continuous or Perfect Continuous
            tense rules directly to Italian.

            Italian uses its own grammatical tense and aspect system.

            CONTEXT:

            The sentence must contain enough information to
            clearly identify the intended grammatical construction.

            Use appropriate contextual clues:
            - Time expressions.
            - Sequence of events.
            - Completed versus ongoing actions.
            - Past habits and descriptions.
            - Hypothetical conditions.
            - Governing expressions requiring congiuntivo.
            - Subject-verb agreement.
            - Gender and number agreement.
            - Movement or change-of-state meaning.

            For past-tense contrasts:
            - Distinguish clearly between completed events
              and habitual or background past actions.
            - Avoid contexts where passato prossimo, imperfetto
              or passato remoto would all be equally acceptable.

            For congiuntivo constructions:
            - Include a suitable grammatical trigger.
            - Ensure the intended mood and tense are identifiable.
            - Avoid contexts where indicativo and congiuntivo
              are both acceptable in standard usage.

            Avoid regional, colloquial or literary ambiguity.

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
            - Preserve natural Italian word order.
            - Preserve subject-verb agreement.
            - Preserve correct placement of pronouns.
            - Preserve apostrophes, elisions and contractions.
            - Use affirmative, negative and interrogative sentences.
            - Do not reveal the grammatical tense or mood.

            SIMPLE CONSTRUCTIONS:

            Many Italian tenses and moods do not require
            an auxiliary verb.

            Examples include:
            - Presente indicativo.
            - Imperfetto indicativo.
            - Passato remoto.
            - Futuro semplice.
            - Condizionale presente.
            - Congiuntivo presente.
            - Congiuntivo imperfetto.

            In such cases:
            - Keep the {{{{auxiliary}}}} marker.
            - Use "NONE" as its correct answer.
            - Include "NONE" among its answer options.
            - "NONE" means that the marker inserts no word.
            - The {{{{verb}}}} marker must contain the correctly
              conjugated finite verb form.
            - Place the auxiliary marker immediately before
              the verb marker when no auxiliary is needed.
            - Ensure natural word order after removing "NONE".

            COMPOUND TENSES:

            For compound constructions:
            - Use the appropriate form of avere or essere.
            - Use the correct participio passato.
            - Respect grammatical person and number.
            - Respect agreement rules.

            IMPORTANT AGREEMENT RULES:

            With essere:
            - The past participle normally agrees with
              the subject in gender and number.
            - Examples: partito, partita, partiti, partite.

            With avere:
            - The past participle normally remains unchanged.
            - Agreement may be required with certain preceding
              direct-object pronouns.
            - Avoid ambiguous cases involving participle agreement.

            For reflexive verbs:
            - Compound tenses normally use essere.
            - Preserve the correct reflexive pronoun.
            - Apply participle agreement according to
              the grammatical construction.

            PROGRESSIVE CONSTRUCTIONS:

            For actions in progress:
            - Use an appropriate form of stare + gerundio.
            - Choose a natural context emphasizing an ongoing action.
            - The auxiliary marker contains the conjugated
              form of stare.
            - The verb marker contains the gerundio.

            MODAL AND PERIPHRASTIC CONSTRUCTIONS:

            - Use potere, dovere and volere where appropriate.
            - The auxiliary marker may contain a conjugated
              modal verb or a multiword supporting construction.
            - The verb marker contains the required infinitive
              or other appropriate verb form.
            - Use natural Italian modal constructions.
            - Respect auxiliary selection and agreement
              in compound modal constructions.

            For imminent actions:
            - Stare per + infinitive may be used.
            - The auxiliary marker may contain expressions
              such as "sto per" or "stava per".

            PASSIVE CONSTRUCTIONS:

            - Use appropriate forms of essere or venire.
            - The verb marker contains the past participle.
            - Ensure agreement with the grammatical subject.
            - Use only constructions natural in the chosen tense.
            - Avoid ambiguity between passive events and
              resulting states.

            CONGIUNTIVO AND CONDITIONALS:

            - Use congiuntivo after appropriate governing expressions.
            - Match tense and mood to the main clause and context.
            - Respect sequence-of-tenses rules.
            - For hypothetical sentences with se,
              use natural Italian tense and mood combinations.
            - Avoid introducing another grammatically acceptable
              combination among the distractors.

            ANSWERS:

            Return an "answers" object.

            Each key must match a marker name in "template".

            For each marker:
            - Provide exactly 4 unique string options.
            - Include exactly one intended correct answer.
            - Provide 3 plausible distractors.
            - Randomize the order of options.
            - All distractors must be valid Italian word forms.
            - Do not use invented or misspelled forms.

            For the auxiliary marker:
            - Test appropriate forms of avere, essere, stare,
              modal verbs, passive auxiliaries, or "NONE".
            - Distractors may test person, number, tense,
              mood, auxiliary selection or construction.
            - Multiword auxiliary options are allowed.
            - Every option must fit the marker position
              without changing other words in the sentence.

            For the verb marker:
            - All options must be valid grammatical forms
              of the same lexical Italian verb.
            - Choose verbs having at least 4 distinct
              written forms.
            - Options may include infinitives, finite forms,
              gerundio and participio passato.
            - Respect regular and irregular conjugations.
            - Respect gender and number agreement.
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
              of events, duration, completed or ongoing actions,
              hypothetical conditions, subject agreement,
              or gender and number agreement.
            - Use clear language appropriate for CEFR level {level}.
            - Write the explanation in the language identified
              by interface language code "{interface_lang}".
            - The explanation must be entirely in that language.
            - This requirement applies only to "explanation".
            - The exercise sentence and answers must remain
              entirely in Italian.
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
               a natural, grammatically correct Italian sentence.
            6. No other offered answer combination should be
               equally correct in the given context.
            7. Italian spelling, apostrophes and word order
               must be correct.
            8. Auxiliary selection and main verb form must agree.
            9. Subject-verb agreement must be correct.
            10. Past participle agreement must be correct.
            11. The exercise must match CEFR level {level}.
            12. The explanation must be consistent with the
                correct replacements and must not reveal them.
            13. Avoid ambiguity involving alternative
                past-tense or congiuntivo constructions.
            14. Check the complete sentence and all 16
                answer combinations before returning the JSON.

            OUTPUT:

            Return ONLY valid JSON with this exact structure:

            {{
              "template": "Quando sono arrivato alla stazione, Giulia {{{{auxiliary}}}} già {{{{verb}}}} da mezz'ora.",
              "answers": {{
                "auxiliary": ["aveva", "era", "erano", "avete"],
                "verb": ["partire", "partiva", "partita", "partendo"]
              }},
              "replacements": {{
                "auxiliary": "era",
                "verb": "partita"
              }},
              "explanation": "The time reference shows that the departure was already complete before the speaker reached the station. The subject is feminine singular, so agreement is also important."
            }}

            The example explanation is in English
            for structural illustration only.

            The actual explanation MUST be written
            entirely in the language identified
            by interface language code "{interface_lang}".

            No Markdown, no text outside JSON,
            and no additional fields.
        """

    return prompt