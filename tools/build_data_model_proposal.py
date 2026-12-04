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
EventTypeId: EventType*
EventSourceId: EventSource*
DateTimeDetected: DateTime*
DetectedById: User*
~ OwnerId: User | Renamed from AssignedOwnerId, like every other record
+ CAPAId: CAPA | The CAPA that addresses it, if any. One CAPA can cover several events
QualityEventStatusId: QualityEventStatus*
SeverityId: Severity | Also the NCR's risk level (RiskClassification is deleted)
DueDate: Date
LastUpdatedDate: DateTime
# Location
SiteId: Site*
DepartmentId: Department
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
DefectCategory: Text | Also the NCR's defect type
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
QuarantineMaterial: Boolean | Ticked at creation; the hold itself is a QualityHold
Perform100PercentInspection: Boolean | Ticked at creation; the inspection itself is an Action""",
         ["EventTitle (same as ProblemTitle)",
          "CustomerImpactKnown (same as CustomerImpacted)",
          "ProductionStopRequired, StopProduction, BlockShipment, NotifyQualityManager, NotifySupplier: escalations. They and the Escalation table repeated each other; each escalation is now an Action of type Escalation on the event"]),
        ("NCR", "Nonconformance Report: the formal record of a Quality Event's nonconforming material.", """
# Identity
~ QualityEventId: QualityEvent* | Its one parent, one NCR per event (unique index). Problem, defect, severity, traceability and CAPA come from here. An NCR created directly creates its Quality Event first
DateCreated: DateTime*
CreatedById: User*
OwnerId: User
NCRStatusId: NCRStatus*
~ ResponsibleDepartmentId: Department | Was free text
# Nonconformance
Requirement: Text
~ ObservedCondition: Text | Now the only one (ActualCondition merged in)
# Investigation (how much material is affected and where)
+ InvestigationFindings: Text | Replaces the NCRInvestigation table
+ InvestigationConclusion: Text | Recommendations go here too
# Containment verification
~ ContainmentResult: Text | Renamed from the cut-off ContainmentVerificationResul
~ ContainmentComments: Text | Renamed from the cut-off ContainmentVerificationComme
ContainmentVerificationDate: Date
VerifiedById: User | Who verified containment
# Disposition
~ ProposedDispositionId: DispositionType | Was free text
# What it needs
MRBRequired: Boolean
CAPARequired: Boolean
SCARRequired: Boolean""",
         ["NCRNumber: the number shown on screen (such as NCR-2026-00143) is worked out from the Id, so there's nothing to store or keep unique",
          "Product, Material, Lot, SerialNumber, WorkOrder, Supplier, PurchaseOrder, Receipt, InventoryLocation, DefectCode, SupplierLot: read from the Quality Event",
          "ProblemTitle, ProblemDescription: read from the Quality Event",
          "ActualCondition (same as ObservedCondition)",
          "DefectType: the Quality Event's DefectCategory",
          "RiskClassificationId: the Quality Event's SeverityId. Two scales for how bad a problem is would drift apart",
          "QuantityAffected, QuantitySuspect: read from the Quality Event",
          "ImmediateAction: from the event's ImmediateActionNotes; containment steps are Actions",
          "ContainmentStatus: shown from its containment Actions",
          "CustomerImpact, RegulatoryImpact: moved to the Quality Event"]),
        ("MRBReview", "A Material Review Board review of an NCR's material.", """
NCRId: NCR* | Its one parent
ReviewDate: DateTime*
ReviewedById: User*
OwnerId: User
~ MRBStatusId: MRBStatus* | Now mandatory
CustomerExposure: Text
EngineeringInformation: Text
ProposedDispositionId: DispositionType
EstimatedDispositionCost: Currency""",
         ["MRBNumber: the number shown on screen (such as MRB-2026-00081) is worked out from the Id, so there's nothing to store or keep unique",
          "QualityEventId: reached through the NCR",
          "LotId, InventoryLocationId, QuantityAffected: read from the Quality Event",
          "DefectDescription, Specification: from the NCR and Quality Event",
          "ApprovalHistoryId: pointed the wrong way (one review, one approval). Approvals now point at the review"]),
        ("MRBDisposition", "The board's decision on a review. Several rows when the material is split (some reworked, some scrapped).", """
MRBReviewId: MRBReview* | Its one parent
~ DispositionTypeId: DispositionType* | Was MRBDispositionType, whose records (Approved, Rejected) are an approval, not a disposition
+ Quantity: Decimal | How much gets this disposition
DispositionDate: DateTime*
DispositionById: User*
Comments: Text""",
         []),
        ("CAPA", "Corrective and Preventive Action. It links to nothing: Quality Events point at the CAPA that addresses them, so one CAPA can cover several events. A CAPA from an audit or trend has no events.", """
