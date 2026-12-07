import {t} from "../../shared/i18n/index.js";

let modalEl = null;


export async function answerSheetModal(isCorrect, attemptKey) {
    return new Promise((resolve) => {
        if (modalEl) {
            modalEl.remove();
        }

        const messageKey = isCorrect
            ? t("answerQuizModal", "answer_success_text")
            : t("answerQuizModal", "answer_retry_text");

        const buttonText = isCorrect
            ? t("answerQuizModal", "next_sentence")
            : t("answerQuizModal", "answer_retry_button");

        modalEl = document.createElement("div");
        modalEl.className = "answer-overlay";

        modalEl.innerHTML = `
            <div class="answer-window">
                <div class="answer-title">
                    ${t("answerQuizModal", "answer_title")}
                </div>
                <div class="answer-content">
                    <div class="answer-text">${messageKey}</div>
                    <div class="answer-text">${attemptKey}</div>
                </div>
                <div class="answer-buttons">
                    <button
                        type="button"
                        class="answer-btn answer-ok">
                        ${buttonText}
                    </button>
                </div> 
            </div>
        `;
        document.body.appendChild(modalEl);

        modalEl.querySelector(".answer-ok").onclick = () => {
            closeModal();
            resolve(null);
        }

        function closeModal() {
            if (!modalEl) return;

            const el = modalEl;
            modalEl = null;

            el.classList.add("hide");

            setTimeout(() => {
                if (el.parentNode) {
                    el.remove();
                }
            }, 200);
        }

    });
}

