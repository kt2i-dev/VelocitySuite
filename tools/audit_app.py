#!/usr/bin/env python3
"""Post-publish audit of the VS_MFG_QualityAssurance ODC app.

Compares what is live in ODC with the spec and the house standards, and writes
a pass/fail report. It reads files saved from the OutSystems MCP tools; it never
calls ODC itself. See ai-mentor/post-publish-checklist.md for how to collect them.

  python3 tools/audit_app.py \
      --entities entities.json --screens screens.json \
      --graph graph-p1.json graph-p2.json \
      --out ai-mentor/audits/rev-968.md

Inputs
  --entities  context_entities for the app (owned only, limit 100), as saved.
  --screens   context_screens for the app (owned only, limit 100), as saved.
  --graph     every page of context_graph for the app, in page order, as saved
              (a JSON array of {type, text} blocks). Optional: without it the
              lookup-record, screen-variable and styling checks are skipped.
  --theme     the theme stylesheet: either a saved context_themes result for the
              app (full_fields true) or a .css file. Optional: without it the
              theme checks (TH-*) are skipped. Prefer the context_themes copy:
              it keeps the comments. The CSS the app serves is minified, so
              comment-based checks treat every !important as undocumented.
  --spec      the data model spec (default ai-mentor/quality-app-requirements.md).
  --config    expectations and known differences (default ai-mentor/audit-config.json).

Each finding has a key such as "DM-2:SCAR.SCARNumber:extra". The config's
"planned" and "accepted" sections match keys with shell-style wildcards, so a
known to-do shows as PLANNED and an agreed difference as ACCEPTED, and only new
problems show as FAIL.
"""
import argparse
import collections
import datetime
import fnmatch
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- loading


def load_json_rows(path):
    data = json.loads(Path(path).read_text())
    if isinstance(data, dict) and "data" in data:
        if data.get("truncated"):
            sys.exit(f"{path} is truncated: fetch it again with limit 100 and every page.")
        return data["data"]
    sys.exit(f"{path}: expected a context lookup result with a 'data' list.")


def load_graph(paths):
    """Join the XRE text of every page and parse it."""
    header, text = None, ""
    for p in paths:
        blocks = json.loads(Path(p).read_text())
        if isinstance(blocks, dict):  # a raw XRE file
            return None, blocks
        h = json.loads(blocks[0]["text"]) if blocks[0]["text"].lstrip().startswith('{"app_key"') else None
        header = header or h
        body = blocks[1:] if h else blocks
        text += "".join(b["text"] for b in body if b.get("type") == "text")
    if header and header.get("has_more") and len(paths) == 1:
        sys.exit("The graph has more pages: pass every page to --graph, in order.")
    try:
        return header, json.loads(text)
    except json.JSONDecodeError as e:
        sys.exit(f"The graph pages don't join into valid JSON ({e}). Pass every page, in order.")


COMPARISONS = {"Eq", "NotEq", "Neq", "Lt", "Gt", "LtEq", "GtEq", "Le", "Ge"}


class Graph:
    def __init__(self, xre):
        self.n = xre["nodes"]
        self.kids = collections.defaultdict(list)
        self.parent = {}
        for s, t, a in zip(xre["edgeSrc"], xre["edgeDst"], xre["edgeAttr"]):
            self.kids[s].append((t, a.get("_type"), a))
            if a.get("relationType") == "Parent" or a.get("_type") in ("Widgets", "Content", "Style", "StyleClasses"):
                self.parent.setdefault(t, s)

    def of_type(self, t):
        return [i for i, n in enumerate(self.n) if n.get("_type") == t]

    def child(self, i, edge):
        return [t for t, e, _ in self.kids[i] if e == edge]

    def literal(self, expr):
        """The value of a literal ExpressionAST: ('text', value or None, length, hash) etc."""
        for t, e, _ in self.kids[expr]:
            if e == "Root":
                node = self.n[t]
                if node["_type"] == "Text":
                    return node.get("TextValue"), node.get("TextLength"), node.get("TextHash")
                if "Value" in node:
                    return node["Value"], None, None
                return None, None, None
        return None, None, None

    def texts_under(self, i, depth=6):
        """Every literal text under a node (for class expressions)."""
        out, stack = [], [(i, 0)]
        while stack:
            j, d = stack.pop()
            node = self.n[j]
            if node.get("_type") == "Text" and node.get("TextValue") is not None:
                out.append(node["TextValue"])
            # Operands of a comparison (If(Status = "Suspect", ...)) are values, not classes.
            if node.get("_type") == "BinaryOperation" and node.get("Operator") in COMPARISONS:
                continue
            if d < depth:
                stack.extend((t, d + 1) for t, _, _ in self.kids[j])
        return out

    def owner(self, i):
        """The screen or block a widget sits in."""
        seen = 0
        while i in self.parent and seen < 200:
            i = self.parent[i]
            seen += 1
            if self.n[i].get("_type") in ("IMobileScreen", "IMobileBlock"):
                return self.n[i]
        return None


def text_matches(value, length, thash, expected):
    if value is not None:
        return value == expected
    if thash is not None:
        return hashlib.sha1(expected.encode()).hexdigest()[: len(thash)] == thash and (length in (None, len(expected)))
    return False