# Identity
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
         ["CAPANumber: the number shown on screen (such as CAPA-2026-00031) is worked out from the Id, so there's nothing to store or keep unique",
          "QualityEventId: pointed the wrong way, allowing only one event per CAPA. Quality Events point at their CAPA instead (QualityEvent.CAPAId)",
          "NCRId: reached through the NCR's Quality Event",
          "SCARId: reached through the SCAR's Quality Event. SourceId records that the CAPA started from a SCAR",
          "InvestigationSummary, ConfirmedRootCause, EscapePoint: kept on RootCause only",
          "EffectivenessResult, VerifiedById, VerificationDate: kept on EffectivenessCheck only",
          "ReopenReason, ReopenedById: a CAPA can be reopened more than once, so each reopen is an AuditLog entry with its reason"]),
        ("SCAR", "Supplier Corrective Action Request. Started from a Quality Event (and so its NCR), or on its own for a supplier audit or repeat poor performance.", """
# Identity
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
         ["SCARNumber: the number shown on screen (such as SCAR-2026-00024) is worked out from the Id, so there's nothing to store or keep unique",
          "NCRId: reached through the Quality Event, which has one NCR",
          "ProductId, MaterialId, PurchaseOrderId, ReceiptId, InternalPartNumber, SupplierLot, QuantityAffected: read from the Quality Event",
          "SupplierSite: on Supplier",
          "EvidenceId: files point at the SCAR instead"]),
    ]),
    ("Work on a record", "work", "The child rows the spine records own.", [
        ("RootCause", "A root cause found by a CAPA's investigation.", """
~ CAPAId: CAPA* | Its one parent. The spec puts root cause analysis in the CAPA
RootCauseCategoryId: RootCauseCategory* | What caused it: People, Machine, Method…
+ AnalysisMethodId: AnalysisMethod | How it was found: 5 Whys, Fishbone, Fault Tree, 8D. Moved from NCRInvestigation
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
        ("EffectivenessCheck", "One measure of whether a CAPA's fix worked: what's measured, the target, the result and whether it was met. EffectivenessCriterion merges in.", """
CAPAId: CAPA* | Its one parent
~ Criterion: Text* | Renamed from Criteria, now mandatory (EffectivenessCriterion.Name)
MeasurementMethod: Text
~ BaselineValue: Text | Moved from EffectivenessCriterion
~ TargetValue: Text | Moved from EffectivenessCriterion
Result: Text | The measured value (EffectivenessCriterion.CurrentResult)
~ StatusId: EffectivenessStatus* | Moved from EffectivenessCriterion: Pending, Monitoring, Met, Not Met
~ CheckedById: User | Now optional: empty until it's checked
CheckDate: DateTime
Comments: Text""",
         ["ActionId: the check belongs to the CAPA. If it's scheduled as a task, that task is an Action of type Validation"]),
        ("SCAR8DResponse", "One step of the supplier's 8D answer to a SCAR.", """
SCARId: SCAR* | Its one parent
StepCode: Text*
StepTitle: Text
ResponseText: Text
ManufacturerComment: Text
~ ReviewStatusId: ReviewStatus | Renamed from ReviewStatus, to match every other link
SubmittedDate: DateTime""",
         ["AttachmentFileId: files point at the response instead"]),
        ("QualityHold", "A hold on material until it's released.", """
~ QualityEventId: QualityEvent* | Its one parent, now mandatory
LotId: Lot | What's held. Can be a different lot from the event's, such as a finished-goods lot found by Lot Trace
InventoryLocationId: InventoryLocation | Where it's held
Quantity: Decimal
Reason: Text
DatePlaced: DateTime
PlacedById: User
~ QualityHoldStatusId: QualityHoldStatus* | Renamed from QualityHoldStatus, now mandatory
~ ReleasedById: User | Renamed from ReleaseAuthorizationId
ReleaseDate: DateTime""",
         ["HoldNumber: the number shown on screen (such as HOLD-2026-00057) is worked out from the Id, so there's nothing to store or keep unique",
          "NCRId: reached through the Quality Event", "MaterialId: reached through the lot"]),
    ]),
    ("Removed tables", "removed", "Each of these repeated another table. Their rows become rows of the table named.", [
        ("ContainmentAction", "Repeated its Action's owner, due date, status, completion date and evidence. A containment step is an Action with ActionType Containment, which keeps the three inspection counts.", "", []),
        ("NCRInvestigationStep", "A task with a description, owner, dates and status. Each step is an Action on the NCR (ActionType Inspection). InvestigationStepStatus goes with it: ActionStatus has the same values.", "", []),
        ("NCRNextStep", "A task with a description, assignee, due date and done flag. Each next step is an Action on the NCR.", "", []),
        ("NCRInvestigation", "Method, findings and conclusion. The NCR's investigation is working out how much material is affected and where, so findings and conclusion are two fields on the NCR. Analysis methods belong to root cause work, on the CAPA's RootCause.", "", []),
        ("NCRRecommendation", "One line of text per row. Recommendations go in the NCR's InvestigationConclusion.", "", []),
        ("NCRInvestigationTeamMember", "The NCR's owner and the owners of its actions are the people working on it.", "", []),
        ("Escalation", "Repeated the Quality Event's escalation flags (stop production, block shipment, notify quality manager, notify supplier). Each escalation is an Action of type Escalation on the event, with an owner and status.", "", []),
        ("EffectivenessCriterion", "Repeated EffectivenessCheck: both hung off the CAPA with a measure, method and result. Merged into EffectivenessCheck.", "", []),
    ]),
    ("Attached to any record", "cross", "These point at the record they belong to, with a record type and Id. No record points at them, which removes every loop that ran through File.", [
        ("Action", "Every task, on any record: the spec says one Action type is used everywhere (Quality Event, NCR, MRB, CAPA, SCAR, containment, audit, effectiveness). One table, so My Actions is one query.", RECORD_LINK + """
# Task
~ ActionTypeId: ActionType* | Now mandatory. Containment, Inspection, Supplier, Corrective, Validation, Preventive, Escalation
ActionDescription: Text*
ActionDetails: Text
ExpectedOutcome: Text
PriorityId: Priority
ActionScopeId: ActionScope | Internal or External: who carries it out
~ DepartmentId: Department | Was free text
# People and dates
OwnerId: User*
AssignedById: User
CreatedOn: DateTime
~ PlannedStartDate: Date | Was plannedStartDate
DueDate: Date
CompletionDate: Date
# Progress
ActionStatusId: ActionStatus*
Progress: Integer
ApprovalRequired: Boolean
EvidenceRequired: Boolean
VerifiedById: User
VerificationDate: DateTime
# Containment results (containment actions only)
~ QuantityInspected: Decimal | Moved from ContainmentAction
~ QuantityAccepted: Decimal
~ QuantityRejected: Decimal""",
         ["QualityEventId, NCRId, MRBReviewId, CAPAId, SCARId, SourceEntityType: RecordType and RecordId instead, so an action can belong to any record",
          "ActionType (Text): ActionTypeId instead",
          "LinkedSectionId: tied the data to the Quality Event screen's tabs. ActionType Containment marks containment actions",
          "EvidenceId: evidence is a File on the action, which records who uploaded it and when",
          "ActionNumber: not used by the spec or screens. Actions are listed by due or creation date, and the Id identifies one",
          "ImplementationNotes, NoteUploadedby, NoteUploadedDate: notes are Comments on the action, which keep every note with its author and time instead of overwriting one"]),
        ("File", "An attachment on any record.", RECORD_LINK + """
FileName: Text*
AttachmentCategoryId: AttachmentCategory*
Description: Text
UploadedById: User*
UploadDate: DateTime*
ContentType: Text
FileContent: Binary Data
FileUrl: Text | For files stored elsewhere. Use FileContent or FileUrl, not both""",
         ["QualityEventId, CAPAId, NCRId, EffectivenessCheckId, ActionID, RelatedEntityType: RecordType and RecordId instead",
          "FileSize: no screen shows it. The attachments list shows name, category, uploader and date"]),
        ("Approval", "One approver's decision on a record: an MRB review, a CAPA closure…", RECORD_LINK + """
ApproverId: User*
+ RequestedDate: DateTime*
~ ApprovalDate: DateTime | Now optional: empty until the approver decides
~ ApprovalStatusId: ApprovalStatus* | Renamed from ApprovalStatus: Pending, Approved, Rejected, Information Requested
Comments: Text""",
         ["EntityType: RecordType instead. It had no record Id, so an approval couldn't say which record it was for"]),
        ("Comment", "", RECORD_LINK + """
CommentText: Text*
CreatedById: User*
CreatedDate: DateTime*""",
         ["EntityType: RecordType instead. It had no record Id, so a comment couldn't say which record it was on"]),
        ("AuditLog", "Every change, status move and reopen, with its reason.", """+ RecordTypeId: RecordType* | Which kind of record
~ RecordId: Long Integer* | Renamed from EntityId, now mandatory
~ Event: Text* | Renamed from ActionType, so it isn't confused with the ActionType lookup. What happened: Created, Status changed, Reopened…
PerformedById: User*
PerformedDate: DateTime*
Details: Text""",
         ["EntityType: RecordType instead", "QualityEventId: RecordType QualityEvent and its Id instead"]),
    ]),
    ("Master and traceability data", "master", "Your own tables, mocked for now, so these can be changed directly. The rest are unchanged.", [
        ("EventType", "", "Name: Text*\nDescription: Text\n~ Active: Boolean* | Was Text, like Site and Department", []),
        ("Receipt", "", "ReceiptNumber: Text*\nPurchaseOrderId: PurchaseOrder\nReceiptDate: Date\nQuantityReceived: Decimal",
         ["SupplierId: reached through the purchase order"]),
        ("SerialNumber", "", "SerialNumberValue: Text*\n~ LotId: Lot* | Now mandatory",
         ["ProductId: reached through the lot"]),
    ]),
    ("Static entities (lookups)", "static", "Their records, and what changes, are under Lookups below.", [
        ("Standard lookups", "Text Id, with Color: ActionStatus, ActionType, AttachmentCategory, CAPACategory, CAPASource, CAPAStatus, DispositionType, EventSource, NCRStatus, QualityEventStatus, RootCauseCategory, SCARStatus, Severity. "
         "Without Color: ActionScope, AnalysisMethod, ApprovalStatus, QualityHoldStatus, RecordType, ReviewStatus. ActionStatus and QualityEventStatus also have IsFinal.", STANDARD_STATIC, []),
        ("Integer Id", "Priority and EffectivenessStatus as they are. MRBStatus gains Order and Is_Active. DateRangeOption stays as a screen filter.", "Id: Integer*\nLabel: Text*\n~ Order: Integer* | Added to MRBStatus\n~ Is_Active: Boolean* | Added to MRBStatus\ncolor: Text", []),
        ("Screen tabs", "New: QualityEventTab, NCRTab, MRBReviewTab and CAPATab. Each record screen's tabs, so screens refer to Entities.NCRTab.Containment instead of a bare number, and a tab can be reordered or hidden through Order and Is_Active. No record stores them.",
         "Id: Integer*\nLabel: Text*\nOrder: Integer*\nIs_Active: Boolean*", []),
        ("Deleted lookups", "", "", [
            "ActionSource: the same list as RecordType, and nothing uses it",
            "ActionSection: tab names stored on each Action. Tabs are screen state; the screen tab lookups drive them now",
            "InvestigationStepStatus: ActionStatus has the same values, and investigation steps are Actions",
            "RiskClassification: Severity already says how bad it is",
            "MRBDispositionType: Approved and Rejected are an approval (ApprovalStatus). The disposition itself is DispositionType"]),
    ]),
]

