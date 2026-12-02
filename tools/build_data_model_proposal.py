"""Builds docs/quality-engineering/quality-event-capa/data-model-proposal.html: a simplified
version of the QA data model, next to the current one (tools/build_data_model.py).

Edit PROPOSAL here, then run:  python3 tools/build_data_model_proposal.py
Attribute lines are "Name: Type", with a trailing * when mandatory, and optionally " | note".
Start a line with "+ " for a new attribute or "~ " for a changed one. "# " starts a group.
Each entity also lists what it drops, and why.
"""
from html import escape
from pathlib import Path

import build_data_model as current

STANDARD_STATIC = "Id: Text*\nLabel: Text*\nOrder: Integer*\nIs_Active: Boolean*\nColor: Text"
RECORD_LINK = """+ RecordTypeId: RecordType* | Which kind of record: QualityEvent, NCR, MRBReview, CAPA, SCAR, Action…
+ RecordId: Long Integer* | That record's Id"""

PROPOSAL = [
    ("The spine", "spine", "Each record has one required link to the record it came from. Nothing links back up past its parent.", [
        ("QualityEvent", "The issue as it was found. The top of the tree: it links to nothing above it.", """
# Identity and detection
~ ProblemTitle: Text* | Now the only title (EventTitle merged in)
ProblemDescription: Text
EventType: Text
EventSourceId: EventSource*
DateTimeDetected: DateTime*
DetectedById: User*
~ OwnerId: User | Renamed from AssignedOwnerId, like every other record
QualityEventStatusId: QualityEventStatus*
SeverityId: Severity
DueDate: Date
LastUpdatedDate: DateTime
# Location
Plant: Text
Site: Text
Department: Text
ProductionArea: Text
WorkCenter: Text
ProductionLine: Text
# Defect details
DefectCategory: Text
DefectCodeId: DefectCode
FailureMode: Text
SpecificationRequirement: Text
ExpectedMeasurement: Text
ActualMeasurement: Text
UnitOfMeasure: Text
DetectionMethod: Text
# Quantities found
QuantityProduced: Decimal
QuantityInspected: Decimal
QuantityFailed: Decimal
# Risk and impact
Probability: Integer
Detectability: Integer
RiskScore: Integer | Calculated on save from severity, probability and detectability
~ CustomerImpacted: Boolean | One flag plus notes (was CustomerImpact and CustomerImpactKnown here, CustomerImpact on NCR)
+ CustomerImpactNotes: Text
SafetyImpacted: Boolean
~ SafetyImpactNotes: Text | Renamed from SafetyImpact
~ RegulatoryImpacted: Boolean | Moved from NCR
# Immediate actions
ImmediateActionNotes: Text
StopProduction: Boolean
QuarantineMaterial: Boolean
Perform100PercentInspection: Boolean
BlockShipment: Boolean
NotifyQualityManager: Boolean
NotifySupplier: Boolean""",
         ["EventTitle (same as ProblemTitle)",
          "ProductionStopRequired (same as StopProduction)",
          "CustomerImpactKnown (same as CustomerImpacted)",
          "Product, Material, Lot, SerialNumber, Supplier, PurchaseOrder, Receipt, WorkOrder, ProductionOperation: moved to AffectedItem",
          "QuantityAffected, QuantitySuspect: moved to AffectedItem, one per lot or part"]),
        ("AffectedItem", "New. A lot, part, serial or receipt involved in a Quality Event. The only place traceability is recorded: NCRs, MRB reviews, SCARs and holds read it from here.", """
+ QualityEventId: QualityEvent* | Its one parent
+ ProductId: Product
+ MaterialId: Material
+ LotId: Lot
+ SerialNumberId: SerialNumber
+ SupplierId: Supplier
+ PurchaseOrderId: PurchaseOrder
+ ReceiptId: Receipt
+ WorkOrderId: WorkOrder
+ ProductionOperationId: ProductionOperation
+ InventoryLocationId: InventoryLocation | Where it is now
+ SupplierLot: Text
+ QuantityAffected: Decimal
+ QuantitySuspect: Decimal""",
         []),
        ("NCR", "Nonconformance Report: the formal record of a Quality Event's nonconforming material.", """
# Identity
NCRNumber: Text*
QualityEventId: QualityEvent* | Its one parent. Problem, defect and items come from here
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
NCRStatusId: NCRStatus*
ResponsibleDepartment: Text
+ CAPAId: CAPA | The CAPA that addresses it, if any. One CAPA can address several NCRs
# Nonconformance
Requirement: Text
~ ObservedCondition: Text | Now the only one (ActualCondition merged in)
DefectType: Text
# Disposition and risk
~ ProposedDispositionId: DispositionType | Was free text
RiskClassificationId: RiskClassification
# What it needs
MRBRequired: Boolean
CAPARequired: Boolean
SCARRequired: Boolean""",
         ["Product, Material, Lot, SerialNumber, WorkOrder, Supplier, PurchaseOrder, Receipt, InventoryLocation, DefectCode, SupplierLot: read from the event's AffectedItems",
          "ProblemTitle, ProblemDescription: read from the Quality Event",
          "ActualCondition (same as ObservedCondition)",
          "QuantityAffected, QuantitySuspect: from AffectedItem",
          "ImmediateAction: from the event's ImmediateActionNotes; containment steps are Actions",
          "ContainmentStatus: shown from its containment Actions",
          "CustomerImpact, RegulatoryImpact: moved to the Quality Event"]),
        ("MRBReview", "A Material Review Board review of an NCR's material.", """
NCRId: NCR* | Its one parent
ReviewDate: DateTime*
ReviewedById: User*
OwnerId: User
~ MRBStatusId: MRBStatus* | Now mandatory, and MRBStatus has the standard lookup shape
CustomerExposure: Text
EngineeringInformation: Text
ProposedDispositionId: DispositionType
EstimatedDispositionCost: Currency""",
         ["QualityEventId: reached through the NCR",
          "LotId, InventoryLocationId, QuantityAffected: from the event's AffectedItems",
          "DefectDescription, Specification: from the NCR and Quality Event",
          "ApprovalHistoryId: pointed the wrong way (one review, one approval). Approvals now point at the review"]),
        ("MRBDisposition", "The board's decision on a review. Several rows when the material is split (some reworked, some scrapped).", """
MRBReviewId: MRBReview* | Its one parent
~ DispositionTypeId: DispositionType* | One disposition lookup (MRBDispositionType merged in)
+ AffectedItemId: AffectedItem | Which lot or part, when the review covers more than one
+ Quantity: Decimal | How much gets this disposition
DispositionDate: DateTime*
DispositionById: User*
Comments: Text""",
         []),
        ("CAPA", "Corrective and Preventive Action. NCRs point at the CAPA that addresses them.", """
# Identity
~ CAPANumber: Text* | Now mandatory, like NCRNumber and SCARNumber
~ Title: Text* | Now mandatory
Description: Text
CategoryId: CAPACategory*
CAPAStatusId: CAPAStatus*
SeverityId: Severity
SourceId: CAPASource | Where it came from: Quality Event, NCR, SCAR, audit, trend…
QualityEventId: QualityEvent | Set when it comes from an event. Empty for audits and trends
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
DueDate: Date
# Problem
ProblemStatement: Text
BusinessImpact: Text
Scope: Text
# Effectiveness and closure
ReviewPeriodDays: Integer
ClosedOn: DateTime
ClosedById: User""",
         ["NCRId: NCRs point at their CAPA instead (NCR.CAPAId), so a CAPA can address several",
          "SCARId: see open question 3",
          "InvestigationSummary, ConfirmedRootCause, EscapePoint: kept on RootCause only",
          "EffectivenessResult, VerifiedById, VerificationDate: kept on EffectivenessCheck only",
          "ReopenReason, ReopenedById: a CAPA can be reopened more than once, so each reopen is an AuditLog entry with its reason"]),
        ("SCAR", "Supplier Corrective Action Request.", """
# Identity
SCARNumber: Text*
~ NCRId: NCR* | Its one parent, now mandatory
SupplierId: Supplier* | Who it's addressed to
SupplierContactId: SupplierContact
SCARStatusId: SCARStatus*
SeverityId: Severity
+ OwnerId: User | Like every other record
# Content
SupplierPartNumber: Text
ProblemStatement: Text
EvidenceSummary: Text
ManufacturerVerificationNote: Text
# Dates
IssueDate: Date
ResponseDueDate: Date
SupplierAcknowledgementDate: Date""",
         ["QualityEventId: reached through the NCR",
          "ProductId, MaterialId, PurchaseOrderId, ReceiptId, InternalPartNumber, SupplierLot, QuantityAffected: from the event's AffectedItems",
          "SupplierSite: on Supplier",
          "EvidenceId: files point at the SCAR instead"]),
    ]),
    ("Work on a record", "work", "The child rows the spine records own.", [
        ("Action", "Every task: containment on an NCR, corrective or preventive work on a CAPA, follow-ups on a Quality Event. One table, so My Actions is one query.", """
+ ActionTypeId: ActionType* | Containment, Corrective, Preventive, Verification, Follow-up
~ QualityEventId: QualityEvent | Exactly one of QualityEventId, NCRId and CAPAId is set,
+ NCRId: NCR | checked by the CreateAction server action
~ CAPAId: CAPA | (was SourceEntityType plus optional links)
ActionDescription: Text*
OwnerId: User*
Department: Text
DueDate: Date
Priority: Integer
ActionStatusId: ActionStatus*
CompletionDate: Date
ApprovalRequired: Boolean
VerifiedById: User
VerificationDate: DateTime
ImplementationNotes: Text
# Containment results (containment actions only)
~ QuantityInspected: Decimal | Moved from ContainmentAction
~ QuantityAccepted: Decimal
~ QuantityRejected: Decimal""",
         ["SourceEntityType: the ActionType and the one parent link say it",
          "EvidenceId: files point at the action instead"]),
        ("ContainmentAction", "Removed. It linked to an Action and then repeated its owner, due date, status, completion date and evidence. A containment step is now an Action with ActionType Containment, which keeps the three inspection counts.", "", []),
        ("RootCause", "A root cause found by a CAPA's investigation.", """
~ CAPAId: CAPA* | Its one parent. See open question 2
RootCauseCategoryId: RootCauseCategory*
~ Statement: Text* | Renamed from RootCause, now mandatory
+ IsConfirmed: Boolean* | Replaces the separate ConfirmedRootCause text
~ InvestigationSummary: Text | Renamed from InvestigativeSummary
~ EscapePoint: Text | Renamed from EscapePointText""",
         ["QualityEventId, NCRId, SCARId: four optional parents, with nothing saying which one to fill. A SCAR's root cause is in its 8D response (D4)",
          "ConfirmedRootCause: IsConfirmed instead",
          "EvidenceId: files point at the root cause instead"]),
        ("RootCauseAnalysis", "The “Why” rows of a root cause (5 Whys).", """
~ RootCauseId: RootCause* | Now mandatory
~ Order: Integer* | Now mandatory
Question: Text
Answer: Text""",
         []),
        ("EffectivenessCheck", "Whether a CAPA's fix worked.", """
CAPAId: CAPA* | Its one parent
Criteria: Text
MeasurementMethod: Text
CheckDate: DateTime
CheckedById: User*
~ ResultId: EffectivenessResult | Was free text: Effective, Partially effective, Not effective
Comments: Text""",
         ["ActionId: the check belongs to the CAPA. If it's scheduled as a task, that task is an Action of type Verification"]),
        ("SCAR8DResponse", "One step of the supplier's 8D answer to a SCAR.", """
SCARId: SCAR* | Its one parent
StepCode: Text*
StepTitle: Text
ResponseText: Text
ManufacturerComment: Text
~ ReviewStatusId: ReviewStatus | Was free text
SubmittedDate: DateTime""",
         ["AttachmentFileId: files point at the response instead"]),
        ("QualityHold", "A hold on material until it's released.", """
HoldNumber: Text*
+ AffectedItemId: AffectedItem* | What's held. The event and NCR are reached through it
InventoryLocationId: InventoryLocation | Where it's held
Quantity: Decimal
Reason: Text
DatePlaced: DateTime
PlacedById: User
~ QualityHoldStatusId: QualityHoldStatus* | Was free text
~ ReleasedById: User | Renamed from ReleaseAuthorizationId
ReleaseDate: DateTime""",
         ["QualityEventId, NCRId, LotId, MaterialId: through AffectedItem"]),
    ]),
    ("Attached to any record", "cross", "These point at the record they belong to, with a record type and Id. No record points at them, which removes every loop that ran through File.", [
        ("File", "An attachment on any record.", RECORD_LINK + """
FileName: Text*
AttachmentCategoryId: AttachmentCategory*
Description: Text
UploadedById: User*
UploadDate: DateTime*
ContentType: Text
FileSize: Long Integer
FileContent: Binary Data
FileUrl: Text | For files stored elsewhere. Use FileContent or FileUrl, not both""",
         ["QualityEventId, CAPAId, NCRId, EffectivenessCheckId, RelatedEntityType: RecordType and RecordId instead"]),
        ("Approval", "One approver's decision on a record: an MRB review, a CAPA closure…", RECORD_LINK + """
ApproverId: User*
+ RequestedDate: DateTime*
~ ApprovalDate: DateTime | Now optional: empty until the approver decides
~ ApprovalStatusId: ApprovalStatus* | Was free text: Pending, Approved, Rejected, Information requested
Comments: Text""",
         ["EntityType: RecordType instead. It had no record Id, so an approval couldn't say which record it was for"]),
        ("Comment", "", RECORD_LINK + """
CommentText: Text*
CreatedById: User*
CreatedDate: DateTime*""",
         ["EntityType: RecordType instead. It had no record Id"]),
        ("AuditLog", "Every change, status move and reopen, with its reason.", RECORD_LINK + """
ActionType: Text*
PerformedById: User*
PerformedDate: DateTime*
Details: Text""",
         ["EntityType, QualityEventId: RecordType and RecordId instead, so it works for every record"]),
    ]),
    ("Master and traceability data", "master", "Unchanged except for these. If this data is synced from an ERP, it should follow the ERP's shape.", [
        ("Supplier", "", "SupplierName: Text*\nSupplierSite: Text",
         ["ContactId: Supplier and SupplierContact pointed at each other. SupplierContact.IsPrimary marks the main contact"]),
        ("SupplierContact", "", "SupplierId: Supplier*\nContactName: Text*\nPhoneNumber: Phone\nEmail: Email\n+ IsPrimary: Boolean | The supplier's main contact", []),
        ("Receipt", "", "ReceiptNumber: Text*\nPurchaseOrderId: PurchaseOrder\nReceiptDate: Date\nQuantityReceived: Decimal",
         ["SupplierId: reached through the purchase order"]),
        ("SerialNumber", "", "SerialNumberValue: Text*\n~ LotId: Lot* | Now mandatory",
         ["ProductId: reached through the lot"]),
    ]),
    ("Static entities (lookups)", "static", "Every lookup has the same shape. MRBStatus moves to it; MRBDispositionType merges into DispositionType.", [
        ("Standard lookups", "AttachmentCategory, CAPACategory, CAPASource, CAPAStatus, DispositionType, EventSource, MRBStatus, NCRStatus, RiskClassification, RootCauseCategory, SCARStatus, Severity, plus new: ActionType, ApprovalStatus, EffectivenessResult, QualityHoldStatus, RecordType, ReviewStatus.", STANDARD_STATIC, ["MRBDispositionType: merged into DispositionType"]),
        ("ActionStatus, QualityEventStatus", "The standard set plus IsFinal.", STANDARD_STATIC + "\nIsFinal: Boolean", []),
    ]),
]

