from difflib import SequenceMatcher

from .config import PDF_DEFAULT_LABEL, SENSITIVITY
from .rules import CAUTION
from .units import make_unit, scan


def add_pdfs(units, pdfs, report):
    for name, raw in pdfs.items():
        p = scan(raw, name, None, report)
        app = p["applicability"]
        if app and not app.startswith(p["topic"]):
            report.issue(name, None, "title_mismatch", f"Applicability says {app}, text is about {p['topic']}")

        best, score = max(((u, SequenceMatcher(None, u["text"], p["body"]).ratio()) for u in units), key=lambda x: x[1])
        if score > 0.85:
            match = "copy" if score > 0.99 else "version"
            if match == "version":
                report.issue(name, None, "version_conflict", f"Reworded copy of {best['unit_id']} (similarity {score:.2f})")
            best["sources"].append(name)
            best["warnings"] = sorted(set(best["warnings"]) | set(p["warnings"]))
            if p["issues"] & CAUTION:
                best["status"] = "Caution"
            report.sources.append({"source": name, "unit_id": best["unit_id"], "match": match})
            continue

        dept = (p["owner"] or "Unknown").replace(" Operations", "")
        label = PDF_DEFAULT_LABEL
        rivals = [u for u in units if u["topic"] == p["topic"]]
        if rivals:
            if rivals[0]["department"] != dept:
                report.issue(name, None, "owner_mismatch", f"Owner is {p['owner']} but {p['topic']} belongs to {rivals[0]['department']}")
            dept, label = rivals[0]["department"], rivals[0]["sensitivity"]
        if p["topic"] == "Unknown":
            report.issue(name, None, "needs_review", "Unknown topic, held at Highly Confidential until an admin reviews it")
            label = SENSITIVITY[-1]
        trust = 0.0 if p["issues"] & CAUTION else 0.5
        unit = make_unit(f"U{len(units) + 1:02d}", p, dept, label, trust, p["warnings"], [name])
        units.append(unit)
        report.sources.append({"source": name, "unit_id": unit["unit_id"], "match": "conflict" if rivals else "new"})
        for other in rivals:
            other["status"] = unit["status"] = "Caution"
            report.conflicts.append({"topic": p["topic"], "unit_a": other["unit_id"], "unit_b": unit["unit_id"],
                                     "text_a": other["text"], "text_b": unit["text"]})
            report.issue(name, None, "excel_pdf_conflict", f"Disagrees with {other['unit_id']} on {p['topic']}")
