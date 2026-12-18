import { state } from "../../../../core/state.js";
import { anyWord } from "../../../../api/translate.js";
import { BaseButton } from "../../../../ui/baseButton/baseButton.js";
import { logInfo, logError } from "../../../../utils/logger/logger.js";
import { Notification } from "../../../../ui/notificationModal/notificationModal.js";
import { getLanguageLabel } from "../../../../shared/wordHelpers.js";
import { t } from "../../../../shared/i18n/index.js";

export function createAnyWordBtn({ placeholder, doTranslate }) {
  let isLoading = false;
  const anyWordBtn = new BaseButton({
    label: t("translator", "any_word_btn"),
    type: "ui-btn",
    icon: `<img src="/assets/icons/Magnifier.png">`,
    action: "click",
    handler: async () => {
      logInfo("Any Word button clicked");

      if (isLoading) return;

            isLoading = true;

            const icon = anyWordBtn.querySelector("img");

            anyWordBtn.disabled = true;
            if (icon) icon.src = "/assets/icons/Waiting.gif";

      try {
        const language = getLanguageLabel(state.sourceLang);
        const data = await anyWord(language);
        if (!data?.word) {throw new Error("Any Word returned no word");}
        logInfo("Any Word request success");
        placeholder.value = data.word;
        await doTranslate({ showLoading: false });
        Notification.show({ type: "success", message: t("translator", "notification_any_word") });
      } catch (e) {
        logError("Any Word request failed in UI", { error: e.message });
      } finally {
                if (icon) icon.src = "/assets/icons/Magnifier.png";
                anyWordBtn.disabled = false;
                isLoading = false;
      }
    },
  }).render();
  return anyWordBtn;
}
