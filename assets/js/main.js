"use strict";

// Kategorier för artiklar – fungerar utan externa bibliotek.
const filterButtons = [...document.querySelectorAll("[data-filter]")];
const articles = [...document.querySelectorAll(".archive-grid .news-card")];
const emptyNotice = document.getElementById("filter-empty");
filterButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const filter = button.dataset.filter;
    filterButtons.forEach((item) => {
      const active = item === button;
      item.classList.toggle("is-active", active);
      item.setAttribute("aria-pressed", String(active));
    });
    let count = 0;
    articles.forEach((article) => {
      const visible = filter === "alla" || article.dataset.category === filter;
      article.hidden = !visible;
      if (visible) count += 1;
    });
    if (emptyNotice) emptyNotice.hidden = count > 0;
  });
});