# ---------------------------------------------------------------- spec

TYPE_MAP = {
    "datetime": "Date Time", "date": "Date", "decimal": "Decimal", "integer": "Integer",
    "boolean": "Boolean", "long integer": "Long Integer", "currency": "Currency",
    "phone": "Phone Number", "email": "Email", "binary": "Binary Data",
}


def parse_spec(path):
    entities, statics, section = {}, {}, None
    for line in Path(path).read_text().splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        m = re.match(r"- \*\*(\w+)\*\*: (.+)", line)
        if not m:
            continue
        name, body = m.groups()
        if section == "entities":
            attrs = {}
            for part in body.split(", "):
                a = re.match(r"(\w+)(?: → (\w+))?(?: \(([^)]+)\))?(\\\*)?$", part.strip())
                if not a:
                    print(f"spec: can't read '{part}' on {name}", file=sys.stderr)
                    continue
                an, target, typ, star = a.groups()
                typ = typ.split(";")[0].strip() if typ else typ  # "(Decimal; note)" -> Decimal
                attrs[an] = {
                    "target": target,
                    "type": f"{target} Identifier" if target else TYPE_MAP.get((typ or "text").lower(), "Text"),
                    "mandatory": bool(star),
                }
            entities[name] = attrs
        elif section == "static entities":
            statics[name] = [x.strip() for x in body.split(", ")]
    return entities, statics


def label_to_id(label):
    return re.sub(r"[^A-Za-z0-9]", "", label.replace("5 Whys", "FiveWhys"))


# ---------------------------------------------------------------- report


class Report:
    def __init__(self, config):
        self.cfg = config
        self.rows = []  # (check, key, status, message)

    def _status(self, key, default):
        for phase, pats in self.cfg.get("planned", {}).items():
            if any(fnmatch.fnmatchcase(key, p) for p in pats):
                return f"PLANNED ({phase})"
        for pat, why in self.cfg.get("accepted", {}).items():
            if fnmatch.fnmatchcase(key, pat):
                return f"ACCEPTED ({why})"
        return default

    def fail(self, check, key, msg):
        self.rows.append((check, key, self._status(key, "FAIL"), msg))

    def review(self, check, key, msg):
        self.rows.append((check, key, self._status(key, "REVIEW"), msg))

    def ok(self, check, msg):
        self.rows.append((check, None, "PASS", msg))

    def skip(self, check, msg):
        self.rows.append((check, None, "SKIPPED", msg))


CHECKS = collections.OrderedDict([
    ("DM-0", "The search index matches the published revision"),
    ("DM-1", "Entities match the spec: nothing missing, nothing extra"),
    ("DM-2", "Attributes match the spec: nothing missing, nothing extra"),
    ("DM-3", "Attribute types and link targets match the spec"),
    ("DM-4", "Mandatory flags match the spec"),
    ("DM-5", "Naming: links end in Id, names are PascalCase"),
    ("DM-6", "Record numbers are not stored"),
    ("DM-7", "Actions, approvals, files, comments and audit rows use RecordTypeId + RecordId"),
    ("LK-1", "Lookups exist with Label, Order, Is_Active (and Color, IsFinal where required)"),
    ("LK-2", "Lookup records match the spec: labels, order, Ids"),
    ("LK-3", "Every rebuilt record screen has its tab lookup"),
    ("SC-1", "One detail/edit screen per record, with an Id input and an Edit input"),
    ("SC-2", "Detail/edit screens have an IsEditMode local variable"),
    ("SC-3", "Retired screens are gone"),
    ("SC-4", "Screen access: only sign-in screens are open to everyone; role rules hold"),
    ("ST-1", "Screens carry no CSS of their own"),
    ("ST-2", "No inline styles"),
    ("ST-3", "Class names come from the shared families only"),
    ("ST-4", "Buttons use btn or btn btn-primary"),
    ("TH-1", "One Theme Editor header in the theme stylesheet"),
    ("TH-2", "No @import, external URLs or data URIs in the theme"),
    ("TH-3", "No literal colours outside the :root token blocks"),
    ("TH-4", "Page frame comes from --app-page-max-width and --app-page-gutter, with no :has() overrides"),
    ("TH-5", "One definition per selector"),
    ("TH-6", "!important only on documented or agreed OutSystems UI overrides"),
    ("TH-7", "Theme classes are app-* or OutSystems UI classes"),
    ("TH-8", "Every --app-* token used is defined"),
    ("TH-9", "app-* classes used on screens are defined; defined ones are used"),
])


# ---------------------------------------------------------------- theme