SUMMARY_FLOW = [("QualityEvent", "AffectedItem, Action, files, comments"),
                ("NCR", "MRBReview → MRBDisposition, SCAR → SCAR8DResponse, Action"),
                ("CAPA", "RootCause → RootCauseAnalysis, Action, EffectivenessCheck")]

PRINCIPLES = [
    "<strong>One parent.</strong> Each record has one required link to the record it came from: NCR → Quality Event, MRB review → NCR, SCAR → NCR, disposition → review. No shortcut links to a grandparent.",
    "<strong>Record facts once.</strong> Traceability (lot, part, supplier, PO…) lives on <code>AffectedItem</code>, under the Quality Event. Problem text and impact live on the Quality Event. Records further down read them, so they can't drift apart.",
    "<strong>Attachments point at their record.</strong> File, Approval, Comment and AuditLog carry a <code>RecordType</code> and <code>RecordId</code>. No record points at a File, which removes every loop in the model.",
    "<strong>One table per kind of thing.</strong> One Action table for every task, one disposition lookup, one root cause entity.",
    "<strong>Statuses are lookups.</strong> Every status and result is a static entity with the standard shape, never free text.",
]

QUESTIONS = [
    "<strong>Can an NCR cover only some of a Quality Event's items?</strong> The proposal assumes an NCR covers all of them. If not, add an <code>NCRId</code> to <code>AffectedItem</code>.",
    "<strong>Where does root cause work happen?</strong> The NCR statuses include Root Cause, CAPA Actions and Effectiveness. If that work is done in the NCR's CAPA, <code>RootCause</code> belongs to the CAPA alone, as proposed. If an NCR can find a root cause without a CAPA, RootCause gets an NCR parent too, with exactly one of the two set.",
    "<strong>Does a SCAR ever start an internal CAPA?</strong> The CAPA list mockup shows SCAR as a possible source. If that's real, add <code>SCAR.CAPAId</code>, the same way NCRs point at their CAPA.",
    "<strong>Is QuantityFailed the same as the items' QuantityAffected?</strong> If so, drop it and total the AffectedItems.",
    "<strong>Is there real data in these tables?</strong> If there is, the steps below need a migration action for each moved field. If not, the entities can just be changed.",
]

