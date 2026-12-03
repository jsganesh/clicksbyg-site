"""Cache-busting: every /assets/ and /img/ link carries ?v=<hash of the file>.

GitHub Pages sends every file with Cache-Control: max-age=600 and lets no
one change that, so a browser may reuse a cached copy for up to 10 minutes
without asking. When a file's contents change, its ?v= changes too, so a page
that links it fetches the new copy at once instead of mixing new HTML with an
old stylesheet, script, image or video.

publish.py stamps every page, hand-written app pages included, and
check_site.py fails if any link's ?v= is missing or out of date.
"""
import hashlib
import re
from pathlib import Path

# Only these attributes: meta tags, JSON-LD and the sitemap keep the plain URL.
ATTR = re.compile(r'\b(src|href|srcset|poster|data-playlist)="([^"]*)"')
URL = re.compile(r"(/(?:assets|img)/[^\s\"?#,]+)(?:\?v=[0-9a-f]*)?")
SKIP_DIRS = {".git", ".claude", "tools", "photos", "node_modules", "instagram"}


class Versions:
    def __init__(self, root):
        self.root = Path(root)
        self.cache = {}

    def of(self, path):
        """Short hash of the file at a site path, or None if there is no file."""
        if path not in self.cache:
            f = self.root / path.lstrip("/")
            self.cache[path] = hashlib.sha256(f.read_bytes()).hexdigest()[:10] if f.is_file() else None
        return self.cache[path]

    def stamp(self, text):
        def url(m):
            v = self.of(m.group(1))
            return f"{m.group(1)}?v={v}" if v else m.group(0)

        return ATTR.sub(lambda m: f'{m.group(1)}="{URL.sub(url, m.group(2))}"', text)

    def stale(self, text):
        """Links in text whose ?v= is missing or doesn't match the file."""
        return [m.group(0) for a in ATTR.finditer(text) for m in URL.finditer(a.group(2))
                if self.of(m.group(1)) and m.group(0) != f"{m.group(1)}?v={self.of(m.group(1))}"]


def pages(root):
    for path in Path(root).rglob("*.html"):
        if not SKIP_DIRS & set(path.relative_to(root).parts):
            yield path


def stamp_site(root):
    """Rewrite ?v= on every page; returns how many pages changed."""
    versions, changed = Versions(root), 0
    for path in pages(root):
        text = path.read_text()
        new = versions.stamp(text)
        if new != text:
            path.write_text(new)
            changed += 1
    return changed
