"""Check Netlify's publish boundary and installation page before deployment."""

from html.parser import HTMLParser
from pathlib import Path
import tomllib
import unittest


DEPLOY = Path(__file__).resolve().parent
REPO = DEPLOY.parent
NETLIFY = REPO / "netlify.toml"
GITHUB = "https://github.com/CRAJKUMARSINGH/raj-design"


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.styles = set()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "a":
            self.links.add(attrs["href"])
        if tag == "link" and attrs.get("rel") == "stylesheet":
            self.styles.add(attrs["href"])


class PublishTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = tomllib.loads(NETLIFY.read_text(encoding="utf-8"))
        cls.build = config["build"]
        cls.publish = REPO / cls.build["base"] / cls.build["publish"]
        cls.page = (cls.publish / "index.html").read_text(encoding="utf-8")

    def test_publish_directory_contains_only_the_public_site(self):
        self.assertEqual(self.publish.resolve(), DEPLOY / "public")
        self.assertEqual({entry.name for entry in self.publish.iterdir()}, {"index.html", "styles.css"})
        for entry in self.publish.iterdir():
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
        })
        self.assertEqual(parser.styles, {"/styles.css"})
        self.assertGreater((self.publish / "styles.css").stat().st_size, 0)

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
