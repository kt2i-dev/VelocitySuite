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
EventType: Text*
EventSourceId: EventSource*
DateTimeDetected: DateTime*
DetectedById: User*
~ OwnerId: User | Renamed from AssignedOwnerId, like every other record
+ CAPAId: CAPA | The CAPA that addresses it, if any. One CAPA can cover several events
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
# Traceability (the only place it's recorded: NCRs, MRB reviews and SCARs read it from here)
ProductId: Product
MaterialId: Material
LotId: Lot
SerialNumberId: SerialNumber
SupplierId: Supplier
~ SupplierLot: Text | Moved from NCR and SCAR
PurchaseOrderId: PurchaseOrder
ReceiptId: Receipt
WorkOrderId: WorkOrder
ProductionOperationId: ProductionOperation
~ InventoryLocationId: InventoryLocation | Moved from NCR: where the material is now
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
QuantityAffected: Decimal
QuantitySuspect: Decimal
# Risk and impact
Probability: Integer
Detectability: Integer
RiskScore: Integer | Calculated on save from severity, probability and detectability
+ CustomerImpacted: Boolean | Replaces CustomerImpactKnown here and CustomerImpact on the NCR
~ CustomerImpactNotes: Text | Renamed from CustomerImpact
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
          "CustomerImpactKnown (same as CustomerImpacted)"]),
        ("NCR", "Nonconformance Report: the formal record of a Quality Event's nonconforming material.", """
# Identity
NCRNumber: Text*
~ QualityEventId: QualityEvent* | Its one parent, one NCR per event (unique index). Problem, defect, traceability and CAPA come from here. An NCR created directly creates its Quality Event first
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
NCRStatusId: NCRStatus*
ResponsibleDepartment: Text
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
         ["Product, Material, Lot, SerialNumber, WorkOrder, Supplier, PurchaseOrder, Receipt, InventoryLocation, DefectCode, SupplierLot: read from the Quality Event",
          "ProblemTitle, ProblemDescription: read from the Quality Event",
          "ActualCondition (same as ObservedCondition)",
          "QuantityAffected, QuantitySuspect: read from the Quality Event",
          "ImmediateAction: from the event's ImmediateActionNotes; containment steps are Actions",
          "ContainmentStatus: shown from its containment Actions",
          "CustomerImpact, RegulatoryImpact: moved to the Quality Event",
          "CAPARequired stays; the CAPA itself is linked on the Quality Event"]),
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
          "LotId, InventoryLocationId, QuantityAffected: read from the Quality Event",
          "DefectDescription, Specification: from the NCR and Quality Event",
          "ApprovalHistoryId: pointed the wrong way (one review, one approval). Approvals now point at the review"]),
        ("MRBDisposition", "The board's decision on a review. Several rows when the material is split (some reworked, some scrapped).", """
MRBReviewId: MRBReview* | Its one parent
~ DispositionTypeId: DispositionType* | One disposition lookup (MRBDispositionType merged in)
+ Quantity: Decimal | How much gets this disposition
DispositionDate: DateTime*
DispositionById: User*
Comments: Text""",
         []),
        ("CAPA", "Corrective and Preventive Action. It links to nothing: Quality Events point at the CAPA that addresses them, so one CAPA can cover several events. A CAPA from an audit or trend has no events.", """
# Identity
~ CAPANumber: Text* | Now mandatory, like NCRNumber and SCARNumber
~ Title: Text* | Now mandatory
Description: Text
CategoryId: CAPACategory*
CAPAStatusId: CAPAStatus*
SeverityId: Severity
SourceId: CAPASource | Where it came from: Quality Event, NCR, SCAR, audit, trend…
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
         ["QualityEventId: pointed the wrong way, allowing only one event per CAPA. Quality Events point at their CAPA instead (QualityEvent.CAPAId)",
          "NCRId: reached through the NCR's Quality Event",
          "SCARId: reached through the SCAR's Quality Event. SourceId records that the CAPA started from a SCAR",
          "InvestigationSummary, ConfirmedRootCause, EscapePoint: kept on RootCause only",
          "EffectivenessResult, VerifiedById, VerificationDate: kept on EffectivenessCheck only",
          "ReopenReason, ReopenedById: a CAPA can be reopened more than once, so each reopen is an AuditLog entry with its reason"]),
        ("SCAR", "Supplier Corrective Action Request. Started from a Quality Event (and so its NCR), or on its own for a supplier audit or repeat poor performance.", """
# Identity
SCARNumber: Text*
QualityEventId: QualityEvent | Its parent. Empty for a supplier audit or repeat poor performance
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
         ["NCRId: reached through the Quality Event, which has one NCR",
          "ProductId, MaterialId, PurchaseOrderId, ReceiptId, InternalPartNumber, SupplierLot, QuantityAffected: read from the Quality Event",
          "SupplierSite: on Supplier",
          "EvidenceId: files point at the SCAR instead"]),
    ]),
    ("Work on a record", "work", "The child rows the spine records own.", [
        ("ContainmentAction", "Removed. It linked to an Action and then repeated its owner, due date, status, completion date and evidence. A containment step is now an Action with ActionType Containment, which keeps the three inspection counts.", "", []),
        ("RootCause", "A root cause found by a CAPA's investigation.", """
~ CAPAId: CAPA* | Its one parent. The spec puts root cause analysis in the CAPA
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
~ StatusId: EffectivenessStatus | Was the free-text Result. Uses the app's EffectivenessStatus: Pending, Monitoring, Met, Not Met
Comments: Text""",
         ["ActionId: the check belongs to the CAPA. If it's scheduled as a task, that task is an Action of type Validation"]),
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
~ QualityEventId: QualityEvent* | Its one parent, now mandatory
LotId: Lot | What's held. Can be a different lot from the event's, such as a finished-goods lot found by Lot Trace
InventoryLocationId: InventoryLocation | Where it's held
Quantity: Decimal
Reason: Text
DatePlaced: DateTime
PlacedById: User
~ QualityHoldStatusId: QualityHoldStatus* | Was free text
~ ReleasedById: User | Renamed from ReleaseAuthorizationId
ReleaseDate: DateTime""",
         ["NCRId: reached through the Quality Event", "MaterialId: reached through the lot"]),
    ]),
    ("Attached to any record", "cross", "These point at the record they belong to, with a record type and Id. No record points at them, which removes every loop that ran through File.", [
        ("Action", "Every task, on any record: the spec says one Action type is used everywhere (Quality Event, NCR, MRB, CAPA, SCAR, containment, audit, effectiveness). One table, so My Actions is one query.", RECORD_LINK + """
+ ActionTypeId: ActionType* | Already in the app: Containment, Inspection, Supplier, Corrective, Validation, Preventive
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
         ["QualityEventId, CAPAId, SourceEntityType: RecordType and RecordId instead, so an action can belong to any record",
          "ActionType (Text): ActionTypeId instead",
          "EvidenceId: files point at the action instead"]),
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
~ Event: Text* | Renamed from ActionType, so it isn't confused with the ActionType lookup. What happened: Created, Status changed, Reopened…
PerformedById: User*
PerformedDate: DateTime*
Details: Text""",
         ["EntityType, QualityEventId: RecordType and RecordId instead, so it works for every record"]),
    ]),
    ("Master and traceability data", "master", "Your own tables, mocked for now, so these can be changed directly. The rest are unchanged.", [
        ("Supplier", "", "SupplierName: Text*\nSupplierSite: Text",
         ["ContactId: Supplier and SupplierContact pointed at each other. SupplierContact.IsPrimary marks the main contact"]),
        ("SupplierContact", "", "SupplierId: Supplier*\nContactName: Text*\nPhoneNumber: Phone\nEmail: Email\n+ IsPrimary: Boolean | The supplier's main contact", []),
        ("Receipt", "", "ReceiptNumber: Text*\nPurchaseOrderId: PurchaseOrder\nReceiptDate: Date\nQuantityReceived: Decimal",
         ["SupplierId: reached through the purchase order"]),
        ("SerialNumber", "", "SerialNumberValue: Text*\n~ LotId: Lot* | Now mandatory",
         ["ProductId: reached through the lot"]),
    ]),
    ("Static entities (lookups)", "static", "Every lookup has the same shape. MRBStatus moves to it; MRBDispositionType merges into DispositionType.", [
        ("Standard lookups", "AttachmentCategory, CAPACategory, CAPASource, CAPAStatus, DispositionType, EventSource, MRBStatus, NCRStatus, RiskClassification, RootCauseCategory, SCARStatus, Severity, plus ActionType (already in the app) and new: ApprovalStatus, QualityHoldStatus, RecordType, ReviewStatus. The status lookups' values are under Status values.", STANDARD_STATIC, ["MRBDispositionType: merged into DispositionType"]),
        ("ActionStatus, QualityEventStatus", "The standard set plus IsFinal. EffectivenessStatus (Pending, Monitoring, Met, Not Met) is already in the app.", STANDARD_STATIC + "\nIsFinal: Boolean", []),
    ]),
]

