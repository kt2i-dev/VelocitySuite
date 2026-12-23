"""Checks the site before it is committed:

  1. Rebuilds every generated page in a temporary copy and fails if a page differs from what is in docs/
     (a hand edit to a generated page, or a generator changed but not rerun).
  2. Checks that every relative link and anchor in docs/ resolves.
  3. Checks the screen mockups' picklist values against tools/data/model.json: dropdown options, the
     value of lookup fields and columns, attachment categories and status pills. Anything inside an
     element marked data-future is skipped.

  python3 tools/check_site.py
"""
import filecmp
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

import mock_data as M

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
# In this order: build_screens_more also links its screens into the pages build_screens writes
GENERATORS = ["build_icons.py", "build_buttons.py", "build_data_model.py", "build_screens.py", "build_screens_more.py"]


def check_generated():
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / "tools", tmp / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(DOCS, tmp / "docs")
        for name in GENERATORS:
            run = subprocess.run([sys.executable, "-B", str(tmp / "tools" / name)], capture_output=True, text=True)
            if run.returncode:
                return [f"{name} failed:\n{run.stderr}"]
        for built in sorted((tmp / "docs").rglob("*")):
            if not built.is_file():
                continue
            rel = built.relative_to(tmp / "docs")
            if not (DOCS / rel).exists():
                problems.append(f"docs/{rel} is built by a generator but isn't in docs/")
            elif not filecmp.cmp(built, DOCS / rel, shallow=False):
                problems.append(f"docs/{rel} differs from its generator")
    return problems


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.redirect = [], set(), False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh":
            self.redirect = True
        if a.get("id"):
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.links.append(a[key])


def parse(path):
    page = Page()
    page.feed(path.read_text(encoding="utf-8"))
    return page


def check_links():
    problems = []
    pages = {p.resolve(): parse(p) for p in DOCS.rglob("*.html")}
    icons = DOCS / "assets" / "icons.svg"
    pages[icons.resolve()] = parse(icons)
    for path, page in sorted(pages.items()):
        for url in page.links:
            if url == "#" or "://" in url or url.startswith(("mailto:", "data:")):
                continue
            target, _, anchor = url.partition("#")
            target = target.partition("?")[0]
            dest = (path.parent / target).resolve() if target else path
            if dest.is_dir():
                dest = dest / "index.html"
            where = f"{path.relative_to(DOCS.resolve())}: {url}"
            if not dest.exists():
                problems.append(f"broken link in {where}")
            elif anchor and dest in pages and not pages[dest].redirect and anchor not in pages[dest].ids:
                problems.append(f"missing anchor in {where}")
    return sorted(set(problems))


# Field label or column header -> the lookups its value may come from
FIELDS = {
    "Source": ["EventSource", "CAPASource"], "Severity": ["Severity"], "Priority": ["Priority"],
    "Defect category": ["DefectCategoryType"], "Category": ["CAPACategory"], "Root cause category": ["RootCauseCategory"],
    "Analysis method": ["AnalysisMethod"], "Proposed disposition": ["DispositionType"], "Disposition type": ["DispositionType"],
    "Action scope": ["ActionScope"],
}
# Pills that aren't a lookup value: flags and page labels
FLAGS = {"HOLD", "CUSTOMER", "SHIPPED", "Required", "Yes", "Overdue", "High priority", "Confirmed", "Done", "Future", "Not started",
         "Prototype P1", "Phase 4 preview", "Same part", "Same defect", "Same supplier", "Same defect category", "Evidence required: Yes"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def has(self, cls):
        return cls in (self.attrs.get("class") or "").split()

    def all(self, test):
        for c in self.children:
            if isinstance(c, Node) and "data-future" not in c.attrs:
                if test(c):
                    yield c
                yield from c.all(test)

    def text(self):
        return "".join(c if isinstance(c, str) else c.text() for c in self.children).strip()


class Tree(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = self.here = Node("root", [])

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.here)
        self.here.children.append(node)
        if tag not in VOID:
            self.here = node

    def handle_startendtag(self, tag, attrs):
        self.here.children.append(Node(tag, attrs, self.here))

    def handle_endtag(self, tag):
        node = self.here
        while node.parent and node.tag != tag:
            node = node.parent
        self.here = node.parent or node

    def handle_data(self, data):
        self.here.children.append(data)


def check_picklists():
    lookups = {name: set(M.lookup(name)) for name in M.MODEL["lookups"]}
    lists = list(lookups.values()) + [set(x) for x in M.OTHER_PICKLISTS]
    statuses = set().union(*(v for k, v in lookups.items() if k.endswith("Status") or k in ("EffectivenessResult", "Severity", "Priority")))
    problems = []
    for path in sorted((DOCS / "quality-engineering" / "quality-event-capa").glob("*.html")):
        if path.name in ("data-model.html", "about.html", "index.html"):
            continue
        tree = Tree()
        tree.feed(path.read_text(encoding="utf-8"))
        root, found = tree.root, []

        def value_ok(label, value):
            allowed = set().union(*(lookups[n] for n in FIELDS[label]))
            value = value.replace(" (proposed)", "")
            if label == "Source" and path.name == "my-actions.html":  # there it's the record type
                return
            if value and value not in ("–", "Not set yet") and value not in allowed:
                found.append(f"{label} “{value}”")

        for select in root.all(lambda n: n.tag == "select"):
            options = {o.text() for o in select.all(lambda n: n.tag == "option")}
            options = {o for o in options if not o.startswith(("All ", "Any ", "Select ", "Sort:", "New event"))}
            if options and not any(options <= known for known in lists):
                found.append("dropdown " + " / ".join(sorted(options)))
        for box in root.all(lambda n: n.has("app-field")):
            label = next((n.text().rstrip(" *") for n in box.all(lambda n: n.has("app-label"))), "")
            if label in FIELDS:
                for value in box.all(lambda n: n.has("app-value")):
                    value_ok(label, value.text())
        for tbl in root.all(lambda n: n.tag == "table"):
            heads = [n.text() for n in tbl.all(lambda n: n.tag == "th")]
            for tr in tbl.all(lambda n: n.tag == "tr"):
                cells = [c for c in tr.children if isinstance(c, Node) and c.tag == "td"]
                if tbl.has("app-attach-table"):
                    if len(cells) > 1 and cells[1].text() not in lookups["AttachmentCategory"]:
                        found.append(f"attachment category “{cells[1].text()}”")
                    continue
                for head, cell in zip(heads, cells):
                    view = next(cell.all(lambda n: n.has("view-only")), cell)
                    if head in FIELDS:
                        value_ok(head, view.text())
        for p in root.all(lambda n: n.has("app-pill")):
            if p.text() and p.text() not in statuses | FLAGS and not re.fullmatch(r"\d+|[A-Z]+-\d{4}-\d+", p.text()):
                found.append(f"pill “{p.text()}”")
        problems += [f"not in model.json, {path.name}: {f}" for f in sorted(set(found))]
    return problems


def main():
    problems = check_generated() + check_links() + check_picklists()
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)" if problems else "OK: generated pages match, links resolve and picklists match model.json")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
