"""Builds the screens that were "Coming soon" in docs/quality-engineering/quality-event-capa/:

  qe-create.html          Create / Edit Quality Event (quick capture)
  lot-trace.html          Lot Trace & Impact Analysis
  scar-list.html          SCAR list
  scar-workspace.html     SCAR Workspace (View and Edit)
  supplier-portal.html    Supplier SCAR Response Portal
  my-actions.html         My Work (story 1392)
  admin.html              Administration & Configuration
  assistant.html          Quality Assistant panel
  agents.html             Quality agents (phase 4 preview)

It reuses the helpers in build_screens.py but writes only these files, so the screens that
build_screens.py also writes are left as they are. Edit this script, then run:
  python3 tools/build_screens_more.py
"""
from html import escape

import build_screens as b
from build_screens import (APP, DOCS, ROOT, HOLD, SCAR_STATUSES, QE_STATUSES, activity, assistant, attachments, card,
                           card_btn, field, grid, ic, inp, link, more_link, num, page, pill, readiness, related, sel,
                           severity, shell, status, steps, table, ta, text_field, workspace)

# ReviewStatus (SCAR 8D steps): Pending, Accepted, Rejected, Clarification Requested
b.VARIANT.update({"Accepted": "success", "Clarification Requested": "warning"})

PAGE_SCRIPT = b.SCRIPT  # tabs only; these pages have no View / Edit switch unless they add one


def kpi(label, value, note=""):
    n = f'<span class="app-kpi-note">{note}</span>' if note else ""
    return f'<div class="app-kpi"><span class="app-kpi-label">{label}</span><span class="app-kpi-value app-num">{value}</span>{n}</div>'


def page_header(title, desc, actions=""):
    return (f'<div class="app-page-header"><div class="app-row"><div><h1 style="margin:0;font-size:24px">{title}</h1>'
            f'<div class="app-label" style="font-size:13px">{desc}</div></div>'
            f'<div class="app-actions">{actions}</div></div></div>')


def tabs_bar(tabs):
    """tabs: (key, label, count). The first is open."""
    return '<div class="mock-tabs" role="tablist">' + "".join(
        f'<button role="tab" data-tab="{k}"{" class=" + chr(34) + "on" + chr(34) if i == 0 else ""}>{lbl}'
        + (f'<span class="count">{c}</span>' if c else "") + "</button>" for i, (k, lbl, c) in enumerate(tabs)) + "</div>"


def panel(key, html, first=False):
    return f'<div data-panel="{key}" class="app-stack"{"" if first else " hidden"}>{html}</div>'


def row_icons(open_href="#", draft=False):
    out = (f'<a class="app-icon-link" href="#" title="Related records" aria-label="Related records">{ic("link")}</a>'
           f'<a class="app-icon-link" href="{open_href}" title="Details" aria-label="Details">{ic("eye")}</a>')
    if draft:
        out += f'<a class="app-icon-link app-icon-link-danger" href="#" title="Delete (System Administrator, Draft only)" aria-label="Delete">{ic("trash")}</a>'
    return f'<td style="white-space:nowrap">{out}</td>'


def list_screen(*, title, active, heading, desc, new_label, kpis, statuses, extra_filters, headers, rows, count, search):
    """Same list template as build_screens.list_screen, with the current row actions: Details on every row,
    Delete only on Draft rows. kpis: (label, value). rows: lists of cell html; the first cell holds the record link."""
    kpi_html = "".join(f'<a class="app-kpi" href="#"><span class="app-kpi-label">{l}</span><span class="app-kpi-value app-num">{v}</span></a>'
                       for l, v in kpis)
    options = "".join(f"<option>{st}</option>" for st in statuses)
    filters = "".join('<select class="mock-input" style="width:auto">' + "".join(f"<option>{o}</option>" for o in opts) + "</select>"
                      for opts in extra_filters)
    head = "".join(f"<th>{h}</th>" for h in headers) + '<th><span class="app-label">Actions</span></th>'
    body_rows = []
    for r in rows:
        href = r[0].split(chr(34))[3] if "href" in r[0] else "#"
        draft = any(">Draft<" in c for c in r)
        body_rows.append(f'<tr><td class="app-num">{r[0]}</td>' + "".join(f"<td>{c}</td>" for c in r[1:]) + row_icons(href, draft) + "</tr>")
    body = f"""<main class="app-page-wide">
{page_header(heading, desc, f'<button class="btn">{ic("download-simple")}Export</button><button class="btn btn-primary">{ic("plus")}{new_label}</button>')}
<div class="app-stack">
<div class="app-grid app-cols-4">{kpi_html}</div>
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


def as_user(html, name, role, initials):
    return html.replace('<span class="mock-avatar">ML</span><span>Maria Lopez<small>Quality Engineer</small></span>',
                        f'<span class="mock-avatar">{initials}</span><span>{name}<small>{role}</small></span>')


# ======================================================================
# Create / Edit Quality Event
# ======================================================================
QE_CREATE_SCRIPT = """<script>
(function(){
  function setMode(m){
    document.body.classList.add('is-edit');
    document.body.classList.toggle('is-new', m==='new');
    document.querySelectorAll('.mock-toggle button').forEach(function(b){b.classList.toggle('on', b.dataset.mode===m)});
  }
  document.querySelectorAll('[data-mode]').forEach(function(b){b.addEventListener('click', function(){setMode(b.dataset.mode)})});
  var more=document.getElementById('more-details'), btn=document.getElementById('more-toggle');
  btn.addEventListener('click', function(){ more.hidden=!more.hidden; btn.firstChild.nextSibling.nodeValue = more.hidden ? 'Add risk, impact and assignment' : 'Hide risk, impact and assignment'; });
  setMode(/mode=edit/.test(location.search) ? 'edit' : 'new');
})();
</script>"""


def qe_create():
    def f(label, edit, req=False, span=1):
        return field(label, "", edit, req=req, span=span)

    def chk(label, on=False):
        return f'<label class="app-check"><input type="checkbox"{" checked" if on else ""}> {label}</label>'

    what = card("What happened", grid(3,
        f("Event type", sel("Nonconforming material", ["Nonconforming material", "Process deviation", "Customer complaint", "Equipment issue"]), True),
        f("Defect category", sel("Dimensional", ["Dimensional", "Material", "Surface", "Documentation"])),
        f("Source", sel("Incoming inspection", ["Incoming inspection", "In-process inspection", "Final inspection", "Customer complaint", "Supplier"]), True))
        + f("Problem title", inp("RM-1042 shafts oversize at incoming inspection"), True)
        + f("Problem description", ta("Shaft outside diameter measured at 10.48 mm against 10.00 ± 0.20 mm on 25 of 25 samples from supplier lot SUP-84721."), True))
    where = card("Where and when", grid(4,
        field("Detected at", "08/25/2026 09:05", None), field("Detected by", "Sarah Mitchell", None),
        f("Plant", sel("Plant B", ["Plant A", "Plant B"]), True),
        f("Location", sel("Receiving dock 2", ["Receiving dock 1", "Receiving dock 2", "Line 3"])))
        + '<p class="app-label new-only" style="margin:0">Detected at and detected by start as now and you; they are set by the system once the event is saved.</p>')
    material = card("Product and material", grid(3,
        f("Material", sel("RM-1042", ["RM-1042", "RM-1043"]), True),
        f("Internal lot", sel("RM48-9817", ["RM48-9817", "RM48-9818"]), True),
        f("Supplier lot", inp("SUP-84721")),
        field("Supplier", "ABC Precision Components", None), field("Work order", "WO-875443", None), field("Purchase order", "PO-448712", None))
        + '<p class="app-label" style="margin:0">Picking a lot fills the material, supplier and work order. Material and lot are required for product events (BR-003, BR-004).</p>')
    qty = card("Quantities", grid(3, f("Quantity inspected", inp("25")), f("Quantity failed", inp("25")), f("Quantity suspect", inp("200"))))
    immediate = card("Immediate actions", f("What was done at the time", ta("Lot RM48-9817 tagged and moved to quarantine QA-01. Line 3 told not to issue RM-1042 from this lot."))
                     + '<div class="app-row">' + chk("Quarantine material", True) + chk("Perform 100% inspection") + "</div>")
    more = f"""<div id="more-details" hidden class="app-stack">
{card("Risk", grid(4, f("Severity", sel("High", ["Low", "Medium", "High", "Critical"]), True), f("Probability", sel("Likely", ["Rare", "Possible", "Likely"])),
                    f("Detectability", sel("Detected at receipt", ["Detected at receipt", "Detected in process", "Detected by customer"])), field("Risk score", "–", None)))}
{card("Impact", grid(3, f("Customer impacted", '<span class="app-row">' + chk("Yes", True) + "</span>"), f("Safety impacted", '<span class="app-row">' + chk("Yes") + "</span>"),
                       f("Regulatory impacted", '<span class="app-row">' + chk("Yes") + "</span>"))
                 + f("Customer impact notes", ta("40 units shipped to Apex Industrial Systems on SH-48127.")))}
{card("Assignment", grid(2, f("Owner", sel("Maria Lopez", ["Maria Lopez", "Kevin Jones", "David Kim"])), f("Due date", inp("09/01/2026"))))}
</div>"""
    more_btn = (f'<button class="btn" id="more-toggle" type="button">{ic("caret-down")}Add risk, impact and assignment</button>')
    evidence = b.evidence().replace('class="new-only"', "")
    side_classify = card(ic("sparkle") + " Quality Assistant", """<p class="app-text" style="margin:0"><strong>Classification.</strong> From the description, this looks like:</p>
<div class="app-panel app-stack" style="gap:6px">
<span><span class="app-label">Event type</span> Nonconforming material</span>
<span><span class="app-label">Defect category</span> Dimensional</span>
<span><span class="app-label">Severity</span> High: customer exposure</span>
<span><span class="app-label">First actions</span> Quarantine the lot, place a hold, notify the customer</span>
<span class="app-row"><button class="btn">""" + ic("check") + """Accept</button><button class="btn">""" + ic("x") + """Dismiss</button></span></div>
<p class="app-label" style="margin:0">Suggestions only. Nothing changes until you accept.</p>""")
    side = (readiness("Validation rules", [(True, "Problem title and description (BR-002)"), (True, "Event type, source and plant"),
                                           (True, "Material and lot for product events (BR-003, BR-004)"),
                                           (False, "Critical severity needs an impact explanation")], "Ticks update as fields are filled in.")
            + side_classify)
    body = f"""<main class="app-page-wide">
