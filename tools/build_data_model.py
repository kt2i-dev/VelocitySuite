"""Builds docs/quality-engineering/quality-event-capa/data-model.html from the entity list below.

Edit MODEL (and RELATIONSHIPS) here, then run:  python3 tools/build_data_model.py
Each attribute is "Name: Type", with a trailing * when mandatory. A line starting with "# "
is a group heading inside the entity's table. Every entity also has an Id (Long Integer,
except the static entities, whose Id is shown).
"""
from html import escape
from pathlib import Path

STANDARD_STATIC = "Id: Text*\nLabel: Text*\nOrder: Integer*\nIs_Active: Boolean*\nColor: Text"

MODEL = [
    ("Quality Event, NCR and holds", "core", [
        ("QualityEvent", "The issue as it was found. Every other quality record starts from or links to one.", """
# Identity and detection
EventTypeId: EventType*
EventTitle: Text
ProblemTitle: Text*
ProblemDescription: Text
EventSourceId: EventSource*
DateTimeDetected: DateTime*
DetectedById: User*
AssignedOwnerId: User
QualityEventStatusId: QualityEventStatus*
SeverityId: Severity
DueDate: Date
LastUpdatedDate: DateTime
# Location
SiteId: Site*
DepartmentId: Department
ProductionArea: Text
WorkCenter: Text
ProductionLine: Text
# Traceability
ProductId: Product
MaterialId: Material
LotId: Lot
SerialNumberId: SerialNumber
SupplierId: Supplier
PurchaseOrderId: PurchaseOrder
ReceiptId: Receipt
WorkOrderId: WorkOrder
ProductionOperationId: ProductionOperation
# Defect details
DefectCategory: Text
DefectCodeId: DefectCode
FailureMode: Text
SpecificationRequirement: Text
ActualMeasurement: Text
ExpectedMeasurement: Text
UnitOfMeasure: Text
DetectionMethod: Text
# Quantities
QuantityProduced: Decimal
QuantityInspected: Decimal
QuantityAffected: Decimal
QuantitySuspect: Decimal
QuantityFailed: Decimal
# Risk and impact
Probability: Integer
Detectability: Integer
RiskScore: Integer
CustomerImpact: Text
CustomerImpactKnown: Text
SafetyImpact: Text
SafetyImpacted: Boolean
# Immediate actions
ImmediateActionNotes: Text
ProductionStopRequired: Boolean
StopProduction: Boolean
QuarantineMaterial: Boolean
Perform100PercentInspection: Boolean
BlockShipment: Boolean
NotifyQualityManager: Boolean
NotifySupplier: Boolean"""),
        ("NCR", "Nonconformance Report.", """
# Identity
NCRNumber: Text*
QualityEventId: QualityEvent*
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
NCRStatusId: NCRStatus*
ResponsibleDepartment: Text
# Traceability
ProductId: Product
MaterialId: Material
LotId: Lot
SerialNumberId: SerialNumber
WorkOrderId: WorkOrder
SupplierId: Supplier
PurchaseOrderId: PurchaseOrder
ReceiptId: Receipt
InventoryLocationId: InventoryLocation
DefectCodeId: DefectCode
SupplierLot: Text
# Problem description
ProblemTitle: Text
ProblemDescription: Text
Requirement: Text
ObservedCondition: Text
ActualCondition: Text
DefectType: Text
# Quantities
QuantityAffected: Decimal
QuantitySuspect: Decimal
# Containment and risk
ImmediateAction: Text
ContainmentStatus: Text
ContainmentVerificationResul: Text
ContainmentVerificationComme: Text
ContainmentVerificationDate: Date
VerifiedById: User
ProposedDisposition: Text
RiskClassificationId: RiskClassification
# Flags
MRBRequired: Boolean
CAPARequired: Boolean
SCARRequired: Boolean
CustomerImpact: Boolean
RegulatoryImpact: Boolean"""),
        ("NCRInvestigation", "The NCR's investigation: method, findings and conclusion.", """
NCRId: NCR*
OwnerId: User
TargetDate: Date
ActualDate: Date
StatusId: InvestigationStepStatus
AnalysisMethodId: AnalysisMethod
Findings: Text
Conclusion: Text"""),
        ("NCRInvestigationStep", "", """
NCRId: NCR*
StepNumber: Integer
Description: Text
ResponsibleId: User
PlannedDate: Date
ActualDate: Date
StatusId: InvestigationStepStatus
Notes: Text"""),
        ("NCRInvestigationTeamMember", "", "NCRId: NCR*\nUserId: User*"),
        ("NCRNextStep", "", "NCRId: NCR*\nTaskDescription: Text\nDueDate: Date\nAssignedToId: User\nIsCompleted: Boolean"),
        ("NCRRecommendation", "", "NCRId: NCR*\nText: Text"),
        ("ContainmentAction", "A containment step on an NCR, with its inspection counts.", """
NCRId: NCR*
ActionId: Action*
OwnerId: User*
StatusId: ActionStatus*
DueDate: Date
CompletionDate: Date
EvidenceId: File
EvidenceRequired: Boolean
QuantityInspected: Decimal
QuantityAccepted: Decimal
QuantityRejected: Decimal"""),
        ("Escalation", "", "QualityEventId: QualityEvent*\nEscalationType: Text\nDescription: Text\nIsCompleted: Boolean\nCreatedOn: DateTime\nCreatedById: User"),
        ("QualityHold", "A hold on material until it's released.", """
HoldNumber: Text*
QualityEventId: QualityEvent
NCRId: NCR
LotId: Lot
MaterialId: Material
InventoryLocationId: InventoryLocation
Quantity: Decimal
Reason: Text
DatePlaced: DateTime
PlacedById: User
QualityHoldStatus: QualityHoldStatus
ReleaseAuthorizationId: User
ReleaseDate: DateTime"""),
    ]),
    ("CAPA, root cause and effectiveness", "capa", [
        ("CAPA", "Corrective and Preventive Action.", """
# Identity
CAPANumber: Text
Title: Text
Description: Text
CategoryId: CAPACategory*
CAPAStatusId: CAPAStatus*
SeverityId: Severity
SourceId: CAPASource
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
DueDate: Date
# Links
QualityEventId: QualityEvent
NCRId: NCR
SCARId: SCAR
# Investigation
ProblemStatement: Text
BusinessImpact: Text
Scope: Text
InvestigationSummary: Text
ConfirmedRootCause: Text
EscapePoint: Text
# Effectiveness and closure
EffectivenessResult: Text
ReviewPeriodDays: Integer
VerifiedById: User
VerificationDate: DateTime
ClosedOn: DateTime
ClosedById: User
ReopenReason: Text
ReopenedById: User"""),
        ("EffectivenessCheck", "Whether a CAPA's fix worked.", """
CAPAId: CAPA*
CheckedById: User*
ActionId: Action
CheckDate: DateTime
Criteria: Text
MeasurementMethod: Text
Result: Text
Comments: Text"""),
        ("EffectivenessCriterion", "A measure a CAPA's fix is judged by.", """
CAPAID: CAPA
Name: Text
MeasurementMethod: Text
BaselineValue: Text
TargetValue: Text
CurrentResult: Text
Statusid: EffectivenessStatus
Comments: Text
CreatedOn: DateTime
CreatedById: User
UpdatedOn: DateTime
UpdatedById: User"""),
        ("RootCause", "A root cause found for a Quality Event, NCR, CAPA or SCAR.", """
RootCauseCategoryId: RootCauseCategory*
QualityEventId: QualityEvent
NCRId: NCR
CAPAId: CAPA
SCARId: SCAR
EvidenceId: File
InvestigativeSummary: Text
RootCause: Text
ConfirmedRootCause: Text
EscapePointText: Text"""),
        ("RootCauseAnalysis", "The “Why” rows of a root cause (5 Whys).", "RootCauseId: RootCause\nQuestion: Text\nAnswer: Text\nOrder: Integer"),
        ("Action", "A task assigned to someone.", """
# Task
ActionNumber: Integer
ActionDescription: Text*
ActionDetails: Text
ExpectedOutcome: Text
ActionType: Text
ActionTypeId: ActionType
ActionScopeId: ActionScope
LinkedSectionId: ActionSection
PriorityId: Priority
Department: Text
# People and dates
OwnerId: User*
AssignedById: User
CreatedOn: DateTime
plannedStartDate: Date
DueDate: Date
CompletionDate: Date
# Progress
ActionStatusId: ActionStatus*
Progress: Integer
ImplementationNotes: Text
ApprovalRequired: Boolean
EvidenceRequired: Boolean
EvidenceId: File
NoteUploadedDate: Date
NoteUploadedby: User
VerifiedById: User
VerificationDate: DateTime
# Record it belongs to
SourceEntityType: Text
QualityEventId: QualityEvent
NCRId: NCR
MRBReviewId: MRBReview
CAPAId: CAPA
SCARId: SCAR"""),
    ]),
    ("MRB", "mrb", [
        ("MRBReview", "A Material Review Board review of an NCR's material.", """
# Identity
MRBNumber: Text
NCRId: NCR*
ReviewDate: DateTime*
ReviewedById: User*
OwnerId: User
MRBStatusId: MRBStatus
QualityEventId: QualityEvent
# Material
LotId: Lot
InventoryLocationId: InventoryLocation
QuantityAffected: Decimal
# Review content
DefectDescription: Text
CustomerExposure: Text
Specification: Text
EngineeringInformation: Text
# Disposition
ProposedDispositionId: DispositionType
EstimatedDispositionCost: Currency
ApprovalHistoryId: Approval"""),
        ("MRBDisposition", "The board's decision on a review.", """
MRBReviewId: MRBReview*
DispositionTypeId: MRBDispositionType*
DispositionDate: DateTime*
DispositionById: User*
Comments: Text"""),
        ("Approval", "", """
EntityType: Text*
ApproverId: User*
ApprovalDate: DateTime*
ApprovalStatus: ApprovalStatus*
Comments: Text"""),
    ]),
    ("Supplier and SCAR", "scar", [
        ("SCAR", "Supplier Corrective Action Request.", """
# Identity
SCARNumber: Text*
SupplierId: Supplier*
SupplierSite: Text
SupplierContactId: SupplierContact
SCARStatusId: SCARStatus*
SeverityId: Severity
# Links
QualityEventId: QualityEvent
NCRId: NCR
ProductId: Product
MaterialId: Material
PurchaseOrderId: PurchaseOrder
ReceiptId: Receipt
# Part and lot
SupplierPartNumber: Text
InternalPartNumber: Text
SupplierLot: Text
QuantityAffected: Decimal
# Content
ProblemStatement: Text
EvidenceSummary: Text
ManufacturerVerificationNote: Text
EvidenceId: File
# Dates
IssueDate: Date
ResponseDueDate: Date
SupplierAcknowledgementDate: Date"""),
        ("SCAR8DResponse", "One step of the supplier's 8D answer to a SCAR.", """
SCARId: SCAR*
StepCode: Text*
StepTitle: Text
ResponseText: Text
ManufacturerComment: Text
ReviewStatus: ReviewStatus
SubmittedDate: DateTime
AttachmentFileId: File"""),
        ("Supplier", "", "SupplierName: Text*\nSupplierSite: Text"),
        ("SupplierContact", "", "SupplierId: Supplier*\nContactName: Text*\nPhoneNumber: Phone\nEmail: Email\nIsPrimary: Boolean"),
        ("PurchaseOrder", "", "PurchaseOrderNumber: Text*\nSupplierId: Supplier\nOrderDate: Date\nTotalAmount: Currency"),
        ("Receipt", "", "ReceiptNumber: Text*\nPurchaseOrderId: PurchaseOrder\nSupplierId: Supplier\nReceiptDate: Date\nQuantityReceived: Decimal"),
    ]),
    ("Master and traceability data", "master", [
        ("Customer", "", "CustomerName: Text*\nContactName: Text\nPhoneNumber: Phone\nEmail: Email"),
        ("DefectCode", "", "Code: Text*\nDescription: Text"),
        ("Department", "", "Name: Text*\nDescription: Text\nActive: Boolean"),
        ("EventType", "", "Name: Text*\nDescription: Text\nActive: Text*"),
        ("InventoryLocation", "", "LocationName: Text*\nDescription: Text"),
        ("Lot", "", "LotNumber: Text*\nProductId: Product\nMaterialId: Material\nBatchNumber: Text\nSupplierLotNumber: Text\nProductionDate: Date\nWorkOrderId: WorkOrder"),
        ("LotGenealogy", "Parent/child links between lots: splits, merges, rework and multi-level BOMs.", "ParentLotId: Lot*\nChildLotId: Lot*"),
        ("Material", "", "MaterialNumber: Text*\nDescription: Text\nRevision: Text\nSupplierId: Supplier"),
        ("Product", "", "ProductNumber: Text*\nDescription: Text\nRevision: Text\nMaterialId: Material"),
        ("ProductionOperation", "", "OperationName: Text*\nWorkOrderId: WorkOrder\nMachine: Text\nTool: Text\nShift: Text\nOperatorId: User"),
        ("SerialNumber", "", "SerialNumberValue: Text*\nLotId: Lot\nProductId: Product"),
        ("Shipment", "", "ShipmentNumber: Text*\nCustomerId: Customer\nShipmentDate: Date\nLotId: Lot\nQuantityShipped: Decimal"),
        ("Site", "", "Name: Text*\nDescription: Text\nActive: Boolean*"),
        ("WorkOrder", "", "WorkOrderNumber: Text*\nProductId: Product\nQuantity: Decimal\nStartDate: Date\nEndDate: Date"),
    ]),
    ("Attached to records", "cross", [
        ("File", "An attachment on any record.", """
FileName: Text*
AttachmentCategoryId: AttachmentCategory*
Description: Text
UploadedById: User*
UploadDate: DateTime*
RelatedEntityType: Text
FileUrl: Text
FileSize: Long Integer
FileContent: Binary Data
ContentType: Text
QualityEventId: QualityEvent
CAPAId: CAPA
NCRId: NCR
EffectivenessCheckId: EffectivenessCheck
ActionID: Action"""),
        ("AuditLog", "", """
EntityType: Text*
EntityId: Long Integer
ActionType: Text*
PerformedById: User*
PerformedDate: DateTime*
Details: Text
QualityEventId: QualityEvent"""),
        ("Comment", "", "EntityType: Text*\nCommentText: Text*\nCreatedById: User*\nCreatedDate: DateTime*"),
    ]),
    ("Static entities (lookups)", "static", [
        ("Standard lookups", "Text Id. With Color: ActionType, AttachmentCategory, CAPACategory, CAPASource, CAPAStatus, DispositionType, EventSource, MRBDispositionType, NCRStatus, RiskClassification, RootCauseCategory, SCARStatus, Severity. "
         "Without Color: ActionScope, ActionSection, ActionSource, AnalysisMethod, ApprovalStatus, InvestigationStepStatus, QualityHoldStatus, RecordType, ReviewStatus. Their records are under Lookup values below.", STANDARD_STATIC),
        ("ActionStatus, QualityEventStatus", "The standard set plus IsFinal.", STANDARD_STATIC + "\nIsFinal: Boolean"),
        ("Priority, EffectivenessStatus", "Integer Id.", "Id: Integer*\nLabel: Text*\nOrder: Integer*\nIs_Active: Boolean*\ncolor: Text"),
        ("MRBStatus", "Integer Id, with no Order or Is_Active.", "Id: Integer*\nLabel: Text\ncolor: Text"),
        ("DateRangeOption", "Integer Id. A screen filter.", "Id: Integer*\nLabel: Text*\nOrder: Integer*\nIs_Active: Boolean*\nDays: Integer*"),
    ]),
]

