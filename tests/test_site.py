"""The presentation page in docs/: its demo decides exactly like the app, and it holds to a strict CSP.
Needs Node (the demo's logic runs in it). python -m unittest tests.test_site"""

import json
import re
import shutil
import subprocess
import unittest
from html.parser import HTMLParser
from pathlib import Path

import encode

DOCS = Path(__file__).resolve().parent.parent / "docs"
INDEX = DOCS / "index.html"


class Demo(unittest.TestCase):
    def test_same_plan_as_the_app(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node is needed to run docs/plan.js")
        durations = [0, 1, 50, 99, 100, 1000, 3696, 3697, 7223, 7224, 13814, 13815, 25403, 25404]
        durations += [61500, 61546, 61547, 61700, 100000, 360000]
        cases = [(cs, mb) for cs in durations for mb in (19, 48, 480)]
        script = (
            "import { plan } from './docs/plan.js';"
            f"const cases = {json.dumps(cases)};"
            "console.log(JSON.stringify(cases.map(([cs, mb]) => plan(cs, mb))));"
        )
        out = subprocess.run([node, "--input-type=module", "-e", script], cwd=DOCS.parent, capture_output=True,
                             text=True, check=True).stdout  # fmt: skip
        for (cs, mb), got in zip(cases, json.loads(out)):
            p = encode.plan(cs, mb)
            want = {"videoKbps": p.video_kbps, "audioKbps": p.audio_kbps, "maxHeight": p.max_height, "fps": p.fps,
                    "tooLong": p.too_long}  # fmt: skip
            self.assertEqual(got, want, f"{cs} cs at {mb} MB")


class _Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.csp, self.inline, self.links = None, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "content-security-policy":
            self.csp = a.get("content")
        if tag == "style" or any(k == "style" or k.startswith("on") for k in a):
            self.inline.append(tag)
        if tag == "script" and not a.get("src"):
            self.inline.append("script")
        for key in ("src", "href"):
            if a.get(key):
                self.links.append(a[key])


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = _Page()
        cls.page.feed(INDEX.read_text(encoding="utf-8"))

    def test_strict_csp(self):
        csp = self.page.csp or ""
        for directive in ("default-src 'none'", "script-src 'self'", "style-src 'self'", "base-uri 'none'"):
            self.assertIn(directive, csp)
        self.assertNotIn("unsafe-inline", csp)
        self.assertNotIn("unsafe-eval", csp)

    def test_nothing_inline(self):
        self.assertEqual(self.page.inline, [], "inline <style>, <script>, style= or on*= would need unsafe-inline")

    def test_local_links_exist(self):
        for link in self.page.links:
            if re.match(r"^(https?:|mailto:|#)", link):
                continue
            with self.subTest(link=link):
                self.assertTrue((DOCS / link.split("#")[0]).is_file(), f"{link} is missing from docs/")

    def test_credits_and_no_affiliation(self):
        text = INDEX.read_text(encoding="utf-8").lower()
        self.assertIn("logblast", text)
        self.assertIn("not affiliated with discord", text)


if __name__ == "__main__":
    unittest.main()
