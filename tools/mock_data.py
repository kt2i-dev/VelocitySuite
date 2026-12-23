"""Shared values for the screen mockups: picklists read from data/model.json (so every screen shows the
app's own values) and the fictional demo records that more than one screen shows. Change a date, quantity,
owner or status here, not in a screen builder. tools/check_site.py checks the pages against the picklists.
"""
import json
from pathlib import Path

MODEL = json.loads((Path(__file__).resolve().parent / "data" / "model.json").read_text(encoding="utf-8"))


def lookup(name):
    """Active records of a static entity, in order."""
    return list(MODEL["lookups"][name].get("records", []))


SEVERITY = lookup("Severity")
PRIORITY = lookup("Priority")
SOURCES = lookup("EventSource")
DEFECT_CATEGORIES = lookup("DefectCategoryType")
DISPOSITIONS = lookup("DispositionType")
ATTACHMENT_CATEGORIES = lookup("AttachmentCategory")
ROOT_CAUSE_CATEGORIES = lookup("RootCauseCategory")
ANALYSIS_METHODS = lookup("AnalysisMethod")
CAPA_CATEGORIES = lookup("CAPACategory")
CAPA_SOURCES = lookup("CAPASource")
APPROVER_ROLES = lookup("ApproverRole")
RESULTS = lookup("EffectivenessResult")

# Records users maintain in the app (not static entities): demo values
SUPPLIERS = ["ABC Precision Components", "Delta Polymer Supply", "Keystone Alloys", "Summit Fasteners"]
USERS = ["Maria Lopez", "Kevin Jones", "David Kim"]
EVENT_TYPES = ["Nonconforming material", "Process deviation", "Customer complaint", "Equipment issue"]
SITES = ["Plant A", "Plant B"]
DEPARTMENTS = ["Receiving Quality", "Machining", "Supplier Quality"]
LOCATIONS = ["Receiving quarantine QA-01", "FG-WH-A12", "Line 3"]
DEFECT_CODES = [("DIM-01", "Outside diameter low"), ("DIM-02", "Outside diameter high"), ("DIM-05", "Runout"),
                ("DIM-07", "Thread pitch gauge failure"), ("MAT-01", "Wrong material grade"), ("MAT-02", "Hardness below specification"),
                ("SUR-01", "Scratches"), ("SUR-02", "Weld spatter"), ("LAB-01", "Label misprint"), ("OTH-01", "Missing certificate")]

# Other lists a mockup's dropdown may hold (check_site.py): records and screen choices, not lookups
OTHER_PICKLISTS = [SUPPLIERS + ["Internal"], USERS + ["Me"], EVENT_TYPES, SITES, DEPARTMENTS, LOCATIONS, [f"{c} · {d}" for c, d in DEFECT_CODES],
                   ["1", "2", "3", "4", "5"], ["25", "50", "100"], ["Lot", "Serial number", "Work order", "Material"],
                   ["Overdue", "On time", "All"], ["Quality Manager", "Plant Manager"], ["Mark Stevens"], ["RM-1042", "RM-1043"],
                   ["RM48-9817", "RM48-9818"], ["RM-1042 · Stainless steel shaft"],
                   ["QE-2026-00192 · Cracked bracket weld", "QE-2026-00190 · Resin moisture above limit"]]

# ---------- the demo story ----------
TODAY = "09/15/2026"  # lists, home, My Work, Quality Event, CAPA and Lot Trace are as of this date
AS_OF = {"ncr": "08/25/2026", "mrb": "08/28/2026", "qe": TODAY, "capa": TODAY, "scar": "09/16/2026"}
CAPA_31_DUE = "10/30/2026"
MRB_84 = "Disposition for CS22-4410 castings (porosity), 60 units"
# The one tool-life counter action, wherever it shows (an action on CAPA-2026-00031)
TOOL_LIFE = {"text": "Install tool-life counter on lathe L-4", "owner": "Mark Stevens", "due": "09/10/2026",
             "status": "Verified", "completed": "09/09/2026", "verified": "Sarah Mitchell, 09/12/2026"}