STEPS = [
    "Add the new lookups (ActionType, ApprovalStatus, EffectivenessResult, QualityHoldStatus, RecordType, ReviewStatus) and move MRBStatus to the standard shape.",
    "Add <code>AffectedItem</code>. If there's data, copy each Quality Event's traceability fields into one AffectedItem row.",
    "Add <code>RecordTypeId</code> and <code>RecordId</code> to File, Approval, Comment and AuditLog, and fill them from the old links.",
    "Add <code>NCR.CAPAId</code> and fill it from <code>CAPA.NCRId</code>. Move ContainmentAction's counts onto its Action.",
    "Point the screens and server actions at the new fields. The mockups already show the data this way.",
    "Delete the dropped attributes and ContainmentAction last, once nothing references them. Service Studio lists any remaining references.",
]


def anchor(name):
    return "p-" + name.split(",")[0].strip().lower()


ENTITY_NAMES = {n for _, _, _, ents in PROPOSAL for n, _, _, _ in ents}


def type_cell(t):
    return f'<a class="inl" href="#{anchor(t)}">{escape(t)}</a>' if t in ENTITY_NAMES else escape(t)


def table(spec):
    rows = []
    for line in spec.strip().splitlines():
        line = line.strip()
        if line.startswith("# "):
            rows.append(f'<tr><td class="grp" colspan="3">{escape(line[2:])}</td></tr>')
            continue
        tag = ""
        if line[:2] in ("+ ", "~ "):
            tag = '<span class="ours">New</span>' if line[0] == "+" else '<span class="wip">Changed</span>'
            line = line[2:]
        attr, _, note = line.partition(" | ")
        name, typ = (s.strip() for s in attr.split(":", 1))
        req = typ.endswith("*")
        typ = typ.rstrip("*")
        mark = ' <span class="req" title="Mandatory">*</span>' if req else ""
        rows.append(f"<tr><td><code>{escape(name)}</code>{mark}{tag}</td><td>{type_cell(typ)}</td>"
                    f'<td class="muted">{escape(note.strip())}</td></tr>')
    return ('<div class="dm-wrap"><table class="dm"><thead><tr><th>Attribute</th><th>Type</th><th>Note</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def links(model_entities, names, skip):
    """Count attributes that point at another non-lookup entity."""
    n = 0
    for _, spec in model_entities:
        for line in spec.strip().splitlines():
            line = line.strip().lstrip("+~ ")
            if not line or line.startswith("#") or ":" not in line:
                continue
            typ = line.split(":", 1)[1].split("|")[0].strip().rstrip("*")
            if typ in names and typ not in skip:
                n += 1
    return n


def counts():
    static = {"static"}
    cur = [(n, s) for _, g, ents in current.MODEL if g not in static for n, _, s in ents]
    cur_names = {n for n, _ in cur}
    # The proposal only lists the master entities it changes; the rest are unchanged.
    changed_master = {n for _, g, _, ents in PROPOSAL if g == "master" for n, _, _, _ in ents}
    new = [(n, s) for _, g, _, ents in PROPOSAL if g not in static for n, _, s, _ in ents if s]
    new += [(n, s) for _, g, ents in current.MODEL if g == "master" for n, _, s in ents if n not in changed_master]
    new_names = {n for n, _ in new}
    return (len(cur), links(cur, cur_names, set()), len(new), links(new, new_names, set()))


def build():
    home = '<nav class="mock-home" aria-label="Mockup navigation"><a href="../../index.html"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Mockups home</a></nav>'
    ce, cl, ne, nl = counts()
    tree = "".join(f'<div class="flow"><b>{escape(p)}</b><i>→</i>{escape(c)}</div>' for p, c in SUMMARY_FLOW)
    out = [
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Data Model Proposal</title>",
        '<link rel="stylesheet" href="../../assets/site.css"></head>',
        f"<body><main>{home}",
        '<p class="crumbs"><a href="../index.html">Quality / Engineering</a> › <a href="index.html">Quality Event &amp; Corrective Action Management</a> › <a href="data-model.html">Data model</a> ›</p>',
        '<h1>Data model: simplification proposal <span class="wip">Proposal</span></h1>',
        '<p>A simpler version of the <a class="inl" href="data-model.html">current data model</a> in <code>VS_MFG_QualityAssurance</code>. '
        "Nothing here is built yet. The record types and screens stay the same: the change is how the entities link to each other and where each fact is kept. "
        "Generated by <code>tools/build_data_model_proposal.py</code>.</p>",
        '<div class="toc"><a href="#why">Why</a><a href="#principles">Principles</a>'
        + "".join(f'<a href="#{gid}">{escape(g)}</a>' for g, gid, _, _ in PROPOSAL)
        + '<a href="#questions">Open questions</a><a href="#steps">How to get there</a></div>',
        '<h2 id="why">Why</h2><div class="card">'
        "<p>The current model's core shape is right: Quality Event → NCR → MRB, CAPA and SCAR. What makes it hard to work with is on top of that:</p><ul>"
        "<li><strong>Shortcut links.</strong> Records link to their grandparents as well as their parents (an MRB review links to its NCR and to that NCR's Quality Event and lot). The two can disagree.</li>"
        "<li><strong>Copied traceability.</strong> Quality Event, NCR and SCAR each keep their own product, material, lot, supplier, PO and receipt links, 9 to 11 each.</li>"
        "<li><strong>Two real loops.</strong> Records point at File through their evidence fields while File points back at records, and Supplier and SupplierContact point at each other.</li>"
        "<li><strong>Repeated fields and tables.</strong> Pairs that mean the same thing (StopProduction and ProductionStopRequired), root cause fields on both CAPA and RootCause, and ContainmentAction repeating Action.</li>"
        "<li><strong>Records that can't say what they belong to.</strong> Approval and Comment have an entity type but no record Id.</li></ul>"
        f"<p><strong>Links between records: {cl} today, {nl} in this proposal.</strong> Entities (not counting lookups): {ce} today, {ne} in this proposal. "
        "User links and lookups aren't counted.</p></div>",
        '<h2 id="principles">Principles</h2><div class="card"><ul>' + "".join(f"<li>{p}</li>" for p in PRINCIPLES) + "</ul>"
        "<p>The tree that results:</p>" + tree + "</div>",
    ]
    for group, gid, intro, ents in PROPOSAL:
        out.append(f'<h2 id="{gid}">{escape(group)}</h2><p class="muted">{escape(intro)}</p>')
        for name, desc, spec, removed in ents:
            d = f'<p class="muted">{escape(desc)}</p>' if desc else ""
            t = table(spec) if spec else ""
            r = ("<p><strong>Dropped:</strong></p><ul>" + "".join(f"<li>{escape(x)}</li>" for x in removed) + "</ul>") if removed else ""
            out.append(f'<div class="card" id="{anchor(name)}"><h3>{escape(name)}</h3>{d}{t}{r}</div>')
    out.append('<h2 id="questions">Open questions</h2><div class="card"><ol>' + "".join(f"<li>{q}</li>" for q in QUESTIONS) + "</ol></div>")
    out.append('<h2 id="steps">How to get there</h2><div class="card"><p>One change at a time, without starting the app over:</p><ol>'
               + "".join(f"<li>{s}</li>" for s in STEPS) + "</ol></div>")
    out.append("</main></body></html>\n")
    path = Path(__file__).resolve().parent.parent / "docs/quality-engineering/quality-event-capa/data-model-proposal.html"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {path}  (links {cl} -> {nl}, entities {ce} -> {ne})")


if __name__ == "__main__":
    build()