<div class="app-page-header">
<a class="app-back" href="qe-list.html">{ic("caret-left")}Quality Events</a>
<div class="app-row" style="align-items:flex-start">
<div class="app-stack" style="gap:4px">
<div class="app-row new-only"><h1 style="margin:0;font-size:24px">New Quality Event</h1>{status("Draft")}</div>
<div class="app-row not-new"><h1 style="margin:0;font-size:24px">QE-2026-00187</h1>{status("Investigation")}{severity("High")}{HOLD}</div>
<div class="not-new" style="font-size:16px">RM-1042 shafts oversize at incoming inspection</div>
<div class="app-label new-only" style="font-size:13px">A basic event takes about a minute: what happened, which lot, what you did about it.</div>
</div>
<div class="app-actions new-only"><button class="btn">{ic("x")}Cancel</button><button class="btn">{ic("floppy-disk")}Save Draft</button><button class="btn btn-primary">{ic("check")}Submit Quality Event</button></div>
<div class="app-actions not-new"><button class="btn">{ic("x")}Cancel</button><button class="btn btn-primary">{ic("floppy-disk")}Save</button></div>
</div>
<div class="app-card app-card-sm new-only">{steps(QE_STATUSES, 0)}</div>
<div class="app-card app-card-sm not-new">{steps(QE_STATUSES, 4)}</div>
</div>
<div class="app-split">
<div class="app-split-main">
<p class="mock-note new-only" style="align-self:flex-start">New mode: the same screen as the Quality Event workspace with Id 0. Only the cards an inspector needs are open; risk, impact and assignment are one click away. CAPA, MRB and SCAR fields never appear here.</p>
<p class="mock-note not-new" style="align-self:flex-start">Edit mode: the workspace Overview, on one screen. Status isn’t an input; it moves with the workflow buttons.</p>
{what}{where}{material}{qty}{immediate}
<div>{more_btn}</div>
{more}
{evidence}
</div>
<aside class="app-split-side app-stack">{side}</aside>
</div>
</main>"""
    toggle = ('<span class="mock-toggle" role="group" aria-label="Mode"><button data-mode="new" class="on">New</button>'
              '<button data-mode="edit">Edit</button></span>')
    html = shell("Create / Edit Quality Event", "Quality Events", body, toggle, QE_CREATE_SCRIPT)
    return as_user(html, "Sarah Mitchell", "Quality Inspector", "SM")


# ======================================================================
# Lot Trace & Impact Analysis
# ======================================================================
def tnode(key, kind, ident, line, pills="", cls="", selected=False):
    sel_cls = " app-trace-node-selected" if selected else ""
    return (f'<button type="button" class="app-trace-node{(" " + cls) if cls else ""}{sel_cls}" data-node="{key}">'
            f'<span class="app-label">{kind}</span><strong class="app-num">{ident}</strong><span class="app-label">{line}</span>'
            + (f'<span class="app-row" style="gap:4px">{pills}</span>' if pills else "") + "</button>")


def tcol(*nodes, split=False):
    return f'<div class="app-trace-col{" app-trace-col-split" if split else ""}">' + "".join(nodes) + "</div>"


EVENT = pill("QE-2026-00187", "info")
SHIPPED = pill("SHIPPED", "warning")
CUSTOMER = pill("CUSTOMER", "warning")

N = {
    "sup": lambda s=False: tnode("sup", "Supplier lot", "SUP-84721", "ABC Precision Components · 200 units", EVENT, "", s),
    "rcpt": lambda s=False: tnode("rcpt", "Receipt", "RCPT-39471", "PO-448712 · 200 received", "", "", s),
    "rm": lambda s=False: tnode("rm", "Internal lot", "RM48-9817", "120 on hold · 80 consumed", HOLD, "app-trace-node-hold", s),
    "wo": lambda s=False: tnode("wo", "Work order", "WO-875443", "80 consumed · Line 3", "", "", s),
    "fg1": lambda s=False: tnode("fg1", "Finished goods", "FG-50021", "40 units · shipped", SHIPPED, "app-trace-node-exposed", s),
    "fg2": lambda s=False: tnode("fg2", "Finished goods", "FG-50022", "40 units · FG-WH-A12", pill("Released", "success"), "app-trace-node-clear", s),
    "ship": lambda s=False: tnode("ship", "Shipment", "SH-48127", "Apex Industrial Systems", SHIPPED + CUSTOMER, "app-trace-node-exposed", s),
    "po": lambda s=False: tnode("po", "Purchase order", "PO-448712", "ABC Precision Components", "", "", s),
}
GAP = '<div class="app-trace-node app-trace-node-gap" aria-hidden="true"><span class="app-label">.</span><strong>.</strong><span class="app-label">.</span></div>'


def detail(key, title, pills, fields, extra=""):
    cols = "".join(field(l, v) for l, v in fields)
    return (f'<div data-detail="{key}"{"" if key == "rm" else " hidden"} class="app-stack">'
            + card(title, f'<div class="app-row">{pills}</div>' + grid(2, *[field(l, v) for l, v in fields]) + extra) + "</div>")


TRACE_SCRIPT = PAGE_SCRIPT[:-len("</script>")] + """
(function(){
  function pick(k){
    document.querySelectorAll('[data-node]').forEach(function(n){n.classList.toggle('app-trace-node-selected', n.dataset.node===k)});
    document.querySelectorAll('[data-detail]').forEach(function(d){d.hidden = d.dataset.detail!==k});
  }
  document.querySelectorAll('[data-node]').forEach(function(n){n.addEventListener('click', function(){pick(n.dataset.node)})});
  pick('rm');
})();
</script>"""


def lot_trace():
    forward = ('<div class="app-trace">' + tcol(N["sup"]()) + tcol(N["rcpt"]()) + tcol(N["rm"](True)) + tcol(N["wo"]())
               + tcol(N["fg1"](), N["fg2"](), split=True) + tcol(N["ship"](), GAP) + "</div>")
    backward = ('<div class="app-trace">' + tcol(N["fg2"]()) + tcol(N["wo"]()) + tcol(N["rm"]()) + tcol(N["rcpt"]())
                + tcol(N["sup"]()) + tcol(N["po"]()) + "</div>")
    where_used = card("Where used", table(["Object type", "Identifier", "Quantity", "Current status", "Location / customer", "Quality status"],
        [("Work order", link("WO-875443"), num("80"), "Complete", "Line 3", ""),
         ("Finished goods lot", "FG-50022", num("40"), "In inventory", "FG-WH-A12", status("Released")),
         ("Finished goods lot", "FG-50021", num("40"), "Shipped", "SH-48127", SHIPPED),
         ("Shipment", "SH-48127", num("40"), "Delivered", "Apex Industrial Systems", CUSTOMER)]))
    legend = ('<div class="app-trace-legend"><span class="app-label">Quality overlay</span>' + EVENT + " " + HOLD + " " + SHIPPED + " " + CUSTOMER
              + '<span class="app-label">Click a node for its details.</span></div>')
    graph = card("Genealogy", tabs_bar([("fwd", "Forward trace", ""), ("bwd", "Backward trace", ""), ("used", "Where used", "")])
                 + panel("fwd", '<p class="app-label" style="margin:0">Where did this material go? Supplier lot → receipt → internal lot → work orders → finished goods → shipments → customers.</p>' + forward, True)
                 + panel("bwd", '<p class="app-label" style="margin:0">Where did FG-50022 come from? Finished lot → work order → component and raw-material lots → supplier lot → purchase order.</p>' + backward)
                 + panel("used", where_used) + legend)
    kpis = grid(4, kpi("Potentially affected", "200", "Whole supplier lot SUP-84721"), kpi("Known defective", "25", "Failed incoming inspection"),
                kpi("Already shipped", "40", "SH-48127"), kpi("Customers exposed", "1", "Apex Industrial Systems"))
    qty_rows = [("Original (received)", "200", "RCPT-39471", ""), ("Available", "120", "Receiving quarantine QA-01", HOLD), ("Held", "120", "HOLD-2026-00057", HOLD),
                ("Consumed", "80", "WO-875443", ""), ("In production", "0", "", ""), ("WIP", "0", "", ""),
                ("Finished goods", "80", "40 in FG-WH-A12, 40 shipped", ""), ("Shipped", "40", "SH-48127 to Apex Industrial Systems", SHIPPED),
                ("Scrapped", "0", "", ""), ("Reworked", "0", "", "")]
    impact = card("Impact on lot RM48-9817", kpis + '<p class="app-label" style="margin:0">Known defective units are confirmed bad. Potentially affected units may be, and need checking.</p>'
                  + table(["Quantity", "Units", "Where", "Quality status"], [(a, num(q), w, s) for a, q, w, s in qty_rows]))
    details = "".join([
        detail("sup", "Supplier lot SUP-84721", EVENT, [("Supplier", "ABC Precision Components"), ("Shipped", num("200")), ("Known defective", num("25")), ("Open event", link("QE-2026-00187", "qe-workspace.html"))]),
        detail("rcpt", "Receipt RCPT-39471", "", [("Purchase order", link("PO-448712")), ("Received", num("200")), ("Inspected", num("25")), ("Failed", num("25"))]),
        detail("rm", "Internal lot RM48-9817", HOLD + EVENT, [("Material", "RM-1042 · Stainless steel shaft"), ("Original", num("200")), ("Available", num("120")), ("Consumed", num("80")),
               ("Location", "QA-01"), ("Hold", link("HOLD-2026-00057"))],
               f'<span class="app-actions"><button class="btn">{ic("eye")}Open Quality Event</button><button class="btn">{ic("pause-circle")}Open Hold</button></span>'),
        detail("wo", "Work order WO-875443", "", [("Consumed from RM48-9817", num("80")), ("Produced", "FG-50021 (40), FG-50022 (40)"), ("Line", "Line 3")]),
        detail("fg1", "Finished goods FG-50021", SHIPPED, [("Quantity", num("40")), ("Shipment", link("SH-48127")), ("Customer", "Apex Industrial Systems"), ("Notice", "Sent 08/27/2026")],
               f'<div class="app-alert-warning">{ic("warning")}<span>Already shipped, so a hold can’t be placed. A customer-impact assessment is needed instead.</span></div>'),
        detail("fg2", "Finished goods FG-50022", pill("Released", "success"), [("Quantity", num("40")), ("Location", "FG-WH-A12"), ("Hold", link("HOLD-2026-00058")), ("Released", "After the MRB sort")]),
        detail("ship", "Shipment SH-48127", SHIPPED + CUSTOMER, [("Customer", "Apex Industrial Systems"), ("Quantity", num("40")), ("Lot", "FG-50021"), ("Customer notice", "Sent 08/27/2026")]),
        detail("po", "Purchase order PO-448712", "", [("Supplier", "ABC Precision Components"), ("Receipt", link("RCPT-39471"))]),
    ])
    search = (f'<div class="app-card app-card-sm app-row"><select class="mock-input" style="width:auto"><option>Lot</option><option>Serial number</option><option>Work order</option><option>Material</option></select>'
              f'<input class="mock-input" style="flex:1 1 260px;width:auto" value="RM48-9817" placeholder="Lot, serial number, work order or material">'
              f'<button class="btn btn-primary">{ic("magnifying-glass")}Trace</button></div>')
    side_actions = card("Actions", f'<span class="app-actions" style="flex-wrap:wrap"><button class="btn">{ic("pause-circle")}Place Hold</button>'
                        f'<button class="btn">{ic("warning")}Create Quality Event</button></span>')
    body = f"""<main class="app-page-wide">
{page_header("Lot Trace &amp; Impact Analysis", "Where a lot came from, where it went and who received it", f'<button class="btn">{ic("download-simple")}Export</button>')}
<div class="app-stack">
{search}
<div class="app-card app-card-sm">{grid(4, field("Lot", "RM48-9817 " + HOLD), field("Material", "RM-1042 · Stainless steel shaft"), field("Supplier", "ABC Precision Components · SUP-84721"), field("Opened from", link("NCR-2026-00143", "ncr-workspace.html")))}</div>
<div class="app-split">
<div class="app-split-main">{graph}{impact}</div>
<aside class="app-split-side app-stack">{details}{side_actions}</aside>
</div>
</div>
</main>"""
    return shell("Lot Trace & Impact Analysis", "Lot Trace", body, "", TRACE_SCRIPT)


# ======================================================================
# SCAR list and workspace
# ======================================================================
def scar_list():
    rows = [
        [link("SCAR-2026-00027"), b.titled("Fastener torque loss at customer", "From QE-2026-00191"), status("Draft"), severity("Medium"), "Summit Fasteners", "David Kim", num("–"), num("–")],
        [link("SCAR-2026-00026") + b.overdue(True), b.titled("Heat-treat certificates missing", "From NCR-2026-00137"), status("Supplier Response"), severity("Critical"), "Keystone Alloys", "Maria Lopez", num("09/08/2026"), num("08/29/2026")],
        [link("SCAR-2026-00025"), b.titled("Seal hardness below specification", "From NCR-2026-00139"), status("Issued"), severity("High"), "Delta Polymer Supply", "David Kim", num("09/30/2026"), num("09/10/2026")],
        [link("SCAR-2026-00024", "scar-workspace.html"), b.titled("Shaft diameter out of tolerance", "From NCR-2026-00143"), status("Manufacturer Review"), severity("High"), "ABC Precision Components", "Maria Lopez", num("09/18/2026"), num("09/01/2026")],
        [link("SCAR-2026-00019"), b.titled("Wrong resin grade received", "From NCR-2026-00131"), status("Closed"), severity("Medium"), "Delta Polymer Supply", "Kevin Jones", num("08/14/2026"), num("07/30/2026")],
    ]
    return list_screen(
        title="SCAR list", active="SCAR", heading="Supplier Corrective Action Requests", new_label="New SCAR",
        desc="What suppliers have been asked to fix, and where each 8D response stands",
        kpis=[("Open SCARs", "4"), ("Waiting on supplier", "2"), ("In manufacturer review", "1"), ("Past due", "1")],
        statuses=SCAR_STATUSES, extra_filters=[["Any severity", "Low", "Medium", "High", "Critical"],
                                               ["Any supplier", "ABC Precision Components", "Delta Polymer Supply", "Keystone Alloys", "Summit Fasteners"], ["Any owner", "Me"]],
        headers=["SCAR", "Problem · started from", "Status", "Severity", "Supplier", "Owner", "Response due", "Issued"],
        rows=rows, count="Showing 1–5 of 5 SCARs", search="Search SCAR number, problem, supplier or linked record")


EIGHT_D = [
    ("D1", "Team", "Mark Stevens (supplier quality), the lathe L-4 cell lead, a process engineer and a maintenance technician.", "09/03/2026", "Accepted", ""),
    ("D2", "Problem", "Turned shafts RM-1042 from lot SUP-84721 measured 10.48 mm against 10.00 ± 0.20 mm. All 200 parts in the lot were shipped on RCPT-39471.", "09/03/2026", "Accepted", ""),
    ("D3", "Interim containment", "Remaining stock of the lot at ABC Precision was checked. The next two lots are 100% inspected on outside diameter before shipment.", "09/03/2026", "Accepted", "Accepted. Please send the inspection records for the next two lots."),
    ("D4", "Root cause and escape point", "Root cause: cutting-tool life was tracked by hand on a paper log, so the tool on lathe L-4 ran past its 400-part rated life. Escape point: final inspection sampled 1 part in 50, too few to catch the drift.", "09/08/2026", "Accepted", "Matches the diameter trend in your lot data."),
    ("D5", "Corrective action", "Install a tool-life counter on lathe L-4 and change the tool every 400 parts.", "09/09/2026", "Accepted", ""),
    ("D6", "Implementation", "Counter installed 09/09/2026. Control plan revision F, with the 400-part tool change, issued 09/10/2026.", "09/11/2026", "Accepted", "Verified from the photo and control plan on the CAPA."),
    ("D7", "Prevention", "Raise final-inspection sampling to 1 in 10 for outside diameter on turned parts. Add tool-life counters to the other lathes that make RM-1043 and RM-1050.", "09/14/2026", "Pending", ""),
    ("D8", "Closure", "ABC Precision confirms the actions are complete and will report outside-diameter Cpk on the next three lots.", "09/14/2026", "Pending", ""),
]


def d_card(code, title, text, submitted, review, comment, reviewer_buttons=True):
    comment_html = f'<p class="app-text" style="margin:0"><span class="app-label">Manufacturer comment</span><br>{escape(comment)}</p>' if comment else ""
    buttons = ""
    if reviewer_buttons and review == "Pending":
        buttons = (f'<span class="app-actions"><button class="btn">{ic("check")}Accept</button><button class="btn">{ic("x")}Reject</button>'
                   f'<button class="btn">{ic("chat-text")}Request Clarification</button></span>')
    elif reviewer_buttons:
        buttons = f'<span class="app-actions"><button class="btn">{ic("pencil-simple")}Edit response</button></span>'
    head = (f'<div class="app-row"><h3 class="app-card-title">{code} · {title}</h3><span class="app-row" style="gap:8px">'
            f'<span class="app-label app-num">Submitted {submitted}</span>{status(review)}</span></div>')
    return (f'<section class="app-card app-card-sm app-stack">{head}<p class="app-text" style="margin:0">{escape(text)}</p>{comment_html}{buttons}</section>')


def scar_workspace():
    overview = "".join([
        card("Problem",
             text_field("Problem statement", "RM-1042 shafts from lot SUP-84721 measured 10.48 mm against 10.00 ± 0.20 mm on 25 of 25 samples at incoming inspection. 25 units failed and all 200 in the lot are suspect.", req=True)
             + grid(3, field("Supplier part number", "RM-1042", inp("RM-1042")), field("Severity", severity("High"), sel("High", ["Low", "Medium", "High", "Critical"])),
                    text_field("Evidence summary", "Inspection report RCPT-39471 and a gauge photo are attached."))),
        card("Supplier", grid(2, field("Supplier", "ABC Precision Components", sel("ABC Precision Components", ["ABC Precision Components", "Delta Polymer Supply", "Keystone Alloys", "Summit Fasteners"]), req=True),
                              field("Supplier contact", "Mark Stevens · mark.stevens@abcprecision.example", sel("Mark Stevens", ["Mark Stevens"])))),
        card("From the Quality Event",
             grid(3, field("Material", "RM-1042"), field("Lot", "RM48-9817"), field("Supplier lot", "SUP-84721"), field("Purchase order", "PO-448712"),
                  field("Receipt", "RCPT-39471"), field("Quantity affected", num("200")))
             + '<p class="app-label" style="margin:0">Read-only, from QE-2026-00187.</p>'),
        card("Dates and owner", grid(4, field("Owner", "Maria Lopez", sel("Maria Lopez", ["Maria Lopez", "David Kim"])),
                                     field("Response due", num("09/18/2026"), inp("09/18/2026"), req=True),
                                     field("Issued", num("09/01/2026")), field("Acknowledged", num("09/02/2026")))),
        card("Manufacturer verification", text_field("Verification note", "Not entered yet. Needed before the SCAR can be closed (BR-010).")),
    ])
    response = "".join(d_card(*d) for d in EIGHT_D)
    response = card("8D supplier response", '<p class="app-label" style="margin:0">Until the Supplier Portal is live, an internal user records each response. Accepting, rejecting or asking for clarification works step by step; rejecting or asking needs a comment.</p>') + response
    acts = [("Supplier 8D response", "Mark Stevens", "Supplier", "09/18/2026", "In Progress"),
            ("Review D7 and D8 and decide on each step", "Maria Lopez", "Internal", "09/18/2026", "Not Started")]
    actions_html = card("Actions", table(["Action", "Owner", "Scope", "Due", "Status", ""],
                        [(a, o, s, num(d), status(st), more_link()) for a, o, s, d, st in acts]), card_btn("Add Action", "plus"))
    events = [("09/01/2026 10:30", "Maria Lopez", "issued this SCAR to ABC Precision Components (eight 8D steps created)"),
              ("09/02/2026 09:10", "Mark Stevens", "acknowledged the SCAR"),
              ("09/03/2026 14:00", "Maria Lopez", "recorded D1 to D3 for the supplier and accepted them"),
              ("09/09/2026 11:45", "Maria Lopez", "accepted D4 and D5"),
              ("09/14/2026 16:05", "Maria Lopez", "recorded D7 and D8 for the supplier; moved to Manufacturer Review"),
              ("09/15/2026 08:30", "Maria Lopez", "accepted D6")]
    side = "".join([
        readiness("Closure readiness", [(True, "Supplier acknowledged"), (True, "All 8 steps submitted"), (False, "All 8 steps accepted", "6 of 8"),
                                        (False, "Corrective actions completed or verified"), (False, "Manufacturer verification recorded")],
                  "Close SCAR is enabled once every item is met (BR-010)."),
        related([("QE-2026-00187", "Quality Event", "Investigation"), ("NCR-2026-00143", "NCR", "Closed"), ("CAPA-2026-00031", "CAPA", "Implementation"),
                 ("HOLD-2026-00057", "Hold · RM48-9817", "Active")]),
        assistant("ABC Precision has answered all eight steps. Six are accepted; D7 and D8 are waiting for your review.",
                  "<strong>Draft reply.</strong> Ask Mark Stevens for the next two lots’ inspection records, then close D3."),
    ])
    html = workspace(
        title="SCAR Workspace", active="SCAR", back=("SCAR", "scar-list.html"), kind="SCAR",
        number="SCAR-2026-00024", pills=status("Manufacturer Review") + severity("High"), subtitle="ABC Precision Components · RM-1042",
        primary=("Implementation", "arrow-right", "Available when all 8 steps are accepted. Button name pending (flag F-17)"),
        actions=[("Edit", "pencil-simple"), ("Add Internal Comment", "chat-text")],
        more="Open Supplier, Open Related NCR, Open CAPA, Export PDF, Copy Link",
        submit=("Issue SCAR", "paper-plane-tilt"),
        rules=[(True, "Supplier"), (True, "Problem statement"), (True, "Material on the Quality Event"), (False, "Response due date")],
        key_fields=[("Supplier", "ABC Precision Components"), ("Supplier contact", "Mark Stevens"), ("Quality Event", link("QE-2026-00187", "qe-workspace.html")),
                    ("Supplier part number", "RM-1042"), ("Owner", "Maria Lopez"), ("Issued", num("09/01/2026")),
                    ("Response due", num("09/18/2026")), ("Acknowledged", num("09/02/2026"))],
        lifecycle=SCAR_STATUSES, current=4, alert="",
        tabs=[("overview", "Overview", "", overview), ("response", "Supplier Response", "6 of 8", response), ("actions", "Actions", "2", actions_html),
              ("activity", "Activity", "6", activity(events)),
              ("attachments", "Attachments", "3", attachments([("Supplier 8D report rev B.pdf", "Document", "Mark Stevens"),
                                                                ("Control plan rev F.pdf", "Document", "Mark Stevens"),
                                                                ("Tool-life counter photo.jpg", "Defect Photo", "Mark Stevens")]))],
        side=side)
    return html.replace(
        "Edit mode: the Overview cards switch to inputs in place. Fields set by the system stay as text. No Delete here: Drafts are deleted from the list (System Administrator).",
        "Edit mode: the Overview cards switch to inputs in place, under one Save. All tabs stay available. 8D steps are recorded with Record response / Edit response on each step. Fields set by the system stay as text. No Delete here: Drafts are deleted from the list (System Administrator).")


# ======================================================================
# Supplier SCAR Response Portal (the supplier's own view)
# ======================================================================
PORTAL_SCRIPT = """<script>
(function(){
  function setState(s){
    document.querySelectorAll('[data-state]').forEach(function(b){b.classList.toggle('on', b.dataset.state===s)});
    document.querySelectorAll('[data-state-panel]').forEach(function(p){p.hidden = p.dataset.statePanel!==s});
  }
  document.querySelectorAll('[data-state]').forEach(function(b){b.addEventListener('click', function(){setState(b.dataset.state)})});
  setState('responding');
})();
</script>"""


def step_card(code, title, text, review=None, submitted="", comment="", mode="ro"):
    """One 8D step as the supplier sees it. mode: ro (read-only), edit (they can answer), locked (opens after Acknowledge)."""
    badge = status(review) if review else pill("Not started")
    sub = f'<span class="app-label app-num">Submitted {submitted}</span>' if submitted else ""
    head = f'<div class="app-row"><h3 class="app-card-title">{code} · {title}</h3><span class="app-row" style="gap:8px">{sub}{badge}</span></div>'
    comment_html = (f'<div class="app-panel app-stack" style="gap:4px"><span class="app-label">Manufacturer comment</span><span class="app-text">{escape(comment)}</span></div>' if comment else "")
    if mode == "locked":
        inner = f'<p class="app-label" style="margin:0">{ic("lock")} Opens after you acknowledge this request.</p>'
    elif mode == "edit":
        inner = (comment_html + b.ta(text)
                 + f'<span class="app-actions"><button class="btn">{ic("paperclip")}Add evidence</button><button class="btn">{ic("floppy-disk")}Save draft</button>'
                   f'<button class="btn btn-primary">{ic("paper-plane-tilt")}Submit step</button></span>')
    else:
        inner = f'<p class="app-text" style="margin:0">{escape(text)}</p>' + comment_html
    return f'<section class="app-card app-card-sm app-stack">{head}{inner}</section>'


def supplier_portal():
    d = {c: (c, t, x, sub, r, cm) for c, t, x, sub, r, cm in EIGHT_D}
    problem = card("The problem", grid(3, field("Your part", "RM-1042"), field("Your lot", "SUP-84721"), field("Quantity affected", num("200")))
                   + text_field("Problem statement", "RM-1042 shafts from lot SUP-84721 measured 10.48 mm against 10.00 ± 0.20 mm on 25 of 25 samples at incoming inspection. 25 units failed and all 200 in the lot are suspect.")
                   + f'<p class="app-label" style="margin:0">{ic("paperclip")} Inspection report RCPT-39471.pdf · Photo – gauge reading.jpg</p>')
    # Just issued: acknowledge first
    issued = ('<div class="app-panel app-panel-info app-row">' + ic("bell")
              + f'<span style="flex:1">Please acknowledge this request so the manufacturer knows you have it. The 8D form opens once you do. Response due <strong class="app-num">09/18/2026</strong>.</span>'
              f'<button class="btn btn-primary">{ic("check")}Acknowledge</button></div>'
              + problem
              + "".join(step_card(c, t, "", mode="locked") for c, t in [(x[0], x[1]) for x in EIGHT_D]))
    # Responding: the supplier is working through the steps
    resp_steps = [
        step_card(*d["D1"][:3], review="Accepted", submitted="09/03/2026"),
        step_card(*d["D2"][:3], review="Accepted", submitted="09/03/2026"),
        step_card(*d["D3"][:3], review="Pending", submitted="09/03/2026"),
        step_card("D4", "Root cause and escape point", d["D4"][2], review="Clarification Requested", submitted="09/05/2026",
                  comment="Please add the final-inspection sampling plan you used and the data behind the root cause.", mode="edit"),
        step_card("D5", "Corrective action", "Install a tool-life counter on lathe L-4 and change the tool every 400 parts.", mode="edit"),
    ] + [step_card(c, t, "", mode="locked") for c, t in [("D6", "Implementation"), ("D7", "Prevention"), ("D8", "Closure")]]
    responding = ('<div class="app-panel app-panel-info app-row">' + ic("chat-text")
                  + '<span style="flex:1"><strong>1 step needs your reply.</strong> D4 came back with a question from the manufacturer.</span></div>'
                  + problem + "".join(resp_steps))
    # Under review: the manufacturer has the full response
    review_steps = [step_card(c, t, x, review=r, submitted=sub, comment=cm) for c, t, x, sub, r, cm in EIGHT_D]
    under_review = ('<div class="app-panel app-panel-info app-row">' + ic("clock")
                    + '<span style="flex:1"><strong>Waiting on the manufacturer.</strong> All eight steps are submitted. 6 are accepted; D7 and D8 are being reviewed.</span></div>'
                    + problem + "".join(review_steps))
    actions_rows = {
        "responding": [("Install tool-life counter on lathe L-4", "09/10/2026", "In Progress", True), ("Update control plan: change tool every 400 parts", "09/10/2026", "In Progress", True),
                       ("Raise final inspection sampling to 1 in 10 for OD", "09/14/2026", "Not Started", True)],
        "review": [("Install tool-life counter on lathe L-4", "09/10/2026", "Verified", False), ("Update control plan: change tool every 400 parts", "09/10/2026", "Verified", False),
                   ("Raise final inspection sampling to 1 in 10 for OD", "09/14/2026", "Completed", False)],
    }

    def actions_card(key):
        rows = [(a, num(dd), status(s), (f'<button class="btn">{ic("check")}Mark complete</button>' if can else "")) for a, dd, s, can in actions_rows[key]]
        return card("Actions assigned to you", table(["Action", "Due", "Status", ""], rows)
                    + '<p class="app-label" style="margin:0">Completing an action needs a note, and evidence where it is required.</p>')

    messages = card("Messages with the manufacturer", '<div class="app-list-stack">'
                    + f'<div class="app-list-row"><span class="app-label app-num" style="min-width:118px">09/03/2026 14:00</span><span><strong>Maria Lopez</strong> Thanks. Please send the inspection records for the next two lots.</span></div>'
                    + f'<div class="app-list-row"><span class="app-label app-num" style="min-width:118px">09/04/2026 09:20</span><span><strong>Mark Stevens</strong> Will do once they are inspected.</span></div></div>'
                    + '<p class="app-label" style="margin:0">Only messages marked for the supplier appear here. Internal comments never do.</p>', card_btn("Add message", "chat-text"))
    your_scars = card("Your corrective action requests",
                      table(["SCAR", "Problem", "Status", "Response due"],
                            [(link("SCAR-2026-00024"), "Shaft diameter out of tolerance · RM-1042", status("Supplier Response"), num("09/18/2026")),
                             (link("SCAR-2026-00019"), "Wrong resin grade received", status("Closed"), num("08/14/2026"))])
                      + '<p class="app-label" style="margin:0">You see only the SCARs issued to ABC Precision Components.</p>')
    header = (f'<header class="mock-top"><span class="mock-logo">KT2i</span><strong>Supplier Portal</strong><span style="flex:1"></span>'
              f'<div class="mock-user">{ic("bell")}<span class="mock-avatar">MS</span><span>Mark Stevens<small>ABC Precision Components</small></span></div></header>')
    states = {"issued": ("Issued", 1, issued), "responding": ("Supplier Response", 3, responding + actions_card("responding") + messages),
              "review": ("Manufacturer Review", 4, under_review + actions_card("review") + messages)}
    def keys(ack):
        return f'<div class="app-card app-card-sm">{grid(4, field("Manufacturer contact", "Maria Lopez"), field("Issued", num("09/01/2026")), field("Response due", num("09/18/2026")), field("Acknowledged", ack))}</div>'

    panels = "".join(
        f'<div data-state-panel="{k}" class="app-stack">{keys("Not yet" if k == "issued" else num("09/02/2026"))}'
        f'<div class="app-card app-card-sm">{steps(SCAR_STATUSES, cur)}</div>{inner}</div>'
        for k, (st, cur, inner) in states.items())
    body = f"""{header}
