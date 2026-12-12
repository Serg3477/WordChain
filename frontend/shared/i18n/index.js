import { state } from "../../core/state.js";
import { translations } from "./translations.js";

import { englishTheory } from "./quizTheory/english.js";
import { germanTheory } from "./quizTheory/german.js";
import { frenchTheory } from "./quizTheory/french.js";
import { spanishTheory } from "./quizTheory/spanish.js";
import { italianTheory } from "./quizTheory/italian.js";
import { polishTheory } from "./quizTheory/polish.js";
import { ukrainianTheory } from "./quizTheory/ukrainian.js";
import { russianTheory } from "./quizTheory/russian.js";


const quizTranslations = {
    en: englishTheory,
    de: germanTheory,
    fr: frenchTheory,
    es: spanishTheory,
    it: italianTheory,
    pl: polishTheory,
    ua: ukrainianTheory,
    ru: russianTheory,
};

export function t(section, key) {
    const lang = state.userInterface.ui_language || "en";

    return quizTranslations[lang]?.[section]?.[key]
        ?? translations[lang]?.[section]?.[key]
        ?? quizTranslations.en?.[section]?.[key]
        ?? translations.en?.[section]?.[key]
        ?? key;
}

export function getTheoryText() {
    const sourceLang = state.sourceLang || "en";
    const interfaceLang = state.userInterface.ui_language || "en";

    const key = `theory_text_${sourceLang}`;

    return quizTranslations[interfaceLang]?.quizModal?.[key]
        ?? quizTranslations.en?.quizModal?.[key]
        ?? null;
}