PRINCIPLES = [
    "<strong>One parent.</strong> Each record has one required link to the record it came from: NCR → Quality Event, MRB review → NCR, SCAR → Quality Event, disposition → review. No shortcut links to a grandparent.",
    "<strong>Record facts once.</strong> Traceability (lot, part, supplier, PO…), problem text and impact live on the Quality Event. Records further down read them, so they can't drift apart.",
    "<strong>Attachments and actions point at their record.</strong> Action, File, Approval, Comment and AuditLog carry a <code>RecordType</code> and <code>RecordId</code>. No record points at a File, which removes every loop in the model.",
    "<strong>One table per kind of thing.</strong> One Action table for every task, one disposition lookup, one root cause entity.",
    "<strong>Statuses are lookups.</strong> Every status and result is a static entity with the standard shape, never free text.",
]

DECIDED = [
    "<strong>No data to keep.</strong> The entities can be changed directly, with no migration step.",
    "<strong>One NCR per Quality Event.</strong> The spec's paths all show one (Quality Event → NCR → …), and one-to-one keeps it simple. A unique index on <code>NCR.QualityEventId</code> enforces it.",
    "<strong>A SCAR's parent is the Quality Event, and it's optional.</strong> The spec starts SCARs from an NCR, incoming inspection, a supplier lot, a complaint, a supplier audit or repeat poor performance. The first four have an event; the last two don't.",
    "<strong>Root cause belongs to the CAPA.</strong> The spec puts the 5 Whys, category, confirmed root cause and escape point in the CAPA. A SCAR's root cause is the supplier's 8D answer (D4).",
    "<strong>Actions can belong to any record.</strong> The spec uses one Action type for the Quality Event, NCR, MRB, CAPA, SCAR, containment, audits and effectiveness, so Action points at its record the same way files and comments do.",
    "<strong>QuantityFailed and QuantityAffected are different numbers.</strong> Both stay on the Quality Event.",
    "<strong>Master data is your own and mocked.</strong> The Supplier, Receipt and SerialNumber changes can be made directly.",
    "<strong>Approvals and comments get the link they were missing</strong> (<code>RecordTypeId</code> and <code>RecordId</code>).",
    "<strong>Status values</strong> come from the app's lookups, listed under <a class=\"inl\" href=\"#status-values\">Status values</a>. <strong>NCRStatus drops Root Cause, CAPA Actions and Effectiveness:</strong> they repeat the CAPA's lifecycle, and one CAPA can cover several events. An NCR closes once its material is dispositioned; its CAPA carries on and shows in the NCR's related records.",
]

