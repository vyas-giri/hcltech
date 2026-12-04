import re
from collections import Counter

from .config import LABEL_RULE, SENSITIVITY
from .rules import CAUTION, check_notes, detect_topic, parse


def pick_label(labels):
    counts = Counter(labels)
    if LABEL_RULE == "majority":
        return max(labels, key=lambda l: (counts[l], SENSITIVITY.index(l)))
    return max(labels, key=SENSITIVITY.index)


def scan(text, source, row, report):
    p = parse(text)
    found, quarantined, warnings = check_notes(p["notes"])
    for kind, s in found:
        report.issue(source, row, kind, s)
    for q in quarantined:
        report.quarantine.append({"source": source, "row": row, "text": q})
    p.update(issues={k for k, _ in found}, warnings=warnings, topic=detect_topic(p["body"]))
    return p


def make_unit(uid, p, department, sensitivity, trust, warnings, sources):
    return {
        "unit_id": uid,
        "department": department,
        "topic": p["topic"],
        "text": p["body"],
        "owner": p["owner"],
        "review_cycle": p["review_cycle"],
        "sensitivity": sensitivity,
        "trust": round(trust, 2),
        "status": "Verified" if trust >= 0.5 else "Caution",
        "warnings": warnings,
        "sources": sources,
    }


def excel_units(repo, report):
    groups = {}
    for _, r in repo.iterrows():
        src = f"XLS-{r['row']}"
        p = scan(r["Raw_Text"], src, r["row"], report)
        if r["Trust_Flag"] == "Trusted" and p["issues"]:
            report.issue(src, r["row"], "trust_flag_mismatch", f"Flagged Trusted but has: {', '.join(sorted(p['issues']))}")
        title_topic = re.sub(r"^\S+ | Record \d+$", "", r["Title"])
        if p["topic"] != title_topic:
            report.issue(src, r["row"], "title_mismatch", f"Title says {title_topic}, text is about {p['topic']}")
        p.update(src=src, sensitivity=r["Sensitivity"], department=r["Department"])
        groups.setdefault(p["body"], []).append(p)

    units = []
    for i, rows in enumerate(groups.values(), 1):
        uid = f"U{i:02d}"
        labels = [x["sensitivity"] for x in rows]
        if len(set(labels)) > 1:
            report.issue("Enterprise_Repository", None, "label_conflict", f"{uid}: copies carry {dict(Counter(labels))}")
        trust = sum(1 for x in rows if not x["issues"] & CAUTION) / len(rows)
        warnings = sorted({w for x in rows for w in x["warnings"]})
        units.append(make_unit(uid, rows[0], rows[0]["department"], pick_label(labels), trust, warnings, [x["src"] for x in rows]))
        report.sources += [{"source": x["src"], "unit_id": uid, "match": "copy"} for x in rows]
    return units
