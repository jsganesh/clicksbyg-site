// Videos with data-autoplay play (muted, looping, without controls) only once
// they scroll into view, and pause when they leave it, so nothing downloads
// until someone reaches them. Visitors who prefer reduced motion see the poster.
const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if ("IntersectionObserver" in window && !calm) {
  const watcher = new IntersectionObserver((entries) => {
    entries.forEach(({ target, isIntersecting }) => {
      if (isIntersecting) target.play().catch(() => {});
      else target.pause();
    });
  }, { threshold: 0.5 });

  document.querySelectorAll("video[data-autoplay]").forEach((video) => watcher.observe(video));
}
