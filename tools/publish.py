#!/usr/bin/env python3
"""Build the photo side of clicksbyg.com from photos/site.json.

    uv run tools/publish.py
    uv run tools/publish.py --pages-only   # rebuild pages without the photo sources

Makes metadata-free web copies in img/ of each export in photos/source/
(only when the export is newer), then regenerates the home, bird, field
note, collection, photo, about, licensing and contact pages, assets/photos.css,
sitemap.xml and robots.txt, and an Instagram kit in instagram/ for each
new or updated photo. The app pages
(/apps/, /philatally/, /stampalbum-pro/, /birdtally/) are hand-written: the
only change made to them is the ?v= on their /assets/ and /img/ links
(see versions.py), so visitors get changed files without a hard refresh.
"""
import json
import re
import shutil
import sys
from html import escape as e
from pathlib import Path

from PIL import Image

import birds
import instagram
import seo
import sitemap
import versions
from images import credit_exif, encode, outputs, picture
from render import (LICENSE_FORM, PRINT_FORM, collection_cards, enquire_href, fill, follow_band,
                    grid, identity, licensable, page, short_name, shot)

ROOT = Path(__file__).resolve().parent.parent
FOCUS = re.compile(r"(100|\d{1,2})% (100|\d{1,2})%")
HANDLE = re.compile(r"[A-Za-z0-9._]{1,30}")  # Instagram's allowed characters


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def measure(p):
    """Size and average colour from the existing web copy, for --pages-only."""
    copy = ROOT / "img" / f"{p['slug']}-2048.jpg"
    if not copy.exists():
        sys.exit(f"--pages-only needs {copy.relative_to(ROOT)}: run without it to make the web copies")
    with Image.open(copy) as im:
        w, h = im.size
        avg = im.convert("RGB").resize((1, 1), Image.LANCZOS).getpixel((0, 0))
    p.update(w=w, h=h, ar=round(w / h, 4), bg="#%02x%02x%02x" % avg)


def load(pages_only=False):
    data = json.loads((ROOT / "photos" / "site.json").read_text())
    handle = data["site"].get("instagram", "")
    if handle and not HANDLE.fullmatch(handle):
        sys.exit(f"site.instagram {handle!r}: use the handle only, without @ or a URL")
    exif = credit_exif(data["site"]["name"], copyright_notice(data["site"]))
    data["fresh"] = []
    for p in data["photos"]:
        src = ROOT / "photos" / "source" / p["file"]
        if not pages_only and not src.exists():
            sys.exit(f"missing source image: {src}")
        # focus is written into CSS, so only "x% y%" gets through.
        if not FOCUS.fullmatch(p.setdefault("focus", "50% 50%")):
            sys.exit(f"{p['slug']}: focus must look like \"60% 40%\", got {p['focus']!r}")
        if pages_only:
            measure(p)
        elif encode(p, src, ROOT / "img", exif):
            data["fresh"].append((p, src))
    data["by_slug"] = {p["slug"]: p for p in data["photos"]}
    data["by_coll"] = {c["slug"]: [p for p in data["photos"] if p["collection"] == c["slug"]]
                       for c in data["collections"]}
    data["collections"] = visible_collections(data)
    data.setdefault("notes", [])
    birds.attach(data)
    data["shared"] = seo.shared_subjects(data["photos"])
    return data


def copyright_notice(site):
    # ASCII only: EXIF text fields are ASCII, so no "©".
    return (f"Copyright {site['copyright_start']} {site['name']}. All rights reserved. "
            "Licensing: https://clicksbyg.com/licensing/")


def visible_collections(data):
    """Collections with photos, each with a valid cover. Empty ones stay
    hidden, so a new category can be listed before its photos are ready."""
    shown = []
    for c in data["collections"]:
        members = data["by_coll"][c["slug"]]
        if not members:
            print(f"note: collection '{c['slug']}' has no photos yet and is hidden")
            continue
        if c.get("cover") not in {p["slug"] for p in members}:
            c["cover"] = members[0]["slug"]
        shown.append(c)
    return shown


