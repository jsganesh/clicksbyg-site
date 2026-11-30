"""Checks for instagram.py:  python3 tools/instagram_test.py"""
from PIL import Image

from instagram import WIDTH, caption, feed_image

PHOTO = {"slug": "wrybill-head-on", "title": "Coming through", "date": "October 2025",
         "caption": "The wrybill's bill bends to the right.",
         "species": "Wrybill (Anarhynchus frontalis)", "place": "Kaikōura, New Zealand"}


def size(w, h):
    return feed_image(Image.new("RGB", (w, h))).size


# 3:2 landscape fits the feed, so it is only resized.
assert size(3000, 2000) == (WIDTH, 720), size(3000, 2000)
# Too tall: padded out to 4:5. Too wide: padded out to 1.91:1.
assert size(2000, 3000) == (WIDTH, 1350), size(2000, 3000)
assert size(6000, 1000) == (WIDTH, 565), size(6000, 1000)

# Padding, not cropping: a white photo keeps its corners (where the
# signature sits) and gains black bars at the sides.
tall = feed_image(Image.new("RGB", (2000, 3000), (255, 255, 255)))
assert tall.getpixel((WIDTH // 2, 1349)) == (255, 255, 255)
assert tall.getpixel((5, 675)) == (0, 0, 0)

text = caption(PHOTO, ["#birdphotography"])
assert text.startswith("Coming through\n\nThe wrybill's"), text
assert "Wrybill · Kaikōura, New Zealand · October 2025" in text, text
assert "clicksbyg.com/photo/wrybill-head-on/" in text, text
assert text.rstrip().endswith(
    "#birdphotography #wrybill #kaikoura #newzealand #clicksbyg"), text

# No species, place or caption: no empty lines or stray "#".
bare = caption({"slug": "x", "title": "X", "date": "June 2026"}, [])
assert "\n\n\n" not in bare and " # " not in bare, bare
print("instagram ok")
