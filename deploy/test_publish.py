"""Check Netlify's publish boundary and installation page before deployment."""

from csv import DictReader
from decimal import Decimal
from html.parser import HTMLParser
import json
import re
from pathlib import Path
import tomllib
import unittest
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree
from zipfile import ZipFile


DEPLOY = Path(__file__).resolve().parent
REPO = DEPLOY.parent
NETLIFY = REPO / "netlify.toml"
GITHUB = "https://github.com/CRAJKUMARSINGH/raj-design"


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.images = set()
        self.styles = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "a":
            self.links.add(attrs["href"])
        if tag == "img":
            self.images.add(attrs["src"])
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.styles.add(attrs["href"])


class PublishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = tomllib.loads(NETLIFY.read_text(encoding="utf-8"))
        cls.build = config["build"]
        cls.headers = next(rule["values"] for rule in config["headers"] if rule["for"] == "/*")
        cls.publish = REPO / cls.build["base"] / cls.build["publish"]
        cls.page = (cls.publish / "index.html").read_text(encoding="utf-8")

    def test_publish_directory_contains_only_the_public_site(self):
        self.assertEqual(self.publish.resolve(), DEPLOY / "public")
        self.assertEqual({entry.name for entry in self.publish.iterdir()}, {
            "index.html", "styles.css", "high-level-cantilever.html",
            "high-level-cantilever-input.xlsx", "high-level-cantilever-boq.csv",
            "high-level-cantilever-takeoff.json",
            "high-level-cantilever-skew-30.html", "high-level-cantilever-skew-30-input.xlsx",
            "high-level-cantilever-skew-30-boq.csv", "high-level-cantilever-skew-30-takeoff.json",
            "assets",
        })
        for entry in self.publish.iterdir():
            if entry.name == "assets":
                self.assertTrue(entry.is_dir())
                self.assertEqual(entry.resolve(), entry)
                continue
            self.assertTrue(entry.is_file())
            self.assertEqual(entry.resolve(), entry)

    def test_download_docs_and_stylesheet_links(self):
        parser = PageLinks()
        parser.feed(self.page)
        self.assertEqual(parser.links, {
            f"{GITHUB}/archive/refs/heads/main.zip",
            f"{GITHUB}#install-and-open-on-windows",
            f"{GITHUB}#build-the-sample-outputs",
            f"{GITHUB}/blob/main/STATUS.md",
            "/high-level-cantilever.html",
            "/high-level-cantilever-skew-30.html",
        })
        self.assertEqual(parser.styles, {"/styles.css"})
        self.assertGreater((self.publish / "styles.css").stat().st_size, 0)

    def test_all_public_pages_resolve_local_links_and_repository_docs(self):
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        headings = re.findall(r"^#{1,6} +(.+)$", readme, flags=re.MULTILINE)
        anchors = {re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
                   for heading in headings}
        for page in self.publish.rglob("*.html"):
            parser = PageLinks()
            parser.feed(page.read_text(encoding="utf-8"))
            page_url = "https://example.invalid/" + page.relative_to(self.publish).as_posix()
            for link in sorted(parser.links | parser.images | parser.styles):
                with self.subTest(page=page.relative_to(self.publish), link=link):
                    url = urlsplit(urljoin(page_url, link))
                    if url.netloc == "example.invalid":
                        relative = unquote(url.path).lstrip("/")
                        target = (self.publish / (relative or "index.html")).resolve()
                        self.assertTrue(target.is_relative_to(self.publish))
                        self.assertTrue(target.is_file(), f"Missing publish file: {relative}")
                        self.assertGreater(target.stat().st_size, 0)
                    elif link.startswith(GITHUB + "#"):
                        self.assertIn(unquote(url.fragment), anchors)
                    elif link.startswith(GITHUB + "/blob/main/"):
                        relative = unquote(url.path.split("/blob/main/", 1)[1])
                        target = (REPO / relative).resolve()
                        self.assertTrue(target.is_relative_to(REPO))
                        self.assertTrue(target.is_file(), f"Missing repository document: {relative}")

    def test_landing_illustration_is_available_under_the_publish_policy(self):
        parser = PageLinks()
        parser.feed(self.page)
        self.assertEqual(parser.images, {"/assets/hero/som-kherwara-elevation.svg"})
        for image in parser.images:
            self.assertTrue((self.publish / image.lstrip("/")).is_file())

        policy = dict(
            (directive.split()[0], directive.split()[1:])
            for directive in self.headers["Content-Security-Policy"].split(";")
            if directive.strip()
        )
        self.assertEqual(policy.get("default-src"), ["'none'"])
        self.assertEqual(policy.get("img-src"), ["'self'"])

    def test_published_svg_files_have_the_svg_namespace(self):
        for drawing in (self.publish / "assets").rglob("*.svg"):
            with self.subTest(drawing=drawing.relative_to(self.publish)):
                self.assertEqual(ElementTree.parse(drawing).getroot().tag, "{http://www.w3.org/2000/svg}svg")

    def test_bridge_trial_downloads_and_estimate(self):
        for name, skew in (("high-level-cantilever", 0), ("high-level-cantilever-skew-30", 30)):
            with self.subTest(skew=skew):
                self.check_bridge_trial(name, skew)

    def check_bridge_trial(self, name, skew):
        page = (self.publish / f"{name}.html").read_text(encoding="utf-8")
        parser = PageLinks()
        parser.feed(page)
        self.assertEqual(parser.links, {
            "/", f"/{name}-input.xlsx", f"/{name}-boq.csv", f"/{name}-takeoff.json",
        })
        with ZipFile(self.publish / f"{name}-input.xlsx") as book:
            self.assertIsNone(book.testzip())
            self.assertIn("xl/worksheets/sheet1.xml", book.namelist())
            self.assertFalse(any(name.startswith("xl/externalLinks/") for name in book.namelist()))
            project = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
            self.assertEqual(int(project.find(".//{*}c[@r='B11']/{*}v").text), skew)
        with (self.publish / f"{name}-boq.csv").open(
            encoding="utf-8-sig", newline=""
        ) as stream:
            rows = list(DictReader(stream))
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum(Decimal(row["quantity"]) for row in rows), Decimal("800.97"))
        self.assertEqual(sum(Decimal(row["amount"]) for row in rows), Decimal("4273478.28"))
        self.assertIn("42,73,478.28", page)
        takeoff = json.loads((self.publish / f"{name}-takeoff.json").read_text(
            encoding="utf-8"
        ), parse_float=Decimal)
        deck = takeoff["deck"]
        geometry = deck["geometry"]
        self.assertEqual(geometry["skew"], skew)
        by_item = {row["item"]: row for row in rows}
        deck_quantity = geometry["n"] * geometry["span"] * geometry["width"] * geometry["thickness"]
        self.assertEqual(Decimal(by_item[deck["item"]]["quantity"]), deck_quantity)
        self.assertEqual(Decimal(by_item[deck["item"]]["unit_rate"]), deck["rate_per_m3"])
        for line in takeoff["volumes"]:
            row = by_item[line["item"]]
            quantity = line["count"] * line["length_m"] * line["width_m"] * line["depth_m"]
            self.assertEqual(Decimal(row["quantity"]), quantity)
            self.assertEqual(Decimal(row["amount"]), quantity * line["rate_per_m3"])

    def test_page_matches_windows_launcher_and_installation_guide(self):
        guide = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertIn("## Install and open on Windows", guide)
        for command in guide.split("```powershell", 1)[1].split("```", 1)[0].strip().splitlines():
            self.assertIn(command, self.page)
        self.assertIn("http://127.0.0.1:8765", self.page)
        self.assertTrue((REPO / "launch.bat").is_file())
        self.assertTrue((REPO / "requirements-win-py312.lock").is_file())
        self.assertTrue((REPO / "STATUS.md").is_file())


if __name__ == "__main__":
    unittest.main()
