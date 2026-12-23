"""Checks the site before it is committed:

  1. Rebuilds every generated page in a temporary copy and fails if a page differs from what is in docs/
     (a hand edit to a generated page, or a generator changed but not rerun).
  2. Checks that every relative link and anchor in docs/ resolves.

  python3 tools/check_site.py
"""
import filecmp
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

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


def main():
    problems = check_generated() + check_links()
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)" if problems else "OK: generated pages match and links resolve")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
