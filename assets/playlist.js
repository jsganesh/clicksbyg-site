// Plays a video's data-playlist clips one after another, looping back to the first.
// Without JS the video still shows its first clip.
document.querySelectorAll("video[data-playlist]").forEach((video) => {
  const clips = video.dataset.playlist.split(/\s+/);
  let index = 0;

  video.addEventListener("ended", () => {
    index = (index + 1) % clips.length;
    video.src = clips[index];
    video.play();
  });
});
