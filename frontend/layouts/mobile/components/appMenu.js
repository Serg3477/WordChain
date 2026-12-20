// ===============================
// APP MENU — меню кнопки Logo
// ===============================
import { state } from "../../../core/state.js";
import { windowManager } from "../../../core/windowManager.js";
import { renderSets } from "./sets.js";
import { renderSettings } from "./settings.js";
import { renderSentencesQuiz } from "./sentencesQuiz.js";
import { t } from "../../../shared/i18n/index.js";


export class CurriculumMenu {
  constructor(baseRoot) {
    this.baseRoot = baseRoot;
    this.button = null;
    this.dropdown = null;
    this.exerciseDropdown = null;

    this.render();               // первый рендер
    this.attachGlobalClose();    // закрытие при клике вне меню
    this.subscribeToLanguage();  // реактивность
  }


  // Реактивная подписка на язык
  subscribeToLanguage() {
    state.on("interface", () => {
      this.reRender();           // пересоздание меню
    });
  }


  // Перерисовка меню
  reRender() {
    this.dropdown?.remove();
    this.exerciseDropdown?.remove();

    this.render();
  }

  // Шаблон меню
  template() {
    return `
      <div class="menu-item" data-action="translation">
        <span><img class="icon" src="/assets/icons/Text.png"></span>
        ${t("appMenu", "translation_label")}
      </div>

      <div class="menu-item" data-action="sets">
        <span><img class="icon" src="/assets/icons/books.png"></span>
        ${t("appMenu", "sets_label")}
      </div>

      <div class="menu-item" data-action="exercise">
        <span><img class="icon" src="/assets/icons/Fire.png"></span>
        ${t("appMenu", "exercise_label")}
      </div>

      <div class="menu-item" data-action="exams">
        <span><img class="icon" src="/assets/icons/Shield.png"></span>
        ${t("appMenu", "exams_label")}
      </div>

      <div class="menu-item" data-action="options">
        <span><img class="icon" src="/assets/icons/Settings.png"></span>
        ${t("appMenu", "settings_label")}
      </div>
    `;
  }

  // Шаблон субменю пункта Exercises
  exerciseTemplate() {
    return `
      <div class="menu-item" data-action="wordPractice">
        <span><img class="icon" src="/assets/icons/List.png"></span>
        ${t("appMenu", "word_label")}
      </div>
  
      <div class="menu-item" data-action="sentencesQuiz">
        <span><img class="icon" src="/assets/icons/books.png"></span>
        ${t("appMenu", "sentence_label")}
      </div>
    `;
  }

  // Создание DOM меню
  render() {
    this.dropdown = document.createElement("div");
    this.dropdown.className = "dropdown-menu hidden";
    this.dropdown.innerHTML = this.template();

    this.exerciseDropdown = document.createElement("div");
    this.exerciseDropdown.className =
      "dropdown-menu exercise-submenu hidden";
    this.exerciseDropdown.innerHTML = this.exerciseTemplate();

    document.body.appendChild(this.dropdown);
    document.body.appendChild(this.exerciseDropdown);

    this.attachHandlers();
  }

  // Обработчики кликов
  attachHandlers() {
    this.dropdown.addEventListener("click", (e) => {
      const item = e.target.closest(".menu-item");
      if (!item) return;

      const action = item.dataset.action;

      if (action === "translation") {
        windowManager.pushScreen("translator");
      }

      if (action === "sets") {
        windowManager.pushScreen("sets");
        renderSets();
      }

      if (action === "exercise") {
        this.toggleExerciseMenu(item);
        return;
        // windowManager.pushScreen("sentencesQuiz");
        // renderSentencesQuiz();
      }

      this.hide();

      if (action === "exams") {
        windowManager.open("examsModal");
      }

      if (action === "options") {
        windowManager.pushScreen("settings");
        renderSettings();
      }
    });
    // Обработчик дополнительного меню
    this.exerciseDropdown.addEventListener("click", (e) => {
      const item = e.target.closest(".menu-item");
      if (!item) return;

      const action = item.dataset.action;

      if (action === "wordQuiz") {
        // Подключим после реализации Word Quiz
        // this.hide();
        // windowManager.pushScreen("wordQuiz");
        // renderWordQuiz();
        return;
      }

      if (action === "sentencesQuiz") {
        this.hide();
        windowManager.pushScreen("sentencesQuiz");
        renderSentencesQuiz();
      }
    });
  }

  // Глобальное закрытие
  attachGlobalClose() {
    document.addEventListener("click", (e) => {
      if (
        !this.dropdown.contains(e.target) &&
        !this.exerciseDropdown.contains(e.target) &&
        !this.button?.contains(e.target)
      ) {
        this.hide();
      }
    });
  }


  // Показ / скрытие меню
  toggle() {
    if (!this.dropdown.classList.contains("hidden")) {
      this.hide();
      return;
    }

    this.dropdown.classList.remove("hidden");

    const rect = this.button.getBoundingClientRect();
    this.dropdown.style.left = rect.left + "px";
    this.dropdown.style.top = rect.bottom + "px";
  }

  hide() {
    this.dropdown.classList.add("hidden");
    this.exerciseDropdown.classList.add("hidden");
  }

  // Установка кнопки
  setButton(btn) {
    this.button = btn;
  }

  toggleExerciseMenu(item) {
    this.exerciseDropdown.classList.toggle("hidden");

    if (this.exerciseDropdown.classList.contains("hidden")) {
      return;
    }

    const rect = item.getBoundingClientRect();

    // перекрытие основного меню на 10 пикселей
    const left = rect.right - 10;
    const top = rect.top + rect.height / 2;

    const menuWidth = this.exerciseDropdown.offsetWidth;
    const menuHeight = this.exerciseDropdown.offsetHeight;

    this.exerciseDropdown.style.left =
      Math.max(8, Math.min(left, window.innerWidth - menuWidth - 8)) + "px";

    this.exerciseDropdown.style.top =
      Math.max(8, Math.min(top, window.innerHeight - menuHeight - 8)) + "px";
  }
}