<main class="app-page-wide app-stack">
<div class="app-page-header">
<a class="app-back" href="#">{ic("caret-left")}Your requests</a>
<div class="app-row" style="align-items:flex-start"><div class="app-stack" style="gap:4px">
<div class="app-row"><h1 style="margin:0;font-size:24px">SCAR-2026-00024</h1>{severity("High")}</div>
<div style="font-size:16px">Shaft diameter out of tolerance · RM-1042</div></div>
<div class="app-actions"><button class="btn">{ic("download-simple")}Download PDF</button></div></div>
</div>
{panels}
{your_scars}
</main>"""
    toggle = ('<span class="mock-toggle" role="group" aria-label="Preview as"><button data-state="issued">Just issued</button>'
              '<button data-state="responding" class="on">Responding</button><button data-state="review">Under review</button></span>')
    return page("Supplier SCAR Response Portal", body, '<span class="mock-note">Supplier view: one company’s SCARs only</span>' + toggle, PORTAL_SCRIPT)


# ======================================================================
# My Work (story 1392): worklist on the left, details of the selected row on the right
# ======================================================================
def counter(n=1000):
    return f'<span class="app-label" style="align-self:flex-end">0/{n}</span>'


def pager(shown, total):
    return ('<div class="app-row"><span class="app-row" style="gap:8px"><span class="app-label">Show</span>'
            '<select class="mock-input" style="width:auto"><option>25</option><option>50</option><option>100</option></select></span>'
            f'<span class="app-actions"><span class="app-label">{shown} of {total}</span>'
            f'<a class="app-icon-link" href="#" aria-label="Previous page">{ic("arrow-left")}</a>'
            f'<a class="app-icon-link" href="#" aria-label="Next page">{ic("arrow-right")}</a></span></div>')


def checkbox(label="Select row"):
    return f'<input type="checkbox" aria-label="{label}">'


def selected_table(headers, rows, selected=0):
    """table(), with the selected row marked: its details show in the panel on the right."""
    html = table(headers, rows)
    marker = "<tbody><tr>"
    if selected == 0:
        return html.replace(marker, '<tbody><tr class="app-row-selected" aria-selected="true">', 1)
    return html


def kv(label, value):
    return f'<div class="app-field app-field-stack"><span class="app-label">{label}</span><span class="app-value">{value}</span></div>'


MY_ACTIONS = [
    # action, source, record, href, priority, assigned, due, status, late
    ("Collect missing heat-treat certificates from Keystone Alloys", "CAPA", "CAPA-2026-00030", "capa-workspace.html", "Critical", "09/03/2026", "09/13/2026", "Overdue", "2 days"),
    ("Return 25 rejected units to supplier", "MRB", "MRB-2026-00081", "mrb-workspace.html", "High", "09/05/2026", "09/12/2026", "Overdue", "3 days"),
    ("Review customer impact for FG-50021", "NCR", "NCR-2026-00143", "ncr-workspace.html", "High", "09/11/2026", "09/16/2026", "In Progress", ""),
    ("Review 8D steps D7 and D8 and decide on each", "SCAR", "SCAR-2026-00024", "scar-workspace.html", "High", "09/14/2026", "09/18/2026", "In Progress", ""),
    ("Check the next two supplier lots on RM-1042 for diameter", "CAPA", "CAPA-2026-00031", "capa-workspace.html", "Medium", "09/12/2026", "09/25/2026", "Not Started", ""),
]


def action_rows(rows, late_col=False):
    out = []
    for a, src, rec, href, pr, assigned, due, st, late in rows:
        # On the Overdue tab every row is Overdue, so Late takes the Status column's place
        last = f'<span class="app-text-danger app-num">{late} late</span>' if late_col else status(st)
        r = [checkbox(), a, src, link(rec, href), severity(pr), num(assigned), num(due), last]
        out.append(tuple(r))
    return out


def action_details():
    a = MY_ACTIONS[0]
    body = (f'<div class="app-stack" style="gap:4px"><strong>{a[0]}</strong><span class="app-row" style="justify-content:flex-start;gap:8px">{link(a[2], a[3])}{status(a[7])}</span></div>'
            + grid(2, kv("Source", "CAPA"), kv("Priority", severity(a[4])), kv("Assigned by", "Kevin Jones"), kv("Assigned", num(a[5])),
                   kv("Due", f'{num(a[6])}<br><span class="app-text-danger">Overdue by 2 days</span>'), kv("Type", "Supplier"))
            + kv("Description", '<span class="app-text">Get the heat-treat certificates for lots RM48-9817 and RM48-9820 from Keystone Alloys and attach them to the CAPA. '
                 'Without them the root cause can’t be confirmed.</span>')
            + f'<div class="app-field app-field-stack"><span class="app-label">Completion notes <span class="req">*</span></span>'
              f'<textarea class="mock-input" rows="3" maxlength="1000" placeholder="What was done, and where the evidence is"></textarea>{counter()}</div>'
            + f'<div class="app-field app-field-stack"><span class="app-row"><span class="app-label">Evidence <span class="req">*</span></span>{pill("Evidence required: Yes", "info")}</span>'
              f'<div class="app-dropzone">{ic("upload-simple")}Drop files here or <a href="#">browse</a></div></div>'
            + f'<div class="app-actions" style="flex-wrap:wrap"><button class="btn" disabled title="Only for Not Started actions">{ic("arrow-right")}Start</button>'
              f'<button class="btn btn-primary">{ic("check")}Complete</button>'
              f'<button class="btn">{ic("clock")}Request Extension</button><button class="btn">{ic("user")}Reassign</button></div>'
            + '<p class="app-label" style="margin:0"><strong>Start</strong> sets the action to In Progress (Not Started only). '
              '<strong>Complete</strong> needs the notes, and a file when evidence is required; the action moves to Completed and Quality verifies it. '
              '<strong>Request Extension</strong> opens a popup (new due date and reason, both required) that sends a due date extension to the Assigned by person’s Approvals; the due date changes only when they approve. '
              '<strong>Reassign</strong> opens the shared Assign popup (1524). Every button writes a row to the record’s Activity.</p>')
    return card("Action details", body, f'<a class="app-icon-link" href="#" aria-label="Close details">{ic("x")}</a>')


APPROVALS = [
    # type, record, href, requested by, requested, age, priority, due
    ("MRB Approval", "MRB-2026-00084", "mrb-workspace.html", "Kevin Jones", "09/15/2026", "0 days", "High", "09/17/2026"),
    ("Disposition Approval", "NCR-2026-00135", "ncr-workspace.html", "David Kim", "09/14/2026", "1 day", "Medium", "09/18/2026"),
    ("Due Date Extension", "CAPA-2026-00029", "capa-workspace.html", "Robert Chen", "09/11/2026", "4 days", "Medium", "09/16/2026"),
]


def approval_details():
    t, rec, href, who, req, age, pr, due = APPROVALS[0]
    sig = ('<div class="app-list-stack">'
           f'<div class="app-list-row"><span style="flex:1">Production Manager<br><span class="app-label">Tom Reyes · 09/15/2026</span></span>{pill("Approved", "success")}</div>'
           f'<div class="app-list-row"><span style="flex:1">Quality Engineer (you)<br><span class="app-label">Maria Lopez</span></span>{status("Pending")}</div>'
           f'<div class="app-list-row"><span style="flex:1">Quality Manager<br><span class="app-label">Linda Park</span></span>{status("Pending")}</div></div>')
    body = (f'<div class="app-stack" style="gap:4px"><strong>{t}</strong><span class="app-row" style="justify-content:flex-start;gap:8px">{link(rec, href)}{status("Pending")}</span></div>'
            + grid(2, kv("Requested by", who), kv("Requested", num(req)), kv("Due date", num(due)), kv("Priority", severity(pr)))
            + kv("What", '<span class="app-text">Disposition for CS22-4410 castings (porosity), 120 units</span>')
            + kv("Proposed disposition", "Sort / 100% Inspect")
            + kv("Signatures", sig)
            + f'<div class="app-field app-field-stack"><span class="app-label">Comments <span class="app-label">(required to reject or request information)</span></span>'
              f'<textarea class="mock-input" rows="3" maxlength="1000"></textarea>{counter()}</div>'
            + f'<div class="app-actions" style="flex-wrap:wrap"><button class="btn btn-primary">{ic("check")}Approve</button>'
              f'<button class="btn">{ic("x")}Reject</button><button class="btn">{ic("chat-text")}Request Information</button>'
              f'<a class="btn" href="{href}">{ic("eye")}Open Record</a></div>'
            + '<p class="app-label" style="margin:0">Each decision records who, when and why (BR-013), and nobody can decide twice. '
              'Approving a Due Date Extension moves the action’s due date to the one requested. Approve is the primary button and Reject a plain one, per the button standard (the story’s green and red are not used). Review on each row is an eye icon link that selects the row.</p>')
    return card("Approval details", body, f'<a class="app-icon-link" href="#" aria-label="Close details">{ic("x")}</a>')


def split(main, side):
    return f'<div class="app-split app-split-detail"><div class="app-split-main">{main}</div><div class="app-split-side">{side}</div></div>'


def my_actions():
    bulk = (f'<div class="app-row"><span class="app-label">Tick rows to act on several at once</span><span class="app-actions">'
            f'<button class="btn" disabled title="Tick one or more rows first">{ic("arrow-right")}Start</button><button class="btn" disabled title="Tick one or more rows first">{ic("user")}Reassign</button></span></div>')
    heads = [checkbox("Select all"), "Action", "Source", "Record ID", "Priority", "Assigned", "Due", "Status"]
    actions_html = split(card("My Actions", bulk + selected_table(heads, action_rows(MY_ACTIONS)) + pager("1–5", "5")), action_details())

    appr_rows = [(f'<strong>{t}</strong><br>{link(rec, href)}', who, num(req),
                  f'<span class="app-icon-warn app-num">{age}</span>' if age.startswith("4") else num(age), severity(pr), status("Pending"),
                  f'<a class="app-icon-link" href="#" title="Review" aria-label="Review">{ic("eye")}</a>')
                 for t, rec, href, who, req, age, pr, due in APPROVALS]
    sort = ('<select class="mock-input" style="width:auto"><option>Sort: Requested Date (Newest)</option><option>Sort: Requested Date (Oldest)</option>'
            '<option>Sort: Due Date</option><option>Sort: Priority</option></select>')
    approvals_html = split(card("My Approvals", selected_table(["Approval Type / Record ID", "Requested By", "Requested Date", "Age", "Priority", "Decision", ""], appr_rows)
                                + pager("1–3", "3"), sort), approval_details())

    overdue = [r for r in MY_ACTIONS if r[7] == "Overdue"]
    overdue_html = split(card("Overdue", selected_table(heads[:-1] + ["Late"], action_rows(overdue, late_col=True)) + pager("1–2", "2")), action_details())

    done_rows = [
        ("Notify Apex Industrial Systems about FG-50021", "NCR", link("NCR-2026-00143", "ncr-workspace.html"), num("08/27/2026"), status("Verified"), "Customer notice sent"),
        ("Sort RM48-9817 with go / no-go gauge", "MRB", link("MRB-2026-00081", "mrb-workspace.html"), num("09/05/2026"), status("Verified"), ""),
        ("Install tool-life counter on lathe L-4", "CAPA", link("CAPA-2026-00031", "capa-workspace.html"), num("09/12/2026"), status("Completed"), "Photos from ABC Precision"),
        ("Approve disposition for MC77-3290", "NCR", link("NCR-2026-00131", "ncr-workspace.html"), num("09/08/2026"), pill("Approved", "success"), "Approval"),
    ]
    done_html = card("Completed in the last 30 days", table(["Action", "Source", "Record ID", "Completed", "Status", "Notes"], done_rows)
                     + pager("1–4", "4")
                     + '<p class="app-label" style="margin:0">My finished actions and my approval decisions. Selecting a row opens the same details panel, read only.</p>')

    kpis = grid(4, kpi("Open actions", "5", "3 due, 2 overdue"), kpi("Awaiting my approval", "3", "1 due tomorrow"), kpi("Overdue", "2", "Oldest 3 days"), kpi("Completed", "4", "Last 30 days"))
    search = (f'<input class="mock-input" style="width:260px" placeholder="Search my work" aria-label="Search my work">'
              f'<button class="btn">{ic("funnel")}Filter</button>')
    spec = card("How this screen works (story 1392)", '<div class="app-list-stack">'
                '<div class="app-list-row"><span><strong>Menu and title.</strong> The menu item and page are both <em>My Work</em>; the screen in the app is <code>MyWork</code>, and it needs a signed-in user (audit SC-4). It lists only what’s assigned to the signed-in user.</span></div>'
                '<div class="app-list-row"><span><strong>Search.</strong> Searches the open tab as you type: action title, description, record ID, approval type and Requested By. Not case sensitive, matches any part of the text.</span></div>'
                '<div class="app-list-row"><span><strong>Filter.</strong> Opens a filter drawer, built like the NCR list’s: Source (Quality Event, NCR, MRB, CAPA, SCAR), Priority, Status, and a Due date range. Applies to the open tab; Clear resets it. The tab counts ignore filters.</span></div>'
                '<div class="app-list-row"><span><strong>Tabs.</strong> Actions: my open actions (Not Started, In Progress, Overdue), sorted by Due date, oldest first. Approvals: my Pending approvals. Overdue: open actions past their due date, with a count. Completed: my actions and decisions from the last 30 days.</span></div>'
                '<div class="app-list-row"><span><strong>Details panel.</strong> Selecting a row shows its details on the right without leaving the page; the first row is selected when a tab opens. Record ID opens the record.</span></div>'
                '<div class="app-list-row"><span><strong>Source.</strong> NCR, CAPA, MRB, SCAR or QE, from the action’s RecordType. No HOLD: a hold is released on its NCR, so the task is an Action on that NCR.</span></div>'
                '<div class="app-list-row"><span><strong>Model adds (proposed).</strong> Approval needs <code>RequestedById</code> (User), <code>DueDate</code> (Date) and <code>ProposedDueDate</code> (Date, extension requests only), and a RecordType for Action so an extension can point at it. Approval Type comes from the RecordType; Age from <code>RequestedDate</code>; Priority from the record.</span></div>'
                '</div>')
    body = f"""<main class="app-page-wide">
{page_header("My Work", "Everything assigned to me across quality records", search)}
<div class="app-stack">
{kpis}
{tabs_bar([("actions", "Actions", "5"), ("approvals", "Approvals", "3"), ("overdue", "Overdue", "2"), ("completed", "Completed", "")])}
{panel("actions", actions_html, True)}{panel("approvals", approvals_html)}{panel("overdue", overdue_html)}{panel("completed", done_html)}
{spec}
</div>
</main>"""
    return shell("My Work", "My Work", body, "", PAGE_SCRIPT)


# ======================================================================
# Administration & Configuration
# ======================================================================
def lookup_card(title, note, headers, rows, add_label):
    """A reference-data table: the given columns, then Active and edit. rows: tuples of cell html."""
    act = f'<label class="app-check"><input type="checkbox" checked></label>'
    edit = f'<a class="app-icon-link" href="#" title="Edit" aria-label="Edit">{ic("pencil-simple")}</a>'
    inner = (f'<p class="app-label" style="margin:0">{note}</p>' if note else "") + table(
        headers + ["Active", ""], [tuple(r) + (act, edit) for r in rows])
    return card(title, inner, card_btn(add_label, "plus"))


def simple_rows(names):
    return [(str(i), n) for i, n in enumerate(names, 1)]


def admin():
    events = (lookup_card("Event types", "Chosen on every Quality Event.", ["Order", "Name"], simple_rows(["Nonconforming material", "Process deviation", "Customer complaint", "Equipment issue"]), "Add Event Type")
              + lookup_card("Event sources", "Where the issue was found. Sources are configurable, so a plant can add its own.", ["Order", "Name"],
                            simple_rows(["Incoming inspection", "Receiving", "Production", "In-process inspection", "Final inspection", "Laboratory / test", "Customer complaint", "Supplier",
                                         "Audit", "Equipment", "Process monitoring (SPC)", "Warehouse", "Returns / RMA", "Engineering"]), "Add Event Source"))
    defects = (lookup_card("Defect categories", "", ["Order", "Name"], simple_rows(["Dimensional", "Material", "Surface", "Documentation"]), "Add Category")
               + lookup_card("Defect codes", "Each code belongs to one category.", ["Code", "Description", "Category"],
                             [("DC-001", "Oversize diameter", "Dimensional"), ("DC-002", "Thread pitch gauge failure", "Dimensional"), ("DC-003", "Wrong material grade", "Material"),
                              ("DC-004", "Hardness below specification", "Material"), ("DC-005", "Scratches", "Surface"), ("DC-006", "Weld spatter", "Surface"),
                              ("DC-007", "Missing certificate", "Documentation"), ("DC-008", "Label misprint", "Documentation")], "Add Defect Code"))
    risk_rows = [("Low", "Limited quantity, no customer exposure, isolated cause."),
                 ("Medium", "Larger quantity, possible repeat, production impact, supplier involved."),
                 ("High", "Customer exposure, safety or regulatory concern, repeat problem, multiple lots, major disruption."),
                 ("Critical", "Safety-critical, reportable, significant customer exposure, recall potential.")]
    triggers = ["A critical NCR", "A repeat defect", "Multiple affected lots", "A customer received bad product", "Significant business impact", "A previous fix did not work"]
    risk = (lookup_card("Risk levels", "Also used for Severity and Priority. The thresholds that place a record in a level are configurable.", ["Level", "What it means"], risk_rows, "Add Level")
            + card("CAPA Recommended", '<p class="app-label" style="margin:0">The app shows “CAPA Recommended” when any of these is true. A Quality Engineer or Manager decides; nothing starts automatically.</p>'
                   + '<div class="app-list-stack">' + "".join(f'<div class="app-list-row"><label class="app-check"><input type="checkbox" checked> {t}</label></div>' for t in triggers) + "</div>"))
    dispo_rows = [("Use As Is", "Justification"), ("Rework", "Instructions"), ("Repair", "–"), ("Sort / 100% Inspect", "–"), ("Scrap", "Quantity"),
                  ("Return to Vendor", "–"), ("Deviation / Concession", "Justification"), ("Reclassify", "–")]
    dispo = (lookup_card("Dispositions", "What happens to nonconforming material, and what the MRB must record with each one.", ["Disposition", "Required with it"], dispo_rows, "Add Disposition")
             + lookup_card("MRB approver roles", "Members of these roles can be asked to review a disposition.", ["Order", "Role"], simple_rows(["Quality", "Engineering", "Operations", "Supply Chain"]), "Add Role")
             + card("MRB decisions", table(["Decision", "Comment"], [("Approve", "Optional"), ("Reject", "Required"), ("Request Information", "Required"), ("Recommend Alternative", "Required")])))
    capa = (lookup_card("Root-cause categories", "", ["Order", "Name"], simple_rows(["People", "Machine", "Method", "Material", "Measurement", "Environment", "Supplier", "Design", "Documentation", "Training", "System", "Other"]), "Add Category")
            + lookup_card("Analysis methods", "", ["Order", "Name"], simple_rows(["5 Whys", "Fishbone", "Fault Tree", "8D", "Other"]), "Add Method")
            + lookup_card("CAPA sources", "Where a CAPA can be started from.", ["Order", "Name"], simple_rows(["NCR", "Quality Event", "Customer Complaint", "Audit", "SCAR", "Trend Analysis", "Management Review", "User Initiated"]), "Add Source"))
    rules = [("BR-001", "Every submitted Quality Event gets a unique system-generated number."), ("BR-002", "A Quality Event can’t be submitted without a problem description."),
             ("BR-003", "Product-related events require the product or material where available."), ("BR-004", "Events on lot-controlled material require a lot number."),
             ("BR-005", "Critical events notify the Quality Manager."), ("BR-006", "Material on an active hold shows a visible HOLD indicator."),
             ("BR-007", "An MRB disposition can’t complete until required approvals are in."), ("BR-008", "A CAPA can’t close with open corrective actions."),
             ("BR-009", "A CAPA can’t close without an effectiveness check, unless an authorized manager documents an exception."),
             ("BR-010", "A SCAR can’t close until the manufacturer’s quality representative accepts the supplier response."),
             ("BR-011", "Closed records are read-only except for authorized reopen."), ("BR-012", "Reopening requires a reason."),
             ("BR-013", "Every approval records user, time, decision and comments."), ("BR-014", "Overdue actions are visibly flagged."), ("BR-015", "Lot genealogy can’t be circular.")]
    routing = card("Approval routing", '<p class="app-label" style="margin:0">Choose which roles must approve an MRB disposition, by risk, value, product, customer, plant, disposition and quantity. '
                   'Example rules shown; the real thresholds are set with each customer (to confirm).</p>'
                   + table(["Rule", "When", "Approver roles", "Active", ""],
                           [("High and Critical risk", "Risk is High or Critical", "Quality, Engineering", '<label class="app-check"><input type="checkbox" checked></label>', f'<a class="app-icon-link" href="#" aria-label="Edit">{ic("pencil-simple")}</a>'),
                            ("Scrap", "Disposition is Scrap", "Quality, Operations", '<label class="app-check"><input type="checkbox" checked></label>', f'<a class="app-icon-link" href="#" aria-label="Edit">{ic("pencil-simple")}</a>'),
                            ("Customer exposure", "Customer impacted is Yes", "Quality, Supply Chain", '<label class="app-check"><input type="checkbox" checked></label>', f'<a class="app-icon-link" href="#" aria-label="Edit">{ic("pencil-simple")}</a>')]),
                   card_btn("Add Rule", "plus"))
    built_in = card("Business rules built into the app", '<p class="app-label" style="margin:0">' + ic("lock") + ' Read-only: these are enforced by the workflow and aren’t switched off here.</p>'
                    + table(["Rule", "What it enforces"], [(link(i), t) for i, t in rules]))
    notes = card("Notification rules", '<p class="app-label" style="margin:0">Who is told, and when. Example values; each customer sets its own.</p>' + table(
        ["Rule", "When", "Who is notified", "Channel", "Active"],
        [("Critical event", "A Critical event is submitted (BR-005)", "Quality Manager", "Email, in-app", '<label class="app-check"><input type="checkbox" checked></label>'),
         ("Approval requested", "An MRB or NCR disposition needs a decision", "The approvers", "Email, in-app", '<label class="app-check"><input type="checkbox" checked></label>'),
         ("Action overdue", "An action passes its due date (BR-014)", "The action owner", "Email, in-app", '<label class="app-check"><input type="checkbox" checked></label>'),
         ("SCAR response due", "A supplier response is close to its due date", "Supplier contact, SCAR owner", "Email", '<label class="app-check"><input type="checkbox" checked></label>'),
         ("Effectiveness review ends", "A CAPA’s review period ends", "The CAPA owner", "Email, in-app", '<label class="app-check"><input type="checkbox" checked></label>')]), card_btn("Add Rule", "plus"))
    escal = card("Escalation", '<p class="app-label" style="margin:0">If an action stays overdue, tell the next person up.</p>' + grid(3,
        field("Escalate after", "3 days", inp("3 days")), field("Escalate to", "Quality Manager", sel("Quality Manager", ["Quality Manager", "Plant Manager"])),
        field("Repeat every", "2 days", inp("2 days"))))
    tabs = [("events", "Event types and sources", ""), ("defects", "Defect codes", ""), ("risk", "Risk levels", ""), ("dispo", "Dispositions", ""),
            ("capa", "Root cause and CAPA", ""), ("workflow", "Workflow and approvals", ""), ("notify", "Notifications", "")]
    body = f"""<main class="app-page-wide">
{page_header("Administration &amp; Configuration", "Reference data and rules for every Quality record · System Administrator")}
<div class="app-stack">
{tabs_bar(tabs)}
{panel("events", events, True)}{panel("defects", defects)}{panel("risk", risk)}{panel("dispo", dispo)}{panel("capa", capa)}
{panel("workflow", routing + built_in)}{panel("notify", notes + escal)}
</div>
</main>"""
    return as_user(shell("Administration & Configuration", "Administration", body, "", PAGE_SCRIPT), "Robert Chen", "System Administrator", "RC")


# ======================================================================
# Quality Assistant panel (prototype P1)
# ======================================================================
ASSIST_SCRIPT = """<script>
(function(){
  function ask(k){
    document.querySelectorAll('[data-ask]').forEach(function(b){b.style.borderColor = b.dataset.ask===k ? 'var(--app-accent)' : ''});
    document.querySelectorAll('[data-answer]').forEach(function(a){a.hidden = a.dataset.answer!==k});
  }
  document.querySelectorAll('[data-ask]').forEach(function(b){b.addEventListener('click', function(){ask(b.dataset.ask)})});
  var body=document.getElementById('assist-body'), tog=document.getElementById('assist-toggle');
  tog.addEventListener('click', function(){ body.hidden=!body.hidden; tog.lastChild.nodeValue = body.hidden ? 'Show' : 'Hide'; });
  ask('summarize');
})();
</script>"""


def assistant_panel():
    def accept_row(label="Accept"):
        return (f'<span class="app-row"><button class="btn">{ic("check")}{label}</button><button class="btn">{ic("x")}Dismiss</button></span>')

    asks = [("summarize", "Summarize", "file-text"), ("similar", "Find similar events", "magnifying-glass"), ("next", "Suggest next steps", "arrow-right"),
            ("classify", "Classify", "flag"), ("areas", "Investigation areas", "list-checks"), ("draft", "Draft supplier message", "paper-plane-tilt")]
    buttons = '<div class="app-grid app-cols-1">' + "".join(f'<button class="btn" data-ask="{k}">{ic(i)}{l}</button>' for k, l, i in asks) + "</div>"
    answers = {
        "summarize": ('<p class="app-text" style="margin:0"><strong>Management summary.</strong> RM-1042 shafts from ABC Precision Components were 0.28 mm oversize at incoming inspection. '
                      '25 units failed and the whole supplier lot (200) is suspect. 80 were consumed, 40 shipped to Apex Industrial Systems. The cause traces to manual tool-life tracking at the supplier. '
                      'The SCAR response is in review and the CAPA is in implementation.</p>' + accept_row("Add to the record")),
        "similar": ('<div class="app-list-stack">'
                    f'<div class="app-list-row"><span class="app-stack" style="gap:4px">{link("NCR-2025-00412")}<span class="app-label">03/14/2025 · Closed · RM-1042 oversize</span><span class="app-row" style="gap:4px;flex-wrap:wrap">{pill("Same part", "info")}{pill("Same defect", "info")}{pill("Same supplier", "info")}</span></span></div>'
                    f'<div class="app-list-row"><span class="app-stack" style="gap:4px">{link("NCR-2026-00140")}<span class="app-label">Thread pitch gauge failure · Summit Fasteners</span><span class="app-row">{pill("Same defect category", "info")}</span></span></div>'
                    f'<div class="app-list-row"><span class="app-stack" style="gap:4px">{link("NCR-2026-00135")}<span class="app-label">Bore runout out of tolerance · Machining</span><span class="app-row">{pill("Same defect category", "info")}</span></span></div></div>'
                    f'<div class="app-panel app-stack" style="gap:6px"><span><strong>Likely repeat.</strong> NCR-2025-00412 matches on part, defect and supplier. A CAPA is recommended.</span>{accept_row("Link as related")}</div>'),
        "next": ('<div class="app-list-stack">'
                 f'<div class="app-list-row"><span style="flex:1"><strong>Send a reminder to Mark Stevens.</strong><br><span class="app-label">The SCAR response is due in 3 days.</span></span></div>'
                 f'<div class="app-list-row"><span style="flex:1"><strong>Widen the effectiveness check.</strong><br><span class="app-label">RM-1043 and RM-1050 run on the same lathe; add their next lots to CAPA-2026-00031.</span></span></div></div>' + accept_row()),
        "classify": ('<p class="app-text" style="margin:0"><strong>Classification</strong> from the problem description.</p><div class="app-panel app-stack" style="gap:6px">'
                     '<span><span class="app-label">Event type</span> Nonconforming material</span><span><span class="app-label">Defect category</span> Dimensional</span>'
                     '<span><span class="app-label">Severity</span> High: customer exposure</span><span><span class="app-label">First actions</span> Quarantine the lot, place a hold, notify the customer</span></div>' + accept_row()),
        "areas": ('<p class="app-text" style="margin:0"><strong>Where to look.</strong> From earlier root causes and corrective actions. These are leads, not a stated root cause.</p>'
                  '<div class="app-list-stack"><div class="app-list-row">Tool wear and how tool life is controlled at the supplier</div><div class="app-list-row">The supplier’s final-inspection sampling plan</div>'
                  '<div class="app-list-row">Other parts made on the same lathe</div></div>' + accept_row("Add to investigation")),
        "draft": ('<p class="app-text" style="margin:0"><strong>Draft message</strong> to Mark Stevens. A person reviews it before it is sent.</p>'
                  '<div class="app-panel app-text"><strong>Subject:</strong> SCAR-2026-00024: 8D response due 09/18/2026<br><br>Hi Mark, thanks for the 8D steps so far. '
                  'We are reviewing D7 and D8 now. Could you send the inspection records for the next two RM-1042 lots? Thanks, Maria</div>'
                  f'<span class="app-row"><button class="btn">{ic("pencil-simple")}Edit</button><button class="btn">{ic("paper-plane-tilt")}Review and send</button><button class="btn">{ic("x")}Dismiss</button></span>'),
    }
    answer_html = "".join(f'<div data-answer="{k}" class="app-stack" hidden>{html}</div>' for k, html in answers.items())
    head = (f'<div class="app-row"><h3 class="app-card-title">{ic("sparkle")} Quality Assistant</h3>{pill("Prototype P1", "info")}'
            f'<button class="btn" id="assist-toggle" type="button">{ic("caret-down")}Hide</button></div>')
    return (f'<section class="app-card app-card-sm app-stack">{head}<div id="assist-body" class="app-stack">'
            f'<p class="app-label" style="margin:0">Suggestions only. A person accepts every one, and accepted suggestions are logged in Activity.</p>'
            f'{buttons}{answer_html}</div></section>')


def assistant_screen():
    key = card("Quality Event", grid(4, field("Material", "RM-1042 · Stainless steel shaft"), field("Lot", "RM48-9817 " + HOLD), field("Supplier", "ABC Precision Components"), field("Owner", "Maria Lopez")))
    problem = card("Problem", field("Problem description", '<span class="app-text">Shaft outside diameter measured at 10.48 mm against 10.00 ± 0.20 mm on 25 of 25 samples from supplier lot SUP-84721.</span>'))
    impact = card("Impact", grid(4, kpi("Potentially affected", "200"), kpi("Consumed", "80"), kpi("Already shipped", "40"), kpi("Customers exposed", "1")))
    related_card = related([("NCR-2026-00143", "NCR", "Closed"), ("SCAR-2026-00024", "SCAR · ABC Precision Components", "Manufacturer Review"), ("CAPA-2026-00031", "CAPA", "Implementation")])
    body = f"""<main class="app-page-wide">