# ---------- list rows ----------
NCR_ROWS = [
    ("NCR-2026-00143", "Shaft diameter out of tolerance", "RM-1042", "Containment", "High", "RM48-9817", True, "ABC Precision Components", "Maria Lopez", "08/25/2026", False),
    ("NCR-2026-00142", "Porosity in housing casting", "CS-2210", "Disposition Approval", "Medium", "CS22-4410", True, "Northline Castings", "Kevin Jones", "08/22/2026", False),
    ("NCR-2026-00141", "Label misprint on carton", "PK-0311", "Submitted", "Low", "PK03-1187", False, "Internal (Packaging)", "Sarah Mitchell", "08/21/2026", False),
    ("NCR-2026-00140", "Thread pitch gauge failure", "FS-0880", "Investigation", "Medium", "FS08-2291", False, "Summit Fasteners", "Maria Lopez", "08/18/2026", False),
    ("NCR-2026-00139", "Seal hardness below specification", "PL-5520", "Submitted", "High", "PL55-0712", False, "Delta Polymer Supply", "David Kim", "08/15/2026", True),
    ("NCR-2026-00138", "Weld spatter on mounting bracket", "FG-31007", "Verification", "Low", "WIP-31007-B", False, "Internal (Line 3)", "Kevin Jones", "08/12/2026", False),
    ("NCR-2026-00137", "Heat-treat certificate missing", "RM-2040", "Investigation", "Critical", "RM20-5530", True, "Keystone Alloys", "Maria Lopez", "08/11/2026", True),
    ("NCR-2026-00136", "Surface scratches on cover", "FG-20415", "Draft", "Low", "FG20-0098", False, "Internal (Paint)", "Sarah Mitchell", "08/10/2026", False),
    ("NCR-2026-00135", "Bore runout out of tolerance", "MC-7781", "Disposition Approval", "Medium", "MC77-3302", False, "Internal (Machining)", "David Kim", "08/07/2026", False),
    ("NCR-2026-00131", "Wrong resin grade received", "PL-5521", "Closed", "Medium", "PL55-0650", False, "Delta Polymer Supply", "Kevin Jones", "07/29/2026", False),
]

QE_ROWS = [
    ("QE-2026-00192", "Cracked bracket weld", "FG-31007 · Line 3", "Submitted", "Medium", "Internal", "Kevin Jones", "09/15/2026", False, False),
    ("QE-2026-00191", "Customer complaint: loose fasteners", "FS-0880 · Apex Industrial Systems", "Under Review", "High", "Customer", "Maria Lopez", "09/14/2026", False, False),
    ("QE-2026-00190", "Resin moisture above limit", "PL-5520 · lot PL55-0790", "Contained", "Medium", "Internal", "David Kim", "09/12/2026", True, False),
    ("QE-2026-00189", "Paint adhesion failure on cover", "FG-20415 · Line 2", "Action Required", "Medium", "Internal", "Kevin Jones", "09/08/2026", False, True),
    ("QE-2026-00188", "Spindle vibration out of limit", "Machine MC-04", "Investigation", "Low", "Internal", "David Kim", "09/02/2026", False, False),
    ("QE-2026-00187", "RM-1042 shafts oversize", "RM-1042 · lot RM48-9817", "Investigation", "High", "Supplier", "Maria Lopez", "08/25/2026", True, True),
    ("QE-2026-00186", "Casting porosity", "CS-2210 · lot CS22-4410", "Action Required", "Medium", "Supplier", "Kevin Jones", "08/22/2026", True, False),
    ("QE-2026-00185", "Label misprint on carton", "PK-0311 · Packaging", "Verification", "Low", "Internal", "Sarah Mitchell", "08/21/2026", False, False),
    ("QE-2026-00184", "Heat-treat certificate missing", "RM-2040 · lot RM20-5530", "Investigation", "Critical", "Supplier", "Maria Lopez", "08/11/2026", True, True),
    ("QE-2026-00183", "Scratch on cover", "FG-20415", "Draft", "Low", "Internal", "Sarah Mitchell", "08/10/2026", False, False),
]

MRB_ROWS = [
    ("MRB-2026-00084", "CS22-4410 castings", "NCR-2026-00142", "Disposition Approval", "60", "Use As Is (proposed)", "2 of 3", "09/17/2026", "Kevin Jones", False),
    ("MRB-2026-00083", "PL55-0712 seals", "NCR-2026-00139", "Under Review", "300", "Return to Vendor (proposed)", "1 of 3", "08/28/2026", "David Kim", True),
    ("MRB-2026-00082", "FS08-2291 fasteners", "NCR-2026-00140", "Disposition Approval", "1,200", "Sort / 100% Inspect", "3 of 3", "09/10/2026", "Maria Lopez", False),
    ("MRB-2026-00081", "RM-1042 shafts, 160 held", "NCR-2026-00143", "Completed", "160", "Sort / 100% Inspect", "4 of 4", "08/29/2026", "Maria Lopez", False),
    ("MRB-2026-00080", "MC77-3302 housings", "NCR-2026-00135", "Under Review", "24", "Rework (proposed)", "0 of 3", "09/18/2026", "David Kim", False),
    ("MRB-2026-00079", "PK03-1187 cartons", "NCR-2026-00141", "Draft", "4,000", "–", "–", "–", "Sarah Mitchell", False),
    ("MRB-2026-00077", "PL55-0650 resin", "NCR-2026-00131", "Completed", "800", "Return to Vendor", "3 of 3", "08/02/2026", "Kevin Jones", False),
]

