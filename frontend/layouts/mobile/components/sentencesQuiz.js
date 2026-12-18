import { sentenceQuizRequest } from "../../../api/quizes.js"

import {logError, logInfo} from "../../../utils/logger/logger.js";
import {BaseButton} from "../../../ui/baseButton/baseButton.js";
import {escapeHtml} from "../../../shared/wordHelpers.js";
import {theorySheetModal} from "../../../ui/theorySheet/theorySheet.js";
import {answerSheetModal} from "../../../ui/sentAnswerSheetModal/sentAnswerSheet.js";
import { t } from "../../../shared/i18n/index.js";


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
                <h3 class="sq-sentence-title">${t("sentenceQuiz", "sentence_quiz_title")}</h3>
                <div class="sq-sentence-output"></div>
            </div>
            
            <button class="sq-button"></button>
            
            <div class="sq-answers-container hidden">
                <div class="sq-answer-container1">
                    <ul class="sq-answer-list1"></ul>
                </div>
    
                <div class="sq-answer-container2">
                    <ul class="sq-answer-list2"></ul>
                </div>
            </div>
            <button class="sq-check-button hidden"></button>
            <button class="sq-theory-button"></button>
        </div>
    `;

    const sentenceOutput = screen.querySelector(".sq-sentence-output");
    const answerList1 = screen.querySelector(".sq-answer-list1");
    const answerList2 = screen.querySelector(".sq-answer-list2");
    const answersContainer = screen.querySelector(".sq-answers-container");



    let result = null;
    let slotName1 = null;
    let slotName2 = null;
    let slot1 = null;
    let slot2 = null;
    let firstChoise = false;
    let secondChoise = false;
    let isSentenceLoading = false;
    let count = 1;
    let attemptKey = "";
    let explanation = "";
    let rightSentence ="";
    const maxAttempts = 2;


    const requestBtn = new BaseButton({
        label: t("sentenceQuiz", "get_sentence"),
        type: "sq-btn",
        icon: `<img src="/assets/icons/Check.png" alt="💾">`,
        action: "click",
        handler: doRequestSentence
    }).render();
    screen.querySelector(".sq-button").replaceWith(requestBtn);
    const buttonIcon = requestBtn.querySelector("img");

    async function doRequestSentence() {
        logInfo("Request Sentence button clicked");

        // Если запрос уже выполняется — игнорируем повторный клик
        if (isSentenceLoading) return;

        // Блокируем новые запросы
        isSentenceLoading = true;
        buttonIcon.src = "/assets/icons/Waiting.gif";

        try {
            result = await sentenceQuizRequest();

            console.log(result.template);
            console.log(result.answers);
            console.log(result.replacements);
            console.log(result.explanation);

            if (result) {
                displaySentence(result);
            }

            count = 0;

            firstChoise = false;
            secondChoise = false;
            updateCheckButton();

            answersContainer.classList.remove("hidden");
            logInfo("Get quiz sentence success");

        } catch (e) {
            logError("Quiz Sentence request failed in UI", {error: e.message});

        } finally {
        // Освобождаем блокировку, меняем иконку кнопки на изначальную при любом результате
        isSentenceLoading = false;
        buttonIcon.src = "/assets/icons/Check.png";
        }
    }

    function displaySentence(result) {

        // Находим два слота
        const slots = [...result.template.matchAll(/\{\{(\w+)\}\}/g)]
            .map(match => match[1]);

        if (slots.length !== 2 || slots[0] === slots[1]) {
            throw new Error("Expected two different slots");
        }

        [slotName1, slotName2] = slots;

        // Заменяем маркеры на span
        sentenceOutput.innerHTML = escapeHtml(result.template).replace(
            /\{\{(\w+)\}\}/g,
            (_, name) => `<span class="sq-blank" data-slot="${name}">_________</span>`
        );

        // Получаем оба DOM-элемента
        [slot1, slot2] = sentenceOutput.querySelectorAll(".sq-blank");

        // Присваиваем разные классы
        slot1.classList.add("sq-blank1");
        slot2.classList.add("sq-blank2");

        answerList1.innerHTML = "";
        answerList2.innerHTML = "";

        // Первый список
        for (const answer of result.answers[slotName1]) {
            const item = document.createElement("li");
            item.textContent = answer === "NONE" ? "—" : answer;
            item.dataset.answer = answer;
            answerList1.append(item);
        }

        // Второй список
        for (const answer of result.answers[slotName2]) {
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
        slot1.textContent = selectedAnswer;
        firstChoise = true;
        updateCheckButton();
        logInfo(`Selected auxiliary: ${selectedAnswer}`);
        logInfo(`Right auxiliary: ${result.replacements[slotName1]}`);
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
        slot2.textContent = selectedAnswer;
        secondChoise = true;
        updateCheckButton();
        logInfo(`Selected verb:  ${selectedAnswer}`);
        logInfo(`Right verb:  ${result.replacements[slotName2]}`);
    });

    const theoryBtn = new BaseButton({
        label: t("sentenceQuiz", "show_theory"),
        type: "sq-btn",
        icon: `<img src="/assets/icons/icon_idea.png" alt="💾">`,
        action: "click",
        handler: theorySheetModal
    }).render();
    screen.querySelector(".sq-theory-button").replaceWith(theoryBtn);

    const checkBtn = new BaseButton({
        label: t("sentenceQuiz", "check_result"),
        type: "sq-btn",
        icon: `<img src="/assets/icons/Binocle.png" alt="💾">`,
        action: "click",
        handler: checkAnswers
    }).render();
    screen.querySelector(".sq-check-button").replaceWith(checkBtn);
    checkBtn.classList.add("hidden");

    async function checkAnswers() {
        logInfo("Check answers clicked");
        const answer1 = answerList1.querySelector("li.selected")?.dataset.answer;
        const answer2 = answerList2.querySelector("li.selected")?.dataset.answer;

        const isCorrect =
            answer1 === result.replacements[slotName1] &&
            answer2 === result.replacements[slotName2];

        if (isCorrect || count >= maxAttempts) {
            await doRequestSentence();
            if (isCorrect) logInfo("The answer is correct");
        } else {
            count++;
            console.log(count);
            logInfo(`"Checking wrong answer. Attempt: " ${count}` );
        }
        if (count < maxAttempts) attemptKey = `${t("answerQuizModal", "you_have")} ${maxAttempts - count} ${t("answerQuizModal", "attempts")}`;
        if (count >= maxAttempts) {
            logInfo("All attempts lost");
            rightSentence = result.template.replace(
                /\{\{(\w+)\}\}/g,
                (_, name) => result.replacements[name] === "NONE"
                    ? ""
                    : result.replacements[name]
            );
            attemptKey = t("answerQuizModal", "answer_failed_text");

            await doRequestSentence();
        }
        if (isCorrect) {
                explanation = "";
                rightSentence = "";
            }
        if (!isCorrect && count < maxAttempts) explanation = result.explanation;
        await answerSheetModal(isCorrect, attemptKey, explanation, rightSentence);
    }

    function updateCheckButton() {
        checkBtn.classList.toggle(
            "hidden",
            !(firstChoise && secondChoise)
        );
    }

}