PRINCIPLES = [
    "<strong>One parent.</strong> Each record has one required link to the record it came from: NCR → Quality Event, MRB review → NCR, SCAR → Quality Event, disposition → review. No shortcut links to a grandparent.",
    "<strong>Record facts once.</strong> Traceability (lot, part, supplier, PO…), problem text, severity and impact live on the Quality Event. Records further down read them, so they can't drift apart.",
    "<strong>Attachments and actions point at their record.</strong> Action, File, Approval, Comment and AuditLog carry a <code>RecordType</code> and <code>RecordId</code>. No record points at a File, which removes every loop in the model.",
    "<strong>Every task is an Action.</strong> Containment steps, investigation steps, next steps and escalations are Actions with a type, so My Actions is one query and every task has an owner, due date and status.",
    "<strong>One table or lookup per kind of thing.</strong> One effectiveness table, one disposition lookup, one severity scale, one status lookup per lifecycle.",
    "<strong>Statuses are lookups.</strong> Every status and result is a static entity, never free text.",
]

DECIDED = [
    "<strong>No data to keep.</strong> The entities can be changed directly, with no migration step.",
    "<strong>One NCR per Quality Event.</strong> The spec's paths all show one (Quality Event → NCR → …), and one-to-one keeps it simple. A unique index on <code>NCR.QualityEventId</code> enforces it.",
    "<strong>A SCAR's parent is the Quality Event, and it's optional.</strong> The spec starts SCARs from an NCR, incoming inspection, a supplier lot, a complaint, a supplier audit or repeat poor performance. The first four have an event; the last two don't.",
    "<strong>Root cause belongs to the CAPA.</strong> The spec puts the 5 Whys, category, confirmed root cause and escape point in the CAPA. A SCAR's root cause is the supplier's 8D answer (D4).",
    "<strong>Actions can belong to any record.</strong> The spec uses one Action type for the Quality Event, NCR, MRB, CAPA, SCAR, containment, audits and effectiveness, so Action points at its record the same way files and comments do.",
    "<strong>QuantityFailed and QuantityAffected are different numbers.</strong> Both stay on the Quality Event.",
    "<strong>Master data is your own and mocked.</strong> The Receipt, SerialNumber and EventType changes can be made directly.",
    "<strong>Approvals and comments get the link they were missing</strong> (<code>RecordTypeId</code> and <code>RecordId</code>).",
    "<strong>NCRStatus drops Root Cause, CAPA Actions and Effectiveness:</strong> they repeat the CAPA's lifecycle, and one CAPA can cover several events. An NCR closes once its material is dispositioned; its CAPA carries on and shows in the NCR's related records.",
    "<strong>Built from the full model</strong> (12/02/2026): all 28 lookups with their records, and the 42 entities listed. Duplicates removed: 8 tables (ContainmentAction, the five NCR investigation tables, Escalation, EffectivenessCriterion) and 5 lookups (ActionSource, ActionSection, InvestigationStepStatus, RiskClassification, MRBDispositionType). <strong>ActionScope stays</strong> (Internal, External): an action can be, say, Containment and carried out at the supplier, which ActionType alone can’t say.",
    "<strong>Root cause categories follow the spec:</strong> People, Machine, Method, Material, Measurement, Environment, Supplier, Design, Documentation, Training, System, plus Other. 5 Whys, Fishbone and Causal Factor are methods, in AnalysisMethod.",
    "<strong>Record numbers aren’t stored.</strong> NCRNumber, MRBNumber, CAPANumber, SCARNumber and HoldNumber go. Screens show <code>NCR-2026-00143</code> and the like from the record’s Id and year, through one function. Nothing to generate or keep unique, and the Quality Event (which never had a number field) works the same way. Numbers keep counting across years and drafts use them up; if gap-free yearly numbering is ever needed, add a stored field then.",
    "<strong>Action notes are Comments.</strong> ImplementationNotes, NoteUploadedby and NoteUploadedDate go: a Comment on the action (RecordType Action) keeps every note with its author and time, where the field kept only the last one. Completing an action requires a comment.",
    "<strong>Screen tabs are lookups.</strong> QualityEventTab, NCRTab, MRBReviewTab and CAPATab drive each record screen's tabs, so screens name the tab (<code>Entities.NCRTab.Containment</code>) instead of using a bare number, and Order and Is_Active reorder or hide one. Unlike ActionSection, no record stores them.",
    "<strong>Dispositions follow the spec's eight:</strong> Use As Is, Rework, Repair, Sort / 100% Inspect, Scrap, Return to Vendor, Deviation / Concession, Reclassify.",
]

