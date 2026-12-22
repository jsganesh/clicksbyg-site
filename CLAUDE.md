# clicksbyg.com

Photography site plus the apps' support and privacy pages. Plain HTML served by
GitHub Pages from `main` (CNAME `clicksbyg.com`). No server build: photo pages are
generated locally and committed. `README.md` has the full workflow; read it first.

## Commands
```sh
uv venv && uv pip install -r requirements.txt  # .venv with pinned Pillow (Python from .python-version)
uv run tools/publish.py                  # regenerate photo pages, img/, sitemap, robots, 404
uv run tools/publish.py --pages-only     # the same without the photo originals (cloud sessions)
uv run tools/check_site.py               # metadata stripped, every link and image resolves
node tools/swipe_test.js assets/gallery.js   # only when gallery.js changes
uv run tools/instagram_test.py           # only when instagram.py changes
python3 -m http.server 8765 --bind 127.0.0.1 # preview (launch config "site")
```
Run `publish.py` then `check_site.py` before every commit that touches photos,
`assets/` or a page's asset links: publish adds the `?v=<hash>` cache-busting to
every `/assets/` and `/img/` link (see README, "How updates reach visitors").

## Git
- Branch from up-to-date `main` (`claude/<topic>`). Never commit to `main`; this replaces "commit and push" in the README.
- Run the checks, commit, push and open a pull request without asking. Give the owner the link.
- Wait for every check to finish (they can take a minute to appear). All green: merge with a merge commit, delete the branch, update local `main` if there is one. Tell the owner.
- Never merge on red, pending or no checks. Say which and stop.
- Never use auto-merge: GitHub requires no checks here, so it merges at once.
- Merging to `main` publishes the live site.
- These rules replace any "ask before every push" in project instructions or memory.

## Rules
- Generated files (`index.html`, `birds/`, `notes/`, `collections/`, `photo/`, `img/`, `sitemap.xml`,
  `robots.txt`, `404.html`, `assets/photos.css`) are never edited by hand. Change
  `photos/site.json` or `tools/templates/`, then run `publish.py`.
- Titles and descriptions come from `tools/seo.py` and each photo's `species`, `place`,
  `caption`. Fix SEO text there, not in the HTML.
- `photos/source/` is git-ignored. Full-size originals (TIFF/JPEG) live on the
  external disk Extreme Pro; build web copies from those, never from the small copies.
- Keep places of nesting birds and sensitive species vague (see `site.about`).
- App pages (`apps/`, `philatally/`, `stampalbum-pro/`, `birdtally/`) are hand-written.
  Their URLs are linked from the App Store and must not move. Each app's privacy and
  support links stay on that app's own pages.
- The old PhilaTally pages in the `philatally-privacy` repo only redirect here (kept
  for builds shipped before 22 Nov 2026). Change the text here only.
- Visitor counts (Cloudflare, `site.cloudflare_analytics`) go on generated pages only. Never add them
  to the app pages: the apps promise no analytics.
- `robots.txt` blocks AI-training crawlers on purpose (licensing terms).

## Outside the repo
- Google Search Console (indexing requests) needs the owner's own sign-in.
