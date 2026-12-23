"""Offline checks for the links and numbered photos in the Maxima field guide."""

from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

DOCS = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://bender1011001.github.io/nissan-maxima-a56-z89-ecu/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.links = []
        self.pins = []
        self.photos = {}
        self.part = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for key in ("src", "href"):
            if attrs.get(key):
                self.links.append(attrs[key])
        classes = attrs.get("class", "").split()
        if "pin" in classes:
            self.pins.append(attrs["href"])
        if tag == "li" and attrs.get("id", "").startswith("part-"):
            self.part = attrs["id"]
            self.photos[self.part] = {}
        if self.part and tag in ("a", "img"):
            self.photos[self.part][tag] = attrs

    def handle_endtag(self, tag):
        if tag == "li":
            self.part = None


class GuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {p.relative_to(DOCS).as_posix() for p in DOCS.rglob("*") if p.is_file()}
        cls.pages = {p: Page(DOCS / p) for p in cls.files if p.endswith(".html")}

    def check_target(self, source, link):
        address = urljoin(SITE + source, link)
        if not address.startswith(SITE):
            self.assertTrue(urlsplit(link).scheme, f"{source}: outside site: {link}")
            return
        parts = urlsplit(address[len(SITE):])
        path = unquote(parts.path) or "index.html"
        self.assertIn(path, self.files, f"{source}: missing {link}")
        if parts.fragment and path in self.pages:
            self.assertIn(unquote(parts.fragment), self.pages[path].ids, f"{source}: {link}")

    def test_links_and_ids(self):
        for path, page in self.pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), f"duplicate id in {path}")
            for link in page.links:
                with self.subTest(path=path, link=link):
                    self.check_target(path, link)
        for loc in ElementTree.parse(DOCS / "sitemap.xml").iterfind(".//{*}loc"):
            self.assertTrue(loc.text.startswith(SITE))
            self.check_target("sitemap.xml", loc.text)

    def test_board_pins_open_labeled_photos(self):
        page = self.pages["index.html"]
        self.assertEqual(page.pins, [f"#part-{i}" for i in range(1, 10)])
        self.assertCountEqual(page.pins, ["#" + key for key in page.photos])
        for pin, tags in page.photos.items():
            with self.subTest(pin=pin):
                self.assertEqual(tags["a"]["href"], tags["img"]["src"])
                self.assertTrue(tags["img"]["alt"].strip())


if __name__ == "__main__":
    unittest.main()
