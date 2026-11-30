"""Ready-to-post Instagram kits: a feed-sized image and a caption to paste."""
import re
import unicodedata

from PIL import Image, ImageOps

WIDTH = 1080
TALLEST, WIDEST = 4 / 5, 1.91  # the feed's allowed width/height range
SITE = "clicksbyg.com"


def write_kit(photo, src, kit_dir, collection_tags):
    out = kit_dir / photo["slug"]
    out.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        feed_image(im).save(out / f"{photo['slug']}.jpg", "JPEG", quality=90)
    (out / "caption.txt").write_text(caption(photo, collection_tags))
    print("instagram kit", photo["slug"])


def feed_image(im):
    """Resize to the feed width. A photo taller or wider than Instagram
    allows is padded with black rather than cropped, so the signature in
    the corner survives."""
    w, h = im.size
    ratio = min(max(w / h, TALLEST), WIDEST)
    cw, ch = (round(h * ratio), h) if w / h < ratio else (w, round(w / ratio))
    canvas = Image.new("RGB", (cw, ch))
    canvas.paste(im, ((cw - w) // 2, (ch - h) // 2))
    return canvas.resize((WIDTH, round(ch * WIDTH / cw)), Image.LANCZOS)


def caption(p, collection_tags):
    facts = " · ".join(v for v in (_common(p.get("species")), p.get("place"), p["date"]) if v)
    parts = [p["title"], p.get("caption", ""), facts,
             f"Prints and licensing: {SITE}/photo/{p['slug']}/",
             " ".join(hashtags(p, collection_tags))]
    return "\n\n".join(x for x in parts if x) + "\n"


def hashtags(p, collection_tags):
    words = [_common(p.get("species"))] + (p.get("place") or "").split(",")
    tags = list(collection_tags) + [_tag(w) for w in words if w] + ["#clicksbyg"]
    return list(dict.fromkeys(t for t in tags if t != "#"))


def _common(species):
    # "Wrybill (Anarhynchus frontalis)" -> "Wrybill"
    return (species or "").split(" (")[0]


def _tag(text):
    # "Kaikōura" -> "#kaikoura": Instagram search ignores macrons inconsistently.
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "#" + re.sub(r"[^a-z0-9]", "", plain.lower())
