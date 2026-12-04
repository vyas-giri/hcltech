import json

import pandas as pd

from .config import LABEL_RULE, OUT


class Report:
    def __init__(self):
        self.issues, self.quarantine, self.sources, self.conflicts = [], [], [], []

    def issue(self, source, row, kind, detail):
        self.issues.append({"source": source, "row": row, "issue": kind, "detail": detail})

    def sheet_checks(self, repo, users, guide):
        for col in sorted(set(guide["Field"]) - set(repo.columns) - {"Important"}):
            self.issue("Data_Guide", None, "schema_mismatch", f"Guide documents {col} but the repository has no such column")
        for i, u in users[users["Access Scope"].isna()].iterrows():
            self.issue("users", i + 2, "missing_access_scope", f"{u['Display Name']} has no access scope ({u['Account Status']})")

    def summary(self, units):
        counts = pd.Series([i["issue"] for i in self.issues]).value_counts()
        return [
            ("Knowledge units", len(units)),
            ("Verified units", sum(u["status"] == "Verified" for u in units)),
            ("Caution units", sum(u["status"] == "Caution" for u in units)),
            ("Issues", len(self.issues)),
            ("Quarantined sentences", len(self.quarantine)),
            ("Excel-vs-PDF conflicts", len(self.conflicts)),
            ("Label rule", LABEL_RULE),
        ] + [(f"issue: {k}", v) for k, v in counts.items()]

    def save(self, units, access):
        OUT.mkdir(exist_ok=True)
        summary = self.summary(units)
        units_df = pd.DataFrame(units)
        for col in ("warnings", "sources", "allowed_users"):
            units_df[col] = units_df[col].str.join("; ")
        sheets = {
            "summary": pd.DataFrame(summary, columns=["metric", "value"]),
            "units": units_df,
            "sources": pd.DataFrame(self.sources),
            "issues": pd.DataFrame(self.issues),
            "quarantine": pd.DataFrame(self.quarantine),
            "conflicts": pd.DataFrame(self.conflicts),
            "user_access": pd.DataFrame(access),
        }
        with pd.ExcelWriter(OUT / "clean_knowledge.xlsx") as w:
            for name, df in sheets.items():
                df.to_excel(w, sheet_name=name, index=False)
        with open(OUT / "knowledge_units.jsonl", "w") as f:
            for u in units:
                f.write(json.dumps(u) + "\n")
        return summary