QUESTIONS = [
    "<strong>NCR Investigation is assumed to mean scoping:</strong> working out how much material is affected and where, before disposition. That's why the five NCR investigation tables become two fields and Actions. If your NCRs really do run root-cause analysis, say so: it would go through RootCause rather than a parallel set of tables.",
    "<strong>The other 15 server entities.</strong> Your list says 57 server entities but names 42. If the rest are system or other-module entities, nothing changes; if any are quality records, send them.",
    "<strong>Optional tidy-ups to the status names.</strong> CAPA starts at Initiated where everything else starts at Draft. CAPA's Quality Approval and NCR's QA Approval are the same step with two names.",
    "<strong>Optional: Integer Ids.</strong> Priority, EffectivenessStatus and MRBStatus use Integer Ids where the rest use Text. Moving them to Text keeps every lookup the same shape, but nothing depends on it.",
]

# The proposal's lookups: the app's records with changes marked.
DELETED_LOOKUPS = {"ActionSource", "ActionSection", "InvestigationStepStatus", "RiskClassification", "MRBDispositionType"}
_rcc = [("People", "People"), ("Machine", "Machine"), ("Method", "Method"), ("Material", "Material"), ("Measurement", "Measurement"),
        ("Environment", "Environment"), ("Supplier", "Supplier"), ("Design", "Design"), ("Documentation", "Documentation"),
        ("Training", "Training"), ("System", "System"), ("Other", "Other")]
NEW_DISPOSITIONS = [("Repair", "Repair"), ("Sort", "Sort / 100% Inspect"), ("ReturnToVendor", "Return to Vendor"),
                    ("Deviation", "Deviation / Concession"), ("Reclassify", "Reclassify")]


def _tabs(*names):
    return [(n.replace(" ", ""), n) for n in names]


TAB_LOOKUPS = [
    ("QualityEventTab", _tabs("Overview", "Impact", "Actions", "Activity", "Attachments")),
    ("NCRTab", _tabs("Overview", "Containment", "Investigation", "Disposition", "Activity", "Attachments")),
    ("MRBReviewTab", _tabs("Disposition", "Actions", "Approvals", "Activity", "Attachments")),
    ("CAPATab", _tabs("Overview", "Root Cause", "Actions", "Effectiveness", "Activity", "Attachments")),
]


def proposed_lookups():
    values, removed, added = [], set(), set()
    for name, recs in current.LOOKUP_VALUES:
        recs = list(recs)
        if name in DELETED_LOOKUPS:
            removed |= {(name, i) for i, _ in recs}
        elif name == "QualityEventStatus":
            recs = [("Contained", l) if i.startswith("Contained") else (i, l) for i, l in recs]
            added.add((name, "Contained"))
        elif name == "CAPAStatus":
            recs = [("ActionPlan", l) if i == "CorrectiveActionPlan" else (i, l) for i, l in recs]
            added.add((name, "ActionPlan"))
        elif name == "NCRStatus":
            removed |= {(name, i) for i in ("RootCause", "CapaActions", "Effectiveness")}
        elif name == "ActionStatus":
            removed.add((name, "Draft"))
        elif name == "ActionType":
            recs.append(("Escalation", "Escalation"))
            added.add((name, "Escalation"))
        elif name == "DispositionType":
            recs += NEW_DISPOSITIONS
            added |= {(name, i) for i, _ in NEW_DISPOSITIONS}
        elif name == "RootCauseCategory":
            removed |= {(name, i) for i in ("Process", "FiveWhys", "Fishbone", "CausalFactor")}
            recs = [r for r in recs if r[0] in ("Process", "FiveWhys", "Fishbone", "CausalFactor")] + _rcc
            added |= {(name, i) for i, _ in _rcc if i not in ("Material", "Other")}
        values.append((name, recs))
    for name, recs in TAB_LOOKUPS:
        values.append((name, recs))
        added |= {(name, i) for i, _ in recs}
    return values, removed, added


LOOKUP_CHANGES = {
    "QualityEventStatus": "Remove the trailing space from Contained’s Id. Set IsFinal = False where it’s blank.",
    "NCRStatus": "Delete Root Cause, CAPA Actions and Effectiveness.",
    "MRBStatus": "Add Order and Is_Active.",
    "CAPAStatus": "Change Action Plan’s Id from CorrectiveActionPlan to ActionPlan.",
    "ActionStatus": "Delete Draft (already inactive).",
    "ActionType": "Add Escalation.",
    "DispositionType": "Add the spec’s other five dispositions.",
    "RootCauseCategory": "Replace with the spec’s categories. The methods are in AnalysisMethod.",
    "AnalysisMethod": "Now used by RootCause.",
    "QualityEventTab": "New. Drives the Quality Event screen’s tabs.", "NCRTab": "New. Drives the NCR screen’s tabs.",
    "MRBReviewTab": "New. Drives the MRB screen’s tabs.", "CAPATab": "New. Drives the CAPA screen’s tabs.",
    "ActionSource": "Delete the lookup.", "ActionSection": "Delete the lookup.",
    "InvestigationStepStatus": "Delete the lookup.", "RiskClassification": "Delete the lookup.", "MRBDispositionType": "Delete the lookup.",
}


def _c(x):
    return f"<code>{x}</code>"


def _ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def _lookup(name, records, cols=("Id", "Label")):
    head = "".join(f"<th>{c}</th>" for c in cols)
    rows = "".join("<tr>" + "".join(f"<td>{_c(v) if k == 0 else v}</td>" for k, v in enumerate(r)) + "</tr>" for r in records)
    return ('<div class="dm-wrap"><table class="dm"><thead><tr>' + head + "</tr></thead><tbody>" + rows + "</tbody></table></div>")


PUBLISH = "<strong>Publish.</strong> Check TrueChange shows no errors first."
FIX = "<strong>Fix the errors.</strong> Open TrueChange (the Errors tab). Each deleted attribute, record or entity shows every place that still uses it. Fix each one as described below, until there are none."
RL = "add <code>RecordTypeId</code> (RecordType Identifier, mandatory) and <code>RecordId</code> (Long Integer, mandatory), and an index on the two (entity › Indexes › New Index)"

