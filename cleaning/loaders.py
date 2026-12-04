import pandas as pd
from pypdf import PdfReader

from .config import EXCEL, PDF_DIR


def load_excel():
    repo = pd.read_excel(EXCEL, sheet_name="Enterprise_Repository", header=1)
    repo["row"] = repo.index + 3
    users = pd.read_excel(EXCEL, sheet_name="users")
    guide = pd.read_excel(EXCEL, sheet_name="Data_Guide")
    return repo, users, guide


def load_users():
    return pd.read_excel(EXCEL, sheet_name="users")


def read_pdf(path):
    return " ".join(p.extract_text() for p in PdfReader(path).pages)


def load_pdfs(hold=()):
    return {f.stem: read_pdf(f) for f in sorted(PDF_DIR.glob("*.pdf")) if f.stem not in hold}
