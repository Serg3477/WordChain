import { sentenceQuizRequest } from "../../../api/quizes.js"

import {logError, logInfo} from "../../../utils/logger/logger.js";
import {BaseButton} from "../../../ui/baseButton/baseButton.js";
import {escapeHtml} from "../../../shared/wordHelpers.js";


export function renderSentencesQuiz() {
    logInfo("Sentences Quiz screen render start");

    const screen = document.querySelector('[data-screen="sentencesQuiz"]');
    if (!screen) {
        logError("Sentences Quiz screen not found");
        return;
    }

    screen.innerHTML = `
        <div class="sq-screen">
            <div class="sq-sentence-container">
                <h3 class="sq-sentence-title">Choose right answer</h3>
                <div class="sq-sentence-output"></div>
            </div>
            
            <button class="sq-button"></button>
            
            <div class="sq-answers-container">
                <div class="sq-answer-container1">
                    <ul class="sq-answer-list1"></ul>
                </div>
    
                <div class="sq-answer-container2">
                    <ul class="sq-answer-list2"></ul>
                </div>
            </div>

        </div>
    `;

    const sentenceOutput = screen.querySelector(".sq-sentence-output");
    const answerList1 = screen.querySelector(".sq-answer-list1");
    const answerList2 = screen.querySelector(".sq-answer-list2");

    let result = null;
    let slot1 = null;
    let slot2 = null;

    const requestBtn = new BaseButton({
        label: "Get",
        type: "ui-btn",
        icon: `<img src="/assets/icons/Check.png" alt="💾">`,
        action: "click",
        handler: doRequestSentence
    }).render();
    screen.querySelector(".sq-button").replaceWith(requestBtn);

    async function doRequestSentence() {
        logInfo("Request Sentence button clicked");
        try {
            result = await sentenceQuizRequest();

            console.log(result.sentence);
            console.log(result.answers);
            console.log(result.replacements);

            displaySentence(result);
            logInfo("Get quiz sentence success");

        } catch (e) {
            logError("Quiz Sentence request failed in UI", {error: e.message});
            return;
        }
    }

    function displaySentence(result) {

        // Находим два слота
        const slots = [...result.template.matchAll(/\{\{(\w+)\}\}/g)]
            .map(match => match[1]);

        if (slots.length !== 2 || slots[0] === slots[1]) {
            throw new Error("Expected two different slots");
        }

        [slot1, slot2] = slots;

        // Заменяем маркеры на span
        sentenceOutput.innerHTML = escapeHtml(result.template).replace(
            /\{\{(\w+)\}\}/g,
            (_, slot) => `<span class="sq-blank" data-slot="${slot}">_________</span>`
        );

        answerList1.innerHTML = "";
        answerList2.innerHTML = "";

        // Первый список
        for (const answer of result.answers[slot1]) {
            const item = document.createElement("li");
            item.textContent = answer === "NONE" ? "—" : answer;
            item.dataset.answer = answer;
            answerList1.append(item);
        }

        // Второй список
        for (const answer of result.answers[slot2]) {
            const item = document.createElement("li");
            item.textContent = answer === "NONE" ? "—" : answer;
            item.dataset.answer = answer;
            answerList2.append(item);
        }
    }
    answerList1.addEventListener("click", function(e) {
        const item = e.target.closest("li");
        if (!item || !answerList1.contains(item)) return;
        if (!result) return;
        const selectedAnswer = item.dataset.answer;
        answerList1.querySelectorAll("li").forEach(li => {
            li.classList.remove("selected");
        });
        item.classList.add("selected");
        logInfo(`Selected auxiliary: ${selectedAnswer}`);
        logInfo(`Right auxiliary: ${result.replacements[slot1]}`);
    });
    answerList2.addEventListener("click", function(e) {
        const item = e.target.closest("li");
        if (!item || !answerList2.contains(item)) return;
        if (!result) {
            logInfo("No result");
            return;
        }
        const selectedAnswer = item.dataset.answer;
        answerList2.querySelectorAll("li").forEach(li => {
            li.classList.remove("selected");
        });
        item.classList.add("selected");
        logInfo(`Selected verb:  ${selectedAnswer}`);
        logInfo(`Right verb:  ${result.replacements[slot2]}`);
    });
}



