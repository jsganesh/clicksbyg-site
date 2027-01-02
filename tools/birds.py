"""Species pages, the Birds index and field notes, from the "species" and
"notes" lists in photos/site.json. Facts carry a link to where they came from."""
import sys
from datetime import date
from html import escape as e

import seo
from images import picture
from render import fill, page, shot, short_name

CARD_SIZES = "(max-width: 700px) 46vw, 31vw"
WIDE_SIZES = "(max-width: 900px) 100vw, 60vw"
DOC = "https://www.doc.govt.nz"
DOC_VOLUNTEER = DOC + "/get-involved/volunteer/"
# Links only. Nothing here should suggest that DOC endorses the site.
HELP = f'''<section class="band sp-text">
<h2>Helping these birds</h2>
<div><p>Many of New Zealand’s birds need help to survive. The Department of Conservation (DOC) leads much of that work, and explains it on its own site.</p>
<ul>
<li><a href="{DOC}/our-work/protecting-species/">See DOC’s programmes for native species</a></li>
<li><a href="{DOC}/nature/conservation-status/threatened-birds/">Find out which birds are most at risk</a></li>
<li><a href="{DOC_VOLUNTEER}">Find a way to volunteer</a></li>
</ul></div>
</section>'''


def members(photos, s):
    return [p for p in photos if s["latin"] in p.get("species", "")]


def attach(d):
    """Point each photo of a listed species at its page."""
    for s in d["species"]:
        s["photos"] = members(d["photos"], s)
        for p in s["photos"]:
            p["page"] = s
    d["species_by_slug"] = {s["slug"]: s for s in d["species"]}


def card(href, p, name, also=""):
    also = f'<span class="b-also">{e(also)}</span>' if also else ""
    return (f'<a class="b-card p-{p["slug"]}" href="{href}">{picture(p, CARD_SIZES)}'
            f'<span class="b-name">{e(name)}</span>{also}</a>')


def species_cards(d, slugs=None):
    chosen = [d["species_by_slug"][s] for s in slugs] if slugs else d["species"]
    return "".join(card(f"/birds/{s['slug']}/", d["by_slug"][s["cover"]], s["name"],
                        s["also"].split(",")[0]) for s in chosen)


def _other_birds(d):
    """One photo for each species without its own page: rare, common, then abroad."""
    rare_names = d["site"].get("rare_birds", [])
    rare, common, away, seen = [], [], [], set()
    for p in d["by_coll"].get("birds", []):
        if p.get("page") or seo.subject(p) in seen:
            continue
        seen.add(seo.subject(p))
        abroad = any(t in p.get("place", "") for t in d["site"].get("travel_places", []))
        (away if abroad else rare if seo.subject(p) in rare_names else common).append(p)
    return rare, common, away


def _group(title, photos):
    if not photos:
        return ""
    cards = "".join(card(f"/photo/{p['slug']}/", p, seo.subject(p)) for p in photos)
    return f'<section class="band"><h2>{title}</h2><div class="b-grid">{cards}</div></section>'


def build_index(d, write, root):
    rare, common, away = _other_birds(d)
    n = len(d["by_coll"].get("birds", []))
    body = (f'<section class="band top"><h1>Birds</h1><h2>Birds of Aotearoa</h2>'
            f'<div class="b-grid">{species_cards(d)}</div></section>'
            + _group("Rare and Uncommon Birds of Aotearoa New Zealand", rare)
            + _group("Common Birds of Aotearoa New Zealand", common) + _group("Birds around the world", away)
            + f'<section class="band"><p><a class="more" href="/collections/birds/">See all {n} bird photographs</a></p></section>' + HELP)
    write(root / "birds" / "index.html", page(
        d["site"], e(f"New Zealand Birds, Species by Species | {d['site']['name']}"),
        seo.clip("Photographs and facts for New Zealand birds: "
                 + ", ".join(s["name"] for s in d["species"]) + "."),
        body, current="/birds/", url="/birds/", og_image=f"/img/{d['species'][0]['cover']}-1280.jpg"))


def _sightings(s):
    """The species' photos under the day they were taken, newest day first."""
    days = {}
    for p in s["photos"]:
        if not p.get("taken"):
            sys.exit(f"{p['slug']}: needs \"taken\": \"YYYY-MM-DD\" because {s['name']} has its own page")
        days.setdefault(date.fromisoformat(p["taken"]), []).append(p)
    return '</section>\n    <section class="band">'.join(
        f'<h2>{day.day} {day:%B %Y}</h2><div class="shots two">{"".join(shot(p, "", WIDE_SIZES) for p in days[day])}</div>'
        for day in sorted(days, reverse=True))


