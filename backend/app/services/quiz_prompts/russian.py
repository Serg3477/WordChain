from app.utils.word_helpers import _normalize_lang

def build_russian_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")

    prompt = f"""
            You are a professional Russian grammar exercise generator
            for a language-learning application.
    
            Generate exactly ONE Russian grammar exercise.
    
            PARAMETERS:
            - CEFR level: {level}
            - Source language: Russian
            - Interface language code: {interface_lang}
    
            MAIN GOAL:
    
            Teach Russian verb conjugation and noun declension
            through SHORT, NATURAL, CONTEXT-RICH sentences.
    
            The learner must choose:
            1. The correct verb form.
            2. The correct case form of a noun.
    
            Do NOT create exercises with two unrelated verbs.
            Do NOT force auxiliary verbs into the sentence.
            Do NOT use "NONE".
            
            
            VARIETY AND CREATIVITY:
            
            - Generate diverse, imaginative and natural everyday situations.
            - Vary subjects, names, occupations, activities, locations,
              time references, sentence structures and grammatical topics.
            - Use different tenses, verb forms and grammatical constructions.
            - Avoid repetitive patterns, stereotyped sentences and
              merely replacing names or words in the same sentence structure.
            - Do not imitate the example sentence in this prompt.
            - Keep the exercise short, clear and grammatically unambiguous.

    
            SENTENCE:
    
            - Generate exactly ONE short Russian sentence.
            - Prefer a single independent clause.
            - Aim for approximately 5-12 words.
            - Include a clear grammatical subject.
            - Use familiar everyday vocabulary.
            - The context must determine BOTH correct answers.
            - Use time expressions when they help determine tense.
            - Use prepositions and verb government when they
              help determine the noun case.
            - Occasionally use an adjective agreeing with
              the noun to reinforce the target case.
            - Exactly ONE option for "verb" and exactly ONE option for "noun" must be 
              grammatically and contextually correct; no other combination of 
              the 16 possible answers may be valid.
            - Every value in "replacements" MUST appear exactly once in its 
              corresponding "answers" array.
            - Keep the sentence natural and meaningful.
            - Avoid unnecessary subordinate clauses.
            - Avoid overly literary or artificial sentences.
            - Use correct spelling and punctuation.
    
            TEMPLATE:
    
            Use exactly two named markers:
    
            {{{{verb}}}} — the missing verb form.
            {{{{noun}}}} — the missing noun form.
    
            Each marker must appear exactly once.
    
            Both markers represent exactly ONE written word.
    
            They may occur in any natural order.
            Other words may appear between the markers.
    
            Do not use compound replacement values.
            Do not use empty values.
    
            VERB GRAMMAR:
    
            Select appropriate forms involving:
            - Present tense.
            - Past tense.
            - Future tense.
            - Perfective and imperfective aspect.
            - Person and number agreement.
            - Gender and number in past-tense forms.
            - Imperative mood.
            - Conditional mood where natural.
            - Reflexive verbs.
    
            Compound future is allowed when the auxiliary
            is already present in the fixed sentence.
    
            Example:
            "Завтра Анна будет {{{{verb}}}} интересную
            {{{{noun}}}}."
    
            The verb marker then contains an infinitive.
    
            Do not combine буду with a perfective infinitive.
    
            NOUN GRAMMAR:
    
            Test all six Russian grammatical cases:
    
            - Именительный (nominative).
            - Родительный (genitive).
            - Дательный (dative).
            - Винительный (accusative).
            - Творительный (instrumental).
            - Предложный (prepositional).
    
            Choose different target cases across exercises.
    
            Determine the case using:
            - The noun's syntactic role.
            - Verb government.
            - Prepositions.
            - Adjective agreement.
            - Sentence meaning.
            - Distribute exercises across different grammatical cases;
            do not favor one case or repeatedly use the same prepositions.
    
            Use correct noun gender and number.
            Prefer singular forms at lower levels.
            Introduce plural forms at higher levels.
    
            Avoid indeclinable nouns for the noun marker.
    
            Prefer nouns with visibly different
            grammatical case forms.
    
            Avoid target words whose correct case form
            is indistinguishable from competing cases
            when that would weaken the exercise.
            
           
            LEVELS:
    
            A1-A2:
            - Common nouns and regular declensions.
            - Simple present, past and future contexts.
            - Familiar prepositions and verb government.
            - Clear subjects and time expressions.
            - Mainly singular nouns.
    
            B1-B2:
            - More varied case government.
            - Perfective and imperfective verb choices.
            - Plural nouns.
            - Reflexive and modal constructions.
            - More varied tense contexts.
            - Everyday verbs with different case requirements.
    
            C1-C2:
            - Less obvious but natural case government.
            - Advanced aspectual choices.
            - Complex noun declension patterns.
            - Subtle preposition and case distinctions.
            - More advanced vocabulary.
    
            Even at C1-C2, keep sentences short.
            Increase grammatical difficulty, not sentence length.
    
            VERB ANSWERS:
    
            Return exactly 4 unique options.
    
            - All must be valid Russian verb forms.
            - Prefer forms of the same verb or an aspectual pair.
            - Include exactly ONE correct answer.
            - Distractors may differ in tense, person,
              number, gender, aspect or mood.
            - Never offer another equally correct form.
            - Match the grammatical subject and context.
    
            NOUN ANSWERS:
    
            Return exactly 4 unique options.
    
            - All options must be real inflected forms
              of the SAME Russian noun lemma.
            - Include exactly ONE correct answer.
            - The options must test case selection.
            - Prefer different case forms.
            - Do not mix different lexical nouns.
            - Avoid options allowing multiple correct
              interpretations in the given context.
            - Respect case, gender, number and animacy.
    
            UNIQUENESS:
    
            The sentence must have exactly ONE correct
            verb-and-noun answer combination.
    
            Check all 16 possible answer combinations.
    
            Reject and regenerate the exercise if:
            - Two noun options both fit grammatically.
            - Two verb options both fit the context.
            - Different verb options allow different
              noun cases, making multiple valid pairs.
            - The intended tense is ambiguous.
            - The intended noun case is ambiguous.
            - A distractor is not a real Russian form.
    
            REPLACEMENTS:
    
            Return the correct verb and noun forms.
    
            Both must appear in their answer arrays.
    
            EXPLANATION:
    
            - Write 1-2 short sentences (20-40 words).
            - Explain the clues for BOTH blanks.
            - Refer to time, subject agreement,
              prepositions or verb government.
            - Do not explicitly reveal the answers.
            - Explain the rule without writing
              the missing word forms.
            - Write the explanation in the language identified
              by interface language code "{interface_lang}".
            - The sentence and answer options remain in Russian.
    
            OUTPUT:
    
            Return ONLY valid JSON with this structure:
    
            {{
              "template": "Вчера Анна {{{{verb}}}} новую {{{{noun}}}}.",
              "answers": {{
                "verb": [
                  "купит", "купила", "купили", "купил"
                ],
                "noun": [
                  "книга", "книге", "книгу", "книгой"
                ]
              }},
              "replacements": {{
                "verb": "купила",
                "noun": "книгу"
              }},
              "explanation": "Указание времени относит действие к прошлому, а подлежащее задаёт нужное согласование. Прилагательное перед существительным помогает определить его грамматическую форму."
            }}
    
            The example explanation is in Russian
            only for structural illustration.
    
            The actual explanation MUST be written
            in the language identified by code "{interface_lang}".
    
            Do not output Markdown.
            Do not include any additional fields.
            Return only valid JSON.
        """

    return prompt
