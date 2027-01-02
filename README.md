# clicksbyg.com

Photography by Clicks by G, plus the support pages for its apps. Served by
GitHub Pages at clicksbyg.com. Plain HTML, no build step on the server:
the photo pages are generated locally and committed.

## Photo pages (generated)

- `/`: home. The slideshow, favourites and species row are the slug lists under
  `home` in `photos/site.json`
- `/birds/`: every species. `/birds/<slug>/` is a page for each entry in
  `species`, with facts, their source, an optional `help` section (see `whio`),
  and every photo whose `species` contains the entry's `latin` name,
  grouped under the day it was taken (the photo's `taken`, as `YYYY-MM-DD`)
- `/notes/`, `/notes/<slug>/`: field notes, from `notes` (newest first). Each
  paragraph in `text` follows the photo in the same position in `photos`. With no
  notes, remove "Field notes" from `NAV` in `tools/render.py`
- `/collections/`, `/collections/<slug>/`, `/photo/<slug>/`
- `/about/`, `/licensing/`, `/contact/` (pre-filled licence and print request emails)
- `img/`: web copies (640/1280/2048 px, WebP + JPEG). Camera metadata and GPS are
  stripped; only artist and copyright are written in.

`sitemap.xml` (every page, with each photo's image) and `robots.txt` are
regenerated too. robots.txt turns away AI-training crawlers, matching the
licensing terms; search engines are unaffected.

Photo pages also carry schema.org licensing data, so Google Images can show
them as licensable with a link to `/contact/`.
- `assets/gallery.css`: the look. Light pages, and a dark page for a single photo.
  The fonts in `assets/fonts/` are free to use (SIL Open Font License)
- `assets/photos.css`: per-photo aspect ratio and placeholder colour

Page titles and descriptions come from `tools/seo.py`: species, place and
kind of photo first, brand last, built from each photo's `species`/`place`
and `site.region`, `site.home_title`, `site.description` and each
collection's `kind`. `404.html` is generated too, marked noindex.
`site.region` says where the photos come from ("around the world") and goes
into the collection titles; `site.based_in` is where you live and goes into the
About title.

Don't edit these by hand. Change `photos/site.json` or the HTML in
`tools/templates/` and run the script.

### Adding photos

1. Export a full-size JPEG (or TIFF/PNG) from your editor into `photos/source/`.
   This folder is git-ignored: originals stay on your Mac or Pi, never on GitHub.
   Files are sorted by collection (`photos/source/birds/`, `cityscapes/`, …), using the
   full-size version of each photo. `photos/source/originals-needed.txt` lists any
   still waiting on a full-size export.
2. Add an entry to `photos/site.json` (`slug`, `file`, `title`, `collection`,
   `alt`, optional `caption`, `species`, `place`, `date`, `camera`, `lens`,
   `settings`, `print_url`, `license_url`, and `focus`: the subject's position
   as `"x% y%"` so crops keep it in frame, and `"whole": true` for a bird too wide
   for the thumbnails, which then show the full photo). Order in the list is the order on the site.
3. Run `uv run tools/publish.py` (needs Pillow: once, `uv venv && uv pip install -r requirements.txt`).
4. Run `uv run tools/check_site.py`: it checks metadata is stripped and
   every link and image resolves.
   If you change `assets/gallery.js`, also run `node tools/swipe_test.js assets/gallery.js`.
5. Preview, then commit and push.
6. Post to Instagram: each new or updated photo gets `instagram/<slug>/` with a
   1080 px image and `caption.txt`. AirDrop the image, paste the caption, then
   delete the folder. Hashtags per collection are in `site.json` (`hashtags`).
   To make a kit for an older photo, `touch` its source file and run `publish.py`.

`print_url` / `license_url` can be a Stripe Payment Link, a Lemon Squeezy or
Gumroad product, or a print-on-demand shop page. Without them, the buttons
email `site.contact_email`, or go to `/licensing/` if no email is set.

## App pages (hand-written)

- `/apps/`: list of apps
- `/philatally/`: PhilaTally overview, `support/` and `privacy/`
- `/stampalbum-pro/`: StampAlbum Pro overview, downloads, privacy and support
- `/birdtally/`: BirdTally overview, `support/` and `privacy/`

These URLs are linked from the App Store and must not move.
The app links to the PhilaTally privacy and support pages here. The old
pages in the `philatally-privacy` repo redirect here, for builds that shipped
with those links.

## How updates reach visitors (cache-busting)

GitHub Pages serves every file with `Cache-Control: max-age=600` and doesn't
let the site change it, so browsers and GitHub's CDN may reuse a copy for up
to 10 minutes. To keep a changed page from showing with an old stylesheet,
script, screenshot or video, every `/assets/` and `/img/` link carries
`?v=<hash of the file>`, for example `/assets/site.css?v=dab0d43721`.
When a file changes its hash changes, so the browser fetches it fresh.

- `publish.py` writes the `?v=` on every page, generated and hand-written,
  as its last step (`tools/versions.py`). It touches nothing else in the app pages.
- `check_site.py` fails if any link's `?v=` is missing or out of date.
- When you edit an app page or a file in `assets/`, write links without a
  `?v=` (or leave the old one), then run `publish.py` and `check_site.py`.
  If the photo sources aren't on hand, `uv run tools/publish.py --pages-only`
  rebuilds and stamps every page from the web copies already in `img/`.
- The HTML itself still has the 10-minute cache, which GitHub Pages fixes for
  every site. Within 10 minutes of a push a visitor may see the previous page,
  but a normal reload after that shows the new one, with matching files.
  No hard refresh is needed.

## Preview

    python3 -m http.server 8765 --bind 127.0.0.1