# Every lookup's records as they are in the app, in Order: (Id, Label)
def _same(*names):
    return [(n, n) for n in names]


LOOKUP_VALUES = [
    ("QualityEventStatus", [("Draft", "Draft"), ("Submitted", "Submitted"), ("UnderReview", "Under Review"), ("Contained␣", "Contained"),
                            ("Investigation", "Investigation"), ("ActionRequired", "Action Required"), ("Verification", "Verification"),
                            ("Closed", "Closed"), ("Reopened", "Reopened")]),
    ("NCRStatus", [("Draft", "Draft"), ("Submitted", "Submitted"), ("QaTriage", "QA Triage"), ("Containment", "Containment"),
                   ("Investigation", "Investigation"), ("Disposition", "Disposition"), ("RootCause", "Root Cause"),
                   ("CapaActions", "CAPA Actions"), ("Effectiveness", "Effectiveness"), ("QaApproval", "QA Approval"), ("Closed", "Closed")]),
    ("MRBStatus", [("1", "Draft"), ("2", "Under Review"), ("3", "Disposition Approved"), ("4", "Completed")]),
    ("CAPAStatus", [("Initiated", "Initiated"), ("Containment", "Containment"), ("Investigation", "Investigation"), ("RootCause", "Root Cause"),
                    ("CorrectiveActionPlan", "Action Plan"), ("Implementation", "Implementation"), ("EffectivenessVerification", "Effectiveness Verification"),
                    ("QualityApproval", "Quality Approval"), ("Closed", "Closed")]),
    ("SCARStatus", [("Draft", "Draft"), ("Issued", "Issued"), ("SupplierAcknowledged", "Supplier Acknowledged"),
                    ("ContainmentSubmitted", "Containment Submitted"), ("RootCauseSubmitted", "Root Cause Submitted"),
                    ("CorrectiveActionSubmitted", "Corrective Action Submitted"), ("ManufacturerReview", "Manufacturer Review"),
                    ("Implementation", "Implementation"), ("EffectivenessVerification", "Effectiveness Verification"), ("Closed", "Closed")]),
    ("ActionStatus", [("Draft", "Draft (inactive)"), ("NotStarted", "Not Started"), ("InProgress", "In Progress"), ("Completed", "Completed"), ("Verified", "Verified")]),
    ("EffectivenessStatus", [("1", "Pending"), ("2", "Monitoring"), ("3", "Met"), ("4", "Not Met")]),
    ("QualityHoldStatus", [("Pending", "Pending"), ("Active", "Active"), ("PartiallyReleased", "Partially Released"), ("Released", "Released")]),
    ("ApprovalStatus", [("Pending", "Pending"), ("Approved", "Approved"), ("Rejected", "Rejected"), ("InformationRequested", "Information Requested")]),
    ("ReviewStatus", [("Pending", "Pending"), ("Accepted", "Accepted"), ("Rejected", "Rejected"), ("ClarificationRequested", "Clarification Requested")]),
    ("InvestigationStepStatus", [("NotStarted", "Not Started"), ("InProgress", "In Progress"), ("Completed", "Completed")]),
    ("ActionType", _same("Containment", "Inspection", "Supplier", "Corrective", "Validation", "Preventive")),
    ("ActionScope", _same("Internal", "External")),
    ("ActionSection", [("Overview", "Overview"), ("Impact", "Impact"), ("Containment", "Containment"), ("RelatedRecords", "Related Records"),
                       ("Actions", "Actions"), ("Attachments", "Attachments")]),
    ("ActionSource", [("QualityEvent", "Quality Event"), ("NCR", "NCR"), ("MRB", "MRB"), ("CAPA", "CAPA"), ("SCAR", "SCAR")]),
    ("RecordType", _same("QualityEvent", "NCR", "MRBReview", "SCAR", "SCAR8DResponse", "CAPA", "RootCause", "EffectivenessCheck", "QualityHold", "Action")),
    ("Priority", [("1", "Low"), ("2", "Medium"), ("3", "High"), ("4", "Critical")]),
    ("Severity", _same("Low", "Medium", "High", "Critical")),
    ("RiskClassification", _same("Low", "High")),
    ("EventSource", _same("Internal", "Customer", "Supplier")),
    ("DispositionType", [("UseAsIs", "Use As Is"), ("Scrap", "Scrap"), ("Rework", "Rework")]),
    ("MRBDispositionType", _same("Approved", "Rejected")),
    ("AnalysisMethod", [("FiveWhys", "5 Whys"), ("Fishbone", "Fishbone"), ("FaultTree", "Fault Tree"), ("EightD", "8D"), ("Other", "Other")]),
    ("RootCauseCategory", [("Process", "Process"), ("Material", "Material"), ("FiveWhys", "5 Whys"), ("Fishbone", "Fishbone"),
                           ("CausalFactor", "Causal Factor"), ("Other", "Other")]),
    ("CAPACategory", _same("Corrective", "Preventive")),
    ("CAPASource", [("NCR", "NCR"), ("QualityEvent", "Quality Event"), ("CustomerComplaint", "Customer Complaint"), ("Audit", "Audit"), ("SCAR", "SCAR"),
                    ("TrendAnalysis", "Trend Analysis"), ("ManagementReview", "Management Review"), ("UserInitiated", "User Initiated")]),
    ("AttachmentCategory", [("DefectPhoto", "Defect Photo"), ("InspectionReport", "Inspection Report"), ("Document", "Document"), ("Report", "Report"),
                            ("Other", "Other"), ("TestResult", "Test Result"), ("Video", "Video")]),
    ("DateRangeOption", [("1", "All time"), ("2", "Last 7 days"), ("3", "Last 30 days"), ("4", "Last 90 days"), ("5", "Last 365 days")]),
]

