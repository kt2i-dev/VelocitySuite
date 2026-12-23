"""Builds the screen mockups for Quality Event & Corrective Action Management, in
docs/quality-engineering/quality-event-capa/:

  sign-in.html, home.html                     sign-in and the home dashboard
  qe-list.html, qe-workspace.html             Quality Event list and workspace (View and Edit)
  ncr-list.html, ncr-workspace.html           NCR list and workspace (View and Edit)
  mrb-list.html, mrb-workspace.html           MRB list, review and disposition (View and Edit)
  capa-list.html, capa-workspace.html         CAPA list and workspace (View and Edit)

They use docs/assets/app.css (the app-* classes and tokens) and docs/assets/icons.svg
(Phosphor names). All data is the fictional demo scenario. Edit this script, then run:
  python3 tools/build_screens.py
"""
from html import escape
from pathlib import Path

import mock_data as M
from mock_data import CAPA_ROWS, MRB_ROWS, NCR_ROWS as ROWS, QE_ROWS

DOCS = Path(__file__).resolve().parent.parent / "docs"
APP = "quality-engineering/quality-event-capa"
ROOT = "../../"  # from the app folder back to docs/


def ic(name, cls="i"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="{ROOT}assets/icons.svg#{name}"/></svg>'


# ---------- status -> pill variant (what the StatusBadge block does) ----------
# grey: draft · blue: in progress · amber: waiting on someone · green: done · red: rejected or held
VARIANT = {
    # Status lookups in the app's database, shown by Label (lists decided 12/07/2026)
    # NCRStatus
    "Draft": "", "Submitted": "info", "Containment": "info", "Investigation": "info",
    "Disposition Approval": "warning", "Verification": "info", "Closed": "success",
    # QualityEventStatus
    "Under Review": "warning", "Contained": "info", "Action Required": "warning", "Reopened": "warning",
    # MRBStatus
    "Completed": "success",
    # CAPAStatus
    "Root Cause Identified": "info", "Action Plan": "info", "Implementation": "info", "Effectiveness Review": "info",
    # SCARStatus
    "Issued": "info", "Supplier Acknowledged": "info", "Supplier Response": "warning", "Manufacturer Review": "warning",
    # ActionStatus
    "Not Started": "", "In Progress": "info", "Verified": "success",
    # EffectivenessStatus and EffectivenessResult
    "Pending": "", "Monitoring": "info", "Met": "success", "Not Met": "danger",
    "Effective": "success", "Partially Effective": "warning", "Not Effective": "danger",
    # Approval decisions, holds and the overdue flag
    "Approved": "success", "Information Requested": "warning", "Rejected": "danger",
    "Active": "danger", "Released": "success", "Overdue": "danger",
}
NCR_STATUSES = M.lookup("NCRStatus")
QE_STATUSES = M.lookup("QualityEventStatus")
MRB_STATUSES = M.lookup("MRBStatus")
CAPA_STATUSES = M.lookup("CAPAStatus")
SCAR_STATUSES = M.lookup("SCARStatus")


def pill(label, variant=""):
    cls = "app-pill" + (f" app-pill-{variant}" if variant else "")
    return f'<span class="{cls}">{escape(label)}</span>'


def status(label):
    return pill(label, VARIANT[label])


def severity(label):
    # Low and Medium read as text; only High and Critical get color
    return {"High": pill("High", "warning"), "Critical": pill("Critical", "danger")}.get(label, f"<span>{label}</span>")


HOLD = pill("HOLD", "danger")


def link(text, href="#"):  # record numbers never wrap
    return f'<a class="app-link app-num" href="{href}">{text}</a>'


def num(text):
    return f'<span class="app-num">{text}</span>'


# ---------- shell: LayoutSideMenu stand-in ----------
MENU = [
    ("house", "Home", "home.html"), ("warning", "Quality Events", "qe-list.html"), ("file-x", "NCRs", "ncr-list.html"),
    ("users-three", "MRB", "mrb-list.html"), ("shield-check", "CAPA", "capa-list.html"), ("arrows-clockwise", "SCAR", "scar-list.html"),
    ("tree-structure", "Lot Trace", "lot-trace.html"), ("list-checks", "My Work", "my-actions.html"),
    ("-", "Insights", None), ("chart-bar", "Reports", None), ("gear", "Administration", "admin.html"),
]

TOGGLE = ('<span class="mock-toggle" role="group" aria-label="Mode"><button data-mode="view" class="on">View</button>'
          '<button data-mode="edit">Edit</button><button data-mode="new">New</button></span>')

SCRIPT = """<script>
(function(){
  function setMode(m){
    document.body.classList.toggle('is-edit', m==='edit' || m==='new');
    document.body.classList.toggle('is-new', m==='new');
    document.querySelectorAll('.mock-toggle button').forEach(function(b){b.classList.toggle('on', b.dataset.mode===m)});
    if(m!=='view') showTab(document.querySelector('[data-tab]').dataset.tab);
  }
  function showTab(t){
    document.querySelectorAll('[data-tab]').forEach(function(b){b.classList.toggle('on', b.dataset.tab===t)});
    document.querySelectorAll('[data-panel]').forEach(function(p){p.hidden = p.dataset.panel!==t});
  }
  document.querySelectorAll('[data-mode]').forEach(function(b){b.addEventListener('click', function(){setMode(b.dataset.mode)})});
  document.querySelectorAll('[data-tab]').forEach(function(b){b.addEventListener('click', function(){showTab(b.dataset.tab)})});
  var q=/mode=(edit|new)/.exec(location.search); if(q) setMode(q[1]);
})();
</script>"""


def page(title, body, mockbar="", script="", head=""):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · Mockup</title>
<link rel="stylesheet" href="{ROOT}assets/app.css">{head}</head>
<body>
<div class="mock-bar"><strong>Mockup</strong><span>{title}</span>{mockbar}<span class="mock-sp"></span><a href="index.html">Quality Event &amp; CAPA</a><a href="{ROOT}template.html">Screen template notes</a><a href="{ROOT}index.html">Mockups home</a></div>
{body}
{script}
</body></html>
"""


def as_of(date):
    return f'<span class="mock-note">As of {date}</span>'


def shell(title, active, body, mockbar="", script="", head=""):
    items = []
    for icon, label, href in MENU:
        if icon == "-":
            items.append(f'<div class="mock-group">{label}</div>')
            continue
        cls = ' class="active"' if label == active else ""
        items.append(f'<a{cls} href="{href or "#"}">{ic(icon)}{label}</a>')
    inner = f"""<div class="mock-shell">
<nav class="mock-menu" aria-label="Main menu">
<div class="mock-brand"><span class="mock-logo">KT2i</span><span><b>Velocity Suite</b><small>Quality &amp; CAPA</small></span></div>
{''.join(items)}
</nav>
<div class="mock-body">
<header class="mock-top"><span class="mock-search">{ic("magnifying-glass")}Search events, NCRs, lots, suppliers…</span>
<div class="mock-user">{ic("bell")}<span class="mock-avatar">ML</span><span>Maria Lopez<small>Quality Engineer</small></span></div></header>
{body}
</div></div>"""
    return page(title, inner, mockbar, script, head)


# ---------- building blocks ----------
def inp(v):
    return f'<input class="mock-input" value="{escape(v)}">'


def sel(v, opts):
    return '<select class="mock-input">' + "".join(
        f'<option{" selected" if o == v else ""}>{escape(o)}</option>' for o in opts) + "</select>"


def ta(v):
    return f'<textarea class="mock-input" rows="3">{escape(v)}</textarea>'


def field(label, value, edit=None, req=False, span=1):
    """A label and value. edit=None: set by the system, stays text in Edit mode.
    value=None: only shown in Edit mode (it's already in the key fields at the top)."""
    star = ' <span class="req edit-only">*</span>' if req and edit else ""
    style = f' style="grid-column:span {span}"' if span > 1 else ""
    if value is None:
        return f'<div class="app-field app-field-stack edit-only"{style}><span class="app-label">{label}{star}</span>{edit}</div>'
    if edit is None:
        return f'<div class="app-field app-field-stack"{style}><span class="app-label">{label}</span><span class="app-value">{value}</span></div>'
    return (f'<div class="app-field app-field-stack"{style}><span class="app-label">{label}{star}</span>'
            f'<span class="app-value view-only">{value}</span><span class="edit-only">{edit}</span></div>')


def text_field(label, value, req=False):
    """A long text: paragraph in View, text area in Edit."""
    return field(label, f'<span class="app-text">{escape(value)}</span>', ta(value), req=req)


def grid(n, *items, cls=""):
    return f'<div class="app-grid app-cols-{n}{" " + cls if cls else ""}">' + "".join(items) + "</div>"


def card(title, inner, extra=""):
    return f'<section class="app-card app-card-sm app-stack"><div class="app-row"><h3 class="app-card-title">{title}</h3>{extra}</div>{inner}</section>'


def card_btn(label, icon, primary=False):
    return f'<span class="app-actions"><button class="btn{" btn-primary" if primary else ""}">{ic(icon)}{label}</button></span>'


def steps(names, current):
    out = []
    for i, n in enumerate(names):
        state = "done" if i < current else "current" if i == current else "pending"
        dot = ic("check") if state == "done" else ""
        out.append(f'<div class="app-step-{state}"><span class="app-step-dot">{dot}</span><span class="app-step-name">{n}</span></div>')
    return '<div class="app-steps">' + "".join(out) + "</div>"


def ready(ok, text, note=""):
    icon = (f'<span style="color:var(--app-success)">{ic("check-circle")}</span>' if ok
            else f'<span class="app-icon-warn">{ic("x-circle")}</span>')
    n = f'<br><span class="app-label">{note}</span>' if note else ""
    return f'<div class="app-list-row">{icon}<span>{text}{n}</span></div>'


def readiness(title, rows, footer):
    return card(title, '<div class="app-list-stack">' + "".join(ready(*r) for r in rows)
                + f'</div><p class="app-label" style="margin:0">{footer}</p>')


def related(rows):
    """rows: (record, kind, status label or pill html or '')"""
    out = []
    for rec, kind, st in rows:
        badge = status(st) if st in VARIANT else st
        out.append(f'<div class="app-list-row"><span style="flex:1">{link(rec, "scar-workspace.html" if rec == "SCAR-2026-00024" else "#")}<br><span class="app-label">{kind}</span></span>{badge}</div>')
    return card("Related records", '<div class="app-list-stack">' + "".join(out) + "</div>")


def assistant(summary, suggestion):
    return card(ic("sparkle") + " Quality Assistant", f"""<p class="app-text" style="margin:0"><strong>Summary.</strong> {summary}</p>
<div class="app-panel app-stack" style="gap:8px"><span>{suggestion}</span>
<span class="app-row"><button class="btn">{ic("check")}Accept</button><button class="btn">{ic("x")}Dismiss</button></span></div>""")


def table(headers, rows):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div style="overflow-x:auto"><table class="app-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def more_link():
    return f'<a class="app-icon-link" href="#" aria-label="More">{ic("dots-three")}</a>'


def activity(events):
    return card("Activity", '<div class="app-list-stack">' + "".join(
        f'<div class="app-list-row"><span class="app-label app-num" style="min-width:118px">{t}</span><span><strong>{w}</strong> {e}</span></div>'
        for t, w, e in reversed(events)) + "</div>", card_btn("Add Comment", "chat-text"))


def attachments(files):
    return card("Attachments", '<table class="app-attach-table"><tbody>' + "".join(
        f'<tr><td>{ic("paperclip")} {link(n)}</td><td class="app-label">{c}</td><td class="app-label">{u}</td>'
        f'<td style="text-align:right"><a class="app-icon-link app-icon-link-danger" href="#" aria-label="Remove">{ic("trash")}</a></td></tr>'
        for n, c, u in files)
        + f'</tbody></table><div class="app-dropzone">{ic("upload-simple")}Drop files here or <a href="#">browse</a> · JPG, PNG, PDF, XLSX, DOCX</div>')


def validation(rows):
    """New/Edit mode side card: what's needed to save and to submit. rows: (ok, text)."""
    return readiness("Validation rules", [(ok, t) for ok, t in rows], "Ticks update as fields are filled in.")


def evidence():
    """New mode: files held until the first save (the shared Attachments block)."""
    return '<div class="new-only">' + card("Evidence", f'''<table class="app-attach-table"><tbody><tr><td>{ic("paperclip")} Photo – gauge reading.jpg</td><td class="app-label">Defect Photo</td><td class="app-label">Gauge showing 10.48 mm</td><td style="text-align:right"><a class="app-icon-link app-icon-link-danger" href="#" aria-label="Remove">{ic("trash")}</a></td></tr></tbody></table>
<div class="app-dropzone">{ic("upload-simple")}Drop files here or <a href="#">Add Attachment</a> · uploaded when you first save</div>''') + "</div>"


def workspace(*, title, active, back, number, pills, subtitle, primary, actions, more, key_fields, lifecycle,
              current, alert, tabs, side, kind, submit, rules, date, edit_note=None, mockbar="", popup=""):
    """The Details/Edit Screen Template. primary = (label, icon, disabled reason or None).
    submit = (label, icon): the first workflow step, shown in New mode. rules: Validation rules rows for New/Edit mode."""
    p_label, p_icon, p_reason = primary
    p_attr = f' disabled title="{escape(p_reason)}"' if p_reason else ""
    view_btns = f'<button class="btn btn-primary"{p_attr}>{ic(p_icon)}{p_label}</button>' + "".join(
        f'<button class="btn"{" data-mode=" + chr(34) + "edit" + chr(34) if lbl == "Edit" else ""}>{ic(i)}{lbl}</button>' for lbl, i in actions)
    view_btns += f'<button class="btn" title="More: {escape(more)}" aria-label="More actions">{ic("dots-three")}</button>'
    reason = f'<span class="app-label view-only" style="width:100%;text-align:right">{ic("lock")} {p_reason}</span>' if p_reason else ""
    alert_html = f'<div class="app-alert-warning">{ic("warning")}<span>{alert}</span></div>' if alert else ""
    on = ' class="on"'
    tab_html = '<div class="mock-tabs" role="tablist">' + "".join(
        f'<button role="tab" data-tab="{k}"{on if i == 0 else ""}>{lbl}' + (f'<span class="count">{c}</span>' if c else "") + "</button>"
        for i, (k, lbl, c, _) in enumerate(tabs)) + "</div>"
    panels = "".join(
        f'<div data-panel="{k}" class="app-stack"{"" if i == 0 else " hidden"}>{html}</div>' for i, (k, _, _, html) in enumerate(tabs))
    body = f"""<main class="app-page-wide">
<div class="app-page-header">
<a class="app-back" href="{back[1]}">{ic("caret-left")}{back[0]}</a>
<div class="app-row" style="align-items:flex-start">
<div class="app-stack" style="gap:4px">
<div class="app-row not-new"><h1 style="margin:0;font-size:24px">{number}</h1>{pills}</div>
<div class="not-new" style="font-size:16px">{subtitle}</div>
<div class="app-row new-only"><h1 style="margin:0;font-size:24px">New {kind}</h1>{status("Draft")}</div>
</div>
<div class="app-actions view-only">{view_btns}{reason}</div>
<div class="app-actions edit-only not-new">
<button class="btn" data-mode="view">{ic("x")}Cancel</button>
<button class="btn btn-primary" data-mode="view">{ic("floppy-disk")}Save</button>
</div>
<div class="app-actions new-only">
<button class="btn" data-mode="view">{ic("x")}Cancel</button>
<button class="btn" data-mode="view">{ic("floppy-disk")}Save Draft</button>
<button class="btn btn-primary" data-mode="view">{ic(submit[1])}{submit[0]}</button>
</div>
</div>
<div class="app-card app-card-sm not-new">{grid(4, *[field(l, v) for l, v in key_fields])}</div>
<div class="app-card app-card-sm not-new">{steps(lifecycle, current)}</div>
<div class="app-card app-card-sm new-only">{steps(lifecycle, 0)}</div>
<div class="not-new">{alert_html}</div>
</div>
<div class="app-split">
<div class="app-split-main">
{tab_html}
<p class="mock-note edit-only not-new" style="align-self:flex-start">{edit_note or f"Edit mode: the {tabs[0][1]} cards switch to inputs in place."} Fields set by the system stay as text. No Delete here: Drafts are deleted from the list (System Administrator).</p>
<p class="mock-note new-only" style="align-self:flex-start">New mode: the same screen with Id 0. Every {tabs[0][1]} card is an input; files picked in Evidence upload on the first save. Save Draft or {submit[0]} opens the new {kind}.</p>
{panels}
</div>
<aside class="app-split-side"><div class="view-only app-stack">{side}</div><div class="edit-only app-stack">{validation(rules)}</div></aside>
</div>
</main>{popup}"""
    return shell(title, active, body, TOGGLE + as_of(date) + mockbar, SCRIPT)


# ======================================================================
# NCR list
# ======================================================================


def row_icons(open_href="#", draft=False):
    """Details, related records, then Delete (Draft rows only)."""
    out = (f'<a class="app-icon-link" href="{open_href}" title="Details" aria-label="Details">{ic("eye")}</a>'
           f'<a class="app-icon-link" href="#" title="Related records" aria-label="Related records">{ic("link")}</a>')
    if draft:
        out += f'<a class="app-icon-link app-icon-link-danger" href="#" title="Delete (System Administrator, Draft only)" aria-label="Delete">{ic("trash")}</a>'
    return f'<td style="white-space:nowrap">{out}</td>'


def list_screen(*, title, active, heading, desc, new_label, kpis, statuses, extra_filters, headers, rows, count, search):
    """The list template: title and buttons, one row of KPI cards (four or five), one filter row, the table, paging.
    kpis: (label, value, note, warn). rows: lists of cell html (the first cell holds the record link)."""
    kpi_html = "".join(
        f'<a class="app-kpi" href="#"><span class="app-kpi-label">{l}</span><span class="app-kpi-value app-num">{v}</span>'
        + (f'<span class="app-kpi-note">{(ic("clock") + " ") if w else ""}{n}</span>' if n else "") + "</a>" for l, v, n, w in kpis)
    options = "".join(f"<option>{st}</option>" for st in statuses)
    filters = "".join('<select class="mock-input" style="width:auto">' + "".join(f"<option>{o}</option>" for o in opts) + "</select>"
                      for opts in extra_filters)
    head = "".join(f"<th>{h}</th>" for h in headers) + '<th><span class="app-label">Actions</span></th>'
    body_rows = []
    for r in rows:
        href = r[0].split(chr(34))[3] if "href" in r[0] else "#"
        cells = f'<tr><td class="app-num">{r[0]}</td>' + "".join(f"<td>{c}</td>" for c in r[1:])
        body_rows.append(cells + row_icons(href, any(">Draft<" in c for c in r)) + "</tr>")
    body = f"""<main class="app-page-wide">
<div class="app-page-header">
<div class="app-row"><div><h1 style="margin:0;font-size:24px">{heading}</h1>
<div class="app-label" style="font-size:13px">{desc}</div></div>
<div class="app-actions"><button class="btn">{ic("download-simple")}Export</button><button class="btn btn-primary">{ic("plus")}{new_label}</button></div></div>
</div>
<div class="app-stack">
<div class="app-grid app-cols-{len(kpis)}">{kpi_html}</div>
<div class="app-card app-card-sm app-stack">
<div class="app-row">
<input class="mock-input" style="flex:1 1 260px;width:auto" placeholder="{search}">
<select class="mock-input" style="width:auto"><option>All open statuses</option>{options}</select>
{filters}
<button class="btn">{ic("funnel")}More filters</button>
</div>
<div style="overflow-x:auto"><table class="app-table"><thead><tr>{head}</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>
<div class="app-row"><span class="app-label">{count}</span><span class="app-actions"><button class="btn" disabled>Previous</button><button class="btn">Next</button></span></div>
</div>
</div>
</main>"""
    return shell(title, active, body)


SEVERITIES = ["Any severity"] + M.SEVERITY
OWNERS = ["Any owner", "Me"]


def overdue(flag):
    return f' <span class="app-icon-warn" title="Has overdue actions">{ic("clock")}</span>' if flag else ""


def titled(title, sub):
    return f'{escape(title)}<br><span class="app-label">{sub}</span>'


def ncr_list():
    rows = [[link(n, "ncr-workspace.html" if n == "NCR-2026-00143" else "#") + overdue(od), titled(t, mat), status(st), severity(sev),
             num(lot) + (" " + HOLD if held else ""), escape(sup), owner, num(opened)]
            for n, t, mat, st, sev, lot, held, sup, owner, opened, od in ROWS]
    return list_screen(
        title="NCR list", active="NCRs", heading="Nonconformances", new_label="New NCR",
        desc="Material, product and process conditions that don’t meet requirements",
        kpis=[("Open NCRs", "14", "4 opened this week", False), ("In containment", "5", "2 with held material", False),
              ("Awaiting disposition approval", "2", "MRB or QA sign-off", False), ("Overdue actions", "3", "On 2 NCRs", True)],
        statuses=NCR_STATUSES, extra_filters=[SEVERITIES, OWNERS],
        headers=["NCR", "Title · material", "Status", "Severity", "Lot", "Supplier / source", "Owner", "Opened"],
        rows=rows, count="Showing 1–10 of 14 open NCRs", search="Search NCR number, title, material, lot or supplier")




def qe_list():
    rows = [[link(n, "qe-workspace.html" if n == "QE-2026-00187" else "#") + overdue(od), titled(t, sub) + (" " + HOLD if held else ""),
             status(st), severity(sev), src, owner, num(d)]
            for n, t, sub, st, sev, src, owner, d, held, od in QE_ROWS]
    return list_screen(
        title="Quality Event list", active="Quality Events", heading="Quality Events", new_label="New Quality Event",
        desc="Every quality issue, from the moment it’s found to closure",
        kpis=[("Open events", "12", "3 reported this week", False), ("Awaiting review", "3", "Not yet assigned an engineer", False),
              ("Contained", "4", "Material on hold", False), ("Overdue actions", "2", "On 2 events", True)],
        statuses=QE_STATUSES, extra_filters=[SEVERITIES, ["Any source"] + M.SOURCES, OWNERS],
        headers=["Event", "Title · what and where", "Status", "Severity", "Source", "Owner", "Detected"],
        rows=rows, count="Showing 1–10 of 12 open events", search="Search event number, title, material, lot or customer")




def mrb_list():
    ncrs = {r[0]: r for r in ROWS}
    rows, drawers = [], []
    for n, t, ncr, st, q, disp, appr, due, who, od in MRB_ROWS:
        _, _, part, _, sev, lot, held = ncrs[ncr][:7]
        opened = M.MRB_OPENED[n]
        rows.append([link(n, "mrb-workspace.html" if n == "MRB-2026-00081" else "#") + overdue(od), link(ncr, "ncr-workspace.html" if ncr == "NCR-2026-00143" else "#"),
                     num(part), num(lot) + (" " + HOLD if held else ""), status(st), num(q), disp, num(appr), num(opened), num(due), who])
        drawers.append((n, grid(1, field("Severity", severity(sev)), field("Status", status(st)), field("Related NCR", num(ncr)),
                                field("Part Number", num(part)), field("Lot", num(lot)), field("Quantity", num(q)), field("Date Opened", num(opened)))))
    html = list_screen(
        title="MRB list", active="MRB", heading="Material Review Boards (MRBs)", new_label="Create MRB",
        desc="Decisions on nonconforming material: what to do with it and who approved",
        kpis=[("Total MRBs", "7", "All statuses", False), ("Under Review", "2", "Being evaluated", False),
              ("Pending Decision", "2", "In Disposition Approval", False), ("Completed This Month", "2", "960 units dispositioned", False),
              ("Overdue", '<span class="app-text-danger">1</span>', "Past the due date", True)],
        statuses=MRB_STATUSES,
        extra_filters=[["Any disposition"] + M.DISPOSITIONS, ["Any approver", "Me"]],
        headers=["MRB", "Related NCR", "Part Number", "Lot", "Status", "Quantity", "Disposition", "Approvals", "Date Opened", "Decision due", "Requested by"],
        rows=rows, count="Showing 1–7 of 7 MRBs", search="Search MRB number, NCR, material or lot")
    return with_drawer(html.replace('class="app-table"', 'class="app-table app-table-compact"'), drawers)


def with_drawer(html, drawers):
    """The eye icon on each row opens a details drawer on the right. drawers: (record number, html), in row order."""
    parts = html.split('title="Details" aria-label="Details"')
    html = parts[0] + "".join(f'title="Details" aria-label="Details" data-open="{n}"' + rest for (n, _), rest in zip(drawers, parts[1:]))
    panels = "".join(
        f'<aside data-drawer="{n}" hidden aria-label="{n} details" class="app-card app-stack" style="position:fixed;top:0;right:0;bottom:0;width:320px;max-width:100%;z-index:20;overflow:auto">'
        f'<div class="app-row"><h3 class="app-card-title">{n}</h3><button type="button" class="btn" data-close>{ic("x")}Close</button></div>{inner}</aside>'
        for n, inner in drawers)
    return html.replace("</body>", panels + DRAWER_SCRIPT + "\n</body>").replace(
        "</head>", "<style>[hidden]{display:none!important}.app-table th,.app-table td{padding-left:4px;padding-right:4px;font-size:12px}</style></head>")


DRAWER_SCRIPT = """<script>
(function(){
  function show(n){document.querySelectorAll('[data-drawer]').forEach(function(d){d.hidden = d.dataset.drawer!==n})}
  document.querySelectorAll('[data-open]').forEach(function(a){a.addEventListener('click', function(e){e.preventDefault(); show(a.dataset.open)})});
  document.querySelectorAll('[data-close]').forEach(function(b){b.addEventListener('click', function(){show('')})});
})();
</script>"""




def capa_list():
    rows = [[link(n, "capa-workspace.html" if n == "CAPA-2026-00031" else "#") + overdue(od), titled(t, "From " + src),
             status(st), severity(sev), escape(sup), num(acts), owner, num(due)]
            for n, t, src, st, sev, sup, acts, owner, due, od in CAPA_ROWS]
    return list_screen(
        title="CAPA list", active="CAPA", heading="Corrective and Preventive Actions", new_label="New CAPA",
        desc="Root causes being found and fixed, and checks that the fixes worked",
        kpis=[("Open CAPAs", "7", "", False), ("In implementation", "2", "", False),
              ("Effectiveness review", "1", "", False), ("Past due", "1", "", False)],
        statuses=CAPA_STATUSES, extra_filters=[SEVERITIES, ["Any supplier", "ABC Precision Components", "Delta Polymer Supply", "Keystone Alloys", "Summit Fasteners", "Internal"], OWNERS],
        headers=["CAPA", "Title · started from", "Status", "Severity", "Supplier / area", "Actions verified", "Owner", "Due"],
        rows=rows, count="Showing 1–8 of 8 CAPAs", search="Search CAPA number, title, supplier or linked record")


# ======================================================================
# NCR workspace (08/25/2026, day one)
# ======================================================================
def ncr_workspace():
    yes_no = ["Yes", "No"]
    overview = "".join([
        '<div class="new-only">' + card("Quality Event",
             grid(2, field("Quality Event", None, sel("New event", ["New event", "QE-2026-00192 · Cracked bracket weld", "QE-2026-00190 · Resin moisture above limit"]), req=True),
                  field("Product", None, sel("RM-1042 · Stainless steel shaft", ["RM-1042 · Stainless steel shaft"])))
             + grid(4, field("Lot", None, sel("RM48-9817", ["RM48-9817", "RM48-9818"]), req=True), field("Material", None, inp("RM-1042")),
                    field("Work order", None, inp("WO-875443")), field("Supplier", None, inp("ABC Precision Components")))
             + '<p class="app-label" style="margin:0">The picklist shows events that don’t have an NCR yet. <strong>New event</strong> creates the Quality Event on save. Picking a Lot fills Material, Work order and Supplier.</p>') + "</div>",
        card("Nonconformance",
             grid(2, '<div class="app-panel app-panel-info"><div class="app-label">Requirement</div><div class="app-value-lg app-num">Ø 10.00 mm ± 0.20</div><div class="app-label">Drawing RM-1042 rev C</div></div>',
                  '<div class="app-panel app-panel-danger"><div class="app-label">Observed condition</div><div class="app-value-lg app-num">Ø 10.48 mm</div><div class="app-label">0.28 mm over the upper limit</div></div>', cls="view-only")
             + grid(2, field("Requirement", "", inp("Ø 10.00 mm ± 0.20 (drawing RM-1042 rev C)"), req=True),
                    field("Observed condition", "", inp("Ø 10.48 mm measured on 25 of 25 samples"), req=True), cls="edit-only")
             + grid(3, field("Defect category", "Dimensional", sel("Dimensional", M.DEFECT_CATEGORIES), req=True),
                    field("Defect code", "DIM-02 · Outside diameter high", sel("DIM-02 · Outside diameter high", [f"{c} · {d}" for c, d in M.DEFECT_CODES])),
                    field("Detected by", "Sarah Mitchell, 08/25/2026 09:05"))
             + text_field("Problem description", "Incoming inspection of receipt RCPT-39471 measured the shaft outside diameter at 10.48 mm against 10.00 ± 0.20 mm. All 25 sampled units failed, so the whole supplier lot SUP-84721 (200 units) is suspect.", req=True)),
        card("Product and source",
             grid(4, field("Supplier lot", "SUP-84721"), field("Receipt", "RCPT-39471"), field("Purchase order", "PO-448712"),
                  field("Work order", "WO-875443 · consumed 80"), field("Location", "Receiving quarantine QA-01"),
                  field("Quantity failed", num("25")), field("Quantity suspect", num("200")), field("On hold", num("160")))
             + '<p class="app-label" style="margin:0">Read-only from QE-2026-00187. Edit these on the Quality Event.</p>'),
        card("Risk and impact",
             grid(3, field("Severity", severity("High")), field("Customer impact", "Yes · 40 units shipped"), field("Regulatory impact", "No"))
             + '<p class="app-label view-only" style="margin:0">From the Quality Event.</p>'),
        card("Assignment",
             grid(4, field("Owner", None, sel("Maria Lopez", M.USERS)),
                  field("Responsible department", "Receiving Quality", sel("Receiving Quality", M.DEPARTMENTS)),
                  field("Created by", "Sarah Mitchell"), field("Date created", num("08/25/2026")))),
        card("Follow-up required",
             grid(3, field("MRB", pill("Required", "warning")), field("SCAR", pill("Required", "warning")), field("CAPA", "To be decided"), cls="view-only")
             + grid(3, '<label class="app-check"><input type="checkbox" checked> MRB required</label>',
                    '<label class="app-check"><input type="checkbox" checked> SCAR required</label>',
                    '<label class="app-check"><input type="checkbox"> CAPA required</label>', cls="edit-only")),
        evidence(),
    ])
    actions = [("Quarantine 120 units of RM48-9817 in QA-01", "Sarah Mitchell", "08/25/2026", "Verified", "120 / 0 / 0"),
               ("Hold FG-50022 (40 units) in FG-WH-A12", "Robert Chen", "08/25/2026", "Verified", "40 / 0 / 0"),
               ("Notify Apex Industrial Systems about FG-50021", "Maria Lopez", "08/27/2026", "In Progress", "–"),
               ("100% inspect the remaining 120 units", "Kevin Jones", "08/29/2026", "Not Started", "–")]
    kpis = grid(4, *[f'<div class="app-kpi"><span class="app-kpi-label">{l}</span><span class="app-kpi-value app-num">{v}</span></div>'
                     for l, v in [("Open containment actions", "2 of 4"), ("Active holds", "2"), ("Quantity contained", "160"), ("Customer exposure review", "Yes")]])
    containment = kpis + card("Containment actions", table(
        ["Action", "Owner", "Due", "Status", "Inspected / accepted / rejected", ""],
        [(a, o, num(d), status(s), num(q), more_link()) for a, o, d, s, q in actions]), card_btn("Add Containment", "plus"))
    containment += card("Holds", table(
        ["Hold", "Lot", "Location", "Quantity", "Reason", "Hold date", "Status"],
        [(link("HOLD-2026-00057"), "RM48-9817", "QA-01", num("120"), "Oversize diameter", num("08/25/2026"), status("Active")),
         (link("HOLD-2026-00058"), "FG-50022", "FG-WH-A12", num("40"), "Pending customer exposure review", num("08/25/2026"), status("Active"))])
        + '<p class="app-label" style="margin:0">Each hold opens its hold record (details, release, criteria, activity).</p>',
        card_btn("Place Hold", "pause-circle"))
    containment += card("Verification of containment",
        grid(4, field("Containment result", "", inp("")), field("Verification date", "", inp("mm/dd/yyyy")),
             field("Verified by", "", sel("Select user", ["Select user"] + M.USERS)), field("Containment comments", "", inp("")))
        + '<p class="app-label" style="margin:0">Saved with the NCR’s one Save.</p>')
    steps_rows = [("1", "Collect and review inspection data", "Kevin Jones", "08/26/2026", "08/26/2026", "Completed", "25 of 25 out of tolerance"),
                  ("2", "Review measurement equipment", "Tom Reynolds", "08/27/2026", "08/27/2026", "Completed", "Gauge calibration in spec"),
                  ("3", "Analyze supplier process records", "Sarah Mitchell", "08/29/2026", "", "In Progress", "Waiting on supplier data"),
                  ("4", "Request supplier 8D", "Maria Lopez", "08/30/2026", "", "Not Started", "")]
    investigation = (card("Investigation",
                          text_field("Findings", "Diameter drift on all 25 samples points to the supplier's turning process; our gauges are in calibration.")
                          + text_field("Conclusion", "Preliminary: supplier tool wear. Confirm with the supplier 8D before closing the investigation."))
                     + card("Investigation steps", table(["#", "Description", "Owner", "Planned", "Actual", "Status", "Notes"],
                            [(n, st, who, num(pl), num(ac), status(stt), nt) for n, st, who, pl, ac, stt, nt in steps_rows]), card_btn("Add Step", "plus")))
    disposition = (card("Disposition summary",
                        grid(3, field("MRB required", pill("Yes", "warning")), field("CAPA required", "No"), field("SCAR required", pill("Yes", "warning")),
                             field("Proposed disposition", "Sort / 100% Inspect"), field("Disposition status", "MRB not requested"),
                             field("Customer exposure review", pill("Required", "danger"))))
                   + card("Disposition decision",
                          grid(3, field("Proposed disposition", "Sort / 100% Inspect", sel("Sort / 100% Inspect", M.DISPOSITIONS), req=True),
                               field("Quantity affected", num("200")))
                          + text_field("Disposition rationale", "Oversize units can't be reworked; sorting keeps the in-tolerance units. (Required for Use As Is and Deviation.)")
                          + text_field("Special instructions", "Sort with the approved 10.00 ± 0.20 mm gauge and segregate rejects. (Required for Rework.)"))
                   + card("MRB review", f"""<p class="app-text" style="margin:0">No MRB yet. MRB is required, so Submit Disposition waits for it.</p>
<div><button class="btn">{ic("users-three")}Request MRB</button></div>"""))
    events = [("08/25/2026 09:05", "Sarah Mitchell", "created Quality Event QE-2026-00187 from incoming inspection"),
              ("08/25/2026 09:21", "Sarah Mitchell", "placed lot RM48-9817 on hold (HOLD-2026-00057)"),
              ("08/25/2026 09:40", "Sarah Mitchell", "created this NCR from QE-2026-00187"),
              ("08/25/2026 09:55", "Sarah Mitchell", "submitted the NCR; Kevin Jones assigned Maria Lopez"),
              ("08/25/2026 10:02", "Maria Lopez", "moved the NCR to Containment"),
              ("08/25/2026 11:15", "Robert Chen", "held FG-50022 in FG-WH-A12 (HOLD-2026-00058)")]
    files = [("Inspection report RCPT-39471.pdf", "Inspection Report", "Sarah Mitchell"),
             ("Shaft measurements.xlsx", "Test Result", "Sarah Mitchell"),
             ("Photo – gauge reading.jpg", "Defect Photo", "Sarah Mitchell")]
    side = "".join([
        readiness("Closure readiness", [(True, "Problem described and risk set"), (False, "Containment actions open", "2 of 4 still open"),
                                        (False, "MRB required, not requested"), (False, "Disposition not recorded"), (False, "SCAR required, not created")],
                  "Close NCR becomes available when every item is met."),
        related([("QE-2026-00187", "Quality Event", "Contained"), ("HOLD-2026-00057", "Hold · RM48-9817", "Active"),
                 ("HOLD-2026-00058", "Hold · FG-50022", "Active"), ("Lot RM48-9817", "Open in Lot Trace", "")]),
        assistant("Supplier lot SUP-84721 of RM-1042 is 0.28 mm oversize. 120 units are held, 40 finished units are held, and 40 have shipped to one customer.",
                  f'<strong>Likely repeat.</strong> {link("NCR-2025-00412")} (03/14/2025) had the same defect on RM-1042 from ABC Precision Components. Consider a CAPA.'),
    ])
    return workspace(
        title="NCR &amp; Containment Workspace", active="NCRs", back=("NCRs", "ncr-list.html"), kind="NCR",
        number="NCR-2026-00143", pills=status("Containment") + severity("High") + HOLD, subtitle="Shaft diameter out of tolerance",
        primary=("Begin Investigation", "arrow-right", None),
        actions=[("Edit", "pencil-simple"), ("Request MRB", "users-three"), ("Trace Lot", "arrow-right")],
        more="Add Containment, Place Hold, Create SCAR, Create CAPA, Export PDF, Copy Link",
        submit=("Submit NCR", "check"),
        rules=[(True, "Quality Event picked, or New event with title, type, site and description"), (True, "Lot picked"),
               (False, "Requirement and observed condition entered"), (False, "Owner and responsible department set")],
        key_fields=[("Quality Event", link("QE-2026-00187", "qe-workspace.html")), ("Material", "RM-1042 · Stainless steel shaft"),
                    ("Lot", "RM48-9817 " + HOLD + " · supplier lot SUP-84721"), ("Supplier", "ABC Precision Components"), ("Owner", "Maria Lopez"),
                    ("Opened", num("08/25/2026")), ("Source", "Supplier"), ("Responsible department", "Receiving Quality")],
        lifecycle=NCR_STATUSES, current=2,
        alert="<strong>40 units from this lot have shipped.</strong> FG-50021 went to Apex Industrial Systems on SH-48127. Customer notification is in progress.",
        tabs=[("overview", "Overview", "", overview), ("containment", "Containment", "4", containment),
              ("investigation", "Investigation", "", investigation),
              ("disposition", "Disposition", "", disposition), ("activity", "Activity", "6", activity(events)),
              ("attachments", "Attachments", "3", attachments(files))],
        side=side, date=M.AS_OF["ncr"], edit_note="Edit mode: the Overview, Containment, Investigation and Disposition cards switch to inputs in place, under one Save. All tabs stay available.")


# ======================================================================
# Quality Event workspace (09/15/2026, the whole chain open)
# ======================================================================
def qe_workspace():
    overview = "".join([
        card("What happened",
             grid(3, field("Event type", "Nonconforming material", sel("Nonconforming material", M.EVENT_TYPES), req=True),
                  field("Defect category", "Dimensional", sel("Dimensional", M.DEFECT_CATEGORIES)),
                  field("Source", None, sel("Supplier", M.SOURCES), req=True)) +
             text_field("Problem description", "Shaft outside diameter measured at 10.48 mm against 10.00 ± 0.20 mm on 25 of 25 samples from supplier lot SUP-84721.", req=True)),
        card("Where and when",
             grid(4, field("Detected at", "08/25/2026 09:05"), field("Detected by", "Sarah Mitchell"),
                  field("Site", "Plant B", sel("Plant B", M.SITES), req=True),
                  field("Inventory location", "Receiving quarantine QA-01", sel("Receiving quarantine QA-01", M.LOCATIONS)))),
        card("Measurement", grid(4, field("Detection method", "Incoming inspection", inp("Incoming inspection")),
             field("Specification requirement", "Ø 10.00 ± 0.20", inp("Ø 10.00 ± 0.20")), field("Actual measurement", "10.48", inp("10.48")),
             field("Unit of measure", "mm", inp("mm")))),
        '<div class="edit-only">' + card("Product and material",
             grid(3, field("Material", None, sel("RM-1042", ["RM-1042", "RM-1043"]), req=True),
                  field("Internal lot", None, sel("RM48-9817", ["RM48-9817", "RM48-9818"]), req=True),
                  field("Supplier lot", None, inp("SUP-84721")))) + "</div>",
        card("Immediate actions",
             text_field("What was done at the time", "Lot RM48-9817 tagged and moved to quarantine QA-01. Line 3 told not to issue RM-1042 from this lot.")),
        evidence(),
    ])
    def kpi(l, v, n=""):
        return f'<div class="app-kpi"><span class="app-kpi-label">{l}</span><span class="app-kpi-value app-num">{v}</span><span class="app-kpi-note">{n}</span></div>'
    impact = card("Impact summary", grid(4, *[kpi(*k) for k in [
                      ("Supplier lot", "SUP-84721", "ABC Precision Components"), ("Potentially affected", "200", "Whole supplier lot"),
                      ("Remaining", "120", "RM48-9817"), ("Consumed", "80", "WO-875443"),
                      ("Finished goods", "80", "FG-50021, FG-50022"), ("Already shipped", "40", "SH-48127"),
                      ("Customer exposure", "1", "Apex Industrial Systems")]]), card_btn("Open Lot Trace", "tree-structure"))
    impact += card("Impact analysis", table(["Object type", "Identifier", "Quantity", "Current status", "Location / customer", "Quality status"],
                   [("Raw material lot", "RM48-9817", num("120"), "In stock", "Receiving quarantine QA-01", HOLD),
                    ("Work order", "WO-875443", num("80"), "Complete", "Line 3", ""),
                    ("Finished goods lot", "FG-50022", num("40"), "In inventory", "FG-WH-A12", status("Released")),
                    ("Finished goods lot", "FG-50021", num("40"), "Shipped", "Apex Industrial Systems · SH-48127", pill("CUSTOMER", "warning"))]))
    containment = card("Containment summary", grid(4, *[kpi(*k) for k in [
                      ("Active holds", "1", "HOLD-2026-00057"), ("Open containment actions", "0 of 3", "All complete"),
                      ("Quantity contained", "120", "On active holds"), ("Shipped", "40", "1 customer exposed")]]))
    containment += card("Holds", table(["Hold", "Lot", "Location", "Quantity", "Reason", "Status", "Placed by", "Date placed"],
                        [(link("HOLD-2026-00057"), "RM48-9817", "QA-01", num("120"), "Oversize diameter", status("Active"), "Sarah Mitchell", num("08/25/2026")),
                         (link("HOLD-2026-00058"), "FG-50022", "FG-WH-A12", num("40"), "Customer exposure review", status("Released"), "Robert Chen", num("08/25/2026"))]),
                        card_btn("Place Hold", "pause-circle"))
    containment += card("Containment actions", table(["Action", "Owner", "Due", "Status", "Notes"],
                        [("Quarantine 120 units of RM48-9817 in QA-01", "Sarah Mitchell", num("08/25/2026"), status("Verified"), ""),
                         ("Hold FG-50022 (40 units) in FG-WH-A12", "Robert Chen", num("08/25/2026"), status("Verified"), "Released after MRB sort"),
                         ("Notify Apex Industrial Systems about FG-50021", "Maria Lopez", num("08/27/2026"), status("Verified"), "Customer notice sent")]),
                        card_btn("Add Containment", "plus"))
    acts = [("Notify Apex Industrial Systems about FG-50021", "NCR-2026-00143", "Maria Lopez", "08/27/2026", "Verified"),
            ("Sort RM48-9817 with go / no-go gauge", "MRB-2026-00081", "Kevin Jones", "09/05/2026", "Verified"),
            ("Return 25 rejected units to supplier", "MRB-2026-00081", "Robert Chen", "09/12/2026", "Overdue"),
            ("Supplier 8D response", "SCAR-2026-00024", "Mark Stevens", "09/18/2026", "In Progress"),
            (M.TOOL_LIFE["text"], "CAPA-2026-00031", M.TOOL_LIFE["owner"], M.TOOL_LIFE["due"], M.TOOL_LIFE["status"])]
    actions_html = card("Actions across this event", table(["Action", "Record", "Owner", "Due", "Status"],
                        [(a, link(r), o, num(d), status(s)) for a, r, o, d, s in acts]), card_btn("Add Action", "plus"))
    events = [("08/25/2026 09:05", "Sarah Mitchell", "created this event from incoming inspection"),
              ("08/25/2026 09:21", "Sarah Mitchell", "placed RM48-9817 on hold"),
              ("08/25/2026 09:40", "Sarah Mitchell", "created NCR-2026-00143"),
              ("08/27/2026 14:10", "Maria Lopez", "requested MRB-2026-00081"),
              ("09/01/2026 10:30", "Maria Lopez", "issued SCAR-2026-00024 to ABC Precision Components"),
              ("09/02/2026 08:45", "Maria Lopez", "created CAPA-2026-00031 on the assistant’s suggestion")]
    side = "".join([
        readiness("Closure readiness", [(True, "Contained: material held and customer notified"), (True, "MRB-2026-00081 completed"),
                                        (False, "SCAR-2026-00024 waiting on supplier", "Response due 09/18/2026"),
                                        (False, "CAPA-2026-00031 in Implementation"), (False, "1 overdue action")],
                  "Verification becomes available when every linked record is done."),
        related([("NCR-2026-00143", "NCR", "Closed"), ("MRB-2026-00081", "MRB · Sort / 100% inspect", "Completed"),
                 ("SCAR-2026-00024", "SCAR · ABC Precision Components", "Manufacturer Review"), ("CAPA-2026-00031", "CAPA", "Implementation"),
                 ("HOLD-2026-00057", "Hold · RM48-9817", "Active")]),
        assistant("RM-1042 shafts from ABC Precision were 0.28 mm oversize. 25 units rejected, 40 shipped to one customer, root cause traced to tool wear at the supplier.",
                  "<strong>Next step.</strong> Send a reminder to Mark Stevens: the SCAR response is due in 3 days."),
    ])
    return workspace(
        title="Quality Event Workspace", active="Quality Events", back=("Quality Events", "qe-list.html"), kind="Quality Event",
        number="QE-2026-00187", pills=status("Investigation") + severity("High") + HOLD, subtitle="RM-1042 shafts oversize at incoming inspection",
        primary=("Verification", "check", "Available when the SCAR and CAPA are done"),
        actions=[("Edit", "pencil-simple"), ("Assign", "user"), ("Add Action", "plus")],
        more="Trace Lot, Open NCR (Create NCR until one exists), Request MRB, Create SCAR, Open CAPA, Place Hold, Action Required, Close Event (disabled until readiness passes), Export PDF, Copy Link",
        submit=("Submit Quality Event", "check"),
        rules=[(True, "Problem title and description"), (True, "Event type, source and site"),
               (False, "Lot required for lot-controlled material"), (False, "Critical severity needs an impact explanation")],
        key_fields=[("Material", "RM-1042 · Stainless steel shaft"), ("Lot", "RM48-9817 " + HOLD + " · supplier lot SUP-84721"),
                    ("Supplier", "ABC Precision Components"), ("Owner", "Maria Lopez"), ("Detected", num("08/25/2026")),
                    ("Source", "Supplier"), ("Due date", num("09/01/2026")), ("Age", "21 days")],
        lifecycle=QE_STATUSES, current=4,
        alert="<strong>1 action is overdue.</strong> Return 25 rejected units to supplier (MRB-2026-00081) was due 09/12/2026.",
        tabs=[("overview", "Overview", "", overview), ("impact", "Impact", "", impact), ("containment", "Containment", "3", containment),
              ("actions", "Actions", "5", actions_html),
              ("activity", "Activity", "6", activity(events)),
              ("attachments", "Attachments", "3", attachments([("Inspection report RCPT-39471.pdf", "Inspection Report", "Sarah Mitchell"),
                                                                ("Photo – gauge reading.jpg", "Defect Photo", "Sarah Mitchell"),
                                                                ("Customer notice Apex.pdf", "Document", "Maria Lopez")]))],
        side=side, date=M.AS_OF["qe"])


# ======================================================================
# Complete MRB popup (opened by Disposition Approved)
# ======================================================================
MRB_TOGGLE = ('<button type="button" class="btn" onclick="document.getElementById(\'complete-popup\').hidden=false">'
              'Preview Complete MRB popup</button>')


def complete_popup():
    shut = "document.getElementById('complete-popup').hidden=true"

    def entry(label, control, req=True):
        star = ' <span class="req">*</span>' if req else ""
        return f'<div class="app-field app-field-stack"><span class="app-label">{label}{star}</span>{control}</div>'

    return ('<div id="complete-popup" hidden style="position:fixed;inset:0;z-index:20;background:rgba(0,0,0,.45);overflow:auto;padding:40px 16px">'
            '<div role="dialog" aria-label="Complete MRB" class="app-card app-card-lg app-stack" style="max-width:520px;margin:0 auto">'
            '<h3 class="app-card-title">Complete MRB</h3>'
            '<p class="mock-note" style="margin:0">Opens from Disposition Approved, once every approval is in and the dispositions total the quantity on hold.</p>'
            + entry("Special instructions", ta("Check every unit with the 10.00 ± 0.20 mm go / no-go gauge."), req=False)
            + entry("Responsible person", sel("Maria Lopez", M.USERS))
            + entry("Due date", inp("08/29/2026"))
            + '<p class="app-label" style="margin:0">Save creates an Action on the MRB for the responsible person, saves the special instructions and completes the MRB.</p>'
            f'<div class="app-actions"><button type="button" class="btn" onclick="{shut}">{ic("x")}Cancel</button>'
            f'<button type="button" class="btn btn-primary" onclick="{shut}">{ic("floppy-disk")}Save</button></div></div></div>')


# ======================================================================
# MRB workspace (08/28/2026, under review)
# ======================================================================
def mrb_workspace():
    summary = card("Summary", grid(4, field("Part", "RM-1042 · Stainless steel shaft"), field("Lot", "RM48-9817 " + HOLD),
                                    field("Severity", severity("High")), field("Quantity on hold", num("160")),
                                    field("Defect", "Outside diameter high (DIM-02)"), field("Inventory location", "QA-01, FG-WH-A12"),
                                    field("Customer exposure", "1 customer · 40 units shipped")))
    evid = card("Evidence", grid(2, '<div class="app-panel app-panel-info"><div class="app-label">Specification</div><div class="app-value-lg app-num">Ø 10.00 mm ± 0.20</div></div>',
                                 '<div class="app-panel app-panel-danger"><div class="app-label">Inspection measurement</div><div class="app-value-lg app-num">Ø 10.48 mm</div></div>')
                + grid(2, field("NCR", link("NCR-2026-00143", "ncr-workspace.html") + " · shaft diameter out of tolerance"),
                       field("Trace impact", "80 consumed · 40 shipped · 1 customer")),
                card_btn("Open Lot Trace", "tree-structure"))
    def dispo(kind, qty, comment):
        return (f'<span class="view-only">{kind}</span><span class="edit-only">{sel(kind, M.DISPOSITIONS)}</span>',
                f'<span class="view-only app-num">{qty}</span><span class="edit-only">{inp(qty)}</span>', "Maria Lopez", num("08/27/2026"),
                f'<span class="view-only">{comment}</span><span class="edit-only">{inp(comment)}</span>')
    lines = card("Dispositions", table(["Disposition type", "Quantity", "Disposition by", "Disposition date", "Comments"],
                 [dispo("Sort / 100% Inspect", "135", "Units in tolerance are released"),
                  dispo("Return to Vendor", "25", "Rejects go back against PO-448712")])
                 + '<p class="app-label" style="margin:0">Total <strong class="app-num">160 of 160</strong> held. Rejects from a sort are their own row.</p>',
                 card_btn("Add Disposition", "plus"))
    proposal = card("Proposed disposition",
                    grid(4, field("Proposed disposition", "Sort / 100% Inspect", sel("Sort / 100% Inspect", M.DISPOSITIONS), req=True),
                         field("Proposed by", "Maria Lopez, 08/27/2026"), field("Quantity", num("160")),
                         field("Estimated cost", num("$1,840"), inp("1840")))
                    + grid(2, field("Meeting date", num("08/28/2026"), inp("08/28/2026")), field("Due date", num("08/29/2026"), inp("08/29/2026")))
                    + text_field("Instructions", "Check every unit with the 10.00 ± 0.20 mm go / no-go gauge. Release units in tolerance; tag rejects red and return them to ABC Precision Components against PO-448712.", req=True)
                    + text_field("Engineering rationale", "Oversize units can’t be reworked to size. Sorting saves the in-tolerance units and keeps Line 3 supplied."))
    approvers = [("Maria Lopez", "Quality", "Pending", "", "You"),
                 ("David Kim", "Engineering", "Approved", "08/28/2026 10:12", "Fit is unaffected inside tolerance; sort is fine."),
                 ("Robert Chen", "Operations", "Information Requested", "08/28/2026 11:40", "How many sort hours do we need on second shift?"),
                 ("Kevin Jones", "Quality", "Pending", "", "")]
    rows = []
    for who, role, st, when, note in approvers:
        rows.append(f'<div class="app-list-row"><span style="flex:1"><strong>{who}</strong> · <span class="app-label">{role}</span>'
                    + (f'<br><span class="app-label">{note}</span>' if note else "") + "</span>"
                    + (f'<span class="app-label app-num">{when}</span>' if when else "") + status(st) + "</div>")
    approvals = card("Member decisions", '<div class="app-list-stack">' + "".join(rows) + "</div>"
                     + f"""<div class="app-panel app-stack view-only" style="gap:8px"><strong>Your decision</strong>
<textarea class="mock-input" rows="2" placeholder="Comment (required to reject or request information)"></textarea>
<span class="app-row"><button class="btn btn-primary">{ic("check")}Approve</button><button class="btn">{ic("x")}Reject</button><button class="btn">{ic("chat-text")}Request Information</button></span></div>""", card_btn("Add Approver", "plus"))
    overview = summary + evid + proposal + lines
    mrb_actions = card("Actions", table(["Action", "Owner", "Due", "Status"],
                       [("Sort RM48-9817 with go / no-go gauge", "Kevin Jones", num("09/05/2026"), status("Not Started"))]), card_btn("Add Action", "plus"))
    events = [("08/27/2026 14:10", "Maria Lopez", "requested this MRB from NCR-2026-00143"),
              ("08/27/2026 14:22", "Maria Lopez", "proposed Sort / 100% Inspect for 160 units"),
              ("08/28/2026 08:30", "Maria Lopez", "submitted the MRB for disposition approval"),
              ("08/28/2026 10:12", "David Kim", "approved"),
              ("08/28/2026 11:40", "Robert Chen", "requested information: sort hours on second shift")]
    side = "".join([
        readiness("Completion readiness", [(True, "At least one disposition recorded"), (True, "Dispositions total the quantity on hold", "160 of 160"),
                                           (False, "Approvals", "1 of 4 in · information requested by Robert Chen"), (False, "Disposition actions completed or verified")],
                  "Disposition Approved needs every approval (BR-007) and a disposition total equal to the quantity on hold. It opens the Complete MRB popup."),
        related([("NCR-2026-00143", "NCR", "Containment"), ("QE-2026-00187", "Quality Event", "Contained"),
                 ("HOLD-2026-00057", "Hold · RM48-9817", "Active"), ("HOLD-2026-00058", "Hold · FG-50022", "Active")]),
        assistant("160 held shafts are 0.28 mm oversize at worst. The proposal sorts them all and returns rejects to the supplier.",
                  "<strong>Past decisions.</strong> 2 earlier MRBs on RM-1042 chose Sort / 100% Inspect; rejects averaged 14%."),
    ])
    return workspace(
        title="MRB Review &amp; Disposition", active="MRB", back=("MRB", "mrb-list.html"), kind="MRB",
        number="MRB-2026-00081", pills=status("Disposition Approval") + severity("High"), subtitle="Disposition for 160 held RM-1042 shafts",
        primary=("Disposition Approved", "check", "Waiting on 3 of 4 approvers"),
        actions=[("Edit", "pencil-simple"), ("Open NCR", "file-x"), ("Trace Lot", "arrow-right")],
        more="Not Approved (back to Under Review, comment required), Add Action, Add Comment, Send Reminder, Export PDF, Copy Link",
        submit=("Begin Review", "arrow-right"),
        rules=[(True, "NCR linked"), (True, "Proposed disposition and instructions"), (False, "At least one approver added"),
               (False, "Use As Is and Deviation need justification; Rework needs instructions; Scrap needs a quantity")],
        key_fields=[("NCR", link("NCR-2026-00143", "ncr-workspace.html")), ("Quality Event", link("QE-2026-00187", "qe-workspace.html")),
                    ("Material", "RM-1042 · Stainless steel shaft"), ("Quantity on hold", num("160")), ("Owner", "Maria Lopez"),
                    ("Meeting date", num("08/28/2026")), ("Due date", num("08/29/2026")), ("Proposed disposition", "Sort / 100% Inspect")],
        lifecycle=MRB_STATUSES, current=2, alert="",
        tabs=[("overview", "Overview", "", overview), ("approvals", "Approvals", "4", approvals), ("actions", "Actions", "1", mrb_actions),
              ("activity", "Activity", "5", activity(events)),
              ("attachments", "Attachments", "2", attachments([("Sort plan.pdf", "Document", "Maria Lopez"),
                                                                ("Shaft measurements.xlsx", "Test Result", "Sarah Mitchell")]))],
        side=side, date=M.AS_OF["mrb"], mockbar=MRB_TOGGLE, popup=complete_popup())


# ======================================================================
# CAPA Close popup (there is no Close tab)
# ======================================================================
CLOSE_TOGGLE = ('<button type="button" class="btn" onclick="document.getElementById(\'close-popup\').hidden=false">'
                'Preview Close popup</button>')


def close_popup():
    shut = "document.getElementById('close-popup').hidden=true"
    checks = ["Problem statement, business impact and scope are filled in", "Root cause, escape point and investigation summary confirmed",
              "Corrective actions verified", "At least one effectiveness criterion defined and measured", "Effectiveness result is Effective"]
    return (f'<div id="close-popup" hidden style="position:fixed;inset:0;z-index:20;background:rgba(0,0,0,.45);overflow:auto;padding:40px 16px">'
            f'<div role="dialog" aria-label="Close CAPA" class="app-card app-card-lg app-stack" style="max-width:520px;margin:0 auto">'
            f'<h3 class="app-card-title">Close CAPA</h3>'
            '<p class="mock-note" style="margin:0">Shown as it opens once every closure readiness item is met.</p>'
            '<div class="app-list-stack">' + "".join(ready(True, c) for c in checks) + "</div>"
            '<div class="app-field app-field-stack"><span class="app-label">Closure summary <span class="req">*</span></span>'
            '<textarea class="mock-input" rows="3"></textarea><span class="app-label">Saved as a Comment on the CAPA.</span></div>'
            + grid(2, field("Closed by", "Maria Lopez"), field("Closed on", num(M.TODAY)))
            + f'<div class="app-actions"><button type="button" class="btn" onclick="{shut}">{ic("x")}Cancel</button>'
              f'<button type="button" class="btn btn-primary" onclick="{shut}">{ic("check")}Close CAPA</button></div></div></div>')


# ======================================================================
# CAPA workspace (09/15/2026, implementation)
# ======================================================================
def capa_workspace():
    overview = "".join([
        card("Problem",
             grid(2, field("Title", None, inp("Stop tool-wear drift on RM-1042 at ABC Precision Components"), req=True),
                  field("Description", None, inp("Repeat oversize defect on supplier turned shafts")))
             + text_field("Problem statement", "RM-1042 shafts from ABC Precision Components arrived 0.28 mm oversize (lot SUP-84721). A similar NCR on the same part in 03/2025 makes this a repeat.", req=True)
             + grid(2, text_field("Scope", "RM-1042 and the other turned parts ABC Precision makes on lathe L-4 (RM-1043, RM-1050)."),
                    text_field("Business impact", "40 units shipped to a customer, 25 rejected, 6 hours of line downtime on Line 3."))),
        card("Classification",
             grid(4, field("Category", "Corrective", sel("Corrective", M.CAPA_CATEGORIES), req=True),
                  field("Source", "NCR"), field("Priority", pill("High", "warning"), sel("High", M.PRIORITY)),
                  field("Severity", severity("High"), sel("High", M.SEVERITY)),
                  field("Department", "Supplier Quality", sel("Supplier Quality", M.DEPARTMENTS)),
                  field("Owner", None, sel("Maria Lopez", M.USERS)), field("Target completion", None, inp(M.CAPA_31_DUE)),
                  field("Review period", "60 days", inp("60")), field("Created by", "Maria Lopez"), field("Created", num("09/02/2026")))),
        card("Scope",
             grid(4, field("Part / material", "RM-1042"), field("Supplier", "ABC Precision Components"), field("Supplier lot", "SUP-84721"),
                  field("Internal lot", "RM48-9817"), field("Work order", "WO-875443"), field("Finished goods impacted", "FG-50021, FG-50022"),
                  field("Affected quantity", num("200")), field("Shipped quantity", num("40")))
             + '<p class="app-label" style="margin:0">Read-only, from the linked Quality Event.</p>'),
        evidence(),
        card("Corrective action progress",
             grid(4, *[field(l, f'<span class="app-value-lg app-num">{v}</span>') for l, v in
                       [("Actions", "4"), ("Verified", "2"), ("Awaiting verification", "1"), ("In progress", "1")]])),
    ])
    whys = ["Why were the shafts oversize? The cutting tool on lathe L-4 was worn.",
            "Why was the tool worn? It wasn’t changed at its rated life of 400 parts.",
            "Why wasn’t it changed? Tool life was tracked by hand on a paper log.",
            "Why by hand? Lathe L-4 has no tool-life counter.",
            "Why no counter? The supplier’s control plan doesn’t require one for turned parts."]
    root = card("Root cause",
             grid(2, field("Root cause category", "Supplier", sel("Supplier", M.ROOT_CAUSE_CATEGORIES), req=True),
                  field("Analysis method", "5 Whys", sel("5 Whys", M.ANALYSIS_METHODS)))
             + text_field("Statement", "The supplier tracked cutting-tool life by hand, so tool wear on lathe L-4 went unnoticed and the diameter drifted oversize.", req=True)
             + text_field("Escape point", "Final inspection at the supplier sampled 1 part in 50, too few to catch the drift.", req=True)
             + text_field("Investigation summary", "Supplier data for lot SUP-84721 shows diameter rising across the run with no tool change logged.", req=True)
             + '<p class="app-label" style="margin:0">' + pill("Confirmed", "success") + ' by Maria Lopez, 09/09/2026</p>') + card("5 Whys", '<div class="app-list-stack">' + "".join(
        f'<div class="app-list-row"><span class="app-pill app-pill-info">{i}</span><span class="app-text" style="flex:1">{escape(w)}</span></div>'
        for i, w in enumerate(whys, 1)) + "</div>", card_btn("Add Why", "plus"))
    t = M.TOOL_LIFE
    acts = [("ACT-2026-00131", t["text"], t["owner"] + " (supplier)", "High", t["due"], t["status"], t["completed"], t["verified"]),
            ("ACT-2026-00132", "Update control plan: change tool every 400 parts", "Mark Stevens (supplier)", "High", "09/10/2026", "Verified", "09/10/2026", "Sarah Mitchell, 09/12/2026"),
            ("ACT-2026-00133", "Raise final inspection sampling to 1 in 10 for OD", "Mark Stevens (supplier)", "Medium", "09/14/2026", "Completed", "09/14/2026", ""),
            ("ACT-2026-00134", "Exclude RM-1042 from skip-lot for the next 3 lots", "Sarah Mitchell", "Medium", "09/20/2026", "In Progress", "", "")]
    actions_html = card("Actions", table(["ID", "Action", "Owner", "Priority", "Due", "Status", "Completed", "Verified", ""],
                        [(link(i), a, o, pill(pr, "warning") if pr == "High" else pr, num(d), status(st), num(c), v, more_link()) for i, a, o, pr, d, st, c, v in acts]),
                        card_btn("Add Action", "plus"))
    radios = "".join(f'<label class="app-check"><input type="radio" name="eff"> {r}</label>' for r in M.RESULTS)
    effect = card("Effectiveness review",
                  grid(4, field("Review period", "60 days", inp("60")), field("Effectiveness verified date", "", inp("mm/dd/yyyy")),
                       field("Effectiveness reviewer", "Kevin Jones", sel("Kevin Jones", M.USERS)),
                       field("Result", "Not set yet", radios))
                  + '<p class="app-label" style="margin:0">Review period starts when every action is verified. Close CAPA needs <strong>Effective</strong>; <strong>Not Effective</strong> moves the CAPA to Reopened, then back to Investigation.</p>')
    effect += card("Effectiveness criteria", table(["#", "Criterion", "Measurement method", "Baseline", "Result", "Target", "Status", "Comments", "Checked"],
                   [("1", "Dimensional NCRs on RM-1042", "NCR log, next 3 supplier lots", "2 in 6 months", "0", "0", status("Monitoring"), "1 of 3 lots received", "Kevin Jones " + num("09/14/2026")),
                    ("2", "OD Cpk at supplier final inspection", "Supplier SPC data", "0.82", "–", "≥ 1.33", status("Pending"), "", "")]),
                   card_btn("Add Criterion", "plus"))
    events = [("09/02/2026 08:45", "Maria Lopez", "created this CAPA from NCR-2026-00143 on the assistant’s suggestion"),
              ("09/09/2026 16:20", "Maria Lopez", "confirmed the root cause and escape point"),
              ("09/09/2026 16:25", "Maria Lopez", "created the action plan (Root Cause Identified → Action Plan)"),
              ("09/10/2026 09:00", "Kevin Jones", "completed the implementation review; moved to Implementation"),
              ("09/12/2026 15:30", "Sarah Mitchell", "verified 2 supplier actions with photos from ABC Precision")]
    side = "".join([
        readiness("Closure readiness", [(True, "Problem statement, business impact and scope are filled in"), (True, "Root cause, escape point and investigation summary confirmed"), (False, "Corrective actions verified", "2 of 4"),
                                        (False, "Effectiveness criteria measured", "1 of 2 being monitored"), (False, "Effectiveness result is Effective")],
                  "Close CAPA opens the Close popup once every item is met (BR-008, BR-009)."),
        related([("QE-2026-00187", "Quality Event", "Investigation"), ("NCR-2026-00143", "NCR", "Closed"),
                 ("SCAR-2026-00024", "SCAR · ABC Precision Components", "Manufacturer Review"), ("NCR-2025-00412", "Similar NCR, 03/14/2025", "Closed")]),
        assistant("Repeat oversize defect on RM-1042, traced to manual tool-life tracking at the supplier. Two of four actions are verified.",
                  "<strong>Check the scope.</strong> RM-1043 and RM-1050 run on the same lathe; consider adding their next lots to the effectiveness check."),
    ])
    return workspace(
        title="CAPA Workspace", active="CAPA", back=("CAPA", "capa-list.html"), kind="CAPA",
        number="CAPA-2026-00031", pills=status("Implementation") + pill("High priority", "warning"), subtitle="Stop tool-wear drift on RM-1042 at ABC Precision Components",
        primary=("Start Effectiveness Review", "arrow-right", "Available when all 4 actions are verified"),
        actions=[("Edit", "pencil-simple"), ("Add Action", "plus"), ("Send Reminder", "bell")],
        more="Link Quality Event, Find Similar Events, Export PDF, Copy Link",
        submit=("Begin Investigation", "arrow-right"),
        rules=[(True, "Quality Event picked (required)"), (True, "Title and problem statement"), (False, "Category, priority and department"),
               (False, "Owner and target completion date")],
        key_fields=[("Quality Event", link("QE-2026-00187", "qe-workspace.html")), ("NCR", link("NCR-2026-00143", "ncr-workspace.html")),
                    ("SCAR", link("SCAR-2026-00024", "scar-workspace.html")), ("Supplier", "ABC Precision Components"), ("Owner", "Maria Lopez"),
                    ("Opened", num("09/02/2026")), ("Target completion", num(M.CAPA_31_DUE)), ("Source", "NCR")],
        lifecycle=CAPA_STATUSES, current=4, alert="",
        tabs=[("overview", "Overview", "", overview), ("root", "Root cause", "", root), ("actions", "Actions", "4", actions_html),
              ("effectiveness", "Effectiveness", "", effect), ("activity", "Activity", "5", activity(events)),
              ("attachments", "Attachments", "2", attachments([("Tool-life counter photo.jpg", "Defect Photo", "Mark Stevens"),
                                                                ("Control plan rev F.pdf", "Document", "Mark Stevens")]))],
        side=side, date=M.AS_OF["capa"], mockbar=CLOSE_TOGGLE, popup=close_popup(), edit_note="Edit mode: the Overview, Root Cause and Effectiveness cards switch to inputs in place, under one Save. All tabs stay available; Actions, Activity and Attachments don’t change. Status doesn’t change on Save: the workflow buttons move it and check the gates.")


# ======================================================================
# Home dashboard and sign-in
# ======================================================================
MODULES = [("warning", "Quality Events", "Record an issue in about a minute and follow it to closure.", "12 open", "qe-list.html"),
           ("file-x", "NCR &amp; MRB", "Document nonconformances, contain them and decide the disposition.", "14 NCRs · 5 MRBs", "ncr-list.html"),
           ("shield-check", "CAPA &amp; SCAR", "Find root causes, fix them with suppliers and check the fix worked.", "7 CAPAs · 4 SCARs", "capa-list.html"),
           ("tree-structure", "Lot Trace", "See where a lot came from, where it went and who received it.", "4 lots on hold", "lot-trace.html")]


def module_cards():
    return "".join(f"""<a class="app-card app-card-sm app-stack" href="{href}"><span class="app-icon-badge">{ic(icon)}</span>
<span class="app-card-title">{title}</span><span class="app-label" style="font-size:13px">{desc}</span><span class="app-label app-num">{count}</span></a>"""
                   for icon, title, desc, count, href in MODULES)


def home():
    counts = [("Open events", "12"), ("Contained", "4"), ("Awaiting approval", "3"), ("Overdue actions", "2")]
    count_html = "".join(f'<div class="app-kpi"><span class="app-kpi-label">{l}</span><span class="app-kpi-value app-num">{v}</span></div>' for l, v in counts)
    mine = [("Approve", link("MRB-2026-00084"), "Disposition for CS22-4410 castings", "09/17/2026", "Pending"),
            ("Review", link("SCAR-2026-00024", "scar-workspace.html"), "8D response from ABC Precision Components", "09/18/2026", "Manufacturer Review"),
            ("Verify", link("CAPA-2026-00031", "capa-workspace.html"), "Raise final inspection sampling to 1 in 10", "09/16/2026", "Completed"),
            ("Follow up", link("MRB-2026-00081", "mrb-workspace.html"), "Return 25 rejected units to supplier", "09/12/2026", "Overdue")]
    mine_html = card("My work", table(["", "Record", "What", "Due", "Status"],
                     [(f"<strong>{v}</strong>", r, w, num(d), status(s)) for v, r, w, d, s in mine]), card_btn("All my work", "list-checks"))
    recent = [("QE-2026-00192", "Cracked bracket weld on Line 3", "Submitted", "Medium", "Kevin Jones", "09/15/2026"),
              ("QE-2026-00191", "Customer complaint: loose fasteners", "Under Review", "High", "Maria Lopez", "09/14/2026"),
              ("QE-2026-00190", "Resin moisture above limit", "Contained", "Medium", "David Kim", "09/12/2026"),
              (link("QE-2026-00187", "qe-workspace.html"), "RM-1042 shafts oversize", "Investigation", "High", "Maria Lopez", "08/25/2026")]
    recent_html = card("Recent quality events", table(["Event", "Title", "Status", "Severity", "Owner", "Detected"],
                       [(e if e.startswith("<") else link(e), t, status(s), severity(v), o, num(d)) for e, t, s, v, o, d in recent]))
    attention = card("Needs attention", '<div class="app-list-stack">' + "".join([
        f'<div class="app-list-row"><span class="app-icon-warn">{ic("clock")}</span><span>2 actions overdue<br><span class="app-label">Oldest 3 days, on MRB-2026-00081</span></span></div>',
        f'<div class="app-list-row">{HOLD}<span>4 lots on hold<br><span class="app-label">RM48-9817, CS22-4410, RM20-5530, PL55-0790</span></span></div>',
        f'<div class="app-list-row">{pill("Critical", "danger")}<span>1 critical NCR<br><span class="app-label">NCR-2026-00137 · heat-treat certificate missing</span></span></div>',
        f'<div class="app-list-row">{pill("CUSTOMER", "warning")}<span>1 customer exposed<br><span class="app-label">Apex Industrial Systems · FG-50021</span></span></div>',
    ]) + "</div>")
    body = f"""<main class="app-page-wide app-stack" style="gap:16px">
<section class="app-hero">
<div class="app-stack" style="gap:6px;max-width:560px">
<span class="app-label">Tuesday, {M.TODAY}</span>
<h1 class="app-hero-title">Good morning, Maria. <span class="app-hero-accent">4 things need you today.</span></h1>
<span class="app-text">Contain quality issues fast, trace affected material and fix root causes, from one place.</span>
<span class="app-row" style="margin-top:6px"><button class="btn btn-primary">{ic("plus")}New Quality Event</button><button class="btn">{ic("tree-structure")}Open Lot Trace</button></span>
</div>
<div class="app-grid app-cols-2" style="min-width:300px">{count_html}</div>
</section>
<div class="app-grid app-cols-4">{module_cards()}</div>
<div class="app-split"><div class="app-split-main">{mine_html}{recent_html}</div><aside class="app-split-side">{attention}</aside></div>
</main>"""
    return shell("Home dashboard", "Home", body)


def sign_in():
    body = f"""<main class="app-grid app-cols-2" style="min-height:calc(100vh - 41px);gap:0">
<section class="app-hero" style="border-radius:0;align-content:center">
<div class="app-stack" style="gap:16px;max-width:520px;margin:0 auto">
<div class="app-row"><span class="mock-logo">KT2i</span><span class="app-label">Velocity Suite for Manufacturing</span></div>
<h1 class="app-hero-title" style="font-size:32px">Quality Event &amp; Corrective Action Management<br><span class="app-hero-accent">CAPA · SCAR · MRB · NCR · Lot Trace</span></h1>
<span class="app-text">Contain quality issues faster, trace affected material across lots and shipments, and fix root causes with your suppliers.</span>
<div class="app-grid app-cols-2">{''.join(f'<span class="app-row">{ic(i)}<span>{t}</span></span>' for i, t, _, _, _ in MODULES)}</div>
</div>
</section>
<section class="app-stack" style="justify-content:center;padding:32px">
<div class="app-card app-card-lg app-stack" style="max-width:400px;width:100%;margin:0 auto">
<h2 class="app-card-title" style="font-size:20px">Sign in</h2>
<span class="app-label" style="font-size:13px">Use your company account.</span>
<button class="btn btn-primary" style="justify-content:center">{ic("lock")}Continue with company sign-in</button>
<hr class="app-rule">
<div class="app-field app-field-stack"><span class="app-field-label">Email</span><input class="mock-input" placeholder="name@company.com"></div>
<div class="app-field app-field-stack"><span class="app-field-label">Password</span><input class="mock-input" type="password"></div>
<button class="btn" style="justify-content:center">Sign in with email</button>
<a class="app-link" href="home.html" style="font-size:13px">Mockup: go to the home dashboard</a>
</div>
</section>
</main>"""
    return page("Sign-in", body)


def build():
    out = DOCS / APP
    for name, fn in [("sign-in.html", sign_in), ("home.html", home), ("qe-workspace.html", qe_workspace),
                     ("qe-list.html", qe_list), ("ncr-list.html", ncr_list), ("ncr-workspace.html", ncr_workspace), ("mrb-list.html", mrb_list), ("capa-list.html", capa_list),
                     ("mrb-workspace.html", mrb_workspace), ("capa-workspace.html", capa_workspace)]:
        (out / name).write_text(fn(), encoding="utf-8")
        print(f"Wrote {out / name}")


if __name__ == "__main__":
    build()
