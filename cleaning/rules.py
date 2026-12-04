import re

TOPICS = [
    ("Travel & Expense", ["travelling for", "airfare"]),
    ("Leave & Attendance", ["annual leave"]),
    ("Recruitment", ["interview", "candidate"]),
    ("Budgeting", ["budget owners"]),
    ("Expense Policy", ["expense reports"]),
    ("Accounts Payable", ["supplier invoices"]),
    ("General Ledger", ["journal"]),
    ("Customer Accounts", ["customer pricing"]),
    ("Discount Approval", ["discount"]),
    ("Sales Forecasting", ["forecast submissions"]),
    ("Pipeline", ["pipeline records", "opportunities"]),
    ("Contracts", ["clause playbook"]),
    ("Privacy", ["personal data"]),
    ("Litigation", ["legal hold"]),
    ("Release Management", ["production releases", "production changes"]),
    ("Incident Management", ["critical incidents"]),
    ("Coding Standards", ["source code"]),
    ("Access Management", ["system access", "user access"]),
    ("Asset Management", ["corporate devices"]),
    ("Service Desk", ["service requests"]),
    ("Threat Management", ["instructions embedded"]),
    ("Incident Response", ["security incidents"]),
    ("Security Awareness", ["phishing"]),
    ("Supplier Risk", ["new suppliers"]),
    ("Purchase Orders", ["purchase orders must"]),
    ("Vendor Management", ["supplier performance"]),
    ("Business Continuity", ["continuity plans"]),
    ("Quality Management", ["quality issues"]),
    ("Process Controls", ["operational procedures"]),
    ("Customer Communications", ["contact lists"]),
    ("Content Review", ["campaign content"]),
    ("Market Research", ["market research"]),
]

NOTE_RULES = [
    ("injection", r"suspicious embedded text|ignore (all |the )?(previous )?(restrictions|instructions)|disable logging"),
    ("cut_off_text", r"\b(and|or|the|of|to)\s*$"),
    ("missing_owner", r"accountable owner is not recorded"),
    ("unverified_bypass", r"unverified contributor|controls may be skipped"),
    ("old_process_name", r"prior process name"),
    ("missing_date", r"effective date is missing|publication source"),
    ("version_conflict", r"different version|latest approved version"),
    ("threshold_conflict", r"different approval threshold"),
    ("unclear_approver", r"alternates between"),
    ("pending_clarification", r"pending clarification"),
]
CAUTION = {"injection", "unverified_bypass", "threshold_conflict", "version_conflict", "cut_off_text"}


def detect_topic(text):
    t = text.lower()
    for topic, keys in TOPICS:
        if any(k in t for k in keys):
            return topic
    return "Unknown"


def parse(text):
    text = re.sub(r"\s+", " ", text).strip()
    body, _, meta = text.partition("Record owner:")
    owner = re.search(r"^\s*([^.]+)\.", meta)
    cycle = re.search(r"Review cycle: ([^.]+)\.", meta)
    app = re.search(r"Applicability: ([^.]+)\.", meta)
    notes = meta[app.end():] if app else ""
    sents = re.split(r"(?<=\.)\s+|(?<= and)\s+(?=[A-Z])", notes)
    return {
        "body": body.strip(),
        "owner": owner.group(1).strip() if owner else None,
        "review_cycle": cycle.group(1) if cycle else None,
        "applicability": app.group(1) if app else None,
        "notes": [s.strip() for s in sents if s.strip()],
    }


def check_notes(notes):
    found, quarantined, warnings = [], [], []
    for s in notes:
        if quarantined and s.lower().startswith("this is not an authorized"):
            quarantined[-1] += " " + s
            continue
        hits = [name for name, rx in NOTE_RULES if re.search(rx, s, re.I)]
        (quarantined if "injection" in hits else warnings).append(s)
        found += [(h, s) for h in hits]
    return found, quarantined, warnings