<div class="app-page-header">
<a class="app-back" href="qe-workspace.html">{ic("caret-left")}Back to the workspace</a>
<div class="app-row" style="align-items:flex-start"><div class="app-stack" style="gap:4px">
<div class="app-row"><h1 style="margin:0;font-size:24px">QE-2026-00187</h1>{status("Investigation")}{severity("High")}{HOLD}</div>
<div style="font-size:16px">RM-1042 shafts oversize at incoming inspection</div></div></div>
</div>
<div class="app-split">
<div class="app-split-main"><p class="mock-note" style="align-self:flex-start">The panel sits to the right of any record and collapses. It is shown here on the Quality Event workspace.</p>{key}{problem}{impact}{related_card}</div>
<aside class="app-split-side app-stack">{assistant_panel()}</aside>
</div>
</main>"""
    return shell("Quality Assistant panel", "Quality Events", body, "", ASSIST_SCRIPT)


# ======================================================================
# Quality agents (phase 4 preview)
# ======================================================================
def agents():
    pending = [
        ("Overdue watcher", "Escalate “Return 25 rejected units to supplier” (MRB-2026-00081) to the Quality Manager.", "3 days overdue, owner Robert Chen. One reminder already sent.", "Approve escalation"),
        ("SCAR communications", "Send a reminder to Mark Stevens: SCAR-2026-00024 response is due 09/18/2026.", "Draft ready for your review. Nothing leaves the company until a person sends it.", "Review and send"),
        ("Next-best action", "Add the next lots of RM-1043 and RM-1050 to the CAPA-2026-00031 effectiveness check.", "Same lathe as RM-1042. Based on the CAPA’s root cause.", "Add to CAPA"),
    ]
    queue = card("Needs your approval", '<div class="app-list-stack">' + "".join(
        f'<div class="app-list-row" style="align-items:flex-start"><span style="flex:1"><span class="app-label">{a}</span><br><strong>{t}</strong><br><span class="app-label">{n}</span></span>'
        f'<span class="app-actions" style="flex-wrap:nowrap"><button class="btn">{ic("check")}{btn}</button><button class="btn">{ic("x")}Dismiss</button></span></div>'
        for a, t, n, btn in pending) + "</div>")
    log = card("What the agents did", table(["When", "Agent", "What it did", "Record", "Outcome"], [
        (num("09/15/2026 07:00"), "Evidence gatherer", "Collected the inspection report, receipt and lot genealogy into the CAPA’s evidence list", link("CAPA-2026-00031", "capa-workspace.html"), status("Approved")),
        (num("09/15/2026 07:00"), "Overdue watcher", "Flagged 2 overdue actions and reminded their owners", link("MRB-2026-00081", "mrb-workspace.html"), pill("Done")),
        (num("09/15/2026 07:05"), "SCAR communications", "Drafted a reminder to the supplier", link("SCAR-2026-00024", "scar-workspace.html"), status("Pending")),
        (num("09/14/2026 07:00"), "Next-best action", "Suggested a wider effectiveness check", link("CAPA-2026-00031", "capa-workspace.html"), status("Pending")),
        (num("09/12/2026 07:00"), "Evidence gatherer", "Found 3 similar events for a new complaint", link("QE-2026-00191"), status("Approved"))]))
    roster = [
        ("Evidence gatherer", "Gather investigation evidence", "Collects inspection reports, receipts, genealogy and similar events for an open investigation.", "Needs approval before anything is added to a record."),
        ("Overdue watcher", "Watch overdue actions and effectiveness reviews", "Flags overdue actions (BR-014), reminds owners and watches review periods.", "Needs approval before escalating to a manager."),
        ("SCAR communications", "Draft SCAR communications", "Drafts reminders and clarification requests to suppliers.", "A person reviews and sends. It never sends."),
        ("Next-best action", "Recommend next-best actions", "Reads a record and recommends what to do next.", "Recommends only. A person decides."),
    ]
    roster_html = card("Agents", '<div class="app-list-stack">' + "".join(
        f'<div class="app-list-row" style="align-items:flex-start"><span style="flex:1"><strong>{n}</strong><br><span class="app-label">{t}</span><br><span class="app-text">{d}</span><br><span class="app-label">{c}</span></span>'
        f'<label class="app-check"><input type="checkbox" checked> On</label></div>' for n, t, d, c in roster) + "</div>")
    rules = card("How agents work here", '<div class="app-list-stack">'
                 f'<div class="app-list-row">{ic("lock")}<span>Agents read records and propose. A person approves at each control point.</span></div>'
                 f'<div class="app-list-row">{ic("lock")}<span>An agent never moves a record’s status or approves on anyone’s behalf.</span></div>'
                 f'<div class="app-list-row">{ic("clipboard-text")}<span>Everything an agent does is written to the record’s Activity, with the agent named as the actor.</span></div></div>')
    body = f"""<main class="app-page-wide">
{page_header("Quality agents", "Agents that work alongside the team, with people approving at defined control points", pill("Phase 4 preview", "info"))}
<div class="app-stack">
<p class="mock-note" style="align-self:flex-start">Phase 4 of the solution brief. The screens leave room for agents now; this shows where their work and approvals would appear.</p>
{grid(4, kpi("Agents on", "4"), kpi("Waiting for approval", "3"), kpi("Actions this week", "5"), kpi("Approved by people", "2"))}
<div class="app-split"><div class="app-split-main">{queue}{log}</div><aside class="app-split-side app-stack">{roster_html}{rules}</aside></div>
</div>
</main>"""
    return shell("Quality agents", "", body)


# ======================================================================
# Linking the new screens into the pages that already exist
# ======================================================================
def link_existing_screens():
    """Point the menu, home and the SCAR links in the existing screens at the new pages. Safe to run more than once."""
    import re
    out = DOCS / APP
    menu = [("arrows-clockwise", "SCAR", "scar-list.html"), ("tree-structure", "Lot Trace", "lot-trace.html"),
            ("list-checks", "My Work", "my-actions.html"), ("gear", "Administration", "admin.html")]
    skip = {name for name, _ in SCREENS}
    for path in sorted(out.glob("*.html")):
        if path.name in skip:
            continue
        text = path.read_text(encoding="utf-8")
        new = text
        for icon, label, href in menu:
            new = new.replace(f'<a href="#"><svg class="i" aria-hidden="true"><use href="../../assets/icons.svg#{icon}"/></svg>{label}</a>',
                              f'<a href="{href}"><svg class="i" aria-hidden="true"><use href="../../assets/icons.svg#{icon}"/></svg>{label}</a>')
        new = new.replace('href="#">SCAR-2026-00024</a>', 'href="scar-workspace.html">SCAR-2026-00024</a>')
        new = new.replace('<a class="app-card app-card-sm app-stack" href="#"><span class="app-icon-badge"><svg class="i" aria-hidden="true"><use href="../../assets/icons.svg#tree-structure"/>',
                          '<a class="app-card app-card-sm app-stack" href="lot-trace.html"><span class="app-icon-badge"><svg class="i" aria-hidden="true"><use href="../../assets/icons.svg#tree-structure"/>')
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(f"Linked {path.name}")


SCREENS = [("qe-create.html", qe_create), ("lot-trace.html", lot_trace), ("scar-list.html", scar_list), ("scar-workspace.html", scar_workspace),
           ("supplier-portal.html", supplier_portal), ("my-actions.html", my_actions), ("admin.html", admin),
           ("assistant.html", assistant_screen), ("agents.html", agents)]


def build():
    out = DOCS / APP
    for name, fn in SCREENS:
        (out / name).write_text(fn(), encoding="utf-8")
        print(f"Wrote {out / name}")
    link_existing_screens()


if __name__ == "__main__":
    build()
