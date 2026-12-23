"""Builds docs/quality-engineering/quality-event-capa/data-model.html from tools/data/model.json.

Names, types, mandatory flags and lookup records come from model.json (refresh it
with tools/make_model_json.py). Groups, descriptions, relationships and design
notes live here. The build stops if an entity has no group or the text here names
something the model doesn't have.

  python3 tools/build_data_model.py
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "tools/data/model.json").read_text(encoding="utf-8"))
ENTITIES, LOOKUPS = DATA["entities"], DATA["lookups"]

GROUPS = [
    ("Quality Event, NCR and holds", "core", {
        "QualityEvent": "The issue as it was found. The top of the tree, and the one place traceability, problem text, severity and impact are recorded.",
        "NCR": "Nonconformance Report. One per Quality Event.",
        "QualityHold": "A hold on material until it\u2019s released.",
    }),
    ("MRB", "mrb", {
        "MRBReview": "A Material Review Board review of an NCR\u2019s material.",
        "MRBDisposition": "One row for each disposition the board decides, with its quantity.",
    }),
    ("CAPA, root cause and effectiveness", "capa", {
        "CAPA": "Corrective and Preventive Action. Its events point to it (QualityEvent.CAPAId), so one CAPA can cover several.",
        "RootCause": "A root cause of a CAPA.",
        "RootCauseAnalysis": "The \u201cWhy\u201d rows of a root cause (5 Whys).",
        "EffectivenessCheck": "One criterion a CAPA\u2019s fix is judged by, and how it measured.",
    }),
    ("Supplier and SCAR", "scar", {
        "SCAR": "Supplier Corrective Action Request.",
        "SCAR8DResponse": "One step of the supplier\u2019s 8D answer. All eight rows are always created.",
        "Supplier": "", "SupplierContact": "", "PurchaseOrder": "", "Receipt": "",
    }),
    ("Attached to records", "cross", {
        "Action": "A task assigned to someone. Containment and investigation steps are Actions too.",
        "Approval": "One approver\u2019s decision on a record.",
        "File": "An attachment on any record.",
        "Comment": "A comment on any record.",
        "AuditLog": "What happened to a record, by whom and when.",
    }),
    ("Master and traceability data", "master", {
        "Customer": "", "DefectCode": "", "Department": "", "EventType": "", "InventoryLocation": "",
        "Lot": "", "LotGenealogy": "Parent/child links between lots: splits, merges, rework and multi-level BOMs.",
        "Material": "", "Product": "", "ProductionOperation": "", "SerialNumber": "", "Shipment": "", "Site": "", "WorkOrder": "",
    }),
]

RELATIONSHIPS = [
    "A <strong>QualityEvent</strong> has one <strong>NCR</strong> (unique index on NCR.QualityEventId), quality holds and SCARs. It points at the CAPA that addresses it (CAPAId), so one <strong>CAPA</strong> can cover several events.",
    "An <strong>NCR</strong> has <strong>MRBReview</strong> rows; each has <strong>MRBDisposition</strong> rows.",
    "A <strong>CAPA</strong> has <strong>RootCause</strong> and <strong>EffectivenessCheck</strong> rows. A RootCause has <strong>RootCauseAnalysis</strong> (\u201cWhy\u201d) rows.",
    "A <strong>SCAR</strong> has a <strong>Supplier</strong>, an optional contact and Quality Event, and <strong>SCAR8DResponse</strong> rows. Its Related NCR is the NCR on that event.",
    "<strong>Action</strong>, <strong>Approval</strong>, <strong>File</strong>, <strong>Comment</strong> and <strong>AuditLog</strong> belong to any record through RecordTypeId + RecordId (below). No record points back at them.",
    "A <strong>Lot</strong> links to its product or material, receipt and work order; to parent and child lots (<strong>LotGenealogy</strong>); and has serial numbers and shipments.",
    "A <strong>Receipt</strong> belongs to a <strong>PurchaseOrder</strong>, which belongs to a <strong>Supplier</strong>. A <strong>Material</strong> names its supplier, and a <strong>Product</strong> its material.",
    "The platform\u2019s <strong>User</strong> entity is used as it is. Roles are OutSystems roles.",
]

RECORD_LINK = (
    "<p><strong>RecordTypeId + RecordId.</strong> Action, Approval, File, Comment and AuditLog don\u2019t have a foreign key to each record type. "
    "<code>RecordTypeId</code> says which kind of record the row belongs to (the RecordType lookup) and <code>RecordId</code> is that record\u2019s Id, "
    "as a plain Long Integer. For example, the actions on NCR 12 are the Actions with "
    "<code>RecordTypeId = Entities.RecordType.NCR</code> and <code>RecordId = 12</code>. All five have an index on the pair.</p>")

DECISIONS = [
    "<strong>One parent.</strong> Each record links to the record it came from: NCR \u2192 Quality Event, MRB review \u2192 NCR, SCAR \u2192 Quality Event, disposition \u2192 review. No shortcut links to a grandparent.",
    "<strong>Record facts once.</strong> Lot, part, supplier, PO, problem text, severity and impact live on the Quality Event. Records further down read them, so they can\u2019t drift apart.",
    "<strong>One NCR per Quality Event,</strong> enforced by a unique index. An NCR created directly creates its Quality Event first.",
    "<strong>Record numbers aren\u2019t stored.</strong> Screens show <code>NCR-2026-00143</code> and the like from the record\u2019s Id and year, through the <code>RecordNumber</code> function. There is nothing to generate or keep unique. To search by number, take the digits after the last dash and filter on Id.",
    "<strong>Every task is an Action,</strong> so My Actions is one query and every task has an owner, due date and status.",
    "<strong>Root cause belongs to the CAPA.</strong> A SCAR\u2019s root cause is the supplier\u2019s 8D answer.",
    "<strong>Statuses and types are lookups,</strong> never free text. Screen tabs are lookups too (the *Tab entities); no record stores them.",
]

# Old records still in the app with Is_Active = False. Screens never show them.
INACTIVE = ("Some lookups also keep old records with <code>Is_Active = False</code> (old NCR, CAPA and SCAR statuses, four old root cause "
            "categories and ActionStatus Draft). Screens list active records only.")

LOOKUP_NOTES = {
    "DateRangeOption": "Options of a date filter on screens.",
    "QualityEventTab": "The Quality Event screen\u2019s tabs.",
    "NCRTab": "The NCR screen\u2019s tabs.",
    "MRBReviewTab": "The MRB screen\u2019s tabs.",
    "CAPATab": "The CAPA screen\u2019s tabs.",
    "SCARTab": "The SCAR screen\u2019s tabs.",
}


def anchor(name):
    return "e-" + name.lower()


def check():
    grouped = [n for _, _, ents in GROUPS for n in ents]
    problems = [f"{n} has no group" for n in ENTITIES if n not in grouped]
    problems += [f"{n} is grouped but isn't in the model" for n in grouped if n not in ENTITIES]
    known = set(ENTITIES) | set(LOOKUPS) | {"User"}
    known |= {a for e in list(ENTITIES.values()) + list(LOOKUPS.values()) for a, _, _ in e["attributes"]}
    text = " ".join(RELATIONSHIPS)
    problems += [f"the relationships name {n}, which isn't in the model"
                 for n in re.findall(r"<strong>(\w+)</strong>", text) if n not in known]
    problems += [f"the diagram names {n}, which isn't in the model" for n in BOXES if n not in ENTITIES]
    if problems:
        raise SystemExit("\n".join(problems))


def type_cell(t):
    if t in ENTITIES or t in LOOKUPS:
        return f'<a class="inl" href="#{anchor(t)}">{escape(t)}</a>'
    return escape(t)


def table(attributes):
    rows = []
    for name, typ, req in attributes:
        mark = ' <span class="req" title="Mandatory">*</span>' if req else ""
        rows.append(f"<tr><td><code>{escape(name)}</code>{mark}</td><td>{type_cell(typ)}</td></tr>")
    return '<table class="dm"><thead><tr><th>Attribute</th><th>Type</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>"


def lookup_table():
    rows = []
    for name, spec in LOOKUPS.items():
        attrs = {a: t for a, t, _ in spec["attributes"]}
        records = " \u00b7 ".join(escape(r) for r in spec.get("records", [])) or f'<span class="muted">{LOOKUP_NOTES.get(name, "")}</span>'
        extra = [a for a in attrs if a in ("Color", "color", "IsFinal", "Days")]
        rows.append(f'<tr id="{anchor(name)}"><td><code>{name}</code></td><td>{records}</td>'
                    f'<td class="muted">{attrs["Id"]}</td><td class="muted">{", ".join(extra)}</td></tr>')
    return ('<div class="dm-wrap"><table class="dm"><thead><tr><th>Lookup</th><th>Active records, in order</th><th>Id type</th>'
            "<th>Also has</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


# ---- Diagram -------------------------------------------------------------------------------
BW, BH = 150, 40
# name: (center x, center y, style)   style: spine | work
BOXES = {
    "QualityEvent": (620, 50, "spine"),
    "QualityHold": (270, 160, "work"), "NCR": (500, 160, "spine"), "SCAR": (760, 160, "spine"), "CAPA": (1040, 160, "spine"),
    "MRBReview": (500, 280, "spine"), "SCAR8DResponse": (760, 280, "work"),
    "RootCause": (960, 280, "work"), "EffectivenessCheck": (1120, 280, "work"),
    "MRBDisposition": (500, 400, "work"), "RootCauseAnalysis": (960, 400, "work"),
}
STYLE = {"spine": ("#e3edfb", "#9dbbe6", "#0a3f8f"), "work": ("#ffffff", "#c9d1dc", "#1c2431"), "master": ("#f4f6f9", "#c9d1dc", "#1c2431")}
LINE = "#5b6575"


def _box(name, x, y, style, w=BW, h=BH, sub=None):
    fill, stroke, text = STYLE[style]
    out = (f'<a href="#{anchor(name)}"><rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="8" '
           f'fill="{fill}" stroke="{stroke}"/>'
           f'<text x="{x}" y="{y + 4.5}" text-anchor="middle" font-size="13" font-weight="600" fill="{text}">{name}</text></a>')
    return out


def _path(points, dashed=False, label=None, lx=None, ly=None):
    d = "M" + " L".join(f"{x},{y}" for x, y in points)
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    out = f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.4"{dash} marker-end="url(#dm-arrow)"/>'
    if label:
        out += (f'<text x="{lx}" y="{ly}" font-size="11" fill="{LINE}" text-anchor="middle" '
                f'stroke="#fff" stroke-width="4" paint-order="stroke">{label}</text>')
    return out


def _up(child, parent, mid, dashed=False, cx=None, px=None, label=None):
    """Elbow from the child's top edge up to the parent's bottom edge."""
    c, p_ = BOXES[child], BOXES[parent]
    cx = c[0] if cx is None else cx
    px = p_[0] if px is None else px
    pts = [(cx, c[1] - BH / 2), (cx, mid), (px, mid), (px, p_[1] + BH / 2 + 1)]
    if cx == px:
        pts = [pts[0], pts[3]]
    return _path(pts, dashed, label, (cx + px) / 2 if label else None, mid - 5)


def diagram():
    edges = [
        _up("QualityHold", "QualityEvent", 92, px=590),
        _up("NCR", "QualityEvent", 112, px=610),
        _up("SCAR", "QualityEvent", 112, dashed=True, px=650),
        _up("MRBReview", "NCR", 220),
        _up("MRBDisposition", "MRBReview", 340),
        _up("SCAR8DResponse", "SCAR", 220),
        _up("RootCause", "CAPA", 220, px=1025),
        _up("EffectivenessCheck", "CAPA", 220, px=1055),
        _up("RootCauseAnalysis", "RootCause", 340),
        # QualityEvent -> CAPA (one CAPA can cover several events)
        _path([(695, 50), (1040, 50), (1040, 139)], True, "CAPAId", 870, 44),
        # QualityEvent -> master data (its traceability), QualityHold -> the held lot
        _path([(545, 50), (95, 50), (95, 99)], True, "Traceability", 320, 44),
        _path([(195, 160), (171, 160)], True),
        '<text x="494" y="128" font-size="11" fill="#5b6575" text-anchor="end" stroke="#fff" stroke-width="4" paint-order="stroke">one per event</text>',
    ]
    master_items = ["Product", "Material", "Lot", "SerialNumber", "Supplier", "PurchaseOrder", "Receipt",
                    "WorkOrder", "ProductionOperation", "InventoryLocation", "Site", "Department", "EventType", "DefectCode"]
    fill, stroke, text = STYLE["master"]
    master = (f'<rect x="20" y="100" width="150" height="320" rx="8" fill="{fill}" stroke="{stroke}"/>'
              f'<text x="95" y="122" text-anchor="middle" font-size="12" font-weight="600" fill="{text}">Master data</text>'
              + "".join(f'<text x="95" y="{146 + i * 19}" text-anchor="middle" font-size="12" fill="#5b6575">{m}</text>'
                        for i, m in enumerate(master_items)))
    cross_names = ["Action", "File", "Approval", "Comment", "AuditLog"]
    cross = ('<rect x="20" y="470" width="1175" height="96" rx="10" fill="#f4f6f9" stroke="#c9d1dc" stroke-dasharray="5 4"/>'
             '<text x="40" y="494" font-size="12" font-weight="600" fill="#1c2431">Attached to any record</text>'
             '<text x="40" y="512" font-size="12" fill="#5b6575">RecordTypeId + RecordId point at</text>'
             '<text x="40" y="528" font-size="12" fill="#5b6575">the record they belong to.</text>'
             '<text x="40" y="544" font-size="12" fill="#5b6575">No record points back at them.</text>'
             + "".join(_box(n, 345 + i * 165, 518, "work") for i, n in enumerate(cross_names)))
    legend = ('<g font-size="12" fill="#5b6575">'
              f'<path d="M30,600 L80,600" stroke="{LINE}" stroke-width="1.4" marker-end="url(#dm-arrow)"/><text x="90" y="604">Required link to its one parent</text>'
              f'<path d="M300,600 L350,600" stroke="{LINE}" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#dm-arrow)"/><text x="360" y="604">Optional link</text>'
              f'<rect x="490" y="590" width="28" height="20" rx="5" fill="#e3edfb" stroke="#9dbbe6"/><text x="526" y="604">Main record</text>'
              f'<rect x="640" y="590" width="28" height="20" rx="5" fill="#fff" stroke="#c9d1dc"/><text x="676" y="604">Child record</text>'
              '<text x="800" y="604">Each arrow starts at the record holding the link</text></g>')
    boxes = "".join(_box(n, x, y, st) for n, (x, y, st) in BOXES.items())
    return ('<div class="dm-wrap"><svg class="dm-diagram" viewBox="0 0 1215 625" role="img" '
            'aria-labelledby="dm-diagram-title" font-family="Inter, system-ui, sans-serif">'
            '<title id="dm-diagram-title">Entities: Quality Event at the top, holding the traceability links and pointing at its CAPA; quality holds, its one NCR and SCARs under it; '
            'MRB reviews under the NCR, root causes and effectiveness checks under the CAPA; actions, files, approvals, comments and the '
            'audit log attach to any record.</title>'
            f'<defs><marker id="dm-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>'
            + "".join(edges) + master + boxes + cross + legend + "</svg></div>")


def build():
    check()
    home = '<nav class="mock-home" aria-label="Mockup navigation"><a href="../../index.html"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Mockups home</a></nav>'
    out = [
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>QA Data Model</title>",
        '<link rel="stylesheet" href="../../assets/site.css"></head>',
        f"<body><main>{home}",
        '<p class="crumbs"><a href="../index.html">Quality / Engineering</a> \u203a <a href="index.html">Quality Event &amp; Corrective Action Management</a> \u203a</p><h1>Data model</h1>',
        f"<p>The data model of the OutSystems app <code>VS_MFG_QualityAssurance</code> as of Development revision {DATA['revision']}, {DATA['date']}: "
        f"{len(ENTITIES)} entities and {len(LOOKUPS)} lookups (static entities). "
        '<span class="req">*</span> marks a mandatory attribute. Every entity also has an auto-number <code>Id</code> (Long Integer).</p>',
        "<div class=\"card\"><p><strong>Developers don\u2019t add, rename or remove attributes.</strong> "
        "If something looks missing, ask the project lead; data model changes are not made by developers.</p>" + RECORD_LINK + "</div>",
        "<p><strong>Quantities are Decimal, not Integer.</strong> Not everything is counted in pieces: 12.5&nbsp;kg of resin or 37.2&nbsp;m of wire are real quantities. "
        "Where a quantity must be a whole number (unit &ldquo;each&rdquo;), the screen enforces it, not the type.</p>",
        '<div class="toc"><a href="#relationships">Relationships</a><a href="#diagram">Diagram</a>'
        + "".join(f'<a href="#{gid}">{escape(g)}</a>' for g, gid, _ in GROUPS)
        + '<a href="#lookup-values">Lookups</a><a href="#design-decisions">Design decisions</a></div>',
        '<h2 id="relationships">Relationships</h2><div class="card"><ul>' + "".join(f"<li>{r}</li>" for r in RELATIONSHIPS) + "</ul></div>",
        '<h2 id="diagram">Diagram</h2><div class="card"><p>Select an entity to see its attributes.</p>' + diagram() + "</div>",
    ]
    for group, gid, ents in GROUPS:
        out.append(f'<h2 id="{gid}">{escape(group)}</h2>')
        for name, desc in ents.items():
            d = f'<p class="muted">{escape(desc)}</p>' if desc else ""
            out.append(f'<div class="card" id="{anchor(name)}"><h3>{name}</h3>{d}{table(ENTITIES[name]["attributes"])}</div>')
    out.append('<h2 id="lookup-values">Lookups</h2><div class="card"><p>Screens show the Label. Every lookup has <code>Id</code>, <code>Label</code>, '
               "<code>Order</code> and <code>Is_Active</code>.</p>" + lookup_table() + f'<p class="muted">{INACTIVE}</p></div>')
    out.append('<h2 id="design-decisions">Design decisions</h2><div class="card"><ul>' + "".join(f"<li>{d}</li>" for d in DECISIONS) + "</ul></div>")
    out.append("</main></body></html>\n")
    path = ROOT / "docs/quality-engineering/quality-event-capa/data-model.html"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {path}")


if __name__ == "__main__":
    build()
