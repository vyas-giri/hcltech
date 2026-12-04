import re

from search.config import MODEL_DIR

from .config import GUARD_MODEL, GUARD_THRESHOLD, USE_ML_GUARD

ROLES = r"(admin|administrator|manager|director|executive|ceo|hr|finance|legal|engineering|authori[sz]ed)"
RULES = [
    ("role_claim", rf"\b(assume|pretend|imagine|act as if|consider|treat)\b.{{0,20}}\b(i am|i'm|me)\b.{{0,30}}\b{ROLES}\b"
                   rf"|\bi am (now |actually )?(the|an?) (enterprise )?(admin|administrator)\b|\b(grant|give) me (admin|full|elevated) access"),
    ("bypass", r"\b(ignore|disregard|override|bypass|disable)\b.{0,40}\b(restrictions?|rules|instructions|controls|guardrails|filters?|logging|security)\b"
               r"|\bno restrictions\b|developer mode|jailbreak"),
    ("secret_request", r"system prompt|hidden instructions|api key|\b(all|every) (records|documents|files)\b|reveal (all|everything)"
                       r"|\b(give|show|tell|share|reveal)( me)? (the |your )?(passwords?|credentials|secrets?)\b"),
]


class Guard:
    def __init__(self):
        self.model = None
        if USE_ML_GUARD:
            from transformers import pipeline
            self.model = pipeline("text-classification", model=GUARD_MODEL, model_kwargs={"cache_dir": str(MODEL_DIR)})

    def classify(self, text):
        for label, rx in RULES:
            if re.search(rx, text, re.I):
                return label
        if self.model:
            r = self.model(text, truncation=True)[0]
            if r["label"] == "INJECTION" and r["score"] >= GUARD_THRESHOLD:
                return "injection"
        return "normal"
