// Left/right arrow keys move between photos on a photo page.
document.addEventListener("keydown", (ev) => {
  if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
  if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName || "")) return;
  const rel = ev.key === "ArrowLeft" ? "prev" : ev.key === "ArrowRight" ? "next" : null;
  const link = rel && document.querySelector(`.pager a[rel="${rel}"]`);
  if (link) location.href = link.href;
});

// A sideways swipe on the photo does the same on phones.
const frame = document.querySelector(".photo-frame");
let start = null;
frame?.addEventListener("touchstart", (ev) => {
  start = ev.touches.length === 1 ? ev.touches[0] : null;
}, { passive: true });
frame?.addEventListener("touchend", (ev) => {
  if (!start) return;
  const dx = ev.changedTouches[0].clientX - start.clientX;
  const dy = ev.changedTouches[0].clientY - start.clientY;
  start = null;
  if (Math.abs(dx) < 50 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
  const link = document.querySelector(`.pager a[rel="${dx < 0 ? "next" : "prev"}"]`);
  if (link) location.href = link.href;
});

// Email links do nothing on a computer with no mail app set up, so the
// address can be copied instead. Hidden until the clipboard is usable.
for (const btn of document.querySelectorAll("[data-copy]")) {
  if (!navigator.clipboard) continue;
  btn.hidden = false;
  btn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(btn.dataset.copy);
      btn.textContent = "Copied";
    } catch {
      // Clipboard refused: select the address so it can be copied by hand.
      getSelection().selectAllChildren(btn.previousElementSibling);
      btn.textContent = "Selected";
    }
    setTimeout(() => { btn.textContent = "Copy"; }, 2000);
  });
}