PLAN_INTRO = (
    "<p>Work in the Dev environment, in the <code>VS_MFG_QualityAssurance</code> module, one phase at a time. "
    "There's no data to keep, so attributes, records and entities can be deleted, renamed and retyped directly; nothing needs copying. "
    "Each phase ends with a publish, so the app works again before you start the next one.</p>"
    "<p><strong>The pattern in every phase:</strong> add the new attributes, rename the ones that keep their type, "
    "delete the old ones, then fix whatever TrueChange flags. Deleting first and letting TrueChange list the breakages "
    "is faster and safer than hunting for them.</p>"
    "<p><strong>Terms:</strong> “Add an attribute” means right-click the entity › Add Entity Attribute, then set Name, "
    "Data Type and Is Mandatory in its properties. “<em>X</em> Identifier” is the Data Type for a link to entity <em>X</em>. "
    "“Rename” means select the attribute and change its Name: Service Studio updates every place that uses it. "
    "Delete rules are on the attribute’s properties (Delete Rule: Protect, Delete or Ignore). "
    "A lookup’s records are under the static entity in the Data tab; select one to change its Id, Label, Order or Is_Active.</p>"
)

PLAN = [
    ("Phase 0 · Before you start", [
        "<strong>Take a restore point.</strong> In LifeTime, tag the current version of the application (or in Service Center, download the module’s <code>.oap</code>). If anything goes wrong you can publish this version again.",
        "<strong>Pause other work on these entities</strong> until Phase 10 is done, so nobody builds on attributes that are about to go.",
        "<strong>Read the open questions</strong> below. The plan assumes NCR Investigation means scoping; if that’s wrong, stop before Phase 4. If you take either optional tidy-up, do it in Phase 1.",
    ]),
    ("Phase 1 · Lookup records", [
        "<strong>Already done:</strong> ApprovalStatus, QualityHoldStatus, ReviewStatus and RecordType exist with the right records, and SupplierContact has IsPrimary. Nothing to create.",
        "<strong>ActionType:</strong> add a record:" + _lookup("ActionType", [("Escalation", "Escalation", "7", "True", "red-light")], ("Id", "Label", "Order", "Is_Active", "Color")),
        "<strong>DispositionType:</strong> keep Use As Is, Scrap and Rework, and add the spec’s other five:"
        + _lookup("DispositionType", [("Repair", "Repair", "4", "orange-light"), ("Sort", "Sort / 100% Inspect", "5", "blue-light"),
                                      ("ReturnToVendor", "Return to Vendor", "6", "violet-light"), ("Deviation", "Deviation / Concession", "7", "yellow-light"),
                                      ("Reclassify", "Reclassify", "8", "grey-light")], ("Id", "Label", "Order", "Color")),
        "<strong>RootCauseCategory:</strong> delete the records <code>Process</code>, <code>FiveWhys</code>, <code>Fishbone</code> and <code>CausalFactor</code> (5 Whys and Fishbone are methods, already in AnalysisMethod). "
        "Keep <code>Material</code> and <code>Other</code>, and add the rest of the spec’s categories. Set Order so the list reads:"
        + _lookup("RootCauseCategory", [("People", "People", "1"), ("Machine", "Machine", "2"), ("Method", "Method", "3"), ("Material", "Material (keep)", "4"),
                                        ("Measurement", "Measurement", "5"), ("Environment", "Environment", "6"), ("Supplier", "Supplier", "7"),
                                        ("Design", "Design", "8"), ("Documentation", "Documentation", "9"), ("Training", "Training", "10"),
                                        ("System", "System", "11"), ("Other", "Other (keep)", "12")], ("Id", "Label", "Order")),
        "<strong>QualityEventStatus:</strong> open the <code>Contained</code> record and delete the trailing space at the end of its Id. Set IsFinal = False on the seven records where it’s blank (all but Draft and Closed).",
        "<strong>CAPAStatus:</strong> change the Action Plan record’s Id from <code>CorrectiveActionPlan</code> to <code>ActionPlan</code>.",
        "<strong>ActionStatus:</strong> delete the <code>Draft</code> record (it’s already inactive).",
        "<strong>NCRStatus:</strong> delete the records <code>RootCause</code>, <code>CapaActions</code> and <code>Effectiveness</code>.",
        "<strong>MRBStatus:</strong> add <code>Order</code> (Integer, mandatory) and <code>Is_Active</code> (Boolean, mandatory). Set Order 1–4 and Is_Active = True on Draft, Under Review, Disposition Approved and Completed. Leave its Id as it is (Integer).",
        "<strong>Delete the static entity <code>ActionSource</code>.</strong> Nothing references it; RecordType does its job.",
        FIX + _ul("<strong>NCR workflow</strong> that moves an NCR to Root Cause, CAPA Actions or Effectiveness: move it from Disposition to QA Approval, then Closed, instead. The CAPA carries on by itself.",
                  "<strong>Actions created as Draft:</strong> create them as Not Started.",
                  "<strong>Root cause category pickers</strong> that used 5 Whys or Fishbone: the method moves to RootCause.AnalysisMethodId in Phase 7; until then, pick a category.",
                  "<strong>Code comparing text</strong> to <code>\"Contained \"</code> or <code>\"CorrectiveActionPlan\"</code>: use <code>Entities.QualityEventStatus.Contained</code> and <code>Entities.CAPAStatus.ActionPlan</code> instead of the text.",
                  "<strong>Screens or filters</strong> that list the deleted records: remove them."),
        PUBLISH,
    ]),
    ("Phase 2 · Actions, files, approvals, comments and the audit log", [
        "<strong>Why first:</strong> later phases turn investigation steps, next steps, escalations and containment into Actions, and delete evidence links, so Action and File need to point at their record already.",
        "<strong>Action:</strong> " + RL + ". Set <code>ActionTypeId</code> to Is Mandatory = Yes. "
        "Add <code>DepartmentId</code> (Department Identifier) and <code>QuantityInspected</code>, <code>QuantityAccepted</code>, <code>QuantityRejected</code> (Decimal). Rename <code>plannedStartDate</code> → <code>PlannedStartDate</code>. "
        "Delete <code>ActionType</code> (Text), <code>Department</code> (Text), <code>SourceEntityType</code>, <code>QualityEventId</code>, <code>NCRId</code>, <code>MRBReviewId</code>, <code>CAPAId</code>, <code>SCARId</code>, "
        "<code>EvidenceId</code>, <code>LinkedSectionId</code> and <code>ActionNumber</code>. Keep <code>ActionScopeId</code>. Delete <code>ImplementationNotes</code>, <code>NoteUploadedDate</code> and <code>NoteUploadedby</code> once the screens use Comments for action notes.",
        "<strong>Delete the static entity <code>ActionSection</code>.</strong> Keep <code>ActionScope</code> (Internal, External).",
        "<strong>File:</strong> " + RL + ". Delete <code>RelatedEntityType</code>, <code>QualityEventId</code>, <code>CAPAId</code>, <code>NCRId</code>, <code>EffectivenessCheckId</code> and <code>ActionID</code>. Delete <code>FileSize</code> once the Quality Event and CAPA screens are rebuilt without the attachments size summary.",
        "<strong>Comment:</strong> " + RL + ". Delete <code>EntityType</code>.",
        "<strong>AuditLog:</strong> add <code>RecordTypeId</code> (RecordType Identifier, mandatory). Rename <code>EntityId</code> → <code>RecordId</code> and set it to Is Mandatory = Yes. Add an index on the two. "
        "Rename <code>ActionType</code> → <code>Event</code>. Delete <code>EntityType</code> and <code>QualityEventId</code>.",
        "<strong>Approval:</strong> " + RL + ". Add <code>RequestedDate</code> (Date Time, mandatory). Rename <code>ApprovalStatus</code> → <code>ApprovalStatusId</code> (it’s already an ApprovalStatus Identifier). "
        "Set <code>ApprovalDate</code> to Is Mandatory = No (it stays empty until the approver decides). Delete <code>EntityType</code>. "
        "Add a unique index on <code>RecordTypeId</code> + <code>RecordId</code> + <code>ApproverId</code>: that enforces the spec’s “no one can approve twice”.",
        "<strong>Delete the entity <code>ContainmentAction</code>.</strong> A containment step is now an Action with ActionType Containment on the NCR.",
        FIX + _ul(
            "<strong>Shared blocks</strong> (Attachments, Comments, Activity, Approvals, Actions): replace their record inputs with two, <code>RecordTypeId</code> and <code>RecordId</code>. Filter on both, and set both when creating a row. Each screen passes its own, e.g. <code>Entities.RecordType.NCR</code> and the NCR’s Id.",
            "<strong>Lists of a record’s actions</strong> (a CAPA’s actions, an NCR’s containment): filter Action on RecordTypeId and RecordId. For containment, also <code>ActionTypeId = Entities.ActionType.Containment</code>.",
            "<strong>Quality Event tabs that filtered on <code>LinkedSectionId</code>:</strong> the Containment tab filters on ActionType Containment; every other tab shows all the event’s actions, or drops its actions list.",
            "<strong>My Actions:</strong> one aggregate on Action filtered by <code>OwnerId</code>. To show each action’s record number, add With-or-Without joins to QualityEvent, NCR, MRBReview, CAPA and SCAR, each with the condition <code>Action.RecordTypeId = Entities.RecordType.X and Action.RecordId = X.Id</code>.",
            "<strong>Evidence and notes on an action:</strong> upload evidence as a File with RecordType Action and the action’s Id; File records who uploaded it and when. Notes are Comments with RecordType Action and the action’s Id. Mark Complete opens a popup with a required comment (the spec’s completion notes), saves it as a Comment, then sets the status.",
            "<strong>Department on an action:</strong> a Department dropdown instead of a text box.",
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
        "<strong>Delete</strong> <code>EventTitle</code>, <code>CustomerImpactKnown</code>, <code>ProductionStopRequired</code>, <code>StopProduction</code>, <code>BlockShipment</code>, <code>NotifyQualityManager</code> and <code>NotifySupplier</code>.",
        "<strong>Delete the entity <code>Escalation</code>.</strong>",
        FIX + _ul("<code>EventTitle</code> → use <code>ProblemTitle</code>.",
                  "<code>CustomerImpactKnown</code> → use the new <code>CustomerImpacted</code> flag.",
                  "<strong>The escalation checkboxes</strong> on the create screen (stop production, block shipment, notify quality manager, notify supplier) stay on the screen as local Boolean variables. "
                  "On save, each ticked box creates an Action: RecordType QualityEvent, the event’s Id, ActionType Escalation, ActionDescription such as “Stop production on Line 3”, an owner and a due date.",
                  "<strong>Escalation lists:</strong> Actions on the event where <code>ActionTypeId = Entities.ActionType.Escalation</code>. IsCompleted becomes the action’s status (Completed or Verified)."),
        "<strong>Traceability now lives here only.</strong> The Quality Event’s create and edit screens are where lot, product, material, supplier lot, PO, receipt, work order, location and quantities are entered.",
        PUBLISH,
    ]),
    ("Phase 4 · NCR", [
        "<strong>Add a function <code>RecordNumber</code></strong> (inputs Prefix Text, RecordDate Date Time, Id Long Integer; output Text) returning <code>Prefix + \"-\" + Year(RecordDate) + \"-\" + FormatText(Id, 5, 5, True, \"0\")</code>. Every screen shows record numbers through it: QE with DateTimeDetected, NCR with DateCreated, MRB with ReviewDate, CAPA with DateCreated, SCAR with IssueDate (CurrDate() while it’s a draft), HOLD with DatePlaced. To search by number, take the digits after the last dash and filter on Id.",
        "<strong>Add a unique index on <code>QualityEventId</code></strong> (Indexes › New Index › add QualityEventId › Is Unique = Yes). This is the one-NCR-per-event rule. Set the attribute’s Delete Rule to Protect.",
        "<strong>Add</strong> <code>ProposedDispositionId</code> (DispositionType Identifier), <code>ResponsibleDepartmentId</code> (Department Identifier), <code>InvestigationFindings</code> (Text, length 2000) and <code>InvestigationConclusion</code> (Text, length 2000).",
        "<strong>Rename</strong> <code>ContainmentVerificationResul</code> → <code>ContainmentResult</code> and <code>ContainmentVerificationComme</code> → <code>ContainmentComments</code>.",
        "<strong>Delete these 25 attributes:</strong> <code>NCRNumber</code>, <code>ProductId</code>, <code>MaterialId</code>, <code>LotId</code>, <code>SerialNumberId</code>, <code>WorkOrderId</code>, <code>SupplierId</code>, "
        "<code>PurchaseOrderId</code>, <code>ReceiptId</code>, <code>InventoryLocationId</code>, <code>DefectCodeId</code>, <code>SupplierLot</code>, <code>ProblemTitle</code>, <code>ProblemDescription</code>, "
        "<code>ActualCondition</code>, <code>DefectType</code>, <code>QuantityAffected</code>, <code>QuantitySuspect</code>, <code>ImmediateAction</code>, <code>ContainmentStatus</code>, <code>ProposedDisposition</code> (Text), "
        "<code>RiskClassificationId</code>, <code>ResponsibleDepartment</code> (Text), <code>CustomerImpact</code> and <code>RegulatoryImpact</code>.",
        "<strong>Delete the entities</strong> <code>NCRInvestigation</code>, <code>NCRInvestigationStep</code>, <code>NCRInvestigationTeamMember</code>, <code>NCRNextStep</code> and <code>NCRRecommendation</code>, "
        "<strong>and the static entities</strong> <code>InvestigationStepStatus</code> and <code>RiskClassification</code>.",
        FIX + _ul(
            "<strong>Aggregates that showed NCR traceability or problem text:</strong> add the QualityEvent entity as a source, joined on <code>NCR.QualityEventId = QualityEvent.Id</code> (Only With), and take the field from QualityEvent. For example, the NCR list’s Lot column becomes <code>QualityEvent.LotId</code> → Lot.",
            "<strong>NCR edit screen:</strong> show the traceability and problem fields from the Quality Event, read-only, with a link to it. Edits to them happen on the Quality Event.",
            "<code>ActualCondition</code> → <code>ObservedCondition</code>. <code>DefectType</code> → <code>QualityEvent.DefectCategory</code>. <code>RiskClassificationId</code> → <code>QualityEvent.SeverityId</code>. <code>ImmediateAction</code> → <code>QualityEvent.ImmediateActionNotes</code>. "
            "<code>CustomerImpact</code> / <code>RegulatoryImpact</code> → the Quality Event’s <code>CustomerImpacted</code> / <code>RegulatoryImpacted</code>. <code>ProposedDisposition</code> → <code>ProposedDispositionId</code>. <code>ResponsibleDepartment</code> → <code>ResponsibleDepartmentId</code>.",
            "<code>ContainmentStatus</code> → work it out from the NCR’s containment actions: “Complete” when every one is Completed or Verified, otherwise “In progress”.",
            "<strong>Investigation tab:</strong> Findings and Conclusion are the NCR’s two new fields; recommendations go in Conclusion. "
            "Investigation steps and next steps are Actions on the NCR (RecordType NCR): steps with ActionType Inspection, next steps with whichever type fits. StepNumber → the action’s order of DueDate; PlannedDate → PlannedStartDate; ActualDate → CompletionDate; IsCompleted → status Completed. "
            "The team list becomes the NCR’s owner plus its action owners. The analysis method picker goes; method is chosen on the CAPA’s root cause.",
            "<strong>Creating an NCR directly</strong> (not from a Quality Event): the create action first creates a Quality Event with the problem and traceability fields, then the NCR with that event’s Id.",
            "<strong>Creating a second NCR for an event</strong> now fails on the unique index. Hide or disable “Create NCR” on a Quality Event that already has one.",
        ),
        PUBLISH,
    ]),
    ("Phase 5 · MRB", [
        "<strong>MRBReview:</strong> set <code>MRBStatusId</code> to Is Mandatory = Yes, and <code>NCRId</code>’s Delete Rule to Protect. "
        "Delete <code>MRBNumber</code>, <code>QualityEventId</code>, <code>LotId</code>, <code>InventoryLocationId</code>, <code>QuantityAffected</code>, <code>DefectDescription</code>, <code>Specification</code> and <code>ApprovalHistoryId</code>.",
        "<strong>MRBDisposition:</strong> change <code>DispositionTypeId</code>’s Data Type from MRBDispositionType Identifier to DispositionType Identifier. Add <code>Quantity</code> (Decimal). Set <code>MRBReviewId</code>’s Delete Rule to Delete.",
        "<strong>Delete the static entity <code>MRBDispositionType</code>.</strong>",
        FIX + _ul(
            "<strong>MRB screens:</strong> the lot, location, quantity, defect and specification come from MRBReview → NCR → QualityEvent (two Only With joins).",
            "<strong>Approve / Reject on the MRB</strong> (which used MRBDispositionType): each approver’s decision is an Approval row with RecordType MRBReview and the review’s Id, status Approved or Rejected. “Complete MRB” checks that every required approver’s row is Approved.",
            "<strong>Disposition pickers</strong> use DispositionType, with its eight records. A split disposition is one MRBDisposition row per part, each with its Quantity.",
        ),
        PUBLISH,
    ]),
    ("Phase 6 · SCAR", [
        "<strong>SCAR:</strong> add <code>OwnerId</code> (User Identifier). Keep <code>QualityEventId</code> optional, with Delete Rule Protect. "
        "Delete <code>SCARNumber</code>, <code>NCRId</code>, <code>SupplierSite</code>, <code>ProductId</code>, <code>MaterialId</code>, <code>PurchaseOrderId</code>, <code>ReceiptId</code>, "
        "<code>InternalPartNumber</code>, <code>SupplierLot</code>, <code>QuantityAffected</code> and <code>EvidenceId</code>.",
        "<strong>SCAR8DResponse:</strong> rename <code>ReviewStatus</code> → <code>ReviewStatusId</code> (it’s already a ReviewStatus Identifier). Delete <code>AttachmentFileId</code>. Set <code>SCARId</code>’s Delete Rule to Delete.",
        FIX + _ul(
            "<strong>The SCAR’s NCR:</strong> the NCR whose <code>QualityEventId</code> equals the SCAR’s. Product, material, PO, receipt, supplier lot and quantity come from the Quality Event. Supplier site comes from Supplier.",
            "<strong>A SCAR with no Quality Event</strong> (from a supplier audit or repeat poor performance) shows those fields empty. Allow that on the screen.",
            "<strong>Evidence and 8D attachments:</strong> Files with RecordType SCAR or SCAR8DResponse.",
            "<strong>Accept / Reject / Request Clarification</strong> on an 8D section set <code>ReviewStatusId</code>.",
        ),
        PUBLISH,
    ]),
    ("Phase 7 · CAPA, root cause and effectiveness", [
        "<strong>CAPA:</strong> set <code>Title</code> to Is Mandatory = Yes. "
        "Delete <code>CAPANumber</code>, <code>QualityEventId</code>, <code>NCRId</code>, <code>SCARId</code>, <code>InvestigationSummary</code>, <code>ConfirmedRootCause</code>, <code>EscapePoint</code>, "
        "<code>EffectivenessResult</code>, <code>VerifiedById</code>, <code>VerificationDate</code>, <code>ReopenReason</code> and <code>ReopenedById</code>.",
        "<strong>RootCause:</strong> set <code>CAPAId</code> to Is Mandatory = Yes, Delete Rule Delete. Add <code>AnalysisMethodId</code> (AnalysisMethod Identifier). Rename <code>RootCause</code> → <code>Statement</code> (and make it mandatory), "
        "<code>InvestigativeSummary</code> → <code>InvestigationSummary</code>, <code>EscapePointText</code> → <code>EscapePoint</code>. "
        "Add <code>IsConfirmed</code> (Boolean, mandatory, default False). Delete <code>QualityEventId</code>, <code>NCRId</code>, <code>SCARId</code>, <code>EvidenceId</code> and <code>ConfirmedRootCause</code>.",
        "<strong>RootCauseAnalysis:</strong> set <code>RootCauseId</code> (Delete Rule Delete) and <code>Order</code> to Is Mandatory = Yes.",
        "<strong>EffectivenessCheck</strong> (EffectivenessCriterion merges into it): rename <code>Criteria</code> → <code>Criterion</code> and set it to Is Mandatory = Yes. "
        "Add <code>BaselineValue</code> and <code>TargetValue</code> (the same type as on EffectivenessCriterion) and <code>StatusId</code> (EffectivenessStatus Identifier, mandatory). "
        "Set <code>CheckedById</code> to Is Mandatory = No. Delete <code>ActionId</code>. Set <code>CAPAId</code>’s Delete Rule to Delete.",
        "<strong>Delete the entity <code>EffectivenessCriterion</code>.</strong>",
        FIX + _ul(
            "<strong>A CAPA’s events:</strong> QualityEvent where <code>CAPAId</code> = the CAPA. Its NCRs and SCARs come through those events.",
            "<strong>Starting a CAPA</strong> from a Quality Event, NCR or SCAR: create the CAPA with <code>SourceId</code> set, then set the Quality Event’s <code>CAPAId</code>. To add another event to an existing CAPA, set that event’s <code>CAPAId</code>.",
            "<strong>Root cause tab:</strong> investigation summary, confirmed root cause and escape point are the RootCause row with <code>IsConfirmed</code> = True. The “before Action Plan” rule checks that one exists. The method (5 Whys, Fishbone…) is <code>AnalysisMethodId</code>.",
            "<strong>Effectiveness tab</strong> (which used EffectivenessCriterion): list EffectivenessCheck rows for the CAPA. Name → <code>Criterion</code>, CurrentResult → <code>Result</code>, Statusid → <code>StatusId</code>; MeasurementMethod, BaselineValue, TargetValue and Comments keep their names. "
            "CreatedOn, CreatedById, UpdatedOn and UpdatedById come from the AuditLog (RecordType EffectivenessCheck).",
            "<strong>Closing a CAPA</strong> requires every one of its checks to have <code>StatusId</code> = Met (or a documented manager exception). Verified by and date are <code>CheckedById</code> and <code>CheckDate</code>.",
            "<strong>Reopening:</strong> write an AuditLog row (RecordType CAPA, Event “Reopened”, Details = the reason) and move the CAPA back to Investigation.",
            "<strong>Root cause evidence:</strong> Files with RecordType RootCause.",
        ),
        PUBLISH,
    ]),
    ("Phase 8 · Quality holds", [
        "<strong>QualityHold:</strong> set <code>QualityEventId</code> to Is Mandatory = Yes, Delete Rule Protect. Rename <code>QualityHoldStatus</code> → <code>QualityHoldStatusId</code> (it’s already a QualityHoldStatus Identifier) and set it to Is Mandatory = Yes. "
        "Rename <code>ReleaseAuthorizationId</code> → <code>ReleasedById</code>. Delete <code>HoldNumber</code>, <code>NCRId</code> and <code>MaterialId</code>.",
        FIX + _ul("A hold’s NCR comes through its Quality Event; its material through <code>Lot.MaterialId</code>.",
                  "Placing a hold sets QualityHoldStatus Active; releasing sets Released, ReleasedById and ReleaseDate.",
                  "The HOLD marker shows for lots with a hold in Active or Partially Released."),
        PUBLISH,
    ]),
    ("Phase 9 · Master data", [
        "<strong>EventType:</strong> change <code>Active</code>’s Data Type from Text to Boolean (keep it mandatory), and set Active = True on the mock records.",
        "<strong>Receipt:</strong> delete <code>SupplierId</code>; the supplier comes from the purchase order.",
        "<strong>SerialNumber:</strong> set <code>LotId</code> to Is Mandatory = Yes; delete <code>ProductId</code>; the product comes from the lot.",
        "<strong>Mock data:</strong> give every serial number a lot.",
        FIX + _ul("Event type filters compare <code>Active = True</code> instead of text.",
                  "A receipt’s supplier: Receipt → PurchaseOrder → Supplier.",
                  "A serial number’s product: SerialNumber → Lot → Product."),
        PUBLISH,
    ]),
    ("Phase 10 · Check", [
        "<strong>Deleting a Draft Quality Event</strong> (the only delete the rules allow): its actions, files, comments, approvals and audit rows have no foreign key, so the delete action removes them first (by RecordType QualityEvent and its Id), then the event. Holds and the NCR are protected, so delete those first if a draft has any.",
        "<strong>Run the demo scenario end to end</strong> in Dev: create QE-2026-00187 with lot RM48-9817, ticking Notify supplier (an Escalation action); its NCR, with findings and two investigation actions; a hold on RM48-9817 and one on FG-50022; the MRB with four approvers and a Sort / 100% Inspect disposition; the SCAR to ABC Precision Components with its 8D sections; the CAPA linked from the event, with its root cause (5 Whys), actions and effectiveness checks through to Closed.",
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
    # Entities the proposal doesn't mention stay as they are.
    mentioned = {n for _, _, _, ents in PROPOSAL for n, _, _, _ in ents}
    new = [(n, s) for _, g, _, ents in PROPOSAL if g not in static for n, _, s, _ in ents if s]
    new += [(n, s) for n, s in cur if n not in mentioned]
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
        + '<a href="#lookups">Lookups</a><a href="#decided">Decided</a><a href="#questions">Open questions</a><a href="#steps">Step-by-step plan</a></div>',
        '<h2 id="why">Why</h2><div class="card">'
        "<p>The current model's core shape is right: Quality Event → NCR → MRB, CAPA and SCAR. What makes it hard to work with is on top of that:</p><ul>"
        "<li><strong>Shortcut links.</strong> Records link to their grandparents as well as their parents (an MRB review links to its NCR and to that NCR's Quality Event and lot). The two can disagree.</li>"
        "<li><strong>Copied traceability.</strong> Quality Event, NCR and SCAR each keep their own product, material, lot, supplier, PO and receipt links, 9 to 11 each.</li>"
        "<li><strong>Two real loops.</strong> Records point at File through their evidence fields while File points back at records, and Supplier and SupplierContact point at each other.</li>"
        "<li><strong>Repeated fields.</strong> Pairs that mean the same thing (StopProduction and ProductionStopRequired, EventTitle and ProblemTitle), and root cause fields on both CAPA and RootCause.</li>"
        "<li><strong>Tables that repeat other tables.</strong> ContainmentAction, NCRInvestigationStep, NCRNextStep and Escalation are each a task, which is what Action is. EffectivenessCriterion repeats EffectivenessCheck.</li>"
        "<li><strong>Lookups that repeat other lookups.</strong> ActionSource is RecordType, InvestigationStepStatus is ActionStatus, RiskClassification is Severity, MRBDispositionType is ApprovalStatus, and RootCauseCategory holds analysis methods.</li>"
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
    vals, removed, added = proposed_lookups()
    out.append('<h2 id="lookups">Lookups</h2><div class="card">'
               + current.status_table(vals, removed, added, LOOKUP_CHANGES,
                                      note="The app's 28 lookups with their records, plus the four new screen tab lookups. <strong>Bold</strong>: new or changed. Struck through: deleted. "
                                           "Integer Ids are shown as numbers; the tab lookups show their record names.")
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