def prune_images(photos):
    keep = {o for p in photos for o in outputs(p["slug"], ROOT / "img")}
    for f in (ROOT / "img").glob("*"):
        if f not in keep:
            f.unlink()
            print("removed", f.name)


def build_css(d):
    # Per-photo values live in a stylesheet so the CSP can forbid inline styles.
    write(ROOT / "assets" / "photos.css", "".join(
        f".p-{p['slug']}{{--ar:{p['ar']};--ph:{p['bg']};--focus:{p['focus']}}}\n"
        # "whole": too wide for the 3:2 thumbnails, so fit it in rather than clip the bird.
        + (f".b-card.p-{p['slug']} img,.shot.p-{p['slug']} img{{object-fit:contain;object-position:bottom;background:none}}\n" if p.get("whole") else "")
        for p in d["photos"]))


def slide(p, first):
    return (f'<a class="p-{p["slug"]}" href="/photo/{p["slug"]}/" data-title="{e(p["title"])}" '
            f'data-bird="{e(short_name(p))}"{"" if first else " hidden"}>'
            + picture(p, "100vw", loading="eager" if first else "lazy", priority=first) + "</a>")


def build_home(d):
    site, home = d["site"], d["home"]
    hero = [d["by_slug"][s] for s in home["hero"]]
    favourites = [d["by_slug"][s] for s in home["favourites"]]
    feature = f'<section class="band">{birds.note_feature(d, d["notes"][0])}</section>' if d["notes"] else ""
    body = fill("home.html", slides="".join(slide(p, i == 0) for i, p in enumerate(hero)),
                tagline=e(site["tagline"]), feature=feature,
                favourites="".join(shot(p, short_name(p), "(max-width: 700px) 100vw, 60vw") for p in favourites),
                species=birds.species_cards(d, home["species"]), follow=follow_band(site))
    write(ROOT / "index.html", page(site, e(f"{site['home_title']} | {site['name']}"),
                                    site["description"], body,
                                    og_image=f"/img/{hero[0]['slug']}-1280.jpg", body_class="home",
                                    head=identity(site) + '<script src="/assets/slides.js" defer></script>'))


def build_collections(d):
    site = d["site"]
    # Birds have their own section, so the overview leads with everything else.
    others = [c for c in d["collections"] if c["slug"] != "birds"]
    cards = collection_cards(others, d["by_slug"], d["by_coll"])
    write(ROOT / "collections" / "index.html", page(
        site, e(f"Photography Collections from {site['region']} | {site['name']}"),
        seo.clip(f"Browse photographs from {site['region']} by {site['name']}: "
                 + ", ".join(c["title"].lower() for c in others) + f". {seo.OFFER}"),
        f'<section class="band top"><h1>Other work</h1><p class="lede">Away from the birds. '
        f'Looking for those? <a href="/birds/">Start here</a>.</p>{cards}</section>',
        current="/collections/", url="/collections/"))
    for c in d["collections"]:
        back = '<a href="/birds/">Birds by species</a>' if c["slug"] == "birds" else '<a href="/collections/">Other work</a>'
        body = (f'<section class="band top"><p class="crumb">{back}</p>'
                f'<h1>{e(c["title"])}</h1><p class="lede">{e(c.get("blurb", ""))}</p>'
                f'{grid(d["by_coll"][c["slug"]])}</section>')
        write(ROOT / "collections" / c["slug"] / "index.html", page(
            site, e(seo.collection_title(site, c)),
            seo.collection_desc(site, c, len(d["by_coll"][c["slug"]])), body,
            current="/birds/" if c["slug"] == "birds" else "",
            og_image=f"/img/{c['cover']}-1280.jpg", url=f"/collections/{c['slug']}/"))


def neighbours(seq, p):
    i = seq.index(p)
    return (seq[i - 1] if i > 0 else None), (seq[i + 1] if i < len(seq) - 1 else None)


