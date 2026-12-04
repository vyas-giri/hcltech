from pathlib import Path

from cleaning.access import apply_access
from cleaning.loaders import read_pdf
from cleaning.matching import add_pdfs
from cleaning.report import Report


def ingest_pdf(index, path, users):
    name = Path(path).stem
    units = list(index.units.values())
    if any(name in u["sources"] for u in units):
        raise ValueError(f"{name} is already indexed")

    report = Report()
    add_pdfs(units, {name: read_pdf(path)}, report)
    apply_access(units, users)

    rivals = {c["unit_a"] for c in report.conflicts}
    changed = [u for u in units if name in u["sources"] or u["unit_id"] in rivals]
    index.upsert(changed)
    index.save()
    return {"units": [u["unit_id"] for u in changed], "issues": report.issues,
            "quarantine": report.quarantine, "conflicts": report.conflicts}