DATA_NOTES = [
    "QualityEventStatus <code>Contained</code> has a trailing space in its Id (shown as ␣).",
    "CAPAStatus Action Plan has the Id <code>CorrectiveActionPlan</code>, which doesn't match its record name.",
    "QualityEventStatus.IsFinal is set only on Draft (False) and Closed (True); the others are blank.",
    "ActionStatus Draft is inactive, with Order 0.",
    "Integer Ids are shown as numbers (MRBStatus, EffectivenessStatus, Priority, DateRangeOption).",
]


def status_table(values, removed=(), added=(), changed=None, note=None):
    """values: LOOKUP_VALUES-shaped list. removed / added: (lookup, Id) pairs shown struck through / marked New.
    changed: {lookup: note} shown in a third column."""
    rows = []
    for ent, vals in values:
        cells = []
        for vid, label in vals:
            txt = f"{escape(label)} <span class=\"muted\">({escape(vid)})</span>"
            if (ent, vid) in removed:
                txt = f"<s>{txt}</s>"
            elif (ent, vid) in added:
                txt = f"<strong>{txt}</strong>"
            cells.append(txt)
        third = f"<td class=\"muted\">{changed.get(ent, '')}</td>" if changed is not None else ""
        rows.append(f"<tr><td><code>{ent}</code></td><td>{' · '.join(cells)}</td>{third}</tr>")
    head3 = "<th>Change</th>" if changed is not None else ""
    n = f"<p class=\"muted\">{note}</p>" if note else ""
    return ('<div class="dm-wrap"><table class="dm"><thead><tr><th>Lookup</th><th>Records in order: Label (Id)</th>' + head3 + '</tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>" + n)


RELATIONSHIPS = [
    "A <strong>QualityEvent</strong> has NCRs, CAPAs, SCARs, quality holds, escalations, root causes, files, actions and audit entries.",
    "An <strong>NCR</strong> has MRB reviews, containment actions, an investigation (with steps, team members, next steps and recommendations), root causes, CAPAs, SCARs, holds, actions and files.",
    "An <strong>MRBReview</strong> has MRB dispositions.",
    "A <strong>CAPA</strong> has actions, effectiveness checks, effectiveness criteria, root causes and files.",
    "A <strong>SCAR</strong> has 8D responses.",
    "A <strong>RootCause</strong> has root cause analysis (“Why”) rows.",
    "A <strong>Lot</strong> links to its genealogy (parents and children), serial numbers and shipments, and is referenced by NCRs, Quality Events and quality holds.",
    "A <strong>Supplier</strong> links to materials, purchase orders, receipts and contacts.",
    "A <strong>Product</strong> links to Material, WorkOrder and Lot.",
    "A <strong>QualityEvent</strong> also links to its EventType, Site and Department.",
    "The system <strong>User</strong> and <strong>Role</strong> entities are referenced read-only.",
]

ENTITY_NAMES = {name for _, _, ents in MODEL for name, _, _ in ents}


def anchor(name):
    return "e-" + name.split(",")[0].strip().lower()


def type_cell(t):
    t = t.strip()
    return f'<a class="inl" href="#{anchor(t)}">{escape(t)}</a>' if t in ENTITY_NAMES else escape(t)


def table(spec):
    rows = []
    for line in spec.strip().splitlines():
        line = line.strip()
        if line.startswith("# "):
            rows.append(f'<tr><td class="grp" colspan="2">{escape(line[2:])}</td></tr>')
            continue
        name, typ = (s.strip() for s in line.split(":", 1))
        req = typ.endswith("*")
        typ = typ.rstrip("*")
        mark = ' <span class="req" title="Mandatory">*</span>' if req else ""
        rows.append(f"<tr><td><code>{escape(name)}</code>{mark}</td><td>{type_cell(typ)}</td></tr>")
    return '<table class="dm"><thead><tr><th>Attribute</th><th>Type</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>"


def build():
    home = '<nav class="mock-home" aria-label="Mockup navigation"><a href="../../index.html"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Mockups home</a></nav>'
    out = [
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>QA Data Model</title>",
        '<link rel="stylesheet" href="../../assets/site.css"></head>',
        f"<body><main>{home}",
        '<p class="crumbs"><a href="../index.html">Quality / Engineering</a> › <a href="index.html">Quality Event &amp; Corrective Action Management</a> ›</p><h1>Data model</h1>',
        "<p>The entities in the OutSystems module <code>VS_MFG_QualityAssurance</code>. "
        '<span class="req">*</span> marks a mandatory attribute. Every entity also has an <code>Id</code> '
        "(a Long Integer, except the static entities). Generated by <code>tools/build_data_model.py</code>: edit that, not this page.</p>",
        "<p><strong>Quantities are Decimal, not Integer.</strong> Not everything is counted in pieces: "
        "12.5&nbsp;kg of resin, 37.2&nbsp;m of wire or part of a coil are all real quantities. "
        "The Quality Event records the unit in <code>UnitOfMeasure</code>. "
        "Where a quantity must be a whole number (unit &ldquo;each&rdquo;), the screen enforces it, not the type. "
        "Scores and sequence numbers such as <code>RiskScore</code> and <code>StepNumber</code> are Integer.</p>",
        '<div class="card"><p><strong>Proposed:</strong> a <a class="inl" href="data-model-proposal.html">simplified version of this model</a>, with one parent link per record, traceability recorded once and no duplicate tables or lookups. Not built yet.</p></div>',
        '<div class="toc">' + "".join(f'<a href="#{gid}">{escape(g)}</a>' for g, gid, _ in MODEL) + '<a href="#relationships">Relationships</a><a href="#lookup-values">Lookup values</a></div>',
        '<h2 id="relationships">Relationships</h2><div class="card"><ul>' + "".join(f"<li>{r}</li>" for r in RELATIONSHIPS) + "</ul></div>",
    ]
    for group, gid, ents in MODEL:
        out.append(f'<h2 id="{gid}">{escape(group)}</h2>')
        for name, desc, spec in ents:
            d = f'<p class="muted">{escape(desc)}</p>' if desc else ""
            out.append(f'<div class="card" id="{anchor(name)}"><h3>{escape(name)}</h3>{d}{table(spec)}</div>')
    out.append('<h2 id="lookup-values">Lookup values</h2><div class="card">'
               + status_table(LOOKUP_VALUES, note="As they are in the app, in Order. Screens show the Label, not the Id. "
                              'The <a class="inl" href="data-model-proposal.html#lookups">proposal</a> changes some of these.')
               + "<p><strong>Data notes:</strong></p><ul>" + "".join(f"<li>{n}</li>" for n in DATA_NOTES) + "</ul></div>")
    out.append("</main></body></html>\n")
    path = Path(__file__).resolve().parent.parent / "docs/quality-engineering/quality-event-capa/data-model.html"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {path}")


if __name__ == "__main__":
    build()
