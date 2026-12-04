import { state } from "../../core/state.js";
import { translations } from "./translations.js";
import { quizTranslations } from "./quizTranslations.js";

export function t(section, key) {
    const lang = state.userInterface.ui_language || "en";

    return quizTranslations[lang]?.[section]?.[key]
        ?? translations[lang]?.[section]?.[key]
        ?? quizTranslations["en"]?.[section]?.[key]
        ?? translations["en"]?.[section]?.[key]
        ?? key;
}