def pager(seq, p):
    prev_p, next_p = neighbours(seq, p)
    left = f'<a rel="prev" href="/photo/{prev_p["slug"]}/">Previous: {e(prev_p["title"])}</a>' if prev_p else "<span></span>"
    right = f'<a rel="next" href="/photo/{next_p["slug"]}/">Next: {e(next_p["title"])}</a>' if next_p else "<span></span>"
    return left + right


def photo_arrows(seq, p):
    """Arrow links over the photo itself; the pager below stays as the labelled version."""
    prev_p, next_p = neighbours(seq, p)
    return "".join(
        f'<a class="photo-nav {cls}" href="/photo/{n["slug"]}/" aria-label="{label}: {e(n["title"])}">'
        f'<span aria-hidden="true">{arrow}</span></a>'
        for n, cls, label, arrow in ((prev_p, "prev", "Previous photo", "‹"), (next_p, "next", "Next photo", "›")) if n)


def details(p, fields):
    return "".join(f"<dt>{k}</dt><dd>{e(p[f])}</dd>" for k, f in fields if p.get(f))


def onward(p, coll_titles):
    if p.get("page"):
        return f'<a class="more" href="/birds/{p["page"]["slug"]}/">More about {e(p["page"]["name"])}</a>'
    return f'<a class="more" href="/collections/{p["collection"]}/">{e(coll_titles[p["collection"]])}</a>'


def build_photo(d, p, coll_titles):
    site = d["site"]
    exif = details(p, (("Species", "species"), ("Place", "place"), ("Date", "date")))
    gear = details(p, (("Camera", "camera"), ("Lens", "lens"), ("Settings", "settings")))
    # Photographers can open the kit details; everyone else gets a shorter page.
    gear = f'<details class="gear"><summary>Camera details</summary><dl class="exif">{gear}</dl></details>' if gear else ""
    ref = f"{p['title']} (https://clicksbyg.com/photo/{p['slug']}/)"
    body = fill(
        "photo.html", slug=p["slug"], title=e(p["title"]), exif=exif, gear=gear,
        picture=picture(p, "100vw", cls="photo-img", loading="eager", priority=True),
        onward=onward(p, coll_titles), related=related(d, p),
        caption=f"<p>{e(p['caption'])}</p>" if p.get("caption") else "",
        print_label="Buy a print" if p.get("print_url") else "Ask about a print",
        print_href=e(p.get("print_url") or enquire_href(site, f"Print: {p['title']}", PRINT_FORM, ref)),
        license_href=e(p.get("license_url") or enquire_href(site, f"Licence: {p['title']}", LICENSE_FORM, ref)),
        pager=pager(d["by_coll"][p["collection"]], p), arrows=photo_arrows(d["by_coll"][p["collection"]], p))
    write(ROOT / "photo" / p["slug"] / "index.html", page(
        site, e(seo.photo_title(site, p, d["shared"])), seo.photo_desc(p), body,
        og_image=f"/img/{p['slug']}-1280.jpg", body_class="photo-page", url=f"/photo/{p['slug']}/",
        head=licensable(site, p)))


def build_about(site):
    paras = "".join(f"<p>{e(t)}</p>" for t in site.get("about", []))
    counts = ('<h2>Privacy</h2><p>The photography pages use <a href="https://www.cloudflare.com/web-analytics/">Cloudflare '
              'Web Analytics</a> to count visits. It sets no cookies and does not identify you. It shows totals only, '
              'such as which pages are popular and which countries visitors come from.</p>'
              if site.get("cloudflare_analytics") else "")
    body = (f'<section class="band top prose-g"><h1>About</h1>{paras}'
            f'<p><a class="g-btn" href="/licensing/">Prints and licensing</a></p>{counts}</section>{follow_band(site)}')
    write(ROOT / "about" / "index.html", page(
        site, e(f"About {site['name']}, Photographer in {site['based_in']}"),
        seo.clip(" ".join(site.get("about", [])[:1]) or site["description"]),
        body, current="/about/", url="/about/"))


