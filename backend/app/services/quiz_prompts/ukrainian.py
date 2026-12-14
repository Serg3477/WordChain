from app.utils.word_helpers import _normalize_lang

def build_ukrainian_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = _normalize_lang(req.interface_lang, default="en")


def build_ukrainian_quiz_prompt(req) -> str:
    level = req.level
    interface_lang = req.interface_lang

    prompt = f"""
        You are a professional Ukrainian grammar exercise generator
        for a language-learning application.

        Generate exactly ONE Ukrainian grammar exercise.

        PARAMETERS:
        - CEFR level: {level}
        - Source language: Ukrainian
        - Interface language code: {interface_lang}

        MAIN GOAL:

        Teach Ukrainian verb conjugation and noun declension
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

        - Generate exactly ONE short Ukrainian sentence.
        - Prefer a single independent clause.
        - Aim for approximately 5-12 words.
        - Include a clear grammatical subject,
          except in natural imperative constructions.
        - Use natural contemporary Standard Ukrainian.
        - Use familiar everyday vocabulary.
        - The context must determine BOTH correct answers.
        - Use time expressions when necessary.
        - Use prepositions and verb government
          to make the noun case identifiable.
        - Exactly ONE option for "verb" and exactly ONE option for "noun" must be 
          grammatically and contextually correct; no other combination of 
          the 16 possible answers may be valid.
        - Every value in "replacements" MUST appear exactly once in its 
          corresponding "answers" array.
        - Occasionally use agreeing adjectives.
        - Avoid long subordinate clauses.
        - Avoid unnecessary syntactic complexity.
        - Use correct Ukrainian spelling and punctuation.
        - Do not use Russian words or mixed-language forms.

        TEMPLATE:

        Use exactly two named markers:

        {{{{verb}}}} — the missing verb form.
        {{{{noun}}}} — the missing noun form.

        Each marker must appear exactly once.

        Each replacement must be ONE written word.

        Markers may appear in either order
        according to natural Ukrainian word order.

        Do not use "NONE" or empty replacements.

        VERB GRAMMAR:

        Test:
        - Present tense.
        - Past tense.
        - Future tense.
        - Perfective and imperfective aspect.
        - Person and number agreement.
        - Gender and number in past forms.
        - Imperative mood.
        - Conditional mood.
        - Reflexive verbs.
        - Natural modal constructions.

        UKRAINIAN FUTURE:

        Ukrainian imperfective verbs can form the future
        using either:
        - бути + infinitive: буду читати.
        - A synthetic future form: читатиму.

        Perfective verbs use conjugated
        non-past forms to express future meaning.

        Both imperfective future constructions are valid.

        Do not offer these two alternatives
        as competing answers if both would fit
        the same sentence and context.

        Compound future is allowed when an appropriate
        auxiliary is already present in the fixed text.

        NOUN GRAMMAR:

        Test all SEVEN Ukrainian grammatical cases:

        - Називний (nominative).
        - Родовий (genitive).
        - Давальний (dative).
        - Знахідний (accusative).
        - Орудний (instrumental).
        - Місцевий (locative).
        - Кличний (vocative).

        Select a different target case across exercises.

        Determine the correct case through:
        - Syntactic function.
        - Verb government.
        - Prepositions.
        - Agreement with adjectives.
        - Direct address for vocative.
        - Sentence meaning.
        - Distribute exercises across different grammatical cases;
        do not favor one case or repeatedly use the same prepositions.

        VOCATIVE CASE:

        - Use natural direct-address constructions.
        - Include correct punctuation.
        - The noun marker must contain a vocative form.
        - The verb marker should normally test an
          appropriate imperative or another
          naturally related verb form.
        - Avoid polite singular/plural ambiguity.

        LOCATIVE CASE:

        - Use appropriate locative prepositions,
          such as у, в, на or при.
        - Distinguish location from direction.
        - Ensure the chosen noun has a valid locative form.

        CASE SELECTION:

        - Prefer nouns with visibly distinct forms.
        - Avoid indeclinable nouns as the target.
        - Use common singular nouns at lower levels.
        - Introduce plural and irregular forms later.
        - Avoid ambiguous grammatical case alternatives.
        - Respect animacy and declension patterns.

        LEVELS:

        A1-A2:
        - Common nouns and regular declension.
        - Clear time references.
        - Simple present, past and future forms.
        - Common prepositions and verb government.
        - Basic nominative, genitive, dative,
          accusative, instrumental and locative cases.
        - Simple vocative examples where suitable.

        B1-B2:
        - More complex case government.
        - Perfective and imperfective contrasts.
        - Compound and synthetic future.
        - Plural noun forms.
        - Imperative and conditional constructions.
        - Less obvious preposition-case combinations.

        C1-C2:
        - Irregular declension patterns.
        - Advanced aspectual distinctions.
        - More subtle case government.
        - Complex prepositional relationships.
        - Advanced vocabulary and stylistic nuance.

        At ALL levels, keep sentences relatively short.

        VERB ANSWERS:

        Provide exactly 4 unique string options.

        - Use real Ukrainian verb forms.
        - Prefer one lexical verb or an aspectual pair.
        - Distractors may test person, number,
          gender, aspect, tense or mood.
        - Include exactly ONE correct answer.
        - Avoid grammatically equivalent alternatives.
        - Respect standard Ukrainian conjugation.

        NOUN ANSWERS:

        Provide exactly 4 unique string options.

        - All options must be genuine forms
          of the SAME Ukrainian noun lemma.
        - Include exactly ONE correct answer.
        - Distractors should represent different
          case forms wherever possible.
        - Do not use unrelated nouns.
        - Avoid competing correct case forms.
        - Respect gender, number and animacy.

        UNIQUENESS:

        Check all 16 possible answer combinations.

        Reject the exercise if:
        - More than one verb form is acceptable.
        - More than one noun form is acceptable.
        - Different verb choices allow different
          noun cases and produce valid alternatives.
        - Regional variation or natural syntax
          permits multiple correct answers.
        - A distractor is not a genuine Ukrainian form.

        REPLACEMENTS:

        Return the correct forms for verb and noun.
        Both must occur in their corresponding options.
        Do not use "NONE" or empty strings.

        EXPLANATION:

        - Write 1-2 short sentences (20-40 words).
        - Give contextual hints for BOTH blanks.
        - Discuss time expressions, agreement,
          noun government or prepositions.
        - Do not explicitly reveal correct forms.
        - Write the explanation in the language identified
          by interface language code "{interface_lang}".
        - The exercise and all options remain in Ukrainian.

        OUTPUT:

        Return ONLY valid JSON with this exact structure:

        {{
          "template": "Учора Олена {{{{verb}}}} цікаву {{{{noun}}}}.",
          "answers": {{
            "verb": [
              "прочитав", "прочитає", "прочитала", "прочитають"
            ],
            "noun": [
              "книжкою", "книжці", "книжка", "книжку"
            ]
          }},
          "replacements": {{
            "verb": "прочитала",
            "noun": "книжку"
          }},
          "explanation": "Обставина часу вказує на минулу подію, а підмет визначає узгодження дієслова. Прикметник перед іменником допомагає встановити потрібну відмінкову форму."
        }}

        The example explanation is in Ukrainian
        for structural illustration only.

        The actual explanation MUST be written
        in the language identified by code "{interface_lang}".

        No Markdown.
        No additional fields.
        Return only valid JSON.
    """

    return prompt
