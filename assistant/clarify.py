import re

from search.index import tokens

VAGUE = set(tokens("approval approve limit policy policies rule process procedure threshold company "
                   "allowed apply applies here there same one thing"))
REFERS = r"\b(this|that|it|same|these|those)\b"


def is_vague(question):
    return set(tokens(question)) <= VAGUE


def refers_back(question):
    return re.search(REFERS, question, re.I) is not None


def options(index, user, question):
    topics = []
    for h in index.search(question, user, k=10):
        if h["unit"]["topic"] not in topics:
            topics.append(h["unit"]["topic"])
    return topics[:4]