QUESTIONS = [
    "<strong>NCR Investigation.</strong> Kept on the assumption it means working out how much material is affected before disposition. If it means investigating the cause, drop it too: that's the Quality Event's or CAPA's.",
    "<strong>Optional tidy-ups to the status names.</strong> CAPA starts at Initiated where everything else starts at Draft. CAPA's Quality Approval and NCR's QA Approval are the same step with two names. ActionStatus has both Draft and Not Started; if nothing separates them, drop Draft.",
]

def _c(x):
    return f"<code>{x}</code>"


def _ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def _lookup(name, records):
    rows = "".join(f"<tr><td><code>{i}</code></td><td>{l}</td></tr>" for i, l in records)
    return ('<div class="dm-wrap"><table class="dm"><thead><tr><th>Id</th><th>Label</th></tr></thead><tbody>'
            + rows + "</tbody></table></div>")


STD = "the standard shape: " + _c("Id") + " (Text), " + _c("Label") + " (Text, mandatory), " + _c("Order") + " (Integer), " + _c("Is_Active") + " (Boolean), " + _c("Color") + " (Text)"
PUBLISH = "<strong>Publish.</strong> Check TrueChange shows no errors first."
FIX = "<strong>Fix the errors.</strong> Open TrueChange (the Errors tab). Each deleted attribute shows every place that still uses it. Fix each one as described below, until there are none."

PLAN_INTRO = (
    "<p>Work in the Dev environment, in the <code>VS_MFG_QualityAssurance</code> module, one phase at a time. "
    "There's no data to keep, so attributes can be deleted, renamed and retyped directly; nothing needs copying. "
    "Each phase ends with a publish, so the app works again before you start the next one.</p>"
    "<p><strong>The pattern in every phase:</strong> add the new attributes, rename the ones that keep their type, "
    "delete the old ones, then fix whatever TrueChange flags. Deleting first and letting TrueChange list the breakages "
    "is faster and safer than hunting for them.</p>"
    "<p><strong>Terms:</strong> “Add an attribute” means right-click the entity › Add Entity Attribute, then set Name, "
    "Data Type and Is Mandatory in its properties. “<em>X</em> Identifier” is the Data Type for a link to entity <em>X</em>. "
    "Delete rules are on the attribute’s properties (Delete Rule: Protect, Delete or Ignore).</p>"
)