THEME_EDITOR_SIGNATURE = "--background-dark-theme-hover"   # once per generated Theme Editor block
COLOUR_LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\(\s*[\d.]")
FRAME_SELECTOR = re.compile(r"\.main-content(?![\w-])|ThemeGrid_Container|\.main(?![\w-])|\.content(?![\w-])|\.hero(?:-content)?(?![\w-])")
FRAME_PROPS = re.compile(r"^(?:max-|min-)?width$|^padding|^margin")


def load_theme(path, cfg):
    """The theme stylesheet text, from a context_themes result or a .css file."""
    text = Path(path).read_text(encoding="utf-8-sig")
    if not text.lstrip().startswith("{"):
        return text
    rows = json.loads(text).get("data", [])
    name = cfg.get("theme_name")
    for row in rows:
        if (name and row.get("name") == name) or (not name and row.get("name") != "EmailTheme"):
            css = (row.get("additionalData") or {}).get("styleSheet")
            if isinstance(css, dict):
                sys.exit(f"{path}: the stylesheet is truncated; fetch context_themes again with full_fields true.")
            return css or ""
    sys.exit(f"{path}: no theme named {name or '(app theme)'} in this context_themes result.")


def parse_css(text):
    """Rules as dicts: selectors, declarations, @-context and the comment just before each rule."""
    rules, at_rules, stack = [], [], []
    i, n, buf, last_comment = 0, len(text), "", ""
    while i < n:
        if text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            last_comment = text[i:j]
            i = j
            continue
        ch = text[i]
        if ch in "\"'":                       # quoted strings may hold braces
            j = i + 1
            while j < n and text[j] != ch:
                j += 2 if text[j] == "\\" else 1
            buf += text[i:j + 1]
            i = j + 1
            continue
        if ch == "{":
            head = buf.strip()
            buf = ""
            if head.startswith("@") and not head.startswith(("@font-face", "@page")):
                stack.append(head)
                i += 1
                continue
            # a declaration block: read to its matching close, keeping inner comments
            depth, j, body = 1, i + 1, ""
            while j < n and depth:
                if text.startswith("/*", j):
                    k = text.find("*/", j + 2)
                    k = n if k < 0 else k + 2
                    body += text[j:k]
                    j = k
                    continue
                if text[j] == "{":
                    depth += 1
                elif text[j] == "}":
                    depth -= 1
                    if not depth:
                        break
                body += text[j]
                j += 1
            inner_comments = " ".join(re.findall(r"/\*.*?\*/", body, re.S))
            body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
            decls = []
            for d in body.split(";"):
                if ":" in d:
                    prop, val = d.split(":", 1)
                    decls.append((prop.strip(), val.strip(), "!important" in val))
            rules.append({
                "selectors": [re.sub(r"\s+", " ", s).strip() for s in split_selectors(head)],
                "head": re.sub(r"\s+", " ", head),
                "decls": decls,
                "context": " / ".join(stack),
                "comment": last_comment + " " + inner_comments,
            })
            last_comment = ""
            i = j + 1
            continue
        if ch == "}":
            if stack:
                stack.pop()
            buf = ""
            i += 1
            continue
        if ch == ";" and buf.strip().startswith("@"):
            at_rules.append(buf.strip())
            buf = ""
            i += 1
            continue
        buf += ch
        i += 1
    return rules, at_rules


def split_selectors(head):
    """Split a selector list on top-level commas (not inside () or [])."""
    out, depth, cur = [], 0, ""
    for ch in head:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [s for s in out if s.strip()]


def selector_classes(sel):
    """Class names in a selector, ignoring attribute selectors and strings."""
    sel = re.sub(r"\[[^\]]*\]", "", sel)
    sel = re.sub(r"(['\"]).*?\1", "", sel)
    return re.findall(r"\.(-?[A-Za-z_][\w-]*)", sel)


def theme_checks(rep, css, cfg, g=None, xre=None):
    rules, at_rules = parse_css(css)
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    # TH-1 header
    headers = css.count(THEME_EDITOR_SIGNATURE)
    if headers == 1:
        rep.ok("TH-1", "One Theme Editor header.")
    elif headers == 0:
        rep.fail("TH-1", "TH-1:header:missing", "No Theme Editor header (expected the generated :root block with the brand colours).")
    else:
        rep.fail("TH-1", "TH-1:header:duplicate", f"The Theme Editor header appears {headers} times. ODC re-adds it on save: upload stylesheets without it.")

    # TH-2 imports and URLs
    bad = 0
    for a in at_rules:
        if a.lower().startswith("@import"):
            rep.fail("TH-2", "TH-2:@import", f"{a[:90]}: @import is ignored after other rules and loads from outside the app."); bad += 1
    for r in rules:
        for prop, val, _ in r["decls"]:
            for u in re.findall(r"url\(\s*['\"]?([^'\")]+)", val):
                if u.startswith(("http:", "https:", "//", "data:")):
                    rep.fail("TH-2", f"TH-2:{r['head'][:60]}:url", f"{r['head'][:70]} uses {u[:50]}: add it as an app resource instead."); bad += 1
    if not bad:
        rep.ok("TH-2", "None.")

    # TH-3 literal colours outside :root
    bad = collections.Counter()
    for r in rules:
        if r["head"].strip() == ":root":
            continue
        for prop, val, _ in r["decls"]:
            for m in COLOUR_LITERAL.findall(val):
                bad[r["head"][:70]] += 1
    for head, k in sorted(bad.items()):
        rep.fail("TH-3", f"TH-3:{head}:colour", f"{head} has {k} literal colour{'s' if k > 1 else ''}: use an --app-* token.")
    if not bad:
        rep.ok("TH-3", "Every colour outside :root comes from a token.")

    # TH-4 page frame
    bad = 0
    for tok in ("--app-page-max-width", "--app-page-gutter"):
        if not re.search(re.escape(tok) + r"\s*:", plain):
            rep.fail("TH-4", f"TH-4:{tok}:missing", f"Token {tok} is not defined."); bad += 1
    frame = [r for r in rules if any("main-content" in s and "ThemeGrid_Container" in s for s in r["selectors"]) and ":has(" not in r["head"]]
    if not any("var(--app-page-max-width)" in v and p == "max-width" for r in frame for p, v, _ in r["decls"]):
        rep.fail("TH-4", "TH-4:frame:max-width", "No .main-content.ThemeGrid_Container rule takes max-width from var(--app-page-max-width)."); bad += 1
    for r in rules:
        if not any(FRAME_PROPS.search(p) for p, _, _ in r["decls"]):
            continue
        for s in r["selectors"]:
            if ":has(" in s and FRAME_SELECTOR.search(s):
                rep.fail("TH-4", f"TH-4:{s[:60]}:has", f"{s[:80]} sets the page frame with :has(): use the page-frame tokens."); bad += 1
    if not bad:
        rep.ok("TH-4", "Frame from tokens; no :has() frame overrides.")

    # TH-5 one definition per selector (per @-context); :root may appear twice (Theme Editor + tokens)
    seen = collections.Counter((r["context"], s) for r in rules for s in r["selectors"])
    bad = 0
    for (ctx, s), k in sorted(seen.items()):
        if k > 1 and not (s == ":root" and k <= 2):
            where = f" in {ctx}" if ctx else ""
            rep.fail("TH-5", f"TH-5:{s[:60]}:duplicate", f"{s[:80]} is defined {k} times{where}: merge into one rule."); bad += 1
    if not bad:
        rep.ok("TH-5", "Every selector is defined once.")

    # TH-6 !important
    # Minified CSS drops the spaces around , > + ~, so compare selectors without them.
    squash = lambda s: re.sub(r"\s*([>+~,])\s*", r"\1", re.sub(r"\s+", " ", s)).strip()
    allowed = {squash(s): w for s, w in cfg.get("theme_important_allowed", {}).items()}
    bad = 0
    for r in rules:
        k = sum(1 for _, _, imp in r["decls"] if imp)
        if not k:
            continue
        documented = re.search(r"overrid|OutSystems UI|beats", r["comment"], re.I)
        head = r["head"][:80]
        if documented:
            continue
        sels = {squash(s) for s in r["selectors"]}
        why = allowed.get(squash(r["head"])) or next((w for s, w in allowed.items() if s in sels), None)
        if why:
            rep.rows.append(("TH-6", f"TH-6:{head}:important", f"ACCEPTED ({why})", f"{head} has {k} !important."))
        else:
            rep.fail("TH-6", f"TH-6:{head}:important", f"{head} has {k} !important with no comment saying what it overrides."); bad += 1
    if not bad:
        rep.ok("TH-6", "Every new !important is documented.")

    # TH-7 class families defined in the theme
    osui = [re.compile(p) for p in cfg.get("theme_osui_class_patterns", [])]
    defined = collections.Counter(c for r in rules for s in r["selectors"] for c in selector_classes(s))
    bad = 0
    for c in sorted(defined):
        if c.startswith("app-") or any(p.fullmatch(c) for p in osui):
            continue
        rep.fail("TH-7", f"TH-7:{c}:family", f".{c} is defined in the theme but is neither app-* nor an OutSystems UI class."); bad += 1
    if not bad:
        rep.ok("TH-7", "Only app-* and OutSystems UI classes.")

    # TH-8 tokens
    tokens_defined = set(re.findall(r"(--app-[\w-]+)\s*:", plain))
    used = collections.Counter(re.findall(r"var\(\s*(--app-[\w-]+)", plain))
    bad = 0
    for t in sorted(set(used) - tokens_defined):
        rep.fail("TH-8", f"TH-8:{t}:undefined", f"{t} is used {used[t]} time(s) but never defined."); bad += 1
    if not bad:
        rep.ok("TH-8", f"All {len(used)} --app-* tokens used are defined.")

    # TH-9 classes on screens vs classes in the theme (needs the graph)
    if g is None:
        rep.skip("TH-9", "Needs --graph.")
        return
    app_defined = {c for c in defined if c.startswith("app-")}
    osui_app = [re.compile(p) for p in cfg.get("theme_osui_class_patterns", []) if p.startswith("app-")]
    used_on = collections.defaultdict(set)
    for s, t, a in zip(xre["edgeSrc"], xre["edgeDst"], xre["edgeAttr"]):
        et = a.get("_type")
        if et in ("Style", "StyleClasses") or (et == "ExtendedProperties" and g.n[t].get("Property") == "class"):
            own = g.owner(s)
            for txt in g.texts_under(t):
                for c in txt.split():
                    if c.startswith("app-"):
                        used_on[c].add(own["Name"] if own else "(layout)")
    bad = 0
    for c in sorted(used_on):
        if c.endswith("-") or c in app_defined or any(p.fullmatch(c) for p in osui_app):
            continue      # "app-pill-" + Color is built in an expression
        rep.fail("TH-9", f"TH-9:{c}:undefined", f".{c} is used on {', '.join(sorted(used_on[c])[:4])} but not defined in the theme."); bad += 1
    prefixes = {c for c in used_on if c.endswith("-")}
    for c in sorted(app_defined - set(used_on)):
        if any(c.startswith(p) for p in prefixes):
            continue
        rep.review("TH-9", f"TH-9:{c}:unused", f".{c} is defined in the theme but no screen or block uses it."); bad += 1
    if not bad:
        rep.ok("TH-9", "Every app-* class used is defined, and every one defined is used.")


def run(args):
    cfg = json.loads(Path(args.config).read_text())
    rep = Report(cfg)
    spec_entities, spec_statics = parse_spec(args.spec)
    ents = load_json_rows(args.entities)
    scrs = load_json_rows(args.screens)
    header, xre = load_graph(args.graph) if args.graph else (None, None)
    g = Graph(xre) if xre else None

    live = {e["name"]: e for e in ents if not e.get("isReferenced")}
    live_entities = {k: v for k, v in live.items() if not v.get("isStatic")}
    live_statics = {k: v for k, v in live.items() if v.get("isStatic")}

    def attrs(e):
        return {a["name"]: a for a in e["additionalData"].get("attributes", []) if not a.get("isPrimaryKey")}

    # DM-1
    n = 0
    for name in sorted(set(spec_entities) - set(live_entities)):
        rep.fail("DM-1", f"DM-1:{name}:missing", f"Entity {name} is in the spec but not in the app."); n += 1
    for name in sorted(set(live_entities) - set(spec_entities)):
        rep.fail("DM-1", f"DM-1:{name}:extra", f"Entity {name} is in the app but not in the spec."); n += 1
    for name in sorted(set(spec_statics) - set(live_statics)):
        rep.fail("DM-1", f"DM-1:{name}:missing", f"Lookup {name} is in the spec but not in the app."); n += 1
    allowed_extra_lookups = set(cfg.get("extra_lookups", []))
    for name in sorted(set(live_statics) - set(spec_statics) - allowed_extra_lookups):
        rep.fail("DM-1", f"DM-1:{name}:extra", f"Lookup {name} is in the app but not in the spec."); n += 1
    if not n:
        rep.ok("DM-1", f"{len(live_entities)} entities and {len(live_statics)} lookups match the spec.")

    # DM-2 .. DM-4
    counts = collections.Counter()
    for name in sorted(set(spec_entities) & set(live_entities)):
        want, have = spec_entities[name], attrs(live_entities[name])
        for a in sorted(set(want) - set(have)):
            rep.fail("DM-2", f"DM-2:{name}.{a}:missing", f"{name}.{a} is in the spec but not in the app."); counts["DM-2"] += 1
        for a in sorted(set(have) - set(want)):
            rep.fail("DM-2", f"DM-2:{name}.{a}:extra", f"{name}.{a} is in the app but not in the spec."); counts["DM-2"] += 1
        for a in sorted(set(want) & set(have)):
            w, h = want[a], have[a]
            if w["type"] != h["dataType"]:
                rep.fail("DM-3", f"DM-3:{name}.{a}:type", f"{name}.{a} is {h['dataType']}; the spec says {w['type']}."); counts["DM-3"] += 1
            if w["mandatory"] != bool(h.get("isMandatory")):
                say = "mandatory" if h.get("isMandatory") else "optional"
                rep.fail("DM-4", f"DM-4:{name}.{a}:mandatory", f"{name}.{a} is {say}; the spec says {'mandatory' if w['mandatory'] else 'optional'}."); counts["DM-4"] += 1
    for c in ("DM-2", "DM-3", "DM-4"):
        if not counts[c]:
            rep.ok(c, "All shared entities match.")

    # DM-5 naming
    bad = 0
    for name, e in sorted(live.items()):
        for a in attrs(e).values():
            an = a["name"]
            if a.get("foreignKey") and not an.endswith("Id"):
                rep.fail("DM-5", f"DM-5:{name}.{an}:link-name", f"{name}.{an} is a link but its name doesn't end in Id."); bad += 1
            if an != "Is_Active" and not re.fullmatch(r"[A-Z][A-Za-z0-9]*", an):
                rep.fail("DM-5", f"DM-5:{name}.{an}:case", f"{name}.{an} isn't PascalCase."); bad += 1
    if not bad:
        rep.ok("DM-5", "All attribute names follow the convention.")

    # DM-6 stored record numbers
    bad = 0
    for name in cfg.get("record_entities", []):
        for an in attrs(live_entities.get(name, {"additionalData": {}})):
            if re.search(r"Number$", an):
                rep.fail("DM-6", f"DM-6:{name}.{an}:stored-number", f"{name}.{an} stores a record number; show it with RecordNumber() instead."); bad += 1
    if not bad:
        rep.ok("DM-6", "No record numbers are stored.")

    # DM-7 cross-record entities
    bad = 0
    for name in ("Action", "Approval", "File", "Comment", "AuditLog"):
        a = attrs(live_entities.get(name, {"additionalData": {}}))
        rid, rtype = a.get("RecordId"), a.get("RecordTypeId")
        if not rid or rid["dataType"] != "Long Integer" or rid.get("foreignKey"):
            rep.fail("DM-7", f"DM-7:{name}:RecordId", f"{name}.RecordId must be a plain Long Integer."); bad += 1
        if not rtype or rtype["dataType"] != "RecordType Identifier":
            rep.fail("DM-7", f"DM-7:{name}:RecordTypeId", f"{name}.RecordTypeId must link to RecordType."); bad += 1
        for an, at in a.items():
            target = at["dataType"].replace(" Identifier", "")
            if at.get("foreignKey") and target in cfg.get("record_entities", []) + cfg.get("record_link_targets", []):
                rep.fail("DM-7", f"DM-7:{name}.{an}:direct-link", f"{name}.{an} links straight to a record; use RecordTypeId + RecordId."); bad += 1
    if not bad:
        rep.ok("DM-7", "All five use RecordTypeId + RecordId.")
    rep.review("DM-7", "DM-7:indexes", "Indexes aren't visible to the audit. Confirm in Mentor or Studio: an index on RecordTypeId + RecordId on all five, unique on Approval RecordTypeId + RecordId + ApproverId, unique on NCR.QualityEventId.")

    # The search index can lag a publish by some minutes; the graph is pinned to its revision.
    graph_attrs = {}
    if g:
        for i in g.of_type("IEntity"):
            graph_attrs[g.n[i]["Name"]] = {g.n[t]["Name"] for t in g.child(i, "Attributes")} - {"Id"}
        stale = sorted(n for n, e in live.items() if n in graph_attrs and set(attrs(e)) != graph_attrs[n])
        if stale:
            rep.review("DM-0", "DM-0:index-stale", f"The search index doesn't match revision {(header or {}).get('revision', '?')} yet for {', '.join(stale)}. Lookup checks use the graph; run the audit again in a few minutes for the attribute checks.")

    # LK-1 lookup attributes
    bad = 0
    for name, e in sorted(live_statics.items()):
        a = attrs(e)
        if name in graph_attrs:
            a = {x: {} for x in graph_attrs[name] if x != "Id"}
        need = {"Label", "Order", "Is_Active"}
        if name.endswith("Status") or name in cfg.get("lookups_with_color", []):
            need.add("Color")
        if name in ("ActionStatus", "QualityEventStatus"):
            need.add("IsFinal")
        for x in sorted(need - set(a)):
            rep.fail("LK-1", f"LK-1:{name}.{x}:missing", f"Lookup {name} has no {x}."); bad += 1
    if not bad:
        rep.ok("LK-1", "Every lookup has its standard attributes.")

    # LK-2 lookup records (graph)
    if g:
        bad = 0
        se_nodes = {g.n[i]["Name"]: i for i in g.of_type("IEntity") if g.n[i].get("IsStaticEntity")}
        for name, labels in sorted(spec_statics.items()):
            if name not in se_nodes:
                continue
            recs = []
            for r in g.child(se_nodes[name], "Records"):
                vals = {}
                for av in g.child(r, "AttributeValues"):
                    attr = g.child(av, "Attribute")
                    expr = g.child(av, "Value")
                    if attr and expr:
                        vals[g.n[attr[0]]["Name"]] = g.literal(expr[0])
                recs.append((g.n[r].get("Identifier"), vals))
            matched, orders, odd_ids = set(), [], []
            for label in labels:
                hit = [r for r in recs if "Label" in r[1] and text_matches(*r[1]["Label"], label)]
                hit = hit or [r for r in recs if r[0] == label_to_id(label)]
                if not hit:
                    rep.fail("LK-2", f"LK-2:{name}.{label}:missing", f"{name} has no record '{label}'."); bad += 1
                    continue
                ident, vals = hit[0]
                matched.add(ident)
                rid = vals.get("Id")
                # Only text Ids are compared; a record whose Id is a number keeps it.
                if rid and rid[2] is not None or (rid and isinstance(rid[0], str) and not rid[0].isdigit()):
                    if not text_matches(*rid, label_to_id(label)):
                        odd_ids.append(f"{label} ({rid[1]} characters)" if rid[1] else label)
                order = vals.get("Order", (None,))[0]
                if order is not None:
                    orders.append((label, int(order)))
                if vals.get("Is_Active", ("True",))[0] != "True":
                    rep.fail("LK-2", f"LK-2:{name}.{label}:inactive", f"{name} '{label}' is inactive."); bad += 1
            out_of_order = [b[0] for a, b in zip(orders, orders[1:]) if b[1] <= a[1]]
            if out_of_order:
                rep.fail("LK-2", f"LK-2:{name}:order", f"{name}: Order doesn't follow the spec at {', '.join(out_of_order)}."); bad += 1
            if odd_ids and name not in cfg.get("lookups_with_own_ids", []):
                rep.review("LK-2", f"LK-2:{name}:ids", f"{name}: these records' Ids aren't the label without spaces or symbols: {', '.join(odd_ids)}. Code uses the record names, so this only matters for data and filters that compare the Id text."); bad += 1
            for ident, vals in recs:
                if ident not in matched:
                    active = vals.get("Is_Active", ("?",))[0]
                    rep.fail("LK-2", f"LK-2:{name}.{ident}:extra", f"{name} has a record '{ident}' that isn't in the spec (Is_Active {active})."); bad += 1
        if not bad:
            rep.ok("LK-2", "Every lookup's records match the spec.")
    else:
        rep.skip("LK-2", "Needs --graph.")

    # LK-3 tab lookups
    bad = 0
    for rec in cfg.get("record_screens", []):
        if rec.get("tab_lookup") and rec["tab_lookup"] not in live_statics:
            rep.fail("LK-3", f"LK-3:{rec['tab_lookup']}:missing", f"Lookup {rec['tab_lookup']} for the {rec['screen']} tabs doesn't exist."); bad += 1
    if not bad:
        rep.ok("LK-3", "Every record screen has its tab lookup.")

    # SC-1 .. SC-3 screens
    screens = {s["name"]: s for s in scrs}
    bad = collections.Counter()
    for rec in cfg.get("record_screens", []):
        s = screens.get(rec["screen"])
        if not s:
            rep.fail("SC-1", f"SC-1:{rec['screen']}:missing", f"Screen {rec['screen']} doesn't exist."); bad["SC-1"] += 1
            continue
        inputs = {p.get("name"): p for p in (s["additionalData"].get("inputParameters") or [])}
        if rec["id_input"] not in inputs:
            rep.fail("SC-1", f"SC-1:{rec['screen']}:id-input", f"{rec['screen']} has no {rec['id_input']} input."); bad["SC-1"] += 1
        if "Edit" not in inputs:
            other = [n for n in inputs if "edit" in n.lower()]
            rep.fail("SC-1", f"SC-1:{rec['screen']}:edit-input", f"{rec['screen']} has no Edit input" + (f" (it has {', '.join(other)})" if other else "") + "."); bad["SC-1"] += 1
        for legacy in rec.get("legacy_screens", []):
            if legacy in screens:
                rep.fail("SC-1", f"SC-1:{legacy}:legacy", f"{legacy} still exists alongside {rec['screen']}."); bad["SC-1"] += 1
    if g:
        screen_nodes = {g.n[i]["Name"]: i for i in g.of_type("IMobileScreen")}
        for rec in cfg.get("record_screens", []):
            i = screen_nodes.get(rec["screen"])
            if i is None:
                continue
            locals_ = {g.n[t].get("Name") for t in g.child(i, "LocalVariables")}
            if "IsEditMode" not in locals_:
                rep.fail("SC-2", f"SC-2:{rec['screen']}:IsEditMode", f"{rec['screen']} has no IsEditMode local variable."); bad["SC-2"] += 1
    else:
        rep.skip("SC-2", "Needs --graph.")
    for name in cfg.get("retired_screens", []):
        if name in screens:
            rep.fail("SC-3", f"SC-3:{name}:present", f"{name} is due to be retired but still exists."); bad["SC-3"] += 1
    for c in ("SC-1", "SC-2", "SC-3"):
        if not bad[c] and not (c == "SC-2" and not g):
            rep.ok(c, "Holds.")

    # SC-4 access
    bad = 0
    open_ok = set(cfg.get("anonymous_screens", []))
    for name, s in sorted(screens.items()):
        ad = s["additionalData"]
        roles = {r if isinstance(r, str) else r.get("name") for r in (ad.get("roles") or [])}
        if ad.get("anonymousAccess") is True and name not in open_ok:
            rep.fail("SC-4", f"SC-4:{name}:anonymous", f"{name} is open to everyone without signing in."); bad += 1
        if ad.get("anonymousAccess") is None:
            rep.review("SC-4", f"SC-4:{name}:unknown", f"{name}: access mode not reported yet."); bad += 1
        if ad.get("anonymousAccess") is False and not roles:
            rep.review("SC-4", f"SC-4:{name}:no-roles", f"{name} lists no roles."); bad += 1
        for rule in cfg.get("role_rules", []):
            if fnmatch.fnmatchcase(name, rule["screens"]):
                if rule.get("must_have") and rule["must_have"] not in roles:
                    rep.fail("SC-4", f"SC-4:{name}:{rule['must_have']}:missing", f"{name}: {rule['must_have']} can't open it ({rule['why']})."); bad += 1
                if rule.get("must_not_have") and rule["must_not_have"] in roles:
                    rep.fail("SC-4", f"SC-4:{name}:{rule['must_not_have']}:present", f"{name}: {rule['must_not_have']} can open it ({rule['why']})."); bad += 1
    if not bad:
        rep.ok("SC-4", "Access matches the rules.")

    # ST-1 .. ST-4 styling (graph)
    if g:
        bad = collections.Counter()
        for i in g.of_type("IMobileScreen") + g.of_type("IMobileBlock"):
            node = g.n[i]
            css = (node.get("StyleSheet") or "").strip()
            if len(css) > 2:
                hexes = len(re.findall(r"#[0-9a-fA-F]{3,8}\b", css))
                pxs = len(re.findall(r"\d+px", css))
                imp = css.count("!important")
                kind = "Screen" if node["_type"] == "IMobileScreen" else "Block"
                rep.fail("ST-1", f"ST-1:{node['Name']}:css", f"{kind} {node['Name']} has {len(css)} characters of its own CSS ({hexes} colors, {pxs} px values, {imp} !important)."); bad["ST-1"] += 1
        allowed = [re.compile(p) for p in cfg.get("allowed_class_patterns", [])]
        legacy = [re.compile(p) for p in cfg.get("legacy_class_patterns", [])]
        button_ok = set(cfg.get("allowed_button_classes", ["btn", "btn-primary"]))
        offenders = collections.defaultdict(collections.Counter)
        inline = collections.defaultdict(collections.Counter)
        buttons = collections.defaultdict(collections.Counter)

        def where_of(i):
            own = g.owner(i)
            return own["Name"] if own else "(layout or unplaced widget)"

        for s, t, a in zip(xre["edgeSrc"], xre["edgeDst"], xre["edgeAttr"]):
            et = a.get("_type")
            src = g.n[s]
            if et in ("Style", "StyleClasses") or (et == "ExtendedProperties" and g.n[t].get("Property") == "class"):
                where = where_of(s)
                for txt in g.texts_under(t):
                    for cls in txt.split():
                        if any(p.fullmatch(cls) for p in legacy) or not any(p.fullmatch(cls) for p in allowed):
                            offenders[where][cls] += 1
                if src["_type"].endswith(".Button") and et == "Style":
                    classes = " ".join(g.texts_under(t)).split()
                    base = [c for c in classes if c.startswith("btn")]
                    if not base:
                        buttons[where]["no btn class"] += 1
                    for c in base:
                        if c not in button_ok:
                            buttons[where][c] += 1
            if et == "ExtendedProperties" and g.n[t].get("Property") == "style":
                inline[where_of(s)]["style attribute"] += 1
        for i, node in enumerate(g.n):
            if node.get("CustomStyle") and not node["_type"].startswith("Reference"):
                inline[where_of(i)][node["CustomStyle"].strip()] += 1

        def listing(cnt, n=8):
            text = ", ".join(f"{c} ({k})" if k > 1 else c for c, k in cnt.most_common(n))
            return text + (f" and {len(cnt) - n} more" if len(cnt) > n else "")

        for where, cnt in sorted(inline.items()):
            rep.fail("ST-2", f"ST-2:{where}:inline", f"{where} has {sum(cnt.values())} inline styles: {listing(cnt, 3)}."); bad["ST-2"] += 1
        for where, cnt in sorted(offenders.items()):
            rep.fail("ST-3", f"ST-3:{where}:classes", f"{where} uses classes outside the shared families: {listing(cnt, 12)}."); bad["ST-3"] += 1
        for where, cnt in sorted(buttons.items()):
            rep.fail("ST-4", f"ST-4:{where}:buttons", f"{where} has buttons outside the standard: {listing(cnt)}."); bad["ST-4"] += 1
        for c in ("ST-1", "ST-2", "ST-3", "ST-4"):
            if not bad[c]:
                rep.ok(c, "Holds.")
    else:
        for c in ("ST-1", "ST-2", "ST-3", "ST-4"):
            rep.skip(c, "Needs --graph.")

    # TH-1 .. TH-9 theme stylesheet
    if getattr(args, "theme", None):
        theme_checks(rep, load_theme(args.theme, cfg), cfg, g, xre)
    else:
        for c in [c for c in CHECKS if c.startswith("TH-")]:
            rep.skip(c, "Needs --theme.")

    return rep, header


def write(rep, header, args):
    rev = (header or {}).get("revision") or args.revision or "?"
    totals = collections.Counter(r[2].split(" ")[0] for r in rep.rows)
    lines = [
        f"# Audit: VS_MFG_QualityAssurance revision {rev}",
        "",
        f"Run {datetime.date.today():%m/%d/%Y} with `tools/audit_app.py`. Checklist: `ai-mentor/post-publish-checklist.md`.",
        "",
        "| Result | Count |", "|---|---|",
    ]
    for k in ("FAIL", "REVIEW", "PLANNED", "ACCEPTED", "PASS", "SKIPPED"):
        if totals[k]:
            lines.append(f"| {k} | {totals[k]} |")
    lines += ["", "FAIL is a new problem. PLANNED is known work in the cleanup plan. ACCEPTED is an agreed difference. REVIEW needs a person.", ""]
    for check, title in CHECKS.items():
        rows = [r for r in rep.rows if r[0] == check]
        worst = next((s for s in ("FAIL", "REVIEW", "PLANNED", "ACCEPTED", "SKIPPED", "PASS") if any(r[2].startswith(s) for r in rows)), "PASS")
        lines.append(f"## {check} · {title} · {worst}")
        lines.append("")
        for r in sorted(rows, key=lambda r: (["FAIL", "REVIEW", "PLANNED", "ACCEPTED", "SKIPPED", "PASS"].index(r[2].split(" ")[0]), r[3])):
            lines.append(f"- **{r[2]}** {r[3]}" + (f" `{r[1]}`" if r[1] else ""))
        lines.append("")
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text("\n".join(lines))
    print(f"Wrote {args.out}: " + ", ".join(f"{k} {v}" for k, v in totals.items()))
    return totals["FAIL"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entities", required=True)
    ap.add_argument("--screens", required=True)
    ap.add_argument("--graph", nargs="*")
    ap.add_argument("--theme", help="context_themes result (full_fields) or a .css file of the app theme.")
    ap.add_argument("--spec", default=str(ROOT / "ai-mentor/quality-app-requirements.md"))
    ap.add_argument("--config", default=str(ROOT / "ai-mentor/audit-config.json"))
    ap.add_argument("--revision", help="Revision number, if no graph header gives it.")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    rep, header = run(args)
    fails = write(rep, header, args)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
