import argparse

from cleaning.access import apply_access
from cleaning.loaders import load_excel, load_pdfs
from cleaning.matching import add_pdfs
from cleaning.report import Report
from cleaning.units import excel_units


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hold", nargs="*", default=[], help="PDFs to leave out, e.g. Document_09 for the upload demo")
    args = ap.parse_args()

    repo, users, guide = load_excel()
    report = Report()
    report.sheet_checks(repo, users, guide)
    units = excel_units(repo, report)
    add_pdfs(units, load_pdfs(args.hold), report)
    access = apply_access(units, users)
    for k, v in report.save(units, access)[:7]:
        print(f"{k:24} {v}")


if __name__ == "__main__":
    main()
