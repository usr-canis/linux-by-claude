"""Check that every lesson is a complete page and is linked to its neighbours."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "linux-lessons"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags, self.ids, self.links, self.rel, self.lang = [], [], [], {}, None
        self.viewport = False
        self.text = path.read_text(encoding="utf-8")
        self.feed(self.text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "meta" and attrs.get("name") == "viewport":
            self.viewport = True
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
            if "rel" in attrs:
                self.rel[attrs["rel"]] = attrs["href"]


PAGES = {path.name: Page(path) for path in sorted(SITE.glob("*.html"))}
LESSONS = [name for name in PAGES if name.startswith("day")]


class SiteTest(unittest.TestCase):
    def test_pages_are_complete_documents(self):
        for name, page in PAGES.items():
            with self.subTest(name):
                self.assertTrue(page.text.lower().startswith("<!doctype html>"))
                self.assertEqual(page.lang, "en")
                self.assertTrue(page.viewport, "phones need the viewport tag")
                for tag in ("title", "main", "h1"):
                    self.assertEqual(page.tags.count(tag), 1, tag)
                self.assertEqual(len(page.ids), len(set(page.ids)), "repeated id")

    def test_internal_links_work(self):
        for name, page in PAGES.items():
            for link in page.links:
                if re.match(r"https?:|mailto:", link):
                    continue
                target, _, anchor = link.partition("#")
                with self.subTest(f"{name} -> {link}"):
                    self.assertIn(target or name, PAGES)
                    if anchor:
                        self.assertIn(anchor, PAGES[target or name].ids)

    def test_lessons_are_in_order(self):
        self.assertEqual([link for link in PAGES["index.html"].links], LESSONS)
        for number, name in enumerate(LESSONS):
            with self.subTest(name):
                rel = PAGES[name].rel
                self.assertEqual(rel.get("prev"), LESSONS[number - 1] if number else None)
                self.assertEqual(rel.get("next"), (LESSONS[number + 1:] or [None])[0])
                self.assertIn(f"Day {number + 1} of {len(LESSONS)}<", PAGES[name].text)


if __name__ == "__main__":
    unittest.main()
