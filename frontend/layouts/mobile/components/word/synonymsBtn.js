import { wordRequest } from "../../../../api/word.js";
import { BaseButton } from "../../../../ui/baseButton/baseButton.js";
import { logError, logInfo } from "../../../../utils/logger/logger.js";
import { normalizeList } from "../../../../shared/wordHelpers.js";
import { t } from "../../../../shared/i18n/index.js"

export function renderSynonyms(result) {
  const list = normalizeList(result?.synonyms);
  document.querySelector(".result-value-synonyms").textContent = list.join(", ");
  if (list.length) {
    document.querySelector(".result-label-synonyms")?.classList.remove("hidden");
  }
}

export function createSynonymsBtn(appState, id) {
  let isLoading = false;
  const synonymsBtn = new BaseButton({
    label: t("word", "synonyms_btn"),
    type: "word-nav-btn ui-btn",
    icon: `<img src="/assets/icons/Link.png" alt="💾">`,
    action: "click",
    handler: async () => {
      logInfo("Synonyms button clicked");

      if (isLoading) return;
            isLoading = true;
            const icon = synonymsBtn.querySelector("img");
            synonymsBtn.disabled = true;
            if (icon) icon.src = "/assets/icons/Waiting.gif";

      try {
        const res = await wordRequest({
          endpoint: "/get_synonyms",
          method: "POST",
          id,
          user_id: appState.user.id,
        });
        renderSynonyms(res);
        appState.setField("synonyms", res.synonyms);
      } catch (e) {
        logError("Synonyms fetch failed", { error: e.message });
      } finally {
                if (icon) icon.src = "/assets/icons/Link.png";
                synonymsBtn.disabled = false;
                isLoading = false;
      }
    },
  }).render();
  return synonymsBtn;
}