# Date each MRB was opened (MRBReview.CreatedOn). Part number, lot and severity come from the related NCR's row.
MRB_OPENED = {"MRB-2026-00084": "09/10/2026", "MRB-2026-00083": "08/18/2026", "MRB-2026-00082": "08/20/2026", "MRB-2026-00081": "08/27/2026",
              "MRB-2026-00080": "09/04/2026", "MRB-2026-00079": "08/21/2026", "MRB-2026-00077": "07/29/2026"}

CAPA_ROWS = [
    ("CAPA-2026-00035", "Spindle vibration out of limit", "QE-2026-00188", "Draft", "Medium", "Internal (Metrology)", "0 of 0", "David Kim", "01/22/2027", False),
    ("CAPA-2026-00034", "Fastener torque loss at customer", "QE-2026-00191 · complaint", "Investigation", "High", "Summit Fasteners", "0 of 0", "Maria Lopez", "01/15/2027", False),
    ("CAPA-2026-00033", "Seal hardness drift", "NCR-2026-00139", "Root Cause Identified", "High", "Delta Polymer Supply", "0 of 0", "David Kim", "01/08/2027", False),
    ("CAPA-2026-00032", "Paint adhesion on covers", "QE-2026-00189", "Action Plan", "Medium", "Internal (Paint)", "0 of 3", "Kevin Jones", "12/18/2026", False),
    ("CAPA-2026-00031", "Tool-wear drift on RM-1042", "NCR-2026-00143 · SCAR-2026-00024", "Implementation", "High", "ABC Precision Components", "2 of 4", "Maria Lopez", CAPA_31_DUE, False),
    ("CAPA-2026-00030", "Heat-treat certificates missing", "NCR-2026-00137", "Implementation", "Critical", "Keystone Alloys", "1 of 3", "Maria Lopez", "09/12/2026", True),
    ("CAPA-2026-00029", "Weld spatter on brackets", "NCR-2026-00138", "Effectiveness Review", "Low", "Internal (Line 3)", "3 of 3", "Kevin Jones", "12/21/2026", False),
    ("CAPA-2026-00027", "Wrong resin grade received", "NCR-2026-00131", "Closed", "Medium", "Delta Polymer Supply", "2 of 2", "Kevin Jones", "08/30/2026", False),
]

# number, problem, issued, severity, supplier, material, supplier lot, status, response due, owner, age in days, overdue
SCAR_ROWS = [
    ("SCAR-2026-00027", "Fastener torque loss at customer", "–", "Medium", "Summit Fasteners", "FS-0880", "SF-51220", "Draft", "–", "David Kim", "–", False),
    ("SCAR-2026-00026", "Heat-treat certificates missing", "08/29/2026", "Critical", "Keystone Alloys", "RM-2040", "KA-60412", "Supplier Response", "09/08/2026", "Maria Lopez", "17", True),
    ("SCAR-2026-00025", "Seal hardness below specification", "09/10/2026", "High", "Delta Polymer Supply", "PL-5520", "DP-33108", "Issued", "09/30/2026", "David Kim", "5", False),
    ("SCAR-2026-00024", "Shaft diameter out of tolerance", "09/01/2026", "High", "ABC Precision Components", "RM-1042", "SUP-84721", "Manufacturer Review", "09/18/2026", "Maria Lopez", "14", False),
    ("SCAR-2026-00021", "Burrs on bearing journals", "08/05/2026", "Medium", "ABC Precision Components", "RM-1060", "AB-83310", "Closed", "08/21/2026", "Kevin Jones", "–", False),
    ("SCAR-2026-00019", "Wrong resin grade received", "07/30/2026", "Medium", "Delta Polymer Supply", "PL-5521", "DP-29876", "Closed", "08/14/2026", "Kevin Jones", "–", False),
]
