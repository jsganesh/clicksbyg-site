// Previous and next buttons for the home page photographs. Without
// JavaScript the first photograph shows and the buttons stay hidden.
const slides = [...document.querySelectorAll(".slides > a")];
const nav = document.querySelector(".hero-nav");
let current = 0;

function show(i) {
  current = (i + slides.length) % slides.length;
  slides.forEach((s, n) => { s.hidden = n !== current; });
  nav.querySelector("[data-title]").textContent = slides[current].dataset.title;
  nav.querySelector("[data-bird]").textContent = slides[current].dataset.bird;
}

if (nav && slides.length > 1) {
  show(0);
  nav.hidden = false;
  for (const button of nav.querySelectorAll("[data-step]")) {
    button.addEventListener("click", () => show(current + Number(button.dataset.step)));
  }
}
