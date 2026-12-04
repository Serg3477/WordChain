import {t} from "../../shared/i18n/index.js";

let modalEl = null;


export function answerSheetModal(isCorrect) {
    return new Promise((resolve) => {
        if (modalEl) {
            modalEl.remove();
        }

        const messageKey = isCorrect
            ? "answer_success_text"
            : "answer_retry_text";

        modalEl = document.createElement("div");
        modalEl.className = "answer-overlay";

        modalEl.innerHTML = `
            <div class="answer-window">
                <div class="answer-title">
                    ${t("answerQuizModal", "answer_title")}
                </div>
                <div class="answer-content">
                    <div class="answer-text">${t("answerQuizModal", messageKey)}</div>
                </div>
                <div class="answer-buttons">
                    <button
                        type="button"
                        class="answer-btn answer-ok">
                        ${t("answerQuizModal", "answer_ok_button")}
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

