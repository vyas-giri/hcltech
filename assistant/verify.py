import re

from cleaning.rules import NOTE_RULES

INJECTION = re.compile(dict(NOTE_RULES)["injection"], re.I)
NUMBER_WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "fifty": 50, "hundred": 100}


def split_sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def numbers(text):
    text = re.sub(r"\[S\d+\]", "", text, flags=re.I).lower()
    found = {float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text.rstrip(","))}
    return found | {float(NUMBER_WORDS[w]) for w in re.findall(r"[a-z]+", text) if w in NUMBER_WORDS}


def verify(answer, sources):
    kept, dropped = [], []
    for s in split_sentences(answer):
        cited = [int(n) for n in re.findall(r"\[S(\d+)\]", s)]
        valid = [c for c in cited if 1 <= c <= len(sources)]
        allowed = set().union(*(numbers(sources[c - 1]["text"]) for c in valid))
        ok = valid and len(valid) == len(cited) and numbers(s) <= allowed and not INJECTION.search(s)
        (kept if ok else dropped).append(s)
    return " ".join(kept), dropped