def build_licensing(site):
    write(ROOT / "licensing" / "index.html", page(
        site, e(f"Buy Photo Prints & License Images | {site['name']}"),
        f"Order fine-art prints or license bird and wildlife photographs by {site['name']}: "
        "editorial, commercial and personal use.",
        fill("licensing.html"), current="/licensing/", url="/licensing/"))


def build_contact(site):
    email = site.get("contact_email") or sys.exit("photos/site.json: set site.contact_email")
    body = fill("contact.html", email=e(email),
                license_href=e(enquire_href(site, "Licence request", LICENSE_FORM)),
                print_href=e(enquire_href(site, "Print enquiry", PRINT_FORM)),
                report_href=e(enquire_href(site, "Unlicensed use of my photo")))
    write(ROOT / "contact" / "index.html", page(
        site, e(f"Contact {site['name']} | Prints, Licensing & Commissions"),
        f"Request a photo licence, order a print or ask about commissions with {site['name']}.",
        body, current="/contact/", url="/contact/"))


def build_404(d):
    # GitHub Pages serves /404.html for any missing path, so every link is absolute.
    body = ('<section class="band top prose-g"><h1>That page has flown off</h1>'
            "<p>The link may be old or mistyped. The photographs are still here.</p>"
            '<p><a class="g-btn" href="/">Back to the gallery</a> '
            '<a class="g-btn ghost" href="/birds/">Browse the birds</a></p>'
            f'{grid(d["photos"][:6])}</section>')
    write(ROOT / "404.html", page(d["site"], e(f"Page not found | {d['site']['name']}"),
                                  "This page doesn't exist.", body, url=None,
                                  head='<meta name="robots" content="noindex">'))


def related(d, p, n=3):
    """Other photos of the same species first, then the nearest in the collection."""
    same = [q for q in d["photos"] if q is not p and p.get("species") and q.get("species") == p["species"]]
    seq = d["by_coll"][p["collection"]]
    near = sorted((q for q in seq if q is not p and q not in same), key=lambda q: abs(seq.index(q) - seq.index(p)))
    chosen = (same + near)[:n]
    if not chosen:
        return ""
    shots = "".join(shot(q, short_name(q), "(max-width: 700px) 100vw, 33vw") for q in chosen)
    return f'<section class="band"><h2>More like this</h2><div class="shots three">{shots}</div></section>'


def write_kits(d):
    # Only photos new or updated this run, so old posts don't pile up.
    tags = {c["slug"]: c.get("hashtags", []) for c in d["collections"]}
    for p, src in d["fresh"]:
        instagram.write_kit(p, src, ROOT / "instagram", tags.get(p["collection"], []))


def build():
    d = load(pages_only="--pages-only" in sys.argv[1:])
    # These folders are entirely generated; clearing them drops pages for
    # photos or collections that were renamed or removed.
    for generated in ("birds", "collections", "notes", "photo"):
        shutil.rmtree(ROOT / generated, ignore_errors=True)
    prune_images(d["photos"])
    build_css(d)
    build_home(d)
    birds.build_index(d, write, ROOT)
    birds.build_species(d, write, ROOT)
    birds.build_notes(d, write, ROOT)
    build_collections(d)
    titles = {c["slug"]: c["title"] for c in d["collections"]}
    for p in d["photos"]:
        build_photo(d, p, titles)
    build_about(d["site"])
    build_licensing(d["site"])
    build_contact(d["site"])
    build_404(d)
    sitemap.build(ROOT, d["photos"])
    write_kits(d)
    stamped = versions.stamp_site(ROOT)
    print(f"cache-busting: updated ?v= on {stamped} pages")
    print(f"built {len(d['photos'])} photos in {len(d['collections'])} collections")


if __name__ == "__main__":
    build()
