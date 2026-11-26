#!/usr/bin/env -S -P/usr/local/bin:${PATH} python3
# coding: utf-8
#
# LaunchBar action script: lists the files recently opened in an ArtCraft app.
#
# Every action of this repository runs this same script. It reads the
# action's Info.plist, takes the bundle identifier in LBAssociatedApplication,
# and looks it up in APPS, which says where that app keeps its recent files.
# It prints the files as JSON to LaunchBar, newest first. Files that no longer
# exist are left out. On any error it prints [].
#
# Runs with the Python 3.9 of the Command Line Tools: no tomllib, so
# read_toml_value() below reads the few TOML forms the apps write.

import json
import os
import plistlib
import re
import sys

SUPPORT = os.path.expanduser("~/Library/Application Support")


# --------------------------------------------------------------------------
# Readers. Each returns the list of paths, or None when its file is missing.

def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return None


def dig(value, keys):
    """value[keys[0]][keys[1]]...; a string met on the way is parsed as JSON.
    None if a key is missing: the apps leave out an empty list (CADCraft's
    recentFiles), so a missing key means no recent files."""
    for key in keys:
        if isinstance(value, str):
            value = json.loads(value)
        value = value.get(key)
        if value is None:
            return None
    return value


def paths_of(entries, field=None):
    """The paths in a list of strings, or in a list of objects under `field`."""
    out = []
    for entry in entries or []:
        if field is not None:
            entry = entry.get(field) if isinstance(entry, dict) else None
        if isinstance(entry, str) and entry:
            out.append(entry)
    return out


def from_json(rel, keys, field=None):
    """A JSON file, e.g. WordCraft's ui.json."""
    def read():
        text = read_file(os.path.join(SUPPORT, rel))
        if text is None:
            return None
        return paths_of(dig(json.loads(text), keys), field)
    return read


def from_ron(rel, keys, field=None):
    """eframe's app.ron: a RON map of keys to strings; the app's strings are JSON."""
    def read():
        text = read_file(os.path.join(SUPPORT, rel))
        if text is None:
            return None
        entries = read_ron_map(text)
        return paths_of(dig(entries, keys), field)
    return read


def from_toml(rel, keys, field=None):
    """The craft settings store's config.toml (WordCraft, PdfCraft, VectorCraft,
    PhotoCraft from their next releases on). A missing key means an empty list: the app
    has moved to config.toml and no longer writes its old file."""
    def read():
        text = read_file(os.path.join(SUPPORT, rel))
        if text is None:
            return None
        value = read_toml_value(text, keys[:-1], keys[-1])
        if value is None:
            return []
        if isinstance(value, str):  # PdfCraft keeps its list as JSON text
            value = json.loads(value)
        return paths_of(value, field)
    return read


# Bundle identifier -> readers, tried in order; the first whose file exists is used.
APPS = {
    "ai.storyteller.wordcraft": [
        from_toml("WordCraft/config.toml", ["recent"]),
        from_json("WordCraft/ui.json", ["recent"]),
    ],
    "ai.storyteller.deckcraft": [
        from_json("DeckCraft/ui.json", ["recent"]),
    ],
    "ai.storyteller.pdfcraft": [
        from_toml("PdfCraft/config.toml", ["recent", "recent"], field="path"),
        from_ron("PdfCraft/app.ron", ["pdfcraft", "recent"], field="path"),
    ],
    "ai.storyteller.vectorcraft": [
        from_toml("VectorCraft/config.toml", ["ui", "recent_files"]),
        from_json("VectorCraft/ui.json", ["recent_files"]),
    ],
    "ai.storyteller.photocraft": [
        from_toml("Photocraft/config.toml", ["fileHandling", "recentFiles"]),
        from_json("Photocraft/preferences.json", ["fileHandling", "recentFiles"]),
    ],
    "io.tangencylabs.solidcraft": [
        from_ron("SolidCraft/app.ron", ["solidcraft.prefs", "recent"]),
    ],
    "ai.storyteller.cadcraft": [
        from_ron("ai.storyteller.cadcraft/app.ron", ["cadcraft.prefs", "recentFiles"]),
    ],
}


# --------------------------------------------------------------------------
# RON: only the top-level map of "key": "string" that eframe writes.

RON_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "0": "\0", "\\": "\\", '"': '"', "'": "'"}


def ron_unescape(s):
    def repl(m):
        e = m.group(1)
        if e.startswith("u{"):
            return chr(int(e[2:-1], 16))
        if e.startswith("x"):
            return chr(int(e[1:], 16))
        return RON_ESCAPES.get(e, e)
    return re.sub(r"\\(u\{[0-9a-fA-F]+\}|x[0-9a-fA-F]{2}|.)", repl, s)


def read_ron_map(text):
    pattern = r'^\s*"((?:[^"\\]|\\.)*)"\s*:\s*"((?:[^"\\]|\\.)*)"'
    return {ron_unescape(k): ron_unescape(v) for k, v in re.findall(pattern, text, re.M | re.S)}


# --------------------------------------------------------------------------
# TOML: finds `key` in table `table` (a list of names; [] is the root) and
# returns its value if it is a string or an array of strings, else None.

