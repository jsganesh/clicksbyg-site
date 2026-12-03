// Videos with data-autoplay start (muted) only once they scroll into view and
// pause when they leave it, so nothing downloads until someone reaches them.
// Visitors who prefer reduced motion get the poster and the play button.
// A video's data-playlist clips play one after another, looping back to the first.
// Without JS each video shows its poster and plays its first clip on a tap.
const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const watcher = "IntersectionObserver" in window && !calm
  ? new IntersectionObserver((entries) => {
      entries.forEach(({ target, isIntersecting }) => {
        if (isIntersecting) target.play().catch(() => {});
        else target.pause();
      });
    }, { threshold: 0.5 })
  : null;

document.querySelectorAll("video[data-autoplay]").forEach((video) => {
  if (watcher) watcher.observe(video);
});

document.querySelectorAll("video[data-playlist]").forEach((video) => {
  const clips = video.dataset.playlist.split(/\s+/);
  let index = 0;

  video.addEventListener("ended", () => {
    index = (index + 1) % clips.length;
    video.src = clips[index];
    video.play();
  });
});