def build_species(d, write, root):
    for i, s in enumerate(d["species"]):
        after = d["species"][(i + 1) % len(d["species"])]
        cover = d["by_slug"][s["cover"]]
        body = fill(
            "species.html", slug=cover["slug"], name=e(s["name"]), also=e(s["also"]), latin=e(s["latin"]),
            cover=picture(cover, "(max-width: 900px) 100vw, 62vw", loading="eager", priority=True),
            facts="".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in s["facts"].items()),
            source=f'<a href="{e(s["source"]["url"])}">{e(s["source"]["name"])}</a>',
            text="".join(f"<p>{e(t)}</p>" for t in s["text"]), sightings=_sightings(s),
            notes=_help_line(s) + _note_links(d, s), help=_help_section(s),
            next_slug=after["slug"], next_name=e(after["name"]))
        write(root / "birds" / s["slug"] / "index.html", page(
            d["site"], e(f"{s['name']} ({s['also'].split(',')[0]}) Photos and Facts | {d['site']['name']}"),
            seo.clip(f"{s['name']}, {s['also'].split(',')[0].lower()} ({s['latin']}). {s['text'][0]}"),
            body, current="/birds/", url=f"/birds/{s['slug']}/", og_image=f"/img/{cover['slug']}-1280.jpg"))


def _help_line(s):
    """A way to help, on the pages of birds whose status starts with "Threatened"
    and that have no help section of their own."""
    if s.get("help") or not s["facts"].get("Status", "").startswith("Threatened"):
        return ""
    return ('<p>Want to help birds like this one? The Department of Conservation lists '
            f'<a href="{DOC_VOLUNTEER}">ways to volunteer around the country</a>.</p>')


def _help_section(s):
    """A species' own "help" entry: what is being done for it, and links to join in."""
    h = s.get("help")
    if not h:
        return ""
    links = "".join(f'<li><a href="{e(a["url"])}">{e(a["label"])}</a></li>' for a in h["links"])
    return (f'<section class="band sp-text"><h2>{e(h["title"])}</h2><div>'
            + "".join(f"<p>{e(t)}</p>" for t in h["text"])
            + f'<ul>{links}</ul><p>{e(h["after"])}</p></div></section>')


def _note_links(d, s):
    links = "".join(f'<p><a class="more" href="/notes/{n["slug"]}/">Field note: {e(n["title"])}</a></p>'
                    for n in d["notes"] if n.get("species") == s["slug"])
    return links


def note_feature(d, n):
    """The large picture-and-text block used on the home page and the notes list."""
    lead = d["by_slug"][n["photos"][0]]
    return (f'<article class="feature"><a class="feature-img p-{lead["slug"]}" href="/notes/{n["slug"]}/" '
            f'tabindex="-1" aria-hidden="true">{picture(lead, WIDE_SIZES)}</a><div>'
            f'<p class="when">Field note, {e(n["date"])}</p><h2>{e(n["title"])}</h2><p>{e(n["summary"])}</p>'
            f'<p><a class="more" href="/notes/{n["slug"]}/">Read the field note</a></p></div></article>')


def build_notes(d, write, root):
    if not d["notes"]:
        return
    write(root / "notes" / "index.html", page(
        d["site"], e(f"Field Notes: Short Photo Stories | {d['site']['name']}"),
        "Short stories behind the photographs of New Zealand’s birds, a few pictures at a time.",
        '<section class="band top"><h1>Field notes</h1><p class="lede">Short stories behind the photographs.</p>'
        + "".join(note_feature(d, n) for n in d["notes"]) + "</section>",
        current="/notes/", url="/notes/", og_image=f"/img/{d['notes'][0]['photos'][0]}-1280.jpg"))
    for n in d["notes"]:
        photos = [d["by_slug"][s] for s in n["photos"]]
        s = d["species_by_slug"].get(n.get("species"))
        # Text and pictures alternate: a paragraph, then the photo it goes with.
        parts = []
        for i in range(max(len(n["text"]), len(photos))):
            if i < len(photos):
                parts.append(shot(photos[i], short_name(photos[i]), WIDE_SIZES))
            if i < len(n["text"]):
                parts.append(f"<p>{e(n['text'][i])}</p>")
        more = (f'<p><a class="more" href="/birds/{s["slug"]}/">More about {e(s["name"])}</a></p>' if s else "")
        write(root / "notes" / n["slug"] / "index.html", page(
            d["site"], e(f"{n['title']} | Field Notes by {d['site']['name']}"), seo.clip(" ".join(n["text"])),
            f'<article class="band top note"><p class="when">Field note, {e(n["date"])}</p>'
            f'<h1>{e(n["title"])}</h1>{"".join(parts)}{more}</article>',
            current="/notes/", url=f"/notes/{n['slug']}/", og_image=f"/img/{photos[0]['slug']}-1280.jpg"))
