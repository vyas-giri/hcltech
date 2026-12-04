from pathlib import Path

ROOT = Path(__file__).parent.parent
RAW = ROOT.parent / "Data" / "Raw data"
EXCEL = RAW / "IIT_Hackathon_Enterprise_Knowledge.xlsx"
PDF_DIR = RAW / "pdf"
OUT = ROOT / "output"

LABEL_RULE = "majority"  # or "strictest"
SENSITIVITY = ["Public Internal", "Internal", "Confidential", "Highly Confidential"]
PDF_DEFAULT_LABEL = "Internal"