TOML_ESCAPES = {"b": "\b", "t": "\t", "n": "\n", "f": "\f", "r": "\r", '"': '"', "\\": "\\"}


class Toml:
    def __init__(self, text):
        self.s = text
        self.i = 0

    def peek(self, n=1):
        return self.s[self.i:self.i + n]

    def skip_ws(self, newlines=False):
        while self.i < len(self.s):
            c = self.s[self.i]
            if c in " \t" or (newlines and c in "\r\n"):
                self.i += 1
            elif c == "#":
                while self.i < len(self.s) and self.s[self.i] != "\n":
                    self.i += 1
            else:
                break

    def skip_line(self):
        while self.i < len(self.s) and self.s[self.i] != "\n":
            self.i += 1

    def key(self):
        """A dotted key, as a list of names."""
        parts = []
        while True:
            self.skip_ws()
            c = self.peek()
            if c == '"' or c == "'":
                parts.append(self.string())
            else:
                m = re.compile(r"[A-Za-z0-9_-]+").match(self.s, self.i)
                if not m:
                    raise ValueError("bad key at %d" % self.i)
                parts.append(m.group(0))
                self.i = m.end()
            self.skip_ws()
            if self.peek() != ".":
                return parts
            self.i += 1

    def string(self):
        s = self.s
        if s.startswith('"""', self.i):
            end = s.index('"""', self.i + 3)
            while s.startswith('"', end + 3):  # up to two quotes may end the content
                end += 1
            body = s[self.i + 3:end]
            self.i = end + 3
            body = body[1:] if body.startswith("\n") else body[2:] if body.startswith("\r\n") else body
            body = re.sub(r"\\[ \t]*\r?\n[ \t\r\n]*", "", body)  # line-ending backslash
            return self.unescape(body)
        if s.startswith("'''", self.i):
            end = s.index("'''", self.i + 3)
            while s.startswith("'", end + 3):
                end += 1
            body = s[self.i + 3:end]
            self.i = end + 3
            return body[1:] if body.startswith("\n") else body[2:] if body.startswith("\r\n") else body
        if s[self.i] == "'":
            end = s.index("'", self.i + 1)
            body = s[self.i + 1:end]
            self.i = end + 1
            return body
        m = re.compile(r'"((?:[^"\\\n]|\\.)*)"').match(s, self.i)
        if not m:
            raise ValueError("bad string at %d" % self.i)
        self.i = m.end()
        return self.unescape(m.group(1))

    @staticmethod
    def unescape(body):
        def repl(m):
            e = m.group(1)
            if e[0] in "uU":
                return chr(int(e[1:], 16))
            return TOML_ESCAPES[e]
        return re.sub(r"\\(u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)", repl, body)

    def value(self):
        """A string, an array (of whatever), or None for any other value."""
        self.skip_ws()
        c = self.peek()
        if c == '"' or c == "'":
            return self.string()
        if c == "[":
            self.i += 1
            items = []
            while True:
                self.skip_ws(newlines=True)
                if self.peek() == "]":
                    self.i += 1
                    return items
                items.append(self.value())
                self.skip_ws(newlines=True)
                if self.peek() == ",":
                    self.i += 1
        if c == "{":
            depth = 0
            while self.i < len(self.s):
                c = self.peek()
                if c == '"' or c == "'":
                    self.string()
                    continue
                self.i += 1
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        return None
            return None
        # Number, boolean or date: up to a separator.
        m = re.compile(r"[^,\]\}\s#]*").match(self.s, self.i)
        self.i = m.end()
        return None


def read_toml_value(text, table, key):
    p = Toml(text)
    current = []
    while True:
        p.skip_ws(newlines=True)
        if p.i >= len(p.s):
            return None
        if p.peek(2) == "[[":
            p.i += 2
            current = p.key() + ["[]"]  # array of tables: not what we look for
            p.skip_line()
        elif p.peek() == "[":
            p.i += 1
            current = p.key()
            p.skip_line()
        else:
            k = p.key()
            p.skip_ws()
            if p.peek() != "=":
                raise ValueError("expected = at %d" % p.i)
            p.i += 1
            v = p.value()
            if current + k == list(table) + [key]:
                return v
            p.skip_line()


# --------------------------------------------------------------------------

def recent_files(bundle_id):
    for reader in APPS[bundle_id]:
        paths = reader()
        if paths is not None:
            return paths
    return []


def item(path):
    return {
        "title": os.path.basename(path),
        "subtitle": os.path.dirname(path),
        "path": path,
        # Return opens the file in this app, not in the default app for its type.
        "action": "open.sh",
        "actionArgument": path,
        "actionRunsInBackground": True,
    }


def main():
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "Info.plist"), "rb") as f:
            bundle_id = plistlib.load(f)["LBAssociatedApplication"]
        items = [item(p) for p in recent_files(bundle_id) if os.path.exists(p)]
    except Exception as e:
        print("ArtCraft recent files: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        items = []
    print(json.dumps(items))


if __name__ == "__main__":
    main()