PLAN = [
    ("Phase 0 · Before you start", [
        "<strong>Take a restore point.</strong> In LifeTime, tag the current version of the application (or in Service Center, download the module’s <code>.oap</code>). If anything goes wrong you can publish this version again.",
        "<strong>Pause other work on these entities</strong> until Phase 10 is done, so nobody builds on attributes that are about to go.",
        "<strong>Decide the two open questions</strong> below (NCR Investigation and the status name tidy-ups). If you take any of them, do it in Phase 1 with the other lookup changes.",
    ]),
    ("Phase 1 · Lookups", [
        "<strong><code>ActionType</code> is already in the app; keep its records.</strong> Check it has " + STD + ", and add any of those attributes it’s missing. Its records stay as they are:"
        + _lookup("ActionType", [("Containment", "Containment"), ("Inspection", "Inspection"), ("Supplier", "Supplier"),
                                 ("Corrective", "Corrective"), ("Validation", "Validation"), ("Preventive", "Preventive")]),
        "<strong>Create <code>ApprovalStatus</code></strong> (standard shape):"
        + _lookup("ApprovalStatus", [("Pending", "Pending"), ("Approved", "Approved"), ("Rejected", "Rejected"),
                                     ("InformationRequested", "Information Requested")]),
        "<strong>Create <code>QualityHoldStatus</code></strong> (standard shape), from the spec’s hold lifecycle:"
        + _lookup("QualityHoldStatus", [("Pending", "Pending"), ("Active", "Active"), ("PartiallyReleased", "Partially Released"),
                                        ("Released", "Released")]),
        "<strong>Create <code>ReviewStatus</code></strong> (standard shape), for the manufacturer’s review of each 8D section:"
        + _lookup("ReviewStatus", [("Pending", "Pending"), ("Accepted", "Accepted"), ("Rejected", "Rejected"),
                                   ("ClarificationRequested", "Clarification Requested")]),
        "<strong>Create <code>RecordType</code></strong> (standard shape). These are the records that actions, files, approvals, comments and the audit log can belong to:"
        + _lookup("RecordType", [("QualityEvent", "Quality Event"), ("NCR", "NCR"), ("MRBReview", "MRB Review"), ("SCAR", "SCAR"),
                                 ("SCAR8DResponse", "SCAR 8D Response"), ("CAPA", "CAPA"), ("RootCause", "Root Cause"),
                                 ("EffectivenessCheck", "Effectiveness Check"), ("QualityHold", "Quality Hold"), ("Action", "Action")]),
        "<strong>Bring <code>DispositionType</code> up to the spec’s eight dispositions:</strong> Use As Is, Rework, Repair, Sort / 100% Inspect, Scrap, Return to Vendor, Deviation / Concession, Reclassify. "
        "Open <code>MRBDispositionType</code> and add any of its records that <code>DispositionType</code> doesn’t have. Keep the existing Ids. "
        "<em>Check:</em> I can’t see these two entities’ records, so compare them yourself.",
        "<strong>Bring <code>MRBStatus</code> to the standard shape:</strong> add <code>Order</code> (Integer), <code>Is_Active</code> (Boolean) and <code>Color</code> (Text). "
        "Set Order 1–4 and Is_Active = True on Draft, UnderReview, DispositionApproved, Completed. Leave its Id as it is (Integer).",
        "<strong>In <code>NCRStatus</code>, delete the records <code>RootCause</code>, <code>CapaActions</code> and <code>Effectiveness</code>.</strong>",
        FIX + _ul("Workflow actions that move an NCR to Root Cause, CAPA Actions or Effectiveness: move it from Disposition to QA Approval, then Closed, instead. The CAPA carries on by itself.",
                  "Screens or filters that list those statuses: remove them."),
        PUBLISH,
    ]),
    ("Phase 2 · Files, approvals, comments, audit log and actions", [
        "<strong>Why first:</strong> later phases delete evidence links (<code>EvidenceId</code>) and need files to point at their record already.",
        "<strong>File:</strong> add <code>RecordTypeId</code> (RecordType Identifier, mandatory) and <code>RecordId</code> (Long Integer, mandatory). "
        "Add an index on <code>RecordTypeId</code> + <code>RecordId</code> (entity › Indexes › New Index). "
        "Delete <code>RelatedEntityType</code>, <code>QualityEventId</code>, <code>CAPAId</code>, <code>NCRId</code> and <code>EffectivenessCheckId</code>.",
        "<strong>Comment:</strong> add <code>RecordTypeId</code> and <code>RecordId</code> the same way, with the same index. Delete <code>EntityType</code>.",
        "<strong>AuditLog:</strong> add <code>RecordTypeId</code> and <code>RecordId</code>, with the index. Rename the Text attribute <code>ActionType</code> to <code>Event</code> (select it and change its Name; Service Studio updates the places that use it). Delete <code>EntityType</code> and <code>QualityEventId</code>.",
        "<strong>Approval:</strong> add <code>RecordTypeId</code> and <code>RecordId</code> with the index, <code>RequestedDate</code> (Date Time, mandatory) and <code>ApprovalStatusId</code> (ApprovalStatus Identifier, mandatory). "
        "Set <code>ApprovalDate</code> to Is Mandatory = No (it stays empty until the approver decides). Delete <code>EntityType</code> and the Text <code>ApprovalStatus</code>. "
        "Add a unique index on <code>RecordTypeId</code> + <code>RecordId</code> + <code>ApproverId</code>: that enforces the spec’s “no one can approve twice”.",
        "<strong>Action:</strong> add <code>RecordTypeId</code> and <code>RecordId</code> with the index, <code>ActionTypeId</code> (ActionType Identifier, mandatory), "
        "and <code>QuantityInspected</code>, <code>QuantityAccepted</code>, <code>QuantityRejected</code> (Decimal). "
        "Delete <code>ActionType</code> (Text), <code>SourceEntityType</code>, <code>CAPAId</code>, <code>QualityEventId</code> and <code>EvidenceId</code>.",
        "<strong>Delete the entity <code>ContainmentAction</code>.</strong> A containment step is now an Action with ActionType Containment on the NCR.",
        FIX + _ul(
            "<strong>Shared blocks</strong> (Attachments, Comments, Activity, Approvals, Actions): replace their record inputs with two, <code>RecordTypeId</code> and <code>RecordId</code>. Filter on both, and set both when creating a row. Each screen passes its own, e.g. <code>Entities.RecordType.NCR</code> and the NCR’s Id.",
            "<strong>Lists of a record’s actions</strong> (a CAPA’s actions, an NCR’s containment): filter Action on RecordTypeId and RecordId. For containment, also <code>ActionTypeId = Entities.ActionType.Containment</code>.",
            "<strong>My Actions:</strong> one aggregate on Action filtered by <code>OwnerId</code>. To show each action’s record number, add With-or-Without joins to QualityEvent, NCR, MRBReview, CAPA and SCAR, each with the condition <code>Action.RecordTypeId = Entities.RecordType.X and Action.RecordId = X.Id</code>.",
            "<strong>Evidence on an action:</strong> upload it as a File with RecordType Action and the action’s Id.",
            "<strong>Writing the audit log:</strong> every place that creates an AuditLog row sets RecordTypeId and RecordId instead of the old fields, and fills Event where it used to fill ActionType.",
            "<strong>Approvals:</strong> requesting one creates a row with ApprovalStatus Pending and RequestedDate = now; deciding sets the status, ApprovalDate and comments.",
            "<strong>CreateAction</strong> (or wherever actions are created) requires RecordTypeId, RecordId and ActionTypeId.",
        ),
        PUBLISH,
    ]),
    ("Phase 3 · Quality Event", [
        "<strong>Add</strong> <code>CAPAId</code> (CAPA Identifier, optional, Delete Rule Protect), <code>SupplierLot</code> (Text, length 50), "
        "<code>InventoryLocationId</code> (InventoryLocation Identifier), <code>CustomerImpacted</code> (Boolean) and <code>RegulatoryImpacted</code> (Boolean).",
        "<strong>Rename</strong> <code>AssignedOwnerId</code> → <code>OwnerId</code>, <code>CustomerImpact</code> → <code>CustomerImpactNotes</code>, <code>SafetyImpact</code> → <code>SafetyImpactNotes</code>.",
        "<strong>Delete</strong> <code>EventTitle</code>, <code>ProductionStopRequired</code> and <code>CustomerImpactKnown</code>.",
        FIX + _ul("<code>EventTitle</code> → use <code>ProblemTitle</code>.",
                  "<code>ProductionStopRequired</code> → use <code>StopProduction</code>.",
                  "<code>CustomerImpactKnown</code> → use the new <code>CustomerImpacted</code> flag."),
        "<strong>Traceability now lives here only.</strong> The Quality Event’s create and edit screens are where lot, product, material, supplier, PO, receipt, work order, location and quantities are entered.",
        PUBLISH,
    ]),
    ("Phase 4 · NCR", [
        "<strong>Add a unique index on <code>QualityEventId</code></strong> (Indexes › New Index › add QualityEventId › Is Unique = Yes). This is the one-NCR-per-event rule. Set the attribute’s Delete Rule to Protect.",
        "<strong>Add</strong> <code>ProposedDispositionId</code> (DispositionType Identifier).",
        "<strong>Delete these 21 attributes:</strong> <code>ProductId</code>, <code>MaterialId</code>, <code>LotId</code>, <code>SerialNumberId</code>, <code>WorkOrderId</code>, <code>SupplierId</code>, "
        "<code>PurchaseOrderId</code>, <code>ReceiptId</code>, <code>InventoryLocationId</code>, <code>DefectCodeId</code>, <code>SupplierLot</code>, <code>ProblemTitle</code>, <code>ProblemDescription</code>, "
        "<code>ActualCondition</code>, <code>QuantityAffected</code>, <code>QuantitySuspect</code>, <code>ImmediateAction</code>, <code>ContainmentStatus</code>, <code>ProposedDisposition</code> (Text), "
        "<code>CustomerImpact</code> and <code>RegulatoryImpact</code>.",
        FIX + _ul(
            "<strong>Aggregates that showed NCR traceability or problem text:</strong> add the QualityEvent entity as a source, joined on <code>NCR.QualityEventId = QualityEvent.Id</code> (Only With), and take the field from QualityEvent. For example, the NCR list’s Lot column becomes <code>QualityEvent.LotId</code> → Lot.",
            "<strong>NCR edit screen:</strong> show the traceability and problem fields from the Quality Event, read-only, with a link to it. Edits to them happen on the Quality Event.",
            "<code>ActualCondition</code> → <code>ObservedCondition</code>. <code>ImmediateAction</code> → <code>QualityEvent.ImmediateActionNotes</code>. <code>CustomerImpact</code> / <code>RegulatoryImpact</code> → the Quality Event’s <code>CustomerImpacted</code> / <code>RegulatoryImpacted</code>. <code>ProposedDisposition</code> → <code>ProposedDispositionId</code>.",
            "<code>ContainmentStatus</code> → work it out from the NCR’s containment actions: “Complete” when every one is Completed or Verified, otherwise “In progress”.",
            "<strong>Creating an NCR directly</strong> (not from a Quality Event): the create action first creates a Quality Event with the problem and traceability fields, then the NCR with that event’s Id.",
            "<strong>Creating a second NCR for an event</strong> now fails on the unique index. Hide or disable “Create NCR” on a Quality Event that already has one.",
        ),
        PUBLISH,
    ]),
    ("Phase 5 · MRB", [
        "<strong>MRBReview:</strong> set <code>MRBStatusId</code> to Is Mandatory = Yes and <code>NCRId</code>’s Delete Rule to Protect. "
        "Delete <code>QualityEventId</code>, <code>LotId</code>, <code>InventoryLocationId</code>, <code>QuantityAffected</code>, <code>DefectDescription</code>, <code>Specification</code> and <code>ApprovalHistoryId</code>.",
        "<strong>MRBDisposition:</strong> change <code>DispositionTypeId</code>’s Data Type from MRBDispositionType Identifier to DispositionType Identifier. Add <code>Quantity</code> (Decimal). Set <code>MRBReviewId</code>’s Delete Rule to Delete.",
        "<strong>Delete the static entity <code>MRBDispositionType</code>.</strong>",
        FIX + _ul(
            "<strong>MRB screens:</strong> the lot, location, quantity, defect and specification come from MRBReview → NCR → QualityEvent (two Only With joins).",
            "<strong>Approval panel:</strong> list Approval rows with RecordType MRBReview and the review’s Id, instead of <code>ApprovalHistoryId</code>. “Complete MRB” checks that every required approver’s row is Approved.",
            "<strong>Disposition pickers</strong> use DispositionType.",
        ),
        PUBLISH,
    ]),
    ("Phase 6 · SCAR", [
        "<strong>SCAR:</strong> add <code>OwnerId</code> (User Identifier). Keep <code>QualityEventId</code> optional, with Delete Rule Protect. "
        "Delete <code>NCRId</code>, <code>SupplierSite</code>, <code>ProductId</code>, <code>MaterialId</code>, <code>PurchaseOrderId</code>, <code>ReceiptId</code>, "
        "<code>InternalPartNumber</code>, <code>SupplierLot</code>, <code>QuantityAffected</code> and <code>EvidenceId</code>.",
        "<strong>SCAR8DResponse:</strong> add <code>ReviewStatusId</code> (ReviewStatus Identifier). Delete the Text <code>ReviewStatus</code> and <code>AttachmentFileId</code>. Set <code>SCARId</code>’s Delete Rule to Delete.",
        FIX + _ul(
            "<strong>The SCAR’s NCR:</strong> the NCR whose <code>QualityEventId</code> equals the SCAR’s. Product, material, PO, receipt, supplier lot and quantity come from the Quality Event. Supplier site comes from Supplier.",
            "<strong>A SCAR with no Quality Event</strong> (from a supplier audit or repeat poor performance) shows those fields empty. Allow that on the screen.",
            "<strong>Evidence and 8D attachments:</strong> Files with RecordType SCAR or SCAR8DResponse.",
            "<strong>Accept / Reject / Request Clarification</strong> on an 8D section set <code>ReviewStatusId</code>.",
        ),
        PUBLISH,
    ]),
    ("Phase 7 · CAPA, root cause and effectiveness", [
        "<strong>CAPA:</strong> set <code>CAPANumber</code> and <code>Title</code> to Is Mandatory = Yes. "
        "Delete <code>QualityEventId</code>, <code>NCRId</code>, <code>SCARId</code>, <code>InvestigationSummary</code>, <code>ConfirmedRootCause</code>, <code>EscapePoint</code>, "
        "<code>EffectivenessResult</code>, <code>VerifiedById</code>, <code>VerificationDate</code>, <code>ReopenReason</code> and <code>ReopenedById</code>.",
        "<strong>RootCause:</strong> set <code>CAPAId</code> to Is Mandatory = Yes, Delete Rule Delete. Rename <code>RootCause</code> → <code>Statement</code> (and make it mandatory), "
        "<code>InvestigativeSummary</code> → <code>InvestigationSummary</code>, <code>EscapePointText</code> → <code>EscapePoint</code>. "
        "Add <code>IsConfirmed</code> (Boolean, mandatory, default False). Delete <code>QualityEventId</code>, <code>NCRId</code>, <code>SCARId</code>, <code>EvidenceId</code> and <code>ConfirmedRootCause</code>.",
        "<strong>RootCauseAnalysis:</strong> set <code>RootCauseId</code> (Delete Rule Delete) and <code>Order</code> to Is Mandatory = Yes.",
        "<strong>EffectivenessCheck:</strong> add <code>StatusId</code> (EffectivenessStatus Identifier). Delete <code>Result</code> and <code>ActionId</code>. Set <code>CAPAId</code>’s Delete Rule to Delete.",
        FIX + _ul(
            "<strong>A CAPA’s events:</strong> QualityEvent where <code>CAPAId</code> = the CAPA. Its NCRs and SCARs come through those events.",
            "<strong>Starting a CAPA</strong> from a Quality Event, NCR or SCAR: create the CAPA with <code>SourceId</code> set, then set the Quality Event’s <code>CAPAId</code>. To add another event to an existing CAPA, set that event’s <code>CAPAId</code>.",
            "<strong>Root cause tab:</strong> investigation summary, confirmed root cause and escape point are the RootCause row with <code>IsConfirmed</code> = True. The “before Action Plan” rule checks that one exists.",
            "<strong>Effectiveness tab and closing:</strong> use the EffectivenessCheck row. Closing requires its <code>StatusId</code> = Met (or a documented manager exception). Verified by and date are <code>CheckedById</code> and <code>CheckDate</code>.",
            "<strong>Reopening:</strong> write an AuditLog row (RecordType CAPA, Event “Reopened”, Details = the reason) and move the CAPA back to Investigation.",
            "<strong>Root cause evidence:</strong> Files with RecordType RootCause.",
        ),
        PUBLISH,
    ]),
    ("Phase 8 · Quality holds", [
        "<strong>QualityHold:</strong> set <code>QualityEventId</code> to Is Mandatory = Yes, Delete Rule Protect. Rename <code>ReleaseAuthorizationId</code> → <code>ReleasedById</code>. "
        "Add <code>QualityHoldStatusId</code> (QualityHoldStatus Identifier, mandatory). Delete the Text <code>QualityHoldStatus</code>, <code>NCRId</code> and <code>MaterialId</code>.",
        FIX + _ul("A hold’s NCR comes through its Quality Event; its material through <code>Lot.MaterialId</code>.",
                  "Placing a hold sets QualityHoldStatus Active; releasing sets Released, ReleasedById and ReleaseDate.",
                  "The HOLD marker shows for lots with a hold in Active or Partially Released."),
        PUBLISH,
    ]),
    ("Phase 9 · Master data", [
        "<strong>Supplier:</strong> delete <code>ContactId</code>. <strong>SupplierContact:</strong> add <code>IsPrimary</code> (Boolean).",
        "<strong>Receipt:</strong> delete <code>SupplierId</code>; the supplier comes from the purchase order.",
        "<strong>SerialNumber:</strong> set <code>LotId</code> to Is Mandatory = Yes; delete <code>ProductId</code>; the product comes from the lot.",
        "<strong>Mock data:</strong> mark one contact per supplier as primary, and give every serial number a lot.",
        FIX + _ul("A supplier’s main contact: SupplierContact where IsPrimary = True.",
                  "A receipt’s supplier: Receipt → PurchaseOrder → Supplier."),
        PUBLISH,
    ]),
    ("Phase 10 · Check", [
        "<strong>Deleting a Draft Quality Event</strong> (the only delete the rules allow): its actions, files, comments, approvals and audit rows have no foreign key, so the delete action removes them first (by RecordType QualityEvent and its Id), then the event. Holds and the NCR are protected, so delete those first if a draft has any.",
        "<strong>Run the demo scenario end to end</strong> in Dev: create QE-2026-00187 with lot RM48-9817; its NCR; a hold on RM48-9817 and one on FG-50022; the MRB with four approvers and a Sort / 100% Inspect disposition; the SCAR to ABC Precision Components with its 8D sections; the CAPA linked from the event, with its root cause, actions and effectiveness check through to Closed.",
        "<strong>Check every list and dashboard</strong> loads, and My Actions shows actions from every kind of record.",
        "<strong>Tell me when it’s done,</strong> and I’ll update the data model page to match and retire this proposal.",
    ]),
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
STYLE = {"spine": ("#e3edfb", "#9dbbe6", "#0a3f8f"), "new": ("#e8f5ec", "#8cc7a0", "#1d6b35"),
         "work": ("#ffffff", "#c9d1dc", "#1c2431"), "master": ("#f4f6f9", "#c9d1dc", "#1c2431")}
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
    master_items = ["Product", "Material", "Lot", "SerialNumber", "Supplier", "PurchaseOrder",
                    "Receipt", "WorkOrder", "ProductionOperation", "InventoryLocation"]
    fill, stroke, text = STYLE["master"]
    master = (f'<rect x="20" y="100" width="150" height="240" rx="8" fill="{fill}" stroke="{stroke}"/>'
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
            '<title id="dm-diagram-title">Proposed entities: Quality Event at the top, holding the traceability links and pointing at its CAPA; quality holds, its one NCR and SCARs under it; '
            'MRB reviews under the NCR, root causes and effectiveness checks under the CAPA; actions, files, approvals, comments and the '
            'audit log attach to any record.</title>'
            f'<defs><marker id="dm-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{LINE}"/></marker></defs>'
            + "".join(edges) + master + boxes + cross + legend + "</svg></div>")


def build():
    home = '<nav class="mock-home" aria-label="Mockup navigation"><a href="../../index.html"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>Mockups home</a></nav>'
    ce, cl, ne, nl = counts()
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
        '<div class="toc"><a href="#why">Why</a><a href="#principles">Principles</a><a href="#diagram">Diagram</a>'
        + "".join(f'<a href="#{gid}">{escape(g)}</a>' for g, gid, _, _ in PROPOSAL)
        + '<a href="#status-values">Status values</a><a href="#decided">Decided</a><a href="#questions">Open questions</a><a href="#steps">Step-by-step plan</a></div>',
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
        "</div>",
        '<h2 id="diagram">Diagram</h2><div class="card"><p>Each record points at the one record it came from. Select an entity to see its attributes.</p>' + diagram() + "</div>",
    ]
    for group, gid, intro, ents in PROPOSAL:
        out.append(f'<h2 id="{gid}">{escape(group)}</h2><p class="muted">{escape(intro)}</p>')
        for name, desc, spec, removed in ents:
            d = f'<p class="muted">{escape(desc)}</p>' if desc else ""
            t = table(spec) if spec else ""
            r = ("<p><strong>Dropped:</strong></p><ul>" + "".join(f"<li>{escape(x)}</li>" for x in removed) + "</ul>") if removed else ""
            out.append(f'<div class="card" id="{anchor(name)}"><h3>{escape(name)}</h3>{d}{t}{r}</div>')
    removed = {("NCRStatus", v) for v in ("RootCause", "CapaActions", "Effectiveness")}
    out.append('<h2 id="status-values">Status values</h2><div class="card">'
               + current.status_table(current.STATUS_VALUES, removed, note="The app's status lookups. Struck through: the three NCR statuses this proposal deletes.")
               + "</div>")
    out.append('<h2 id="decided">Decided</h2><div class="card"><ul>' + "".join(f"<li>{d}</li>" for d in DECIDED) + "</ul></div>")
    out.append('<h2 id="questions">Open questions</h2><div class="card"><ol>' + "".join(f"<li>{q}</li>" for q in QUESTIONS) + "</ol></div>")
    out.append('<h2 id="steps">Step-by-step plan</h2><div class="card">' + PLAN_INTRO + "</div>")
    for title, steps in PLAN:
        out.append(f'<div class="card plan-phase"><h3>{title}</h3><ol>' + "".join(f"<li>{s}</li>" for s in steps) + "</ol></div>")
    out.append("</main></body></html>\n")
    path = Path(__file__).resolve().parent.parent / "docs/quality-engineering/quality-event-capa/data-model-proposal.html"
    path.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {path}  (links {cl} -> {nl}, entities {ce} -> {ne})")


if __name__ == "__main__":
    build()
