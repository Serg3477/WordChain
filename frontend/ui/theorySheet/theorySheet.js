import { state } from "../../core/state.js";
import { t, getTheoryText } from "../../shared/i18n/index.js";


let modalEl = null;

export function theorySheetModal() {
    return new Promise((resolve) => {


        if (modalEl) {
            modalEl.remove();
        }

        modalEl = document.createElement("div");
        modalEl.className = "theory-overlay";

        modalEl.innerHTML = `
            <div class="theory-window">
                <div class="theory-title">
                    ${t("quizModal", "theory_title")}
                </div>
                <div class="theory-content">
                    <div class="theory-text"></div>
                </div>
                <div class="theory-buttons">
                    <button
                        type="button"
                        class="theory-btn theory-ok">
                        ${t("quizModal", "theory_ok_button")}
                    </button>
                </div> 
            </div>
        `;
        document.body.appendChild(modalEl);

        const sourceLang = state.sourceLang;
        // const theoryKey = `theory_text_${sourceLang}`;

        // renderTheoryText(
        //     modalEl.querySelector(".theory-text"),
        //     getTheoryText("quizModal", theoryKey)
        // );

        const theoryText = getTheoryText();

        const container = modalEl.querySelector(".theory-text");

        if (theoryText) {
            renderTheoryText(container, theoryText);
        } else {
            container.textContent = t(
                "quizModal",
                "theory_unavailable"
            );
        }

        modalEl.querySelector(".theory-ok").onclick = () => {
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


        function renderTheoryText(container, text) {


            const lines = text.split("\n");
            for (const line of lines) {
                if (!line.trim()) continue;

                // Заголовки: 1. Present, 2. Past...
                if (/^\d+\.\s/.test(line.trim())) {
                    const title = document.createElement("h3");
                    title.className = "theory-section-title";
                    title.textContent = line.trim();

                    container.append(title);
                    continue;
                }

                // Строки, разделённые табуляцией
                if (line.includes("\t")) {
                    const [name, description, example] = line.split("\t");
                    const row = document.createElement("div");
                    row.className = "theory-row";
                    const nameEl = document.createElement("div");
                    nameEl.className = "theory-name";
                    nameEl.textContent = name;
                    const descriptionEl = document.createElement("div");
                    descriptionEl.className = "theory-description";
                    descriptionEl.textContent = description;

                    row.append(nameEl, descriptionEl);

                    if (example) {
                        const exampleEl = document.createElement("div");
                        exampleEl.className = "theory-example";
                        exampleEl.textContent = example;

                        row.append(exampleEl);
                    }

                    container.append(row);
                    continue;
                }

                // Остальные строки — пояснения
                const note = document.createElement("div");
                note.className = "theory-note";
                note.textContent = line.trim();

                container.append(note);
            }
        }

    });
}

