#!/usr/bin/env python3
"""Tests of Shared/default.py: each app's files, written the way the app
writes them, in a temporary Application Support folder.

Run with the Python of the Command Line Tools, which LaunchBar uses:
    /usr/bin/python3 tests/test_default.py
"""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Shared"))
import default  # noqa: E402


def ron_string(s):
    """A RON string as eframe writes it: JSON-like, with \\u{..} for non-ASCII."""
    out = []
    for c in s:
        if c in '"\\':
            out.append("\\" + c)
        elif ord(c) > 126:
            out.append("\\u{%x}" % ord(c))
        else:
            out.append(c)
    return '"' + "".join(out) + '"'


def app_ron(entries):
    lines = ["{"] + ["    %s: %s," % (ron_string(k), ron_string(v)) for k, v in entries.items()] + ["}"]
    return "\n".join(lines) + "\n"


class Readers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.support = self.tmp.name
        default.SUPPORT = self.support

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = os.path.join(self.support, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def recent(self, bundle_id):
        return default.recent_files(bundle_id)

    def test_no_files(self):
        for bundle_id in default.APPS:
            self.assertEqual(self.recent(bundle_id), [], bundle_id)

    def test_wordcraft_ui_json(self):
        self.write("WordCraft/ui.json", json.dumps({"recent": ["/a/b.docx", "/a/Ü.docx"], "recentCount": 12}))
        self.assertEqual(self.recent("ai.storyteller.wordcraft"), ["/a/b.docx", "/a/Ü.docx"])

    def test_wordcraft_config_toml_wins(self):
        self.write("WordCraft/ui.json", json.dumps({"recent": ["/old.docx"]}))
        self.write("WordCraft/config.toml", 'tab = "home"\nrecent = [\n    "/new.docx",\n    "/a\\u00fc.docx",\n]\n\n[window]\nx = 1\n')
        self.assertEqual(self.recent("ai.storyteller.wordcraft"), ["/new.docx", "/aü.docx"])

    def test_config_toml_without_key_is_empty(self):
        self.write("WordCraft/ui.json", json.dumps({"recent": ["/old.docx"]}))
        self.write("WordCraft/config.toml", 'tab = "home"\n')
        self.assertEqual(self.recent("ai.storyteller.wordcraft"), [])

    def test_deckcraft(self):
        self.write("DeckCraft/ui.json", json.dumps({"recent": ["/a/b.pptx"]}))
        self.assertEqual(self.recent("ai.storyteller.deckcraft"), ["/a/b.pptx"])

    def test_vectorcraft_ui_json(self):
        self.write("VectorCraft/ui.json", json.dumps({"recent_files": ["/a/b.ai"], "recent_fonts": []}))
        self.assertEqual(self.recent("ai.storyteller.vectorcraft"), ["/a/b.ai"])

    def test_vectorcraft_config_toml(self):
        self.write("VectorCraft/config.toml", '[ui]\nrecent_fonts = []\nrecent_files = ["/a/b.ai", \'/a/c "q".svg\']\n')
        self.assertEqual(self.recent("ai.storyteller.vectorcraft"), ["/a/b.ai", '/a/c "q".svg'])

    def test_pdfcraft_app_ron(self):
        prefs = {"recent": [{"name": "Ä.pdf", "pages": 2, "path": "/a/Ä.pdf", "size": 1}], "recent_limit": 12}
        self.write("PdfCraft/app.ron", app_ron({"window": "(x:1)", "pdfcraft": json.dumps(prefs, ensure_ascii=False)}))
        self.assertEqual(self.recent("ai.storyteller.pdfcraft"), ["/a/Ä.pdf"])

    def test_pdfcraft_config_toml(self):
        recent = json.dumps([{"name": "a.pdf", "path": "/a/a.pdf"}, {"name": "b.pdf", "path": "/a/b.pdf"}])
        self.write("PdfCraft/config.toml", "[layout]\nx = 1\n\n[recent]\nrecent = '%s'\nrecent_limit = 12\n" % recent)
        self.assertEqual(self.recent("ai.storyteller.pdfcraft"), ["/a/a.pdf", "/a/b.pdf"])

    def test_photocraft_preferences_json(self):
        prefs = {"fileHandling": {"recentFileCount": 20, "recentFiles": ["/a/b.png", "/a/c.psd"]}}
        self.write("Photocraft/preferences.json", json.dumps(prefs))
        self.assertEqual(self.recent("ai.storyteller.photocraft"), ["/a/b.png", "/a/c.psd"])

    def test_photocraft_config_toml(self):
        self.write("Photocraft/preferences.json", json.dumps({"fileHandling": {"recentFiles": ["/old.png"]}}))
        self.write("Photocraft/config.toml", '[fileHandling]\nrecentFileCount = 20\nrecentFiles = ["/a/b.png"]\n\n[general]\nx = 1\n')
        self.assertEqual(self.recent("ai.storyteller.photocraft"), ["/a/b.png"])

    def test_solidcraft(self):
        prefs = {"recent": ["/a/b.sc"], "recent_opened_at": {"/a/b.sc": 1}}
        self.write("SolidCraft/app.ron", app_ron({"solidcraft.prefs": json.dumps(prefs), "egui": "(options:())"}))
        self.assertEqual(self.recent("io.tangencylabs.solidcraft"), ["/a/b.sc"])

    def test_cadcraft(self):
        rel = "ai.storyteller.cadcraft/app.ron"
        self.write(rel, app_ron({"cadcraft.prefs": json.dumps({"theme": "dark"})}))
        self.assertEqual(self.recent("ai.storyteller.cadcraft"), [])  # recentFiles is left out when empty
        self.write(rel, app_ron({"cadcraft.prefs": json.dumps({"recentFiles": ["/a/b.dxf"]})}))
        self.assertEqual(self.recent("ai.storyteller.cadcraft"), ["/a/b.dxf"])


class Toml(unittest.TestCase):
    def test_forms(self):
        text = "\n".join([
            "# comment",
            "n = 3",
            "dt = 1979-05-27T07:32:00Z",
            'inline = { a = "}", b = [1, 2] }',
            "[ui]",
            'a = ["x", # comment',
            '  """',
            "multi \\",
            '   line""", \'\'\'lit "q" \'\'\']',
            '[ "q.t" . sub ]',
            'k = "v"',
            "[[arr]]",
            'k = "no"',
        ])
        self.assertEqual(default.read_toml_value(text, ["ui"], "a"), ["x", "multi line", 'lit "q" '])
        self.assertEqual(default.read_toml_value(text, ["q.t", "sub"], "k"), "v")
        self.assertIsNone(default.read_toml_value(text, [], "missing"))


if __name__ == "__main__":
    unittest.main()